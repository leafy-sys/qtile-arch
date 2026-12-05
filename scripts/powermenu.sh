#!/bin/bash
# Power menu, shown with rofi in the arthur theme.
# Opened by right-clicking the Arch logo or pressing mod+shift+e.

menu() {
    rofi -dmenu -i -no-custom -theme arthur -p "$1"
}

confirm() {
    [ "$(printf 'No\nYes\n' | menu "$1?")" = "Yes" ]
}

choice=$(printf 'Lock\nSuspend\nLog out\nReboot\nShut down\n' | menu "Power")

case "$choice" in
    "Lock")      loginctl lock-session ;;
    "Suspend")   systemctl suspend ;;  # xss-lock locks the screen first
    "Log out")   confirm "Log out"   && qtile cmd-obj -o root -f shutdown ;;
    "Reboot")    confirm "Reboot"    && systemctl reboot ;;
    "Shut down") confirm "Shut down" && systemctl poweroff ;;
esac
