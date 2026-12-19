import tkinter as tk
from tkinter import ttk

if __package__ and "." in __package__:
    from ..endpoints.config import MAX_WORKERS
else:
    from endpoints.config import MAX_WORKERS


class WindowMixin:
    def _build_window(self):
        root = self.root
        root.title("Hotstar Episode Downloader")
        root.geometry("900x600")
        root.minsize(650, 400)
        self._build_controls()

        self.status_var = tk.StringVar(value=f"{len(self.episodes)} episodes available")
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
        self._build_episode_table()

    def _build_controls(self):
        controls = ttk.Frame(self.root, padding=10)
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
            to=max(1, len(self.episodes)),
            textvariable=self.start_var,
            width=8,
        )
        self.start_spinbox.grid(row=0, column=1, padx=(5, 15))

        ttk.Label(controls, text="To episode:").grid(row=0, column=2, sticky="w")
        self.end_var = tk.StringVar(
            value=str(max(1, min(20, len(self.episodes))))
        )
        self.end_spinbox = ttk.Spinbox(
            controls,
            from_=1,
            to=max(1, len(self.episodes)),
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
            state="normal" if self.episodes else "disabled",
        )
        self.start_button.grid(row=0, column=6)

    def _build_episode_table(self):
        table_frame = ttk.Frame(self.root, padding=(10, 0, 10, 10))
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
