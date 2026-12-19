from concurrent.futures import ThreadPoolExecutor
from tkinter import messagebox

if __package__ and "." in __package__:
    from ..endpoints.streams import (
        open_stream_url,
        resolve_episode_stream_url,
    )
else:
    from endpoints.streams import open_stream_url, resolve_episode_stream_url


class PlaybackMixin:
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
