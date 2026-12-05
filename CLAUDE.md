# Qtile config

Personal Qtile setup on Arch Linux, **X11 backend** (not Wayland), Qtile 0.37.x, single 1920×1080 screen.

## Layout
- `config.py` — everything: keys, groups, layouts, bar, hooks.
- `scripts/autostart.sh` — run once at login (picom, polkit, wired, nm-applet, xss-lock).
- `scripts/lock.sh` + `make_lock_image.py` — i3lock with a blurred copy of the wallpaper.
- `scripts/powermenu.sh`, `scripts/keybindings.sh` — rofi menus.
- `Assets/` — bar logo, section cap images, SVG icons. `Wallpaper/` — wallpapers.
- Outside this repo: `~/.config/gsimplecal/config` (popup calendar), `~/.config/rofi/arthur.rasi`.

## Checking changes
- Run `qtile check -c config.py` before reloading (mypy/stubtest warnings are expected; ignore them).
- Reload with mod+ctrl+r or `qtile cmd-obj -o root -f reload_config`.
- Log: `~/.local/share/qtile/qtile.log` — check for "Key spec duplicated" after changing keys.
- `autostart.sh` only runs at login (`startup_once`); reloading doesn't rerun it.

## Gotchas
- `follow_mouse_focus = True`: anything that closes on focus loss closes as soon as the mouse moves toward it. That's why the gsimplecal popup has `close_on_unfocus = 0` and the drop-down terminal has `on_focus_lost_hide = False`. Keep popups toggle-only.
- The wallpaper path is in two places: `config.py` (`Screen(wallpaper=...)`) and `scripts/lock.sh`.
- Bar sections are pill shapes built from images: `5.png` closes a section, `1.png`/`2.png` open the next. Text widgets share the `bar_text` dict; layouts share `layout_theme`.
- The `ScratchPad` group is appended *after* the number-key loop so it gets no key and stays out of the GroupBox.
- The keybinding cheat sheet is generated from `keys` on every config load (`~/.cache/qtile/keybindings.txt`), so give every new `Key` a `desc=`.
- `qtile.cmd_*` methods no longer exist; use `lazy.spawn(...)` in `mouse_callbacks`.

## Dependencies
`python-dbus-fast` (Mpris2 widget), `i3lock`, `xss-lock`, `gsimplecal`, `python-pillow`, `rofi`, `picom`, `flameshot`, `playerctl`, `brightnessctl`, `pactl`.

## Preferences
- Rofi theme: always `arthur`.
- mod+f = Firefox, mod+v = pavucontrol (fullscreen/floating are on mod+shift+f / mod+shift+v).
- mod+Return = terminal, mod+q = close window, mod+c = Claude desktop, mod+s = Steam.
- Keep the existing teal/purple colour scheme (`#046F5F`, `#52548D`, `#00DC6C`).
