import os
import subprocess

from libqtile import bar, layout, widget, hook
from libqtile.config import Click, Drag, DropDown, Group, Key, Match, ScratchPad, Screen
from libqtile.lazy import lazy


mod = "mod4" #aka Windows key
terminal = "alacritty" #This is an example on how flexible Qtile is, you create variables then use them in a keybind for example (see below)
mod1 = "mod1" #alt key
filemanager = "thunar"
launcher = "rofi -theme arthur -show drun"
system_monitor = f"{terminal} --hold -e btop"
calendar = "gsimplecal"  # running it again closes the open calendar
scripts = os.path.expanduser("~/.config/qtile/scripts")
power_menu = f"{scripts}/powermenu.sh"
lock_screen = "loginctl lock-session"  # xss-lock (autostart.sh) runs scripts/lock.sh

# Sticky windows

sticky_windows = []

@lazy.function
def toggle_sticky_windows(qtile, window=None):
    if window is None:
        window = qtile.current_screen.group.current_window
    if window in sticky_windows:
        sticky_windows.remove(window)
    else:
        sticky_windows.append(window)
    return window

@hook.subscribe.setgroup
def move_sticky_windows():
    for window in sticky_windows:
        window.togroup()
    return

@hook.subscribe.client_killed
def remove_sticky_windows(window):
    if window in sticky_windows:
        sticky_windows.remove(window)

# Below is an example how to make Firefox Picture-in-Picture windows automatically sticky.
@hook.subscribe.client_managed
def auto_sticky_windows(window):
    info = window.info()
    if (info['wm_class'] == ['Toolkit', 'firefox']
            and info['name'] == 'Picture-in-Picture'):
        sticky_windows.append(window)

# Multi-monitor: send the focused window to the next/previous screen and
# follow it there.
@lazy.function
def window_to_screen(qtile, step):
    window = qtile.current_window
    if window is None or len(qtile.screens) < 2:
        return
    index = (qtile.screens.index(qtile.current_screen) + step) % len(qtile.screens)
    window.togroup(qtile.screens[index].group.name)
    qtile.focus_screen(index)

# █▄▀ █▀▀ █▄█ █▄▄ █ █▄░█ █▀▄ █▀
# █░█ ██▄ ░█░ █▄█ █ █░▀█ █▄▀ ▄█

