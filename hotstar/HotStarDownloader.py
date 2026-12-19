import json
import os
import shutil
import subprocess
import sys
import tkinter as tk
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from queue import Empty, Queue
from threading import Event
from tkinter import messagebox, ttk
from urllib.parse import urlsplit

import m3u8
import requests

if __package__:
    from .seasonsExtractor import (
        load_episodes as fetch_season_episodes,
        parse_show_url,
    )
else:
    from seasonsExtractor import load_episodes as fetch_season_episodes, parse_show_url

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
    if not os.path.isfile(TOKEN_FILE):
        raise FileNotFoundError(
            f"{TOKEN_FILE} is missing. Place hotstar_token.txt next to "
        )
    with open(TOKEN_FILE, "r", encoding="utf-8") as file:
        user_token = file.read().strip()

    if not user_token:
        raise ValueError("hotstar_token.txt is empty.")
    return user_token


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


def season_output_dir(show_url, season_number):
    show_name, show_id = parse_show_url(show_url)
    return os.path.join(
        OUTPUT_DIR, f"{show_name}_{show_id}", f"Season_{season_number}"
    )


def episode_output_path(title, output_dir=OUTPUT_DIR):
    return os.path.join(output_dir, title + ".ts")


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


def _check_not_stopping(stop_event):
    if stop_event and stop_event.is_set():
        raise InterruptedError("The application is shutting down.")


def resolve_episode_stream_url(episode, headers, stop_event=None):
    _check_not_stopping(stop_event)
    url = "https://www.hotstar.com/api/internal/bff" + episode["pageUrl"]

    with requests.Session() as session:
        session.headers.update(headers)
        response = session.get(url, params=PARAMS, timeout=30)
        response.raise_for_status()
        _check_not_stopping(stop_event)
        loaded_data = response.json()

    media_assets = loaded_data["success"]["page"]["spaces"]["player"][
        "widget_wrappers"
    ][0]["widget"]["data"]["player_config"]["media_asset"]
    stream_url = media_assets["primary"]["content_url"]
    if not stream_url:
        stream_url = media_assets["fallback"]["content_url"]
    if not stream_url:
        raise ValueError("No playable URL found.")

    return stream_url


def open_stream_url(stream_url):
    if not urlsplit(stream_url).path.lower().endswith(".mpd"):
        if not webbrowser.open(stream_url):
            raise RuntimeError("The default browser could not be opened.")
        return "browser"

    vlc_executable = shutil.which("vlc")
    if not vlc_executable:
        for program_files in (
            os.environ.get("ProgramFiles"),
            os.environ.get("ProgramFiles(x86)"),
            os.environ.get("LOCALAPPDATA"),
        ):
            if not program_files:
                continue
            candidate = os.path.join(program_files, "VideoLAN", "VLC", "vlc.exe")
            if os.path.isfile(candidate):
                vlc_executable = candidate
                break

    if not vlc_executable:
        raise FileNotFoundError(
            "VLC was not found. Install VLC or add it to PATH to play MPD streams."
        )

    subprocess.Popen([vlc_executable, stream_url])
    return "VLC"


def download_episode(
    episode, headers, progress_callback=None, output_dir=OUTPUT_DIR, stop_event=None
):
    _check_not_stopping(stop_event)
    title = txt2filename(episode["title"])
    output_path = episode_output_path(title, output_dir)
    if os.path.isfile(output_path):
        return None

    stream_url = resolve_episode_stream_url(episode, headers, stop_event)
    return download_stream(
        stream_url, title, progress_callback, output_dir, stop_event
    )


def download_stream(
    master_url,
    file_name,
    progress_callback=None,
    output_dir=OUTPUT_DIR,
    stop_event=None,
):
    _check_not_stopping(stop_event)
    output_path = episode_output_path(file_name, output_dir)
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
        _check_not_stopping(stop_event)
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

        _check_not_stopping(stop_event)
        child_response = session.get(best_stream.absolute_uri, timeout=30)
        child_response.raise_for_status()
        _check_not_stopping(stop_event)
        child_playlist = m3u8.loads(child_response.text, uri=child_response.url)

        os.makedirs(output_dir, exist_ok=True)
        total_segments = len(child_playlist.segments)

        try:
            with open(output_path, "wb") as output_file:
                for index, segment in enumerate(child_playlist.segments, 1):
                    _check_not_stopping(stop_event)
                    segment_response = session.get(segment.absolute_uri, timeout=30)
                    segment_response.raise_for_status()
                    _check_not_stopping(stop_event)
                    output_file.write(segment_response.content)
                    if progress_callback:
                        progress_callback(
                            f"Downloading segments {index}/{total_segments}"
                        )
                _check_not_stopping(stop_event)
        except InterruptedError:
            if os.path.isfile(output_path):
                os.remove(output_path)
            raise
        except requests.RequestException:
            if stop_event and stop_event.is_set() and os.path.isfile(output_path):
                os.remove(output_path)
            raise

    return output_path


