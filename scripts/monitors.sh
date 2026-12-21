#!/bin/bash
# Arrange the monitors: HDMI-1 (AOC, main) on the left, DP-1 to its right.
# Run at login from autostart.sh; also safe to run by hand after plugging a
# monitor in. With DP-1 unplugged it just sets up HDMI-1 on its own.
# Qtile notices the change itself (reconfigure_screens = True).

if xrandr --query | grep -q "^DP-1 connected"; then
    xrandr --output HDMI-1 --mode 1920x1080 --pos 0x0 --primary \
           --output DP-1 --mode 1920x1080 --right-of HDMI-1
else
    xrandr --output HDMI-1 --mode 1920x1080 --pos 0x0 --primary \
           --output DP-1 --off
fi