keys = [
    # A list of available commands that can be bound to keys can be found
    # at https://docs.qtile.org/en/latest/manual/config/lazy.html
    # Switch between windows
    Key([mod], "Left", lazy.layout.left(), desc="Move focus to left"),
    Key([mod], "Right", lazy.layout.right(), desc="Move focus to right"),
    Key([mod], "Down", lazy.layout.down(), desc="Move focus down"),
    Key([mod], "Up", lazy.layout.up(), desc="Move focus up"),
    Key([mod], "h", lazy.layout.left(), desc="Move focus to left"),
    Key([mod], "l", lazy.layout.right(), desc="Move focus to right"),
    Key([mod], "j", lazy.layout.down(), desc="Move focus down"),
    Key([mod], "k", lazy.layout.up(), desc="Move focus up"),
    Key([mod], "space", lazy.layout.next(), desc="Move window focus to other window"),
    # Move windows between left/right columns or move up/down in current stack.
    # Moving out of range in Columns layout will create new column.
    Key([mod, "shift"], "h", lazy.layout.shuffle_left(), desc="Move window to the left"),
    Key([mod, "shift"], "l", lazy.layout.shuffle_right(), desc="Move window to the right"),
    Key([mod, "shift"], "j", lazy.layout.shuffle_down(), desc="Move window down"),
    Key([mod, "shift"], "k", lazy.layout.shuffle_up(), desc="Move window up"),
    # Grow windows. If current window is on the edge of screen and direction
    # will be to screen edge - window would shrink.
    Key([mod, "control"], "h", lazy.layout.grow_left(), desc="Grow window to the left"),
    Key([mod, "control"], "l", lazy.layout.grow_right(), desc="Grow window to the right"),
    Key([mod, "control"], "j", lazy.layout.grow_down(), desc="Grow window down"),
    Key([mod, "control"], "k", lazy.layout.grow_up(), desc="Grow window up"),
    Key([mod], "n", lazy.layout.normalize(), desc="Reset all window sizes"),
    Key([mod, "shift"], "f", lazy.window.toggle_fullscreen(), desc="Toggle focused window to fullscreen"),
    Key([mod, "shift"], "v", lazy.window.toggle_floating(), desc="Toggle focused window to floating"),
    # Toggle between split and unsplit sides of stack.
    # Split = all windows displayed
    # Unsplit = 1 window displayed, like Max layout, but still with
    # multiple stack panes
    Key(
        [mod, "shift"],
        "Return",
        lazy.layout.toggle_split(),
        desc="Toggle between split and unsplit sides of stack",
    ),
    Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
    Key([mod], "Tab", lazy.next_layout(), desc="Toggle between layouts"),
    Key([mod], "q", lazy.window.kill(), desc="Kill focused window"),
    Key([mod, "control"], "r", lazy.reload_config(), desc="Reload the config"),
    Key([mod, "control"], "q", lazy.shutdown(), desc="Shutdown Qtile"),
    Key([mod], "r", lazy.spawn(launcher), desc="Open the app launcher"),
    Key([mod], "f", lazy.spawn("firefox"), desc="Launch Firefox"),
    Key([mod], "v", lazy.spawn("pavucontrol"), desc="Open volume control"),
    Key([mod], "b", lazy.spawn("blueman-manager"), desc="Open Bluetooth manager"),
    Key([mod], "m", lazy.spawn("spotify"), desc="Launch Spotify"),

    Key([mod], "c", lazy.spawn("claude-desktop"), desc="Launch Claude"),
    Key([mod], "s", lazy.spawn("steam"), desc="Launch Steam"),

##CUSTOM
    Key([], "XF86AudioRaiseVolume", lazy.spawn("pactl set-sink-volume @DEFAULT_SINK@ +1%"), desc='Volume Up'),
    Key([], "XF86AudioLowerVolume", lazy.spawn("pactl set-sink-volume @DEFAULT_SINK@ -1%"), desc='volume down'),
    Key([], "XF86AudioMute", lazy.spawn("pactl set-sink-mute @DEFAULT_SINK@ toggle"), desc='Volume Mute'),
    Key([], "XF86AudioPlay", lazy.spawn("playerctl play-pause"), desc='playerctl'),
    Key([], "XF86AudioPrev", lazy.spawn("playerctl previous"), desc='playerctl'),
    Key([], "XF86AudioNext", lazy.spawn("playerctl next"), desc='playerctl'),
    Key([], "XF86MonBrightnessUp", lazy.spawn("brightnessctl s 5%+"), desc='brightness UP'),
    Key([], "XF86MonBrightnessDown", lazy.spawn("brightnessctl s 5%-"), desc='brightness Down'),

##Misc keybinds
    Key([mod, "shift"], "s", lazy.spawn("flameshot gui"), desc='Screenshot'),
    Key(["control"], "Print", lazy.spawn("flameshot full -c -p ~/Pictures/"), desc='Screenshot'),
    Key([mod], "e", lazy.spawn(filemanager), desc="Open file manager"),
    Key([mod], "w", toggle_sticky_windows(), desc="Toggle state of sticky for current window"),
    Key([mod], "grave", lazy.group["scratchpad"].dropdown_toggle("term"), desc="Toggle drop-down terminal"),
    Key([mod], "Escape", lazy.spawn(lock_screen), desc="Lock the screen"),
    Key([mod, "shift"], "Escape", lazy.spawn(f"{scripts}/screensaver.py"), desc="Start the screensaver"),
    Key([mod, "shift"], "e", lazy.spawn(power_menu), desc="Power menu"),
    Key([mod], "period", lazy.next_screen(), desc="Focus the next monitor"),
    Key([mod], "comma", lazy.prev_screen(), desc="Focus the previous monitor"),
    Key([mod, "shift"], "period", window_to_screen(1), desc="Move window to the next monitor"),
    Key([mod, "shift"], "comma", window_to_screen(-1), desc="Move window to the previous monitor"),
    Key([mod], "slash", lazy.spawn(f"{scripts}/keybindings.sh"), desc="Show this list of keybindings"),
]

# █▀▀ █▀█ █▀█ █░█ █▀█ █▀
# █▄█ █▀▄ █▄█ █▄█ █▀▀ ▄█


