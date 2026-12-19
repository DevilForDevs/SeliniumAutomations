import tkinter as tk
from queue import Queue
from threading import Event
from tkinter import messagebox

if __package__:
    from .endpoints.config import OUTPUT_DIR, build_headers, load_inputs
    from .widgets.download_polling import DownloadPollingMixin
    from .widgets.downloads import DownloadMixin
    from .widgets.episodes import EpisodeMixin
    from .widgets.playback import PlaybackMixin
    from .widgets.window import WindowMixin
else:
    from endpoints.config import OUTPUT_DIR, build_headers, load_inputs
    from widgets.download_polling import DownloadPollingMixin
    from widgets.downloads import DownloadMixin
    from widgets.episodes import EpisodeMixin
    from widgets.playback import PlaybackMixin
    from widgets.window import WindowMixin


class DownloaderApp(
    WindowMixin,
    DownloadMixin,
    DownloadPollingMixin,
    EpisodeMixin,
    PlaybackMixin,
):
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
        self._build_window()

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
