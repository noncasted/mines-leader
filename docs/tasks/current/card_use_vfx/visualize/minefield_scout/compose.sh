#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=minefield_scout_variants
sheet() {
    python3 "$compose" --out "$base" --scale 3 --delay 2 --title 'Minefield Scout · 4 directions' \
        "A=A_falcon/$1:Соколиный облёт" "B=B_probe/$2:Сапёрный щуп" \
        "C=C_spyglass/$3:Линза разведчика" "D=D_wave/$4:Импульс сканера"
}
sheet '' '' '' ''
sheet 026.png 027.png 027.png 025.png
