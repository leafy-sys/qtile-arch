#!/bin/bash
# Arrange the monitors: HDMI-1 (AOC, main) on the left, the DisplayPort
# monitor to its right. Run at login from autostart.sh, and by config.py's
# screen_change hook whenever a monitor is plugged, unplugged or renamed.
# Safe to run by hand too. With no DP monitor it just sets up HDMI-1.
# Qtile notices the change itself (reconfigure_screens = True).
#
# The DP monitor doesn't always come back on the same connector (seen as
# DP-1 and DP-2), so use whichever DP-* output is connected.
#
# Exits without calling xrandr when the layout is already right: xrandr
# itself fires screen_change, and this stops the hook from looping.

query=$(xrandr --query)
second=$(awk '/^DP-[0-9]+ connected/ {print $1; exit}' <<<"$query")

# Is everything already where it should be?
ok=1
grep -q '^HDMI-1 connected primary 1920x1080+0+0 ' <<<"$query" || ok=0
for out in $(awk '/^DP-[0-9]+ / {print $1}' <<<"$query"); do
    line=$(grep "^$out " <<<"$query")
    if [ "$out" = "$second" ]; then
        grep -q ' 1920x1080+1920+0 ' <<<"$line" || ok=0
    else
        # Not in use: must have no geometry (i.e. be off).
        grep -qE ' [0-9]+x[0-9]+\+[0-9]+\+[0-9]+ ' <<<"$line" && ok=0
    fi
done
[ "$ok" = 1 ] && exit 0

args=(--output HDMI-1 --mode 1920x1080 --pos 0x0 --primary)
if [ -n "$second" ]; then
    args+=(--output "$second" --mode 1920x1080 --right-of HDMI-1)
fi
# Turn off every other DP output so a stale one can't mirror HDMI-1.
for out in $(awk '/^DP-[0-9]+ / {print $1}' <<<"$query"); do
    [ "$out" != "$second" ] && args+=(--output "$out" --off)
done

xrandr "${args[@]}"
