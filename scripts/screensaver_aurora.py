#!/usr/bin/env python3
"""Aurora screensaver: drifting northern lights, twinkling stars, a clock.

Started by xss-lock as its notifier (see autostart.sh) when the X screensaver
timeout hits, and killed by xss-lock on any input or when the lock kicks in.
It also quits by itself on a key press, click or mouse movement, so it can be
run by hand.

Uses only the standard library (tkinter), in the bar's teal/purple colours.
"""

import math
import random
import signal
import sys
import time
import tkinter as tk

BG = "#0B0A12"
STAR = "#E6E6F0"
TEXT = "#00DC6C"
TEXT_DIM = "#52548D"
# (colour, vertical position 0..1, amplitude px, speed, wavelength factor)
WAVES = [
    ("#046F5F", 0.30, 70, 0.35, 1.0),
    ("#00DC6C", 0.36, 55, 0.50, 1.6),
    ("#52548D", 0.42, 80, 0.25, 0.8),
    ("#7A7CC4", 0.33, 40, 0.65, 2.2),
    ("#039C84", 0.46, 60, 0.40, 1.3),
]
FPS = 30
STARS = 160
POINTS = 64  # samples per aurora curve


def mix(c1, c2, t):
    """Blend two #rrggbb colours; t=0 gives c1, t=1 gives c2."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Saver:
    def __init__(self):
        self.root = tk.Tk(className="screensaver")
        self.w = self.root.winfo_screenwidth()
        self.h = self.root.winfo_screenheight()
        self.root.overrideredirect(True)  # no WM decorations, above everything
        self.root.geometry(f"{self.w}x{self.h}+0+0")
        self.root.configure(cursor="none", bg=BG)
        self.canvas = tk.Canvas(self.root, width=self.w, height=self.h,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.start = time.monotonic()
        self.pointer = None

        self._make_stars()
        self._make_aurora()
        self._make_clock()
        self.shooting = None

        for seq in ("<Key>", "<Button>"):
            self.root.bind_all(seq, lambda e: self.quit())
        self.root.bind_all("<Motion>", self._motion)
        self.root.after(200, self._grab)
        self.tick()

    # --- scene -----------------------------------------------------------
    def _make_stars(self):
        self.stars = []
        for _ in range(STARS):
            x, y = random.uniform(0, self.w), random.uniform(0, self.h * 0.85)
            r = random.choice((0.8, 1.0, 1.0, 1.4, 1.8))
            item = self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                           fill=STAR, outline="")
            self.stars.append((item, random.uniform(0, math.tau),
                               random.uniform(0.6, 2.0)))

    def _make_aurora(self):
        # Each curve is drawn as a few stacked lines: wide and faint
        # underneath, thin and bright on top, which reads as a soft glow.
        self.curves = []
        for colour, *params in WAVES:
            layers = []
            for width, strength in ((64, 0.05), (48, 0.09), (34, 0.14),
                                    (22, 0.22), (12, 0.38), (3, 0.9)):
                layers.append(self.canvas.create_line(
                    0, 0, 1, 1, width=width, smooth=True, capstyle="round",
                    fill=mix(BG, colour, strength)))
            self.curves.append((layers, colour, params))

    def _make_clock(self):
        self.clock = self.canvas.create_text(0, 0, fill=TEXT,
                                             font=("IBM Plex Mono", 96, "bold"))
        self.date = self.canvas.create_text(0, 0, fill=TEXT_DIM,
                                            font=("IBM Plex Mono", 22))

    # --- animation -------------------------------------------------------
    def tick(self):
        t = time.monotonic() - self.start

        for item, phase, speed in self.stars:
            glow = 0.55 + 0.45 * math.sin(t * speed + phase)
            self.canvas.itemconfigure(item, fill=mix(BG, STAR, glow))

        for layers, colour, (ypos, amp, speed, freq) in self.curves:
            breathe = 0.75 + 0.25 * math.sin(t * speed * 0.7)
            coords = []
            for i in range(POINTS + 1):
                x = self.w * i / POINTS
                u = x / self.w * math.tau * freq
                y = (self.h * ypos
                     + amp * breathe * math.sin(u + t * speed)
                     + amp * 0.4 * math.sin(u * 2.3 - t * speed * 1.7))
                coords += (x, y)
            for item in layers:
                self.canvas.coords(item, *coords)

        self._shooting_star()

        # The clock wanders slowly so nothing burns into the panel.
        cx = self.w / 2 + self.w * 0.25 * math.sin(t / 47)
        cy = self.h * 0.72 + self.h * 0.08 * math.sin(t / 31)
        self.canvas.coords(self.clock, cx, cy)
        self.canvas.coords(self.date, cx, cy + 85)
        self.canvas.itemconfigure(self.clock, text=time.strftime("%H:%M"))
        self.canvas.itemconfigure(self.date, text=time.strftime("%A, %d %B"))
        self.canvas.tag_raise(self.clock)
        self.canvas.tag_raise(self.date)

        self.root.after(1000 // FPS, self.tick)

    def _shooting_star(self):
        if self.shooting is None:
            if random.random() < 1 / (FPS * 8):  # roughly one every 8 s
                x, y = random.uniform(0, self.w * 0.7), random.uniform(0, self.h * 0.3)
                item = self.canvas.create_line(x, y, x, y, fill=STAR, width=2,
                                               capstyle="round")
                self.shooting = [item, x, y, 0]
            return
        item, x, y, age = self.shooting
        age += 1
        head = (x + age * 22, y + age * 9)
        tail = (x + max(0, age - 6) * 22, y + max(0, age - 6) * 9)
        self.canvas.coords(item, *tail, *head)
        self.canvas.itemconfigure(item, fill=mix(BG, STAR, max(0, 1 - age / 30)))
        if age > 30:
            self.canvas.delete(item)
            self.shooting = None
        else:
            self.shooting[3] = age

    # --- input -----------------------------------------------------------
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
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))  # xss-lock stops us this way
    saver = Saver()
    # Let Python see SIGTERM while Tk's main loop is running.
    def poll():
        saver.root.after(250, poll)
    poll()
    saver.root.mainloop()
