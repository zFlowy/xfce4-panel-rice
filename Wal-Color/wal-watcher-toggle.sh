#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
COLORS_SCRIPT="$SCRIPT_DIR/wallpaper-colors.py"

STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/wallpaper-accent"
STATE_FILE="$STATE_DIR/watcher.state"
mkdir -p "$STATE_DIR"

if [[ ! -f "$STATE_FILE" ]]; then
    printf 'enabled\n' > "$STATE_FILE"
fi

notify() {
    if command -v notify-send >/dev/null 2>&1; then
        notify-send "Wallpaper Accent" "$1" -i "$2" || true
    fi
}

if [[ "$(<"$STATE_FILE")" == "enabled" ]]; then
    printf 'disabled\n' > "$STATE_FILE"
    notify "Wallpaper watcher DISABLED" dialog-password
else
    printf 'enabled\n' > "$STATE_FILE"
    notify "Wallpaper watcher ENABLED" dialog-information
    [[ -f "$COLORS_SCRIPT" ]] && python3 "$COLORS_SCRIPT" >/dev/null 2>&1 &
fi
