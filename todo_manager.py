"""Cute pastel floating Mini To-Do sticky note card (saved in todos.json)."""

import json
import os
import tkinter as tk


class MiniTodoWindow:
    def __init__(self, parent_root, todo_file, on_complete_cb=None):
        self.parent = parent_root
        self.todo_file = todo_file
        self.on_complete_cb = on_complete_cb
        self.win = None
        self.items = self._load()

    def _load(self):
        if os.path.exists(self.todo_file):
            try:
                with open(self.todo_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []

    def _save(self):
        try:
            with open(self.todo_file, "w", encoding="utf-8") as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def toggle(self):
        if self.win is not None and self.win.winfo_exists():
            self.win.destroy()
            self.win = None
            return
        self._build_ui()

    def _build_ui(self):
        self.win = tk.Toplevel(self.parent)
        self.win.title("Sakura To-Do 🌸")
        self.win.geometry("260x300+40+80")
        self.win.wm_attributes("-topmost", True)
        self.win.configure(bg="#fff7fa")
        self.win.resizable(False, False)

        header = tk.Label(
            self.win, text="🌸 Aaj Ke Coding Tasks", font=("Segoe UI", 10, "bold"),
            bg="#ffe3ec", fg="#5a2e40", pady=7,
        )
        header.pack(fill="x")

        # Input row
        inp_frame = tk.Frame(self.win, bg="#fff7fa", padx=8, pady=6)
        inp_frame.pack(fill="x")
        self.entry = tk.Entry(inp_frame, font=("Segoe UI", 9), bg="#ffffff", fg="#3a2530", relief="solid", bd=1)
        self.entry.pack(side="left", fill="x", expand=True, ipady=3)
        self.entry.bind("<Return>", lambda e: self.add_task())
        add_btn = tk.Button(
            inp_frame, text="+", font=("Segoe UI", 10, "bold"), bg="#f29cb8", fg="#ffffff",
            relief="flat", width=3, command=self.add_task, cursor="hand2",
        )
        add_btn.pack(side="left", padx=(6, 0))

        self.list_frame = tk.Frame(self.win, bg="#fff7fa", padx=8)
        self.list_frame.pack(fill="both", expand=True)
        self._render_items()

    def add_task(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.items.append({"text": text, "done": False})
        self.entry.delete(0, "end")
        self._save()
        self._render_items()

    def _toggle_item(self, idx):
        self.items[idx]["done"] = not self.items[idx]["done"]
        done_now = self.items[idx]["done"]
        self._save()
        self._render_items()
        if done_now and self.on_complete_cb:
            self.on_complete_cb()

    def _delete_item(self, idx):
        self.items.pop(idx)
        self._save()
        self._render_items()

    def _render_items(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        if not self.items:
            tk.Label(
                self.list_frame, text="Koi task nahi hai ✨", font=("Segoe UI", 9, "italic"),
                bg="#fff7fa", fg="#a07c8b", pady=20,
            ).pack()
            return
        for idx, item in enumerate(self.items):
            row = tk.Frame(self.list_frame, bg="#fff7fa", pady=2)
            row.pack(fill="x")
            mark = "☑ " if item["done"] else "☐ "
            fg = "#a68a96" if item["done"] else "#4a2c3a"
            btn = tk.Button(
                row, text=mark + item["text"], anchor="w", font=("Segoe UI", 9),
                bg="#fff7fa", fg=fg, relief="flat", bd=0, cursor="hand2",
                command=lambda i=idx: self._toggle_item(i),
            )
            btn.pack(side="left", fill="x", expand=True)
            del_btn = tk.Button(
                row, text="×", font=("Segoe UI", 9, "bold"), bg="#fff7fa", fg="#d46a88",
                relief="flat", bd=0, cursor="hand2",
                command=lambda i=idx: self._delete_item(i),
            )
            del_btn.pack(side="right")
