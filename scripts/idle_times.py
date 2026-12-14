#!/usr/bin/env python3
"""Set the X idle timers (what `xset s` and `xset dpms` do, without xorg-xset).

Run at login from autostart.sh. With xss-lock running:
  SAVER_TIMEOUT  idle seconds before the screensaver (screensaver.py) starts
  SAVER_CYCLE    further idle seconds before the screen locks (lock.sh)
  MONITOR_OFF    idle seconds before the monitor is switched off (DPMS)
The computer itself is never suspended by these.
"""

import ctypes
import sys

SAVER_TIMEOUT = 10 * 60
SAVER_CYCLE = 10 * 60
MONITOR_OFF = 30 * 60

x11 = ctypes.CDLL("libX11.so.6")
xext = ctypes.CDLL("libXext.so.6")
x11.XOpenDisplay.restype = ctypes.c_void_p
display = x11.XOpenDisplay(None)
if not display:
    sys.exit("idle_times: cannot open the X display")
display = ctypes.c_void_p(display)

# XSetScreenSaver(display, timeout, interval, prefer_blanking, allow_exposures);
# 2 (DefaultBlanking/DefaultExposures) keeps the server default for those.
x11.XSetScreenSaver(display, SAVER_TIMEOUT, SAVER_CYCLE, 2, 2)

if xext.DPMSCapable(display):
    # Standby and suspend at 0 (off); only the "off" stage is used.
    xext.DPMSSetTimeouts(display, 0, 0, MONITOR_OFF)
    xext.DPMSEnable(display)

x11.XCloseDisplay(display)
