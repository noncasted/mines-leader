#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=erosion_dozer_variants
sheet() {
    python3 "$compose" --out "$base" --scale 3 --delay 2 --title 'Erosion Dozer' \
        "A=A_vein/$1:Золотая жила" "B=B_triplet/$2:Три удара" \
        "C=C_magma/$3:Расплавленный шов" "D=D_crystal/$4:Хрустальный скол"
}
sheet '' '' '' ''
sheet 019.png 027.png 035.png 031.png
