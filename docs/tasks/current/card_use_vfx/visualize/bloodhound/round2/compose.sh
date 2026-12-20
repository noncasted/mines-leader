#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=bloodhound_variants
sheet() {
    python3 "$compose" --out "$base" --scale 4 --delay 5 --title "Bloodhound · Scent of Gunpowder" \
        "A=A_powder/$1:Пороховая дорожка" "B=B_breath/$2:Серебряный дым" \
        "C=C_cinders/$3:Тлеющие следы" "D=D_rake/$4:След когтей"
}
sheet '' '' '' ''
sheet 14.png 07.png 16.png 10.png
