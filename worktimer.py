"""WorkTimer - a tiny widget that tells you when you can leave work.

Rules: 8h of work (480 min) + a mandatory 30 min break.
If your actual break is longer than 30 min, the extra time is added.

Uses only the Python standard library (tkinter). Run with:  python worktimer.py
"""

import re
import tkinter as tk
from datetime import datetime, timedelta

WORK_MINUTES = 480
MIN_BREAK_MINUTES = 30

# Dark theme colors
BG = "#1e1f24"
CARD = "#2a2c33"
FG = "#e6e6e6"
MUTED = "#8b8f99"
ACCENT = "#5b9cff"
GREEN = "#4ade80"
FONT = "Segoe UI"


def parse_time(text):
    """Parse '8:30', '08h30', '8.30', '830' or '8' into a datetime for today. None if empty/invalid."""
    text = text.strip().lower()
    if not text:
        return None
    m = re.fullmatch(r"(\d{1,2})\s*[:h.]?\s*(\d{2})?", text)
    if not m:
        m = re.fullmatch(r"(\d{1,2})(\d{2})", text)
        if not m:
            return None
    hours, minutes = int(m.group(1)), int(m.group(2) or 0)
    if hours > 23 or minutes > 59:
        return None
    return datetime.now().replace(hour=hours, minute=minutes, second=0, microsecond=0)


def compute_departure(arrival, break_start=None, break_end=None):
    """Departure = arrival + 8h + max(30 min, actual break)."""
    break_minutes = MIN_BREAK_MINUTES
    if break_start and break_end and break_end > break_start:
        actual = (break_end - break_start).total_seconds() / 60
        break_minutes = max(MIN_BREAK_MINUTES, actual)
    return arrival + timedelta(minutes=WORK_MINUTES + break_minutes), break_minutes


class WorkTimerApp:
    def __init__(self, root):
        self.root = root
        root.title("WorkTimer")
        root.resizable(False, False)
        root.attributes("-topmost", True)
        root.configure(bg=BG, padx=16, pady=14)
        self.dark_title_bar()

        # --- Inputs ---
        self.entries = {}
        fields = [("arrival", "Arrival"), ("break_start", "Break start"), ("break_end", "Break end")]
        for row, (key, label) in enumerate(fields):
            tk.Label(root, text=label, bg=BG, fg=MUTED, font=(FONT, 10)
                     ).grid(row=row, column=0, sticky="w", pady=3)
            var = tk.StringVar()
            var.trace_add("write", lambda *_: self.update())
            entry = tk.Entry(root, textvariable=var, width=7, justify="center",
                             bg=CARD, fg=FG, insertbackground=FG, relief="flat",
                             font=(FONT, 12), highlightthickness=1,
                             highlightbackground=CARD, highlightcolor=ACCENT)
            entry.grid(row=row, column=1, sticky="e", padx=(16, 0), pady=3, ipady=3)
            self.entries[key] = var

        # --- Results ---
        tk.Frame(root, bg=CARD, height=1).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 8))
        tk.Label(root, text="LEAVE AT", bg=BG, fg=MUTED, font=(FONT, 8, "bold")
                 ).grid(row=4, column=0, columnspan=2)
        self.leave_label = tk.Label(root, text="--:--", bg=BG, fg=FG, font=(FONT, 28, "bold"))
        self.leave_label.grid(row=5, column=0, columnspan=2)
        self.countdown_label = tk.Label(root, text="", bg=BG, fg=ACCENT, font=("Consolas", 13))
        self.countdown_label.grid(row=6, column=0, columnspan=2)
        self.info_label = tk.Label(root, text="", bg=BG, fg=MUTED, font=(FONT, 8))
        self.info_label.grid(row=7, column=0, columnspan=2, pady=(4, 0))

        self.tick()

    def dark_title_bar(self):
        """Ask Windows 10/11 for a dark title bar. Silently ignored elsewhere."""
        try:
            import ctypes
            self.root.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            value = ctypes.c_int(1)
            for attr in (20, 19):  # DWMWA_USE_IMMERSIVE_DARK_MODE (new / old builds)
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(
                        hwnd, attr, ctypes.byref(value), ctypes.sizeof(value)) == 0:
                    break
        except Exception:
            pass

    def update(self):
        arrival = parse_time(self.entries["arrival"].get())
        if arrival is None:
            self.leave_label.config(text="--:--", fg=FG)
            self.countdown_label.config(text="")
            self.info_label.config(text="Enter your arrival time (e.g. 8:30)")
            return
        b_start = parse_time(self.entries["break_start"].get())
        b_end = parse_time(self.entries["break_end"].get())
        departure, break_min = compute_departure(arrival, b_start, b_end)

        seconds = int((departure - datetime.now()).total_seconds())
        if seconds > 0:
            h, rem = divmod(seconds, 3600)
            m, s = divmod(rem, 60)
            self.countdown_label.config(text=f"{h:02d}:{m:02d}:{s:02d}", fg=ACCENT)
            self.leave_label.config(fg=FG)
        else:
            self.countdown_label.config(text="You can leave!", fg=GREEN)
            self.leave_label.config(fg=GREEN)

        self.leave_label.config(text=departure.strftime("%H:%M"))
        self.info_label.config(text=f"Break counted: {int(break_min)} min")

    def tick(self):
        self.update()
        self.root.after(1000, self.tick)  # refresh countdown every second


if __name__ == "__main__":
    root = tk.Tk()
    WorkTimerApp(root)
    root.mainloop()
