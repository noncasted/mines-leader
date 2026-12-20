#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
compose="$(git rev-parse --show-toplevel)/.claude/skills/visualize/compose.py"
base=bloodhound_variants
sheet() {
    python3 "$compose" --out "$base" --scale 3 --delay 5 --title 'Bloodhound' \
        "A=A_bark/$1:Стойка и лай" "B=B_dig/$2:Копай сюда" \
        "C=C_wisp/$3:Призрачный след" "D=D_howl/$4:Звонкий вой"
}
sheet '' '' '' ''
sheet 23.png 22.png 19.png 25.png
