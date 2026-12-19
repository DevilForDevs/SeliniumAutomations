import json
import os
import sys
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from queue import Empty, Queue
from tkinter import messagebox, ttk

import m3u8
import requests

BASE_DIR = os.path.dirname(
    sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
)
PARENT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = (
    BASE_DIR if os.path.isfile(os.path.join(BASE_DIR, "episodes.json")) else PARENT_DIR
)
EPISODES_JSON = os.path.join(DATA_DIR, "episodes.json")
TOKEN_FILE = os.path.join(DATA_DIR, "hotstar_token.txt")
OUTPUT_DIR = os.path.join(PARENT_DIR, "episodes")
MAX_WORKERS = 10

CLIENT_CAPABILITIES = {
    "ads": ["non_ssai"],
    "audio_channel": ["stereo"],
    "container": ["fmp4", "fmp4br", "ts"],
    "dvr": ["short"],
    "dynamic_range": ["sdr"],
    "encryption": ["widevine", "plain"],
    "ladder": ["web", "tv", "phone"],
    "package": ["dash", "hls"],
    "resolution": ["sd", "hd", "fhd"],
    "video_codec": ["h264"],
    "video_codec_non_secure": ["h264"],
}

DRM_PARAMETERS = {
    "hdcp_version": ["HDCP_V2_2"],
    "widevine_security_level": ["SW_SECURE_DECODE"],
    "playready_security_level": [],
}

PARAMS = {
    "ulp_id": "693",
    "client_capabilities": json.dumps(CLIENT_CAPABILITIES),
    "drm_parameters": json.dumps(DRM_PARAMETERS),
    "request_features": "consent_supported",
    "lang": "hin",
}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/159.0.0.0 Safari/537.36"
)


def load_inputs():
    if not os.path.isfile(EPISODES_JSON):
        raise FileNotFoundError(
            f"{EPISODES_JSON} is missing. Place episodes.json next to this script "
            "or in its parent folder."
        )
    if not os.path.isfile(TOKEN_FILE):
        raise FileNotFoundError(
            f"{TOKEN_FILE} is missing. Place hotstar_token.txt next to "
            "episodes.json."
        )

    with open(EPISODES_JSON, "r", encoding="utf-8") as file:
        episodes = json.load(file)
    with open(TOKEN_FILE, "r", encoding="utf-8") as file:
        user_token = file.read().strip()

    if not isinstance(episodes, list):
        raise ValueError("episodes.json must contain a list of episodes.")
    if not user_token:
        raise ValueError("hotstar_token.txt is empty.")
    return episodes, user_token


def build_headers(user_token):
    return {
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "identity",
        "Accept-Language": "eng",
        "Origin": "https://www.hotstar.com",
        "Referer": "https://www.hotstar.com/in/shows/",
        "User-Agent": USER_AGENT,
        "sec-ch-ua": (
            '"Google Chrome";v="159", "Not/A)Brand";v="8", "Chromium";v="159"'
        ),
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "priority": "u=1, i",
        "x-country-code": "in",
        "x-hs-accept-language": "eng",
        "x-hs-app": "261203000",
        "x-hs-client": (
            "platform:web;app_version:26.12.03.0;"
            "browser:Chrome;schema_version:0.0.1900;"
            "os:Windows;os_version:10;"
            "browser_version:159;network_data:4g"
        ),
        "x-hs-is-retry": "false",
        "x-hs-platform": "web",
        "x-hs-retry-count": "0",
        "x-hs-usertoken": user_token,
    }


def episode_output_path(title):
    return os.path.join(OUTPUT_DIR, title + ".ts")


def txt2filename(txt):
    special_characters = [
        "@",
        "#",
        "$",
        "*",
        "&",
        "<",
        ">",
        "/",
        "\b",
        "|",
        "?",
        "CON",
        " PRN",
        " AUX",
        " NUL",
        " COM0",
        " COM1",
        " COM2",
        " COM3",
        " COM4",
        " COM5",
        " COM6",
        " COM7",
        " COM8",
        " COM9",
        " LPT0",
        " LPT1",
        " LPT2",
        " LPT3",
        " LPT4",
        " LPT5",
        " LPT6",
        " LPT7",
        " LPT8",
        "LPT9",
        ":",
        '"',
        "'",
    ]
    normal_string = str(txt)
    for sc in special_characters:
        normal_string = normal_string.replace(sc, "")

    return normal_string


