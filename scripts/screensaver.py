#!/usr/bin/env python3
"""Binary rain screensaver: falling columns of 0s and 1s, with a clock.

Started by xss-lock as its notifier (see autostart.sh) when the X screensaver
timeout hits, and killed by xss-lock on any input or when the lock kicks in.
It also quits by itself on a key press, click or mouse movement, so it can be
run by hand (mod+shift+Escape).

It is also the lock screen background: lock.sh runs xsecurelock with this as
its saver, which passes the window to draw in as $XSCREENSAVER_WINDOW. There
xsecurelock owns all input and stops us with SIGTERM. The older aurora version is
screensaver_aurora.py; point autostart.sh and the key at it to switch back.

Uses only the standard library (tkinter), in the bar's teal/purple colours.
"""

import ctypes
import os
import random
import re
import subprocess
import signal
import sys
import time
import tkinter as tk
import tkinter.font as tkfont

BG = "#0B0A12"
FONT = ("IBM Plex Mono", 15, "bold")
# A drop's trail fades from a white-green head through green and teal into
# purple, then out to the background.
FADE = ["#E0FFF0", "#7DF5B0", "#00DC6C", "#00C060", "#02A25C", "#03875E",
        "#046F5F", "#0A5C5C", "#1C4A66", "#2E4170", "#3F4378", "#414370",
        "#36375E", "#2A2A48", "#1E1D33", "#141322"]
FRAMES_PER_LEVEL = 2    # how long a cell stays at each shade
FPS = 20
SPEEDS = (1, 1, 2, 2, 3)  # frames per step; lower is faster
FLICKER = 0.02          # chance a lit cell swaps its digit each frame
CLOCK = "#00DC6C"
CLOCK_DIM = "#52548D"


def window_size(window_id):
    """Width and height of an X window (the one xsecurelock gives us)."""
    try:
        x11 = ctypes.CDLL("libX11.so.6")
        x11.XOpenDisplay.restype = ctypes.c_void_p
        display = x11.XOpenDisplay(None)
        if not display:
            return None
        display = ctypes.c_void_p(display)
        root, border, depth = ctypes.c_ulong(), ctypes.c_uint(), ctypes.c_uint()
        x, y = ctypes.c_int(), ctypes.c_int()
        w, h = ctypes.c_uint(), ctypes.c_uint()
        ok = x11.XGetGeometry(display, ctypes.c_ulong(int(window_id, 0)),
                              ctypes.byref(root), ctypes.byref(x), ctypes.byref(y),
                              ctypes.byref(w), ctypes.byref(h),
                              ctypes.byref(border), ctypes.byref(depth))
        x11.XCloseDisplay(display)
        return (w.value, h.value) if ok else None
    except (OSError, ValueError):
        return None


def monitors(width, height):
    """(x, y, w, h) of each monitor, from xrandr. With two monitors the X
    screen spans both, so the clock is drawn once per monitor instead of in
    the middle of the whole screen (which is the seam between them)."""
    try:
        out = subprocess.run(["xrandr", "--listmonitors"], capture_output=True,
                             text=True, timeout=2).stdout
    except (OSError, subprocess.TimeoutExpired):
        out = ""
    found = [(int(x), int(y), int(w), int(h)) for w, h, x, y in
             re.findall(r"(\d+)/\d+x(\d+)/\d+\+(\d+)\+(\d+)", out)]
    return found or [(0, 0, width, height)]


