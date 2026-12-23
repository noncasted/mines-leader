#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=erosion_dozer_variants
sheet() {
    python3 "$compose" --out "$base" --scale 3 --delay 2 --title 'Erosion Dozer · Undermining' \
        "A=A_ridge/$1:Каменный вал" "B=B_sinkhole/$2:Провал грунта" \
        "C=C_shear/$3:Сдвиг пластов" "D=D_heave/$4:Вздыбленная земля"
}
sheet '' '' '' ''
sheet 036.png 034.png 029.png 031.png
