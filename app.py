#!/usr/bin/env python3
"""tasko - a to-do list with priorities, done toggle and filters."""
import json
import os
import sys
import tkinter as tk
from tkinter import ttk

NAME = "tasko"
PRIORITIES = ["High", "Medium", "Low"]
RANK = {p: i for i, p in enumerate(PRIORITIES)}


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


class Tasko:
    def __init__(self, root):
        self.root = root
        root.title("tasko")
        root.geometry("560x440")
        root.minsize(440, 300)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.tasks = self.load()
        self.shown = []

        top = tk.Frame(root)
        top.pack(fill="x", padx=10, pady=(10, 4))
        self.entry = tk.Entry(top)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.add())
        self.prio = ttk.Combobox(top, values=PRIORITIES, width=8, state="readonly")
        self.prio.set("Medium")
        self.prio.pack(side="left", padx=4)
        tk.Button(top, text="Add", command=self.add).pack(side="left")

        flt = tk.Frame(root)
        flt.pack(fill="x", padx=10)
        tk.Label(flt, text="Show:").pack(side="left")
        self.filter = tk.StringVar(value="Open")
        for label in ("Open", "Done", "All"):
            tk.Radiobutton(flt, text=label, value=label, variable=self.filter,
                           command=self.draw).pack(side="left")
        self.summary = tk.StringVar()
        tk.Label(flt, textvariable=self.summary, fg="#666").pack(side="right")

        self.tree = ttk.Treeview(root, columns=("done", "prio", "task"), show="headings")
        for c, label, w, anc in (("done", "Done", 50, "center"), ("prio", "Priority", 80, "center"),
                                 ("task", "Task", 360, "w")):
            self.tree.heading(c, text=label)
            self.tree.column(c, width=w, anchor=anc)
        self.tree.tag_configure("done", foreground="#999")
        self.tree.tag_configure("High", foreground="#c0392b")
        self.tree.pack(fill="both", expand=True, padx=10, pady=6)
        self.tree.bind("<Double-1>", lambda e: self.toggle())

        row = tk.Frame(root)
        row.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(row, text="Toggle done (Space)", command=self.toggle).pack(side="left")
        tk.Button(row, text="Cycle priority (P)", command=self.cycle).pack(side="left", padx=4)
        tk.Button(row, text="Delete (Delete)", command=self.delete).pack(side="left")
        tk.Button(row, text="Clear done", command=self.clear_done).pack(side="right")

        root.bind("<Control-n>", lambda e: self.entry.focus_set())
        root.bind("<Delete>", lambda e: self.delete())
        self.tree.bind("<space>", lambda e: (self.toggle(), "break")[1])
        self.tree.bind("<Key-p>", lambda e: self.cycle())
        root.bind("<Control-q>", lambda e: self.quit())
        root.bind("<Control-1>", lambda e: self.set_filter("Open"))
        root.bind("<Control-2>", lambda e: self.set_filter("Done"))
        root.bind("<Control-3>", lambda e: self.set_filter("All"))
        self.draw()
        self.entry.focus_set()

    def set_filter(self, name):
        self.filter.set(name)
        self.draw()

    def add(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.tasks.append({"text": text[:200], "prio": self.prio.get() or "Medium", "done": False})
        self.entry.delete(0, "end")
        self.save()
        self.draw()

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.shown[self.tree.index(sel[0])]

    def toggle(self):
        t = self.selected()
        if t is not None:
            t["done"] = not t["done"]
            self.save()
            self.draw()

    def cycle(self):
        t = self.selected()
        if t is not None:
            t["prio"] = PRIORITIES[(RANK.get(t["prio"], 1) + 1) % 3]
            self.save()
            self.draw()

    def delete(self):
        t = self.selected()
        if t is not None:
            self.tasks.remove(t)
            self.save()
            self.draw()

    def clear_done(self):
        self.tasks = [t for t in self.tasks if not t["done"]]
        self.save()
        self.draw()

    def draw(self):
        f = self.filter.get()
        self.shown = [t for t in self.tasks
                      if f == "All" or (f == "Open" and not t["done"]) or (f == "Done" and t["done"])]
        self.shown.sort(key=lambda t: (t["done"], RANK.get(t["prio"], 1)))
        self.tree.delete(*self.tree.get_children())
        for t in self.shown:
            tags = ("done",) if t["done"] else (t["prio"],)
            self.tree.insert("", "end", values=("[x]" if t["done"] else "[ ]", t["prio"], t["text"]), tags=tags)
        open_n = sum(1 for t in self.tasks if not t["done"])
        self.summary.set("%d open, %d done" % (open_n, len(self.tasks) - open_n))

    def path(self):
        return os.path.join(config_dir(), "tasks.json")

    def load(self):
        try:
            with open(self.path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            out = []
            for t in data.get("tasks", []):
                prio = t.get("prio") if t.get("prio") in PRIORITIES else "Medium"
                out.append({"text": str(t.get("text", "")), "prio": prio, "done": bool(t.get("done"))})
            return out
        except (OSError, ValueError, AttributeError, TypeError):
            return []

    def save(self):
        try:
            with open(self.path(), "w", encoding="utf-8") as fh:
                json.dump({"tasks": self.tasks}, fh, indent=2)
        except OSError:
            pass

    def quit(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Tasko(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
