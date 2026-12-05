#!/bin/bash
# Show the keybinding list (written by config.py on each load) in rofi.
# Opened with mod+slash. Type to filter.
rofi -dmenu -i -no-custom -theme arthur -p "Keys" \
    -theme-str 'window { width: 55%; } * { font: "monospace 11"; }' \
    < "$HOME/.cache/qtile/keybindings.txt"
