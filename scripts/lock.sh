#!/bin/bash
# Lock the screen with xsecurelock, showing the binary rain screensaver
# (screensaver.py) behind the password prompt. Press any key to get the prompt.
# Normally run by xss-lock (started in autostart.sh); to lock by hand use
# `loginctl lock-session`, which tells xss-lock to run this.
# Falls back to i3lock with a blurred wallpaper if xsecurelock is missing.

if command -v xsecurelock >/dev/null; then
    export XSECURELOCK_SAVER="$HOME/.config/qtile/scripts/screensaver.py"
    export XSECURELOCK_SAVER_DELAY_MS=600          # let the rain start before showing it
    export XSECURELOCK_BACKGROUND_COLOR="#0B0A12"
    export XSECURELOCK_AUTH_BACKGROUND_COLOR="#0B0A12"
    export XSECURELOCK_AUTH_FOREGROUND_COLOR="#00DC6C"
    export XSECURELOCK_AUTH_WARNING_COLOR="#E0607E"
    export XSECURELOCK_FONT="JetBrainsMono Nerd Font Mono:size=14"
    export XSECURELOCK_SHOW_DATETIME=1
    export XSECURELOCK_DATETIME_FORMAT="%H:%M  %A, %d %B"
    # xsecurelock stays in the foreground and handles xss-lock's
    # XSS_SLEEP_LOCK_FD itself, so locking before suspend still works.
    exec xsecurelock
fi

WALLPAPER="$HOME/.config/qtile/Wallpaper/woodland-treehouse.webp"  # keep in step with config.py
IMAGE="$HOME/.cache/qtile/lock.png"

# Rebuild the image if it's missing or the wallpaper is newer.
if [ ! -f "$IMAGE" ] || [ "$WALLPAPER" -nt "$IMAGE" ]; then
    python3 "$HOME/.config/qtile/scripts/make_lock_image.py" "$WALLPAPER" "$IMAGE"
fi

# -n: stay in the foreground (xss-lock needs this)
# -e: ignore empty passwords   -f: show the number of failed attempts
if [ -f "$IMAGE" ]; then
    exec i3lock -n -e -f -i "$IMAGE"
else
    exec i3lock -n -e -f -c 1F1D2E
fi
