import json
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import requests


IGNORED_KEYWORDS = [
    "google", "analytics", "doubleclick", "googletag", "gstatic", "ads"
]


class HarEditor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HAR Viewer")
        self.geometry("1200x700")

        self.entries = []
        self.selected_entry = None

        # ---------- Top ----------
        top = tk.Frame(self)
        top.pack(fill="x", padx=10, pady=5)

        tk.Button(top, text="Open HAR", command=self.load_har).pack(side="left")

        tk.Label(top, text="URL starts with:").pack(side="left", padx=(15, 3))
        self.starts_var = tk.StringVar()
        tk.Entry(top, textvariable=self.starts_var, width=50).pack(side="left")
        tk.Button(top, text="Apply", command=self.apply_filter).pack(side="left", padx=5)

        # ---------- List ----------
        self.listbox = tk.Listbox(self, width=180, height=18)
        self.listbox.pack(padx=10, pady=5, fill="x")
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        # ---------- Action buttons ----------
        actions = tk.Frame(self)
        actions.pack(pady=5)

        tk.Button(actions, text="Make Request", width=18, command=self.make_request).pack(side="left", padx=5)
        tk.Button(actions, text="Copy Request JSON", width=18, command=self.copy_request).pack(side="left", padx=5)
        tk.Button(actions, text="Copy Response", width=18, command=self.copy_response).pack(side="left", padx=5)

        # ---------- Output ----------
        self.output = scrolledtext.ScrolledText(self, height=20)

        self.output.tag_configure(
            "request_header",
            foreground="#0b5cff",  # brighter blue
            background="#eaf1ff",  # soft blue background
            font=("Consolas", 11, "bold")
        )

        self.output.tag_configure(
            "response_header",
            foreground="#0a7f3f",  # vivid green
            background="#e9f7ef",  # soft green background
            font=("Consolas", 11, "bold")
        )

        # ---------- Progress bar (hidden by default) ----------
        self.progress = ttk.Progressbar(
            self,
            orient="horizontal",
            mode="determinate",
            maximum=100
        )
        self.progress_running = False

        self.output.pack(fill="both", expand=True, padx=10, pady=5)

    def show_progress(self):
        if not self.progress_running:
            self.progress_running = True
            self.progress["value"] = 0
            self.progress.pack(fill="x", padx=10, pady=(0, 5))
            self.animate_progress()

    def hide_progress(self):
        self.progress_running = False
        self.progress.pack_forget()

    def animate_progress(self):
        if not self.progress_running:
            return

        value = self.progress["value"]
        if value < 90:
            self.progress["value"] = value + 2
            self.after(100, self.animate_progress)

    # ---------------- Logic ----------------

    def load_har(self):
        path = filedialog.askopenfilename(filetypes=[("HAR files", "*.har")])
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                har = json.load(f)

            self.entries = har["log"]["entries"]
            self.apply_filter()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def apply_filter(self):
        starts = self.starts_var.get().strip().lower()

        self.listbox.delete(0, tk.END)

        for i, entry in enumerate(self.entries):
            url = entry["request"]["url"].lower()

            if any(k in url for k in IGNORED_KEYWORDS):
                continue

            if starts and not url.startswith(starts):
                continue

            self.listbox.insert(
                tk.END,
                f"{i} | {entry['request']['method']} | {entry['request']['url']}"
            )

    def on_select(self, _):
        sel = self.listbox.curselection()
        if not sel:
            return

        idx = int(self.listbox.get(sel[0]).split(" | ")[0])
        self.selected_entry = self.entries[idx]

        self.show_entry(self.selected_entry)

    def show_entry(self, entry):
        self.output.delete("1.0", tk.END)

        req = entry["request"]
        res = entry.get("response", {})

        # ----- REQUEST -----
        self.output.insert(
            tk.END,
            "===== REQUEST =====\n",
            "request_header"
        )
        self.output.insert(
            tk.END,
            json.dumps(req, indent=2)
        )

        # spacing
        self.output.insert(tk.END, "\n\n")

        # ----- RESPONSE -----
        self.output.insert(
            tk.END,
            "===== RESPONSE =====\n",
            "response_header"
        )

        self.output.insert(
            tk.END,
            f"Status: {res.get('status')}\n"
        )
        self.output.insert(
            tk.END,
            f"MimeType: {res.get('content', {}).get('mimeType')}\n\n"
        )

        content = res.get("content", {}).get("text", "")
        encoding = res.get("content", {}).get("encoding")

        if encoding == "base64":
            try:
                import base64
                content = base64.b64decode(content).decode("utf-8", errors="replace")
            except Exception:
                content = "[binary data]"

        self.output.insert(tk.END, content)

    # ---------------- Actions ----------------

    def make_request(self):
        if not self.selected_entry:
            return

        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, "Making request...\n")

        self.show_progress()

        thread = threading.Thread(
            target=self._make_request_worker,
            daemon=True
        )
        thread.start()

    def _make_request_worker(self):
        req = self.selected_entry["request"]

        try:
            headers = {
                h["name"]: h["value"]
                for h in req.get("headers", [])
                if not h["name"].startswith(":")
            }
            response = requests.request(
                method=req["method"],
                url=req["url"],
                headers=headers,
                data=req.get("postData", {}).get("text"),
                timeout=20,
            )

            self.after(
                0,
                lambda: self._on_request_done(response)
            )

        except Exception as e:
            self.after(
                0,
                lambda error=e: self._on_request_error(error)
            )

    def _on_request_done(self, response):
        self.hide_progress()

        sensitive_headers = {
            "authorization",
            "proxy-authorization",
            "cookie",
            "set-cookie",
        }
        sent_headers = response.request.headers
        header_log = "\n".join(
            f"{name}: {'<redacted>' if name.lower() in sensitive_headers else value}"
            for name, value in sent_headers.items()
        )

        self.output.delete("1.0", tk.END)
        self.output.insert(
            tk.END,
            f"SENT HEADERS:\n{header_log}\n\n"
            f"STATUS: {response.status_code}\n\n{response.text}"
        )

    def _on_request_error(self, error):
        self.hide_progress()
        messagebox.showerror("Request failed", str(error))

    def copy_request(self):
        if not self.selected_entry:
            return

        self.clipboard_clear()
        self.clipboard_append(json.dumps(self.selected_entry["request"], indent=2))
        self.update()

    def copy_response(self):
        if not self.selected_entry:
            return

        res = self.selected_entry.get("response", {})
        self.clipboard_clear()
        self.clipboard_append(json.dumps(res, indent=2))
        self.update()


if __name__ == "__main__":
    HarEditor().mainloop()
