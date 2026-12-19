import os
from queue import Empty


class DownloadPollingMixin:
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
