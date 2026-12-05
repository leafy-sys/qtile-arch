#!/bin/bash

picom --daemon --config $HOME/.config/qtile/scripts/picom.conf & 
/usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1 &
/usr/bin/wired &
# gnome-keyring is started from config.py so apps inherit its environment
nm-applet &
# Lock the screen after the X screensaver timeout (10 min by default) and
# before suspend; also handles `loginctl lock-session` (mod+Escape).
command -v xss-lock >/dev/null && xss-lock --transfer-sleep-lock -- "$HOME/.config/qtile/scripts/lock.sh" &

