# Qtile config

Personal Qtile setup on Arch Linux, **X11 backend** (not Wayland), Qtile 0.37.x, two 1920×1080 monitors: HDMI-1 (AOC, main, left) and DP-1 (right).

## Layout
- `config.py` — everything: keys, groups, layouts, bar, hooks.
- `scripts/autostart.sh` — run once at login (monitor layout, picom, polkit, wired, nm-applet, xss-lock).
- `scripts/monitors.sh` — xrandr layout; turns DP-1 on to the right of HDMI-1 when it's connected. Qtile doesn't enable new outputs itself.
- `scripts/screensaver.py` — binary rain screensaver (tkinter). Run by xss-lock as its notifier after 10 min idle, by mod+shift+Escape, and inside xsecurelock as the lock screen background (it embeds into `$XSCREENSAVER_WINDOW` when set). `screensaver_aurora.py` is an older alternative.
- `scripts/idle_times.py` — sets X idle timers at login (ctypes, no xorg-xset): screensaver 10 min, lock 20 min, monitor off 30 min.
- `scripts/lock.sh` — xsecurelock with the rain behind the password prompt; falls back to i3lock + `make_lock_image.py` (blurred wallpaper) if xsecurelock is missing.
- `scripts/powermenu.sh`, `scripts/keybindings.sh` — rofi menus.
- `Assets/` — bar logo, section cap images, SVG icons. `Wallpaper/` — wallpapers.
- Outside this repo: `~/.config/gsimplecal/config` (popup calendar), `~/.config/rofi/arthur.rasi`.

## Checking changes
- Run `qtile check -c config.py` before reloading (mypy/stubtest warnings are expected; ignore them).
- Reload with mod+ctrl+r or `qtile cmd-obj -o root -f reload_config`.
- Log: `~/.local/share/qtile/qtile.log` — check for "Key spec duplicated" after changing keys.
- `autostart.sh` only runs at login (`startup_once`); reloading doesn't rerun it.
- To restart xss-lock by hand, spawn it through Qtile (`qtile cmd-obj -o root -f spawn -a "..."`). Started from another app's shell it lands outside the logind session, and `loginctl lock-session` (mod+Escape) stops working.

## Gotchas
- `follow_mouse_focus = True`: anything that closes on focus loss closes as soon as the mouse moves toward it. That's why the gsimplecal popup has `close_on_unfocus = 0` and the drop-down terminal has `on_focus_lost_hide = False`. Keep popups toggle-only.
- The wallpaper path is in two places: `config.py` (`wallpaper = ...`) and `scripts/lock.sh`.
- Bars come from `make_bar(primary)`, called once per screen (widgets can't be shared between bars). Only the primary bar gets the Systray, since X allows one tray.
- Bar sections are pill shapes built from images: `5.png` closes a section, `1.png`/`2.png` open the next. Text widgets share the `bar_text` dict; layouts share `layout_theme`.
- The `ScratchPad` group is appended *after* the number-key loop so it gets no key and stays out of the GroupBox.
- The keybinding cheat sheet is generated from `keys` on every config load (`~/.cache/qtile/keybindings.txt`), so give every new `Key` a `desc=`.
- `qtile.cmd_*` methods no longer exist; use `lazy.spawn(...)` in `mouse_callbacks`.

## Open issue
- On 2026-12-20, booting with both monitors connected made the X server reset ~60 s after every login (back to the SDDM login screen). Qtile's log only shows the disconnect; no kernel/GPU errors. Plugging DP-1 in after login works. Cause not found yet.

## Dependencies
`python-dbus-fast` (Mpris2 widget), `xsecurelock`, `i3lock` (fallback), `tk`, `xss-lock`, `gsimplecal`, `python-pillow`, `rofi`, `picom`, `flameshot`, `playerctl`, `brightnessctl`, `pactl`.

## Preferences
- Rofi theme: always `arthur`.
- mod+f = Firefox, mod+v = pavucontrol (fullscreen/floating are on mod+shift+f / mod+shift+v).
- mod+, / mod+. = focus previous/next monitor; add shift to move the window there.
- Workspaces: 9 per monitor. Main ("1"-"9"): mod+1-9 show, mod+shift+1-9 move window. Second ("s1"-"s9"): mod+ctrl+1-9 show, mod+ctrl+shift+1-9 move window. A set never shows on the other monitor (`show_group`, `keep_groups_on_their_monitor`); each bar's GroupBox uses `visible_groups` for its own set.
- mod+Return = terminal, mod+q = close window, mod+c = Claude desktop, mod+s = Steam.
- Keep the existing teal/purple colour scheme (`#046F5F`, `#52548D`, `#00DC6C`).
