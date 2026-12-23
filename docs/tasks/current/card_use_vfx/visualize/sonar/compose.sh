#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=sonar_variants
sheet() {
    python3 "$compose" --out "$base" --scale 3 --delay 2 --title 'Sonar · 4 directions' \
        "A=A_bell/$1:Набат колокола" "B=B_radar/$2:Радарный луч" \
        "C=C_bat/$3:Эхо летучей мыши" "D=D_ripple/$4:Камертон и рябь"
}
sheet '' '' '' ''
sheet 022.png 024.png 024.png 022.png