# Two sets of 9 workspaces, one per monitor:
#   main monitor   "1".."9"    mod+1-9 to show, mod+shift+1-9 to move a window there
#   second monitor "s1".."s9"  mod+ctrl+1-9 to show, mod+ctrl+shift+1-9 to move a window there
# Each set only ever appears on its own monitor. With one monitor connected,
# both sets show on it. Labels are the dots in the bar.
main_groups = [Group(f"{n}", label="⬤", screen_affinity=0) for n in range(1, 10)]
second_groups = [Group(f"s{n}", label="⬤", screen_affinity=1) for n in range(1, 10)]
groups = main_groups + second_groups


def _home_screen(qtile, screen):
    """The screen index to use, falling back to the main one if unplugged."""
    return min(screen, len(qtile.screens) - 1)


def _show_group(qtile, name, screen):
    screen = _home_screen(qtile, screen)
    qtile.groups_map[name].toscreen(screen)
    qtile.focus_screen(screen)


@lazy.function
def show_group(qtile, name, screen):
    _show_group(qtile, name, screen)


@lazy.function
def window_to_group(qtile, name, screen):
    window = qtile.current_window
    if window is None:
        return
    window.togroup(name)
    _show_group(qtile, name, screen)


for screen, (mods, set_groups) in enumerate([([mod], main_groups), ([mod, "control"], second_groups)]):
    where = "main" if screen == 0 else "second"
    for number, group in enumerate(set_groups, start=1):
        keys.extend([
            Key(mods, str(number), show_group(group.name, screen),
                desc=f"Show workspace {number} on the {where} monitor"),
            Key(mods + ["shift"], str(number), window_to_group(group.name, screen),
                desc=f"Move window to workspace {number} on the {where} monitor"),
        ])


@hook.subscribe.screen_change
def arrange_monitors(event):
    """Re-run monitors.sh whenever the outputs change (plugged, unplugged,
    or the DP monitor waking up under a new name), so the screens never get
    left mirrored. The script does nothing if the layout is already right,
    so the event its own xrandr call fires doesn't loop."""
    subprocess.Popen([f"{scripts}/monitors.sh"])


@hook.subscribe.startup_complete
@hook.subscribe.screens_reconfigured
def keep_groups_on_their_monitor():
    """When the second monitor appears, make sure it shows one of its own
    workspaces (Qtile would otherwise hand it any free one)."""
    from libqtile import qtile
    if len(qtile.screens) < 2:
        return
    second_names = {g.name for g in second_groups}
    if qtile.screens[0].group.name in second_names:
        qtile.groups_map["1"].toscreen(0)
    if qtile.screens[1].group.name not in second_names:
        qtile.groups_map["s1"].toscreen(1)


# Drop-down terminal (mod+grave). Added after the loop above so it gets no
# number key, and the bar's workspace dots don't show it.
groups.append(
    ScratchPad("scratchpad", [
        DropDown(
            "term", terminal,
            x = 0.2, y = 0.03, width = 0.6, height = 0.5,
            opacity = 0.95,
            # Stay open until toggled: with focus-follows-mouse, hiding on
            # focus loss would close it whenever the mouse wandered off.
            on_focus_lost_hide = False,
        ),
    ])
)


###𝙇𝙖𝙮𝙤𝙪𝙩###

layout_theme = dict(
    border_focus = '#00DC6C',
    border_normal = '#1F1D2E',
    border_width = 3,
    margin = 0,
)

layouts = [
    layout.Columns(**layout_theme),
    layout.Max(**{**layout_theme, "border_width": 0}),
    # Try more layouts by unleashing below layouts
   #  layout.Stack(num_stacks=2),
   #  layout.Bsp(),
    layout.Matrix(**layout_theme),
    layout.MonadWide(**layout_theme),
    layout.Tile(**layout_theme),
   #  layout.TreeTab(),
   #  layout.VerticalTile(),
   #  layout.Zoomy(),
]


widget_defaults = dict(
    font = "sans",
    fontsize = 12,
    padding = 4,
)

extension_defaults = widget_defaults.copy()

# Shared style for the text widgets in the bar
bar_text = dict(
    font = "IBM Plex Mono Medium",
    fontsize = 15,
    padding = 0,
    background = '#046F5F',
)


# █▄▄ ▄▀█ █▀█
# █▄█ █▀█ █▀▄

