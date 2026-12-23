#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=excavator_variants
sheet() {
    python3 "$compose" --out "$base" --scale 3 --delay 2 --title 'Excavator · 4 directions' \
        "A=A_auger/$1:Бур в сердцевину" "B=B_moles/$2:Кроты-разведчики" \
        "C=C_shovel/$3:Ковш крест-накрест" "D=D_seismic/$4:Сейсмический крест"
}
sheet '' '' '' ''
sheet 028.png 028.png 026.png 025.png
