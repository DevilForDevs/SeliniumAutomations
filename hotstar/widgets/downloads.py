import os
from concurrent.futures import ThreadPoolExecutor
from tkinter import messagebox

if __package__ and "." in __package__:
    from ..endpoints.config import MAX_WORKERS
    from ..endpoints.media import download_episode
    from ..endpoints.streams import _check_not_stopping
    from ..utils.paths import episode_output_path, txt2filename
else:
    from endpoints.config import MAX_WORKERS
    from endpoints.media import download_episode
    from endpoints.streams import _check_not_stopping
    from utils.paths import episode_output_path, txt2filename


class DownloadMixin:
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
