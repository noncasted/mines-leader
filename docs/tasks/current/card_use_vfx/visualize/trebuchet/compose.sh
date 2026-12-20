#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=trebuchet_variants
sheet() {
    python3 "$compose" --out "$base" --scale 3 --delay 5 --title 'Trebuchet' \
        "A=A_quarry/$1:Раскол валуна" "B=B_inferno/$2:Огненное ядро" \
        "C=C_stamp/$3:Железная печать" "D=D_geode/$4:Осколки жеоды"
}
sheet '' '' '' ''
sheet 21.png 16.png 23.png 20.png
