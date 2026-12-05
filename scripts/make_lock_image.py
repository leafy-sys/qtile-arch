#!/usr/bin/env python3
"""Make the lock screen image: the wallpaper, cropped to the screen size,
blurred and darkened. i3lock only shows PNGs at their exact size, so this
renders one to fit.

Usage: make_lock_image.py WALLPAPER OUTPUT.png
"""
import os
import sys

from PIL import Image, ImageEnhance, ImageFilter


def screen_size():
    try:
        from libqtile.command.client import InteractiveCommandClient
        info = InteractiveCommandClient().screen.info()
        return info["width"], info["height"]
    except Exception:
        return 1920, 1080


def main():
    src, out = sys.argv[1], sys.argv[2]
    width, height = screen_size()

    img = Image.open(src).convert("RGB")
    # Same as wallpaper_mode="fill": scale to cover the screen, crop the middle.
    scale = max(width / img.width, height / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (img.width - width) // 2
    top = (img.height - height) // 2
    img = img.crop((left, top, left + width, top + height))

    img = img.filter(ImageFilter.GaussianBlur(10))
    img = ImageEnhance.Brightness(img).enhance(0.6)

    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, "PNG")


if __name__ == "__main__":
    main()