def make_bar(primary=True):
    """Build one bar. Every screen needs its own widget objects, so this is
    called once per screen. X allows only one system tray, so it only goes on
    the primary (left, HDMI-1) screen."""
    return bar.Bar(
            [
                widget.Spacer(
                    length = 18,
                    background = '#033C4B',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/arch-linux.png',
                    background = '#033C4B',
                    mouse_callbacks = {'Button1': lazy.spawn(launcher), 'Button3': lazy.spawn(power_menu)},
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/6.png',
                ),

                widget.GroupBox(
                    # Each bar shows only its own monitor's workspaces.
                    visible_groups = [g.name for g in (main_groups if primary else second_groups)],
                    fontsize = 16,
                    borderwidth = 0,
                    highlight_method = 'block',
                    active = '#56D9C7', # Active workspaces circle color
                    block_highlight_text_color = "#00F076", #Current workspace circle color
                    highlight_color = '#4B427E',
                    inactive = '#052A25', #Empty workspace circle
                    foreground = '#046F5F',
                    background = '#046F5F',
                    this_current_screen_border = '#00361A', #Circle background color
                    this_screen_border = '#52548D',
                    other_current_screen_border = '#52548D',
                    other_screen_border = '#52548D',
                    urgent_border = '#52548D',
                    rounded = True,
                    disable_drag = True,
                 ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/5.png',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/2.png',
                ),

                widget.CurrentLayout(**bar_text),

                widget.Image(
                    filename = '~/.config/qtile/Assets/5.png',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/2.png',
                ),

                widget.WindowName(
                    **{**bar_text, "fontsize": 14},
                    format = "{name}",
                    empty_group_string = 'Desktop',
                ),

                # Now playing (Spotify or any MPRIS player). Click to play/pause,
                # scroll to skip. Shows nothing when no player is open.
                widget.Mpris2(
                    **bar_text,
                    objname = None,
                    format = '{xesam:title} - {xesam:artist}',
                    playing_text = '♪ {track}  ',
                    paused_text = '♪ Paused: {track}  ',
                    stopped_text = '',
                    no_metadata_text = '',
                    scroll = False,
                    max_chars = 50,
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/5.png',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/1.png',
                    background = '#52548D',
                ),

                widget.CPU(
                    **bar_text,
                    format='CPU:({load_percent:.1f}%)',
                    margin = 0,
                    mouse_callbacks = {'Button1': lazy.spawn(system_monitor)},
                ),

                widget.Spacer(
                    length = 2,
                    background = '#046f5f',
                ),

                widget.Memory(
                    **bar_text,
                    format = 'RAM:({MemUsed:.0f}MB)',
                    mouse_callbacks = {'Button1': lazy.spawn(system_monitor)},
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/5.png',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/2.png',
                    background = '#52548D',
                ),

                *([
                widget.Systray(
                    background = '#046F5F',
                    icon_size = 24,
                    padding = 3,
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/5.png',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/2.png',
                    background = '#52548D',
                ),
                ] if primary else []),

                widget.Spacer(
                    length = 6,
                    background = '#046f5f',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/Bar-Icons/volume.svg',
                    background = '#046F5F',
                    margin_y = 3,
                    scale = True,
                    mouse_callbacks = {'Button1': lazy.spawn("pavucontrol")},
                ),

                widget.Spacer(
                    length = 4,
                    background = '#046f5f',
                ),

                widget.PulseVolume(**bar_text),

                widget.Image(
                    filename = '~/.config/qtile/Assets/5.png',
                ),


                widget.Image(
                    filename = '~/.config/qtile/Assets/1.png',
                    background = '#4B427E',
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/Bar-Icons/calendar.svg',
                    background = '#046F5F',
                    margin_y = 3,
                    scale = True,
                    mouse_callbacks = {'Button1': lazy.spawn(calendar)},
                ),

                widget.Spacer(
                    length = 6,
                    background = '#046f5f',
                ),

                widget.Clock(
                    **bar_text,
                    format = '%d/%m/%y ', # Date format (DD/MM/YY); use '%m/%d/%y ' for US style
                    mouse_callbacks = {'Button1': lazy.spawn(calendar)},
                ),

                widget.Image(
                    filename = '~/.config/qtile/Assets/Bar-Icons/clock.svg',
                    background = '#046F5F',
                    margin_y = 3,
                    margin_x = 5,
                    scale = True,
                    mouse_callbacks = {'Button1': lazy.spawn(calendar)},
                ),

                widget.Clock(
                    **bar_text,
                    format = '%H:%M',
                    mouse_callbacks = {'Button1': lazy.spawn(calendar)},
                ),

                widget.Spacer(
                    length = 18,
                    background = '#046f5f',
                ),
            ],
            25,  # Bar size (all axis)
            margin = [0,8,6,8] # Bar margin (Top,Right,Bottom,Left)
        )