class Rain:
    def __init__(self, embed=None):
        if embed:
            # Draw inside xsecurelock's window instead of opening our own.
            self.root = tk.Tk(className="screensaver", use=embed)
        else:
            self.root = tk.Tk(className="screensaver")
        self.w = self.root.winfo_screenwidth()
        self.h = self.root.winfo_screenheight()
        if embed:
            # xsecurelock runs one copy per monitor, each in a window the size
            # of that monitor; draw to fit the window, not the whole X screen.
            self.w, self.h = window_size(embed) or (self.w, self.h)
            self.monitors = [(0, 0, self.w, self.h)]
        else:
            self.monitors = monitors(self.w, self.h)
        if not embed:
            self.root.overrideredirect(True)  # no WM decorations, above everything
            self.root.geometry(f"{self.w}x{self.h}+0+0")
        self.root.configure(cursor="none", bg=BG)
        self.canvas = tk.Canvas(self.root, width=self.w, height=self.h,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.start = time.monotonic()
        self.pointer = None
        self.frame = 0

        font = tkfont.Font(family=FONT[0], size=FONT[1], weight=FONT[2])
        self.cw = font.measure("0") + 4
        self.ch = font.metrics("linespace")
        self.cols = self.w // self.cw + 1
        self.rows = self.h // self.ch + 1

        # One text item per cell, all hidden until a drop passes through.
        self.cells = [[self.canvas.create_text(
            c * self.cw + self.cw // 2, r * self.ch + self.ch // 2,
            text=random.choice("01"), font=FONT, fill=BG)
            for r in range(self.rows)] for c in range(self.cols)]
        self.lit = {}  # (col, row) -> age in frames

        # Each column has a drop: current row and speed. Start them above the
        # screen at staggered heights so the rain fills in gradually.
        self.drops = [[-random.randint(0, self.rows * 2), random.choice(SPEEDS)]
                      for _ in range(self.cols)]

        self._make_clock()
        if not embed:  # in the locker, xsecurelock handles all input
            for seq in ("<Key>", "<Button>"):
                self.root.bind_all(seq, lambda e: self.quit())
            self.root.bind_all("<Motion>", self._motion)
            self.root.after(200, self._grab)
        self.tick()

    def _make_clock(self):
        # One clock (box, time, date) per monitor.
        self.clocks = []
        for _ in self.monitors:
            box = self.canvas.create_rectangle(0, 0, 1, 1, fill=BG,
                                               outline=CLOCK_DIM, width=2)
            clock = self.canvas.create_text(0, 0, fill=CLOCK,
                                            font=("IBM Plex Mono", 84, "bold"))
            date = self.canvas.create_text(0, 0, fill=CLOCK_DIM,
                                           font=("IBM Plex Mono", 20))
            self.clocks.append((box, clock, date))

    def tick(self):
        self.frame += 1
        cfg = self.canvas.itemconfigure

        # Age the lit cells; recolour only when a cell moves to a new shade.
        for key, age in list(self.lit.items()):
            age += 1
            level = age // FRAMES_PER_LEVEL
            item = self.cells[key[0]][key[1]]
            if level >= len(FADE):
                cfg(item, fill=BG)
                del self.lit[key]
                continue
            self.lit[key] = age
            if age % FRAMES_PER_LEVEL == 0:
                cfg(item, fill=FADE[level])
            if random.random() < FLICKER:
                cfg(item, text=random.choice("01"))

        # Move the drops; each new head cell gets a fresh digit.
        for col, drop in enumerate(self.drops):
            row, speed = drop
            if self.frame % speed:
                continue
            row += 1
            if row >= self.rows:
                # Off the bottom: restart above the screen after a pause.
                drop[0] = -random.randint(0, self.rows)
                drop[1] = random.choice(SPEEDS)
                continue
            drop[0] = row
            if row >= 0:
                cfg(self.cells[col][row], text=random.choice("01"), fill=FADE[0])
                self.lit[(col, row)] = 0

        self._update_clock()
        self.root.after(1000 // FPS, self.tick)

    def _update_clock(self):
        # Fixed in the middle of each monitor.
        now, today = time.strftime("%H:%M"), time.strftime("%A, %d %B")
        for (mx, my, mw, mh), (box, clock, date) in zip(self.monitors, self.clocks):
            cx, cy = mx + mw / 2, my + mh / 2
            self.canvas.coords(clock, cx, cy - 18)
            self.canvas.coords(date, cx, cy + 52)
            self.canvas.itemconfigure(clock, text=now)
            self.canvas.itemconfigure(date, text=today)
            self.canvas.coords(box, cx - 225, cy - 85, cx + 225, cy + 85)
            for item in (box, clock, date):
                self.canvas.tag_raise(item)

    def _grab(self):
        # Keep keys from leaking to the window underneath.
        try:
            self.root.focus_force()
            self.root.grab_set_global()
        except tk.TclError:
            pass  # someone else (e.g. the locker) holds the grab

    def _motion(self, event):
        # Ignore the event fired when the window appears under the pointer
        # and tiny jitters; quit on a real move.
        if time.monotonic() - self.start < 1:
            return
        if self.pointer is None:
            self.pointer = (event.x_root, event.y_root)
        elif abs(event.x_root - self.pointer[0]) + abs(event.y_root - self.pointer[1]) > 20:
            self.quit()

    def quit(self):
        self.root.destroy()
        sys.exit(0)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))  # xss-lock/xsecurelock stop us this way
    signal.signal(signal.SIGUSR1, signal.SIG_IGN)  # xsecurelock's "reset"; nothing to reset
    rain = Rain(embed=os.environ.get("XSCREENSAVER_WINDOW"))
    # Let Python see SIGTERM while Tk's main loop is running.
    def poll():
        rain.root.after(250, poll)
    poll()
    rain.root.mainloop()
