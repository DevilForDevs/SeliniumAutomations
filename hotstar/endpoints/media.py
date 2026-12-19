import os

import m3u8
import requests

if __package__ and "." in __package__:
    from .config import OUTPUT_DIR, USER_AGENT
    from ..utils.paths import episode_output_path, txt2filename
    from .streams import (
        _check_not_stopping,
        resolve_episode_stream_url,
    )
else:
    from endpoints.config import OUTPUT_DIR, USER_AGENT
    from utils.paths import episode_output_path, txt2filename
    from endpoints.streams import _check_not_stopping, resolve_episode_stream_url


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
