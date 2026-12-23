#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=gravedigger_variants
sheet() {
    python3 "$compose" --out "$base" --scale 2 --delay 4 --title 'Gravedigger · 4 directions' \
        "A=A_mound/$1:Могильный холм" "B=B_grasp/$2:Рука из склепа" \
        "C=C_wisps/$3:Зов душ" "D=D_vault/$4:Каменный саркофаг"
}
sheet '' '' '' ''
sheet 015.png 025.png 018.png 026.png
