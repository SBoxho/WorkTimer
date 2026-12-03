# WorkTimer

A tiny always-on-top widget that tells you when you can leave work.

- Work day: 8h (480 min) + mandatory 30 min break → leave = arrival + 8h30.
- If your break lasts longer than 30 min, fill in **Break start** and **Break end**: the extra time is added.

## Run

Only needs Python 3 (uses the built-in `tkinter`, nothing to install):

```
python worktimer.py
```

On Windows you can also double-click `worktimer.py`, or rename it to `worktimer.pyw` to launch without a console window.

## Usage

Type times as `8:30`, `08h30`, `8.30` or `830`. The widget shows your leave time and a live countdown.
