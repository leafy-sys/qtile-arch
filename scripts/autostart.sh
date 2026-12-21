#!/bin/bash

# Monitor layout first, so everything below starts on the final screens.
"$HOME/.config/qtile/scripts/monitors.sh"

picom --daemon --config $HOME/.config/qtile/scripts/picom.conf & 
/usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1 &
/usr/bin/wired &
# gnome-keyring is started from config.py so apps inherit its environment
nm-applet &
# Idle timers: screensaver at 10 min, lock at 20 min, monitor off at 30 min
# (the computer never suspends by itself). Change them in idle_times.py.
"$HOME/.config/qtile/scripts/idle_times.py"
# xss-lock shows the binary rain screensaver when the screensaver timer fires
# and locks the screen (lock.sh) when the cycle timer fires. It also locks
# before suspend and on `loginctl lock-session` (mod+Escape).
command -v xss-lock >/dev/null && xss-lock --transfer-sleep-lock \
    --notifier="$HOME/.config/qtile/scripts/screensaver.py" \
    -- "$HOME/.config/qtile/scripts/lock.sh" &

