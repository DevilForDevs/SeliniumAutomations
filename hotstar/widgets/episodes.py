from concurrent.futures import ThreadPoolExecutor
from tkinter import messagebox

if __package__ and "." in __package__:
    from ..seasonsExtractor import load_episodes as fetch_season_episodes
    from ..utils.paths import season_output_dir
else:
    from seasonsExtractor import load_episodes as fetch_season_episodes
    from utils.paths import season_output_dir


class EpisodeMixin:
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