def download_episode(episode, headers, progress_callback=None):
    title = txt2filename(episode["title"])
    output_path = episode_output_path(title)
    if os.path.isfile(output_path):
        return None

    url = "https://www.hotstar.com/api/internal/bff" + episode["pageUrl"]

    with requests.Session() as session:
        session.headers.update(headers)
        response = session.get(url, params=PARAMS, timeout=30)
        response.raise_for_status()
        loaded_data = response.json()

    media_assets = loaded_data["success"]["page"]["spaces"]["player"][
        "widget_wrappers"
    ][0]["widget"]["data"]["player_config"]["media_asset"]
    stream_url = media_assets["primary"]["content_url"]
    if not stream_url:
        stream_url = media_assets["fallback"]["content_url"]
    if not stream_url:
        raise ValueError("No playable URL found.")

    return download_stream(stream_url, title, progress_callback)


def download_stream(master_url, file_name, progress_callback=None):
    output_path = episode_output_path(file_name)
    if os.path.isfile(output_path):
        return None

    with requests.Session() as session:
        session.headers.update(
            {
                "User-Agent": USER_AGENT,
                "Accept": "*/*",
                "Referer": "https://www.hotstar.com/",
                "Origin": "https://www.hotstar.com",
            }
        )
        response = session.get(master_url, timeout=30)
        response.raise_for_status()
        playlist = m3u8.loads(response.text, uri=response.url)

        best_stream = max(
            playlist.playlists,
            key=lambda stream: (
                stream.stream_info.resolution[1] if stream.stream_info.resolution else 0
            ),
            default=None,
        )
        if not best_stream:
            raise ValueError("No child playlists found.")

        child_response = session.get(best_stream.absolute_uri, timeout=30)
        child_response.raise_for_status()
        child_playlist = m3u8.loads(child_response.text, uri=child_response.url)

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        total_segments = len(child_playlist.segments)

        with open(output_path, "wb") as output_file:
            for index, segment in enumerate(child_playlist.segments, 1):
                segment_response = session.get(segment.absolute_uri, timeout=30)
                segment_response.raise_for_status()
                output_file.write(segment_response.content)
                if progress_callback:
                    progress_callback(f"Downloading segments {index}/{total_segments}")

    return output_path


