import os
import shutil
import subprocess
import webbrowser
from urllib.parse import urlsplit

import requests

if __package__:
    from .config import PARAMS
else:
    from endpoints.config import PARAMS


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