wallpaper = '~/.config/qtile/Wallpaper/woodland-treehouse.webp'  # also in scripts/lock.sh

# Screen 0 is the left monitor (HDMI-1, main), screen 1 the right (DP-1 or DP-2).
# With only one monitor connected, Qtile just uses the first entry.
screens = [
    Screen(top = make_bar(primary=True), wallpaper = wallpaper, wallpaper_mode = "fill"),
    Screen(top = make_bar(primary=False), wallpaper = wallpaper, wallpaper_mode = "fill"),
]

# Drag floating layouts.
mouse = [
    Drag([mod], "Button1", lazy.window.set_position_floating(), start=lazy.window.get_position()),
    Drag([mod], "Button3", lazy.window.set_size_floating(), start=lazy.window.get_size()),
    Click([mod], "Button2", lazy.window.bring_to_front()),
]

# Keybinding cheat sheet (mod+slash): written out on every config load, so it
# always matches the keys above. scripts/keybindings.sh shows it in rofi.
def write_keybinding_list():
    names = {"mod4": "Super", "mod1": "Alt", "control": "Ctrl", "shift": "Shift"}
    lines = []
    for key in keys:
        if key.key.isdigit():
            continue  # summarised below instead of nine lines each
        combo = " + ".join([names.get(m, m) for m in key.modifiers] + [key.key])
        lines.append(f"{combo:<30}{key.desc}")
    lines += [
        f"{'Super + 1-9':<30}Show workspace on the main monitor",
        f"{'Super + Shift + 1-9':<30}Move window to workspace on the main monitor",
        f"{'Super + Ctrl + 1-9':<30}Show workspace on the second monitor",
        f"{'Super + Ctrl + Shift + 1-9':<30}Move window to workspace on the second monitor",
        f"{'Super + left drag':<30}Move floating window",
        f"{'Super + right drag':<30}Resize floating window",
        f"{'Super + middle click':<30}Bring window to front",
    ]
    path = os.path.expanduser("~/.cache/qtile/keybindings.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")

write_keybinding_list()

dgroups_key_binder = None
dgroups_app_rules = []  # type: list
follow_mouse_focus = True
bring_front_click = False
cursor_warp = False #This basically puts your mouse in the center on the screen after you switch to another workspace
floating_layout = layout.Floating(
    border_focus='#00DC6C',
    border_normal='#1F1D2E',
    border_width=3,
    float_rules=[
        # Run the utility of `xprop` to see the wm class and name of an X client.
        *layout.Floating.default_float_rules,
        Match(wm_class="confirmreset"),  # gitk
        Match(wm_class="makebranch"),  # gitk
        Match(wm_class="maketag"),  # gitk
        Match(wm_class="ssh-askpass"),  # ssh-askpass
        Match(title="branchdialog"),  # gitk
        Match(title="pinentry"),  # GPG key password entry
        Match(wm_class="gsimplecal"),  # popup calendar from the bar clock
    ]
)

@hook.subscribe.startup_once
def autostart():
    # Start gnome-keyring here (not in the script) so its environment
    # variables land in Qtile's own environment and reach every app it spawns.
    try:
        out = subprocess.run(
            ["gnome-keyring-daemon", "--start"],
            capture_output=True, text=True, timeout=5,
        ).stdout
        for line in out.splitlines():
            if "=" in line:
                name, value = line.split("=", 1)
                os.environ[name] = value
    except (OSError, subprocess.TimeoutExpired):
        pass

    script = os.path.expanduser('~/.config/qtile/scripts/autostart.sh')
    subprocess.Popen([script])

auto_fullscreen = True
focus_on_window_activation = "smart" #or focus
reconfigure_screens = True

# If things like steam games want to auto-minimize themselves when losing
# focus, should we respect this or not?
auto_minimize = True

# When using the Wayland backend, this can be used to configure input devices.
wl_input_rules = None

# XXX: Gasp! We're lying here. In fact, nobody really uses or cares about this
# string besides java UI toolkits; you can see several discussions on the
# mailing lists, GitHub issues, and other WM documentation that suggest setting
# this string if your java app doesn't work correctly. We may as well just lie
# and say that we're a working one by default.
#
# We choose LG3D to maximize irony: it is a 3D non-reparenting WM written in
# java that happens to be on java's whitelist.
wmname = "LG3D"
