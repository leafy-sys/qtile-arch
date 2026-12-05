#!/bin/bash
# Lock the screen with a blurred copy of the wallpaper.
# Normally run by xss-lock (started in autostart.sh); to lock by hand use
# `loginctl lock-session`, which tells xss-lock to run this.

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
