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

DEBOUNCE_PID=""

is_enabled() {
    [[ -f "$STATE_FILE" ]] && [[ "$(<"$STATE_FILE")" == "enabled" ]]
}

cleanup() {
    [[ -n "$DEBOUNCE_PID" ]] && kill "$DEBOUNCE_PID" 2>/dev/null || true
    kill 0 2>/dev/null || true
}
trap cleanup EXIT INT TERM

trigger_debounce() {
    is_enabled || return 0

    if [[ -n "$DEBOUNCE_PID" ]] && kill -0 "$DEBOUNCE_PID" 2>/dev/null; then
        kill "$DEBOUNCE_PID" 2>/dev/null || true
    fi

    (
        sleep 1
        is_enabled && python3 "$COLORS_SCRIPT"
    ) &
    DEBOUNCE_PID=$!
}

echo "Starting XFCE wallpaper watcher (1-second debounce)."

if is_enabled; then
    python3 "$COLORS_SCRIPT" || true
fi

{
    xfconf-query -c xfce4-desktop -m 2>/dev/null | grep --line-buffered -E 'last-image|image-style' &
    xprop -root -spy _NET_CURRENT_DESKTOP 2>/dev/null &
    wait
} | while IFS= read -r _; do
    trigger_debounce
done