class DownloaderApp:
    def __init__(self, root, episodes, headers):
        self.root = root
        self.episodes = episodes
        self.headers = headers
        self.stop_event = Event()
        self.events = Queue()
        self.executor = None
        self.loading_executor = None
        self.loading_future = None
        self.play_executor = None
        self.play_future = None
        self.playing_title = ""
        self.loading_show_url = ""
        self.loading_season_number = 0
        self.output_dir = OUTPUT_DIR
        self.futures = {}
        self.completed = 0
        self.succeeded = 0
        self.skipped = 0
        self.failed = 0

        root.protocol("WM_DELETE_WINDOW", self.close)
        root.title("Hotstar Episode Downloader")
        root.geometry("900x600")
        root.minsize(650, 400)

        controls = ttk.Frame(root, padding=10)
        controls.pack(fill="x")

        ttk.Label(controls, text="Show URL:").grid(
            row=1, column=0, sticky="w", pady=(10, 0)
        )
        self.show_url_var = tk.StringVar()
        ttk.Entry(controls, textvariable=self.show_url_var, width=50).grid(
            row=1, column=1, columnspan=5, sticky="w", pady=(10, 0)
        )
        self.load_button = ttk.Button(
            controls, text="Load episodes", command=self.load_episodes
        )
        self.load_button.grid(row=1, column=6, sticky="e", pady=(10, 0))

        ttk.Label(controls, text="Season number:").grid(
            row=2, column=0, sticky="w", pady=(8, 0)
        )
        self.season_number_var = tk.StringVar()
        ttk.Entry(controls, textvariable=self.season_number_var, width=8).grid(
            row=2, column=1, sticky="w", pady=(8, 0)
        )

        ttk.Label(controls, text="From episode:").grid(row=0, column=0, sticky="w")
        self.start_var = tk.StringVar(value="1")
        self.start_spinbox = ttk.Spinbox(
            controls,
            from_=1,
            to=max(1, len(episodes)),
            textvariable=self.start_var,
            width=8,
        )
        self.start_spinbox.grid(row=0, column=1, padx=(5, 15))

        ttk.Label(controls, text="To episode:").grid(row=0, column=2, sticky="w")
        self.end_var = tk.StringVar(value=str(max(1, min(20, len(episodes)))))
        self.end_spinbox = ttk.Spinbox(
            controls,
            from_=1,
            to=max(1, len(episodes)),
            textvariable=self.end_var,
            width=8,
        )
        self.end_spinbox.grid(row=0, column=3, padx=(5, 15))

        ttk.Label(controls, text="Concurrent downloads (max 20):").grid(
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
            controls,
            text="Start downloads",
            command=self.start_downloads,
            state="normal" if episodes else "disabled",
        )
        self.start_button.grid(row=0, column=6)

        self.status_var = tk.StringVar(value=f"{len(episodes)} episodes available")
        ttk.Label(root, textvariable=self.status_var, padding=(10, 0)).pack(
            fill="x", anchor="w"
        )
        action_frame = ttk.Frame(root, padding=(10, 0))
        action_frame.pack(fill="x")
        self.play_button = ttk.Button(
            action_frame,
            text="Play selected episode",
            command=self.play_selected_episode,
            state="disabled",
        )
        self.play_button.pack(side="right")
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
        self.table.bind("<<TreeviewSelect>>", self._on_episode_selected)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def start_downloads(self):
        if not self.episodes:
            messagebox.showerror(
                "No episodes loaded", "Load episodes before starting downloads."
            )
            return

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
        self.play_button.configure(state="disabled")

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
            output_exists = os.path.isfile(
                episode_output_path(txt2filename(title), self.output_dir)
            )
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
            future = self.executor.submit(
                self._download_one,
                episode_number,
                episode,
                self.output_dir,
                self.stop_event,
            )
            self.futures[future] = episode_number

        self.start_button.configure(state="disabled")
        self.status_var.set(
            f"Queued {len(pending)} episode(s); skipped {self.skipped} existing"
        )
        self.root.after(100, self._poll)

    def _download_one(self, episode_number, episode, output_dir, stop_event):
        _check_not_stopping(stop_event)

        def report_progress(status):
            _check_not_stopping(stop_event)
            self.events.put((episode_number, status))

        self.events.put((episode_number, "Looking up stream"))
        return download_episode(
            episode, self.headers, report_progress, output_dir, stop_event
        )

    def close(self):
        self.stop_event.set()
        for future in self.futures:
            future.cancel()
        for future in (self.loading_future, self.play_future):
            if future:
                future.cancel()

        for executor in (
            self.executor,
            self.loading_executor,
            self.play_executor,
        ):
            if executor:
                executor.shutdown(wait=False)

        self.root.destroy()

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

    def load_episodes(self):
        if self.futures or self.play_future:
            messagebox.showerror(
                "Downloads in progress",
                "Wait for the current action to finish before loading "
                "another season.",
            )
            return

        show_url = self.show_url_var.get().strip()
        try:
            season_number = int(self.season_number_var.get())
        except ValueError:
            messagebox.showerror(
                "Invalid season number", "Season number must be a positive integer."
            )
            return

        if not show_url or season_number < 1:
            messagebox.showerror(
                "Invalid show details",
                "Enter a Hotstar show URL and a positive season number.",
            )
            return

        self.loading_show_url = show_url
        self.loading_season_number = season_number
        self.load_button.configure(state="disabled")
        self.start_button.configure(state="disabled")
        self.play_button.configure(state="disabled")
        self.status_var.set(f"Loading season {season_number} episodes...")
        self.loading_executor = ThreadPoolExecutor(max_workers=1)
        self.loading_future = self.loading_executor.submit(
            fetch_season_episodes,
            show_url,
            season_number,
            self.headers,
            self.stop_event,
        )
        self.root.after(100, self._poll_episode_load)

    def _poll_episode_load(self):
        if not self.loading_future.done():
            self.root.after(100, self._poll_episode_load)
            return

        future = self.loading_future
        self.loading_future = None
        self.loading_executor.shutdown(wait=False)
        self.loading_executor = None

        try:
            episodes = future.result()
        except Exception as error:
            self.status_var.set("Episode loading failed")
            messagebox.showerror("Episode loading error", str(error))
            self.load_button.configure(state="normal")
            self.start_button.configure(state="normal" if self.episodes else "disabled")
            self._on_episode_selected()
            return

        self.episodes = episodes
        self.output_dir = season_output_dir(
            self.loading_show_url, self.loading_season_number
        )
        episode_count = len(episodes)
        self.start_var.set("1")
        self.end_var.set(str(max(1, min(20, episode_count))))
        self.start_spinbox.configure(to=max(1, episode_count))
        self.end_spinbox.configure(to=max(1, episode_count))
        self.start_button.configure(state="normal" if episodes else "disabled")
        self.load_button.configure(state="normal")
        self.play_button.configure(state="disabled")

        for item in self.table.get_children():
            self.table.delete(item)
        for episode_number, episode in enumerate(episodes, start=1):
            self.table.insert(
                "",
                "end",
                iid=str(episode_number),
                values=(episode_number, episode["title"], "Ready"),
            )

        self.status_var.set(
            f"{episode_count} episodes loaded for {self.loading_show_url}, "
            f"season {self.loading_season_number}"
        )

    def _on_episode_selected(self, event=None):
        can_play = bool(self.table.selection()) and not (
            self.loading_future or self.play_future
        )
        self.play_button.configure(state="normal" if can_play else "disabled")

    def play_selected_episode(self):
        selection = self.table.selection()
        if not selection:
            return

        try:
            episode_number = int(selection[0])
            if episode_number < 1:
                raise ValueError
            episode = self.episodes[episode_number - 1]
        except (ValueError, IndexError):
            messagebox.showerror(
                "Unable to play episode", "Select a valid episode from the list."
            )
            return

        self.playing_title = episode["title"]
        self.play_button.configure(state="disabled")
        self.load_button.configure(state="disabled")
        self.status_var.set(f"Looking up stream for {self.playing_title}...")
        self.play_executor = ThreadPoolExecutor(max_workers=1)
        self.play_future = self.play_executor.submit(
            resolve_episode_stream_url, episode, self.headers, self.stop_event
        )
        self.root.after(100, self._poll_play)

    def _poll_play(self):
        if not self.play_future.done():
            self.root.after(100, self._poll_play)
            return

        future = self.play_future
        self.play_future = None
        self.play_executor.shutdown(wait=False)
        self.play_executor = None
        self.load_button.configure(state="normal")

        try:
            stream_url = future.result()
            player = open_stream_url(stream_url)
        except Exception as error:
            self.status_var.set("Unable to open episode stream")
            messagebox.showerror("Play episode error", str(error))
        else:
            self.status_var.set(
                f"Opened stream for {self.playing_title} in {player}"
            )

        self._on_episode_selected()


def launch_gui(episodes, headers):
    root = tk.Tk()
    DownloaderApp(root, episodes, headers)
    root.mainloop()


def main():
    try:
        user_token = load_inputs()
        headers = build_headers(user_token)
    except (OSError, ValueError) as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Downloader setup error", str(error))
        root.destroy()
        return

    launch_gui([], headers)


if __name__ == "__main__":
    main()