class DownloaderApp:
    def __init__(self, root, episodes, headers):
        self.root = root
        self.episodes = episodes
        self.headers = headers
        self.events = Queue()
        self.executor = None
        self.futures = {}
        self.completed = 0
        self.succeeded = 0
        self.skipped = 0
        self.failed = 0

        root.title("Hotstar Episode Downloader")
        root.geometry("900x600")
        root.minsize(650, 400)

        controls = ttk.Frame(root, padding=10)
        controls.pack(fill="x")

        ttk.Label(controls, text="From episode:").grid(row=0, column=0, sticky="w")
        self.start_var = tk.StringVar(value="1")
        ttk.Spinbox(
            controls,
            from_=1,
            to=len(episodes),
            textvariable=self.start_var,
            width=8,
        ).grid(row=0, column=1, padx=(5, 15))

        ttk.Label(controls, text="To episode:").grid(row=0, column=2, sticky="w")
        self.end_var = tk.StringVar(value=str(min(10, len(episodes))))
        ttk.Spinbox(
            controls,
            from_=1,
            to=len(episodes),
            textvariable=self.end_var,
            width=8,
        ).grid(row=0, column=3, padx=(5, 15))

        ttk.Label(controls, text="Concurrent downloads (max 10):").grid(
            row=0, column=4, sticky="w"
        )
        self.workers_var = tk.StringVar(value="10")
        ttk.Spinbox(
            controls,
            from_=1,
            to=MAX_WORKERS,
            textvariable=self.workers_var,
            width=5,
        ).grid(row=0, column=5, padx=(5, 15))

        self.start_button = ttk.Button(
            controls, text="Start downloads", command=self.start_downloads
        )
        self.start_button.grid(row=0, column=6)

        self.status_var = tk.StringVar(value=f"{len(episodes)} episodes available")
        ttk.Label(root, textvariable=self.status_var, padding=(10, 0)).pack(
            fill="x", anchor="w"
        )
        self.progress = ttk.Progressbar(root, mode="determinate")
        self.progress.pack(fill="x", padx=10, pady=8)

        table_frame = ttk.Frame(root, padding=(10, 0, 10, 10))
        table_frame.pack(fill="both", expand=True)
        self.table = ttk.Treeview(
            table_frame,
            columns=("number", "title", "status"),
            show="headings",
        )
        self.table.heading("number", text="#")
        self.table.heading("title", text="Episode")
        self.table.heading("status", text="Status")
        self.table.column("number", width=55, stretch=False, anchor="center")
        self.table.column("title", width=550)
        self.table.column("status", width=220)
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.table.yview
        )
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def start_downloads(self):
        try:
            start = int(self.start_var.get())
            end = int(self.end_var.get())
            workers = int(self.workers_var.get())
        except ValueError:
            messagebox.showerror(
                "Invalid input",
                "Episode numbers and workers must be integers.",
            )
            return

        if start < 1 or end < start or end > len(self.episodes):
            messagebox.showerror(
                "Invalid range",
                f"Choose an episode range from 1 to {len(self.episodes)}.",
            )
            return
        if workers < 1 or workers > MAX_WORKERS:
            messagebox.showerror(
                "Invalid worker count",
                f"Concurrent downloads must be between 1 and {MAX_WORKERS}.",
            )
            return

        for item in self.table.get_children():
            self.table.delete(item)

        selected = list(range(start, end + 1))
        self.progress.configure(maximum=len(selected), value=0)
        self.completed = 0
        self.succeeded = 0
        self.skipped = 0
        self.failed = 0
        self.futures = {}
        self.executor = None
        pending = []

        for episode_number in selected:
            episode = self.episodes[episode_number - 1]
            row_id = str(episode_number)
            title = episode.get("title", "Untitled")
            output_exists = os.path.isfile(episode_output_path(title))
            self.table.insert(
                "",
                "end",
                iid=row_id,
                values=(
                    episode_number,
                    title,
                    "Skipped (already exists)" if output_exists else "Queued",
                ),
            )
            if output_exists:
                self.skipped += 1
                self.completed += 1
            else:
                pending.append((episode_number, episode))

        self.progress.configure(value=self.completed)
        if pending:
            self.executor = ThreadPoolExecutor(
                max_workers=min(workers, len(pending), MAX_WORKERS)
            )
        for episode_number, episode in pending:
            future = self.executor.submit(self._download_one, episode_number, episode)
            self.futures[future] = episode_number

        self.start_button.configure(state="disabled")
        self.status_var.set(
            f"Queued {len(pending)} episode(s); skipped {self.skipped} existing"
        )
        self.root.after(100, self._poll)

    def _download_one(self, episode_number, episode):
        def report_progress(status):
            self.events.put((episode_number, status))

        self.events.put((episode_number, "Looking up stream"))
        return download_episode(episode, self.headers, report_progress)

    def _poll(self):
        while True:
            try:
                episode_number, status = self.events.get_nowait()
            except Empty:
                break
            if self.table.exists(str(episode_number)):
                self.table.set(str(episode_number), "status", status)

        for future, episode_number in list(self.futures.items()):
            if not future.done():
                continue
            del self.futures[future]
            try:
                output_path = future.result()
            except Exception as error:
                self.failed += 1
                status = f"Failed: {error}"
            else:
                if output_path is None:
                    self.skipped += 1
                    status = "Skipped (already exists)"
                else:
                    self.succeeded += 1
                    status = f"Completed: {os.path.basename(output_path)}"
            self.table.set(str(episode_number), "status", status)
            self.completed += 1
            self.progress.configure(value=self.completed)
            self.status_var.set(
                f"Finished {self.completed}/{self.progress['maximum']} "
                f"({self.succeeded} completed, {self.skipped} skipped, "
                f"{self.failed} failed)"
            )

        if self.futures:
            self.root.after(100, self._poll)
        else:
            if self.executor:
                self.executor.shutdown(wait=False)
                self.executor = None
            self.start_button.configure(state="normal")
            self.status_var.set(
                f"Finished: {self.succeeded} completed, {self.skipped} skipped, "
                f"{self.failed} failed"
            )


def launch_gui(episodes, headers):
    root = tk.Tk()
    DownloaderApp(root, episodes, headers)
    root.mainloop()


def main():
    try:
        episodes, user_token = load_inputs()
        headers = build_headers(user_token)
    except (OSError, ValueError) as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Downloader setup error", str(error))
        root.destroy()
        return

    launch_gui(episodes, headers)


if __name__ == "__main__":
    main()
