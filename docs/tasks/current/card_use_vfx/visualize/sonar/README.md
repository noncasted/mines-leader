# Sonar — visual direction studies

Brief: Four distinct directions for `Sonar` (detects unflagged mines in a rhombus on own board, safely flags them with `Flag_Show`, and updates adjacent counts; opens zero cells). Real 12-PPU board (`132 × 108` px = `11 × 9` tiles), 76 frames at 50 fps (20 ms/frame, 1.52 s). Strict Apollo palette for custom VFX; unmodified game tiles and `Flag_Show` (180 ms).

Sheet: `sonar_variants.png`, `sonar_variants.gif`. Run `uv run render.py && bash compose.sh` to reproduce.

Fixture: Three unflagged mines discovered at `(4, 3)`, `(7, 4)`, `(4, 6)` inside a closed patch, centered at their bounding-box midpoint `(66, 54)` px. Surrounding open digits and an existing flag at `(3, 6)` remain untouched and legible.

Tools:
- Game tiles & flag strip: `../chain_reaction/parts/tiles.png`, `../minefield_scout/parts/Flag_Show.png`.
- Existing PixelLab VFX sheets remapped to Apollo: `hit_star`, `shockwave_ring` (`../chain_reaction/parts`).
- Procedural 12-PPU pixel-art props in Apollo palette (`render.py`): swinging medieval bronze bell echoing `Sonar.aseprite` (A), phosphor-lime circular tactical radar sweep (B), 2-pose night scout bat with directional ultrasound & return echo arcs (C), vibrating steel tuning fork with cyan ripple and crimson counter-echo (D).

| Variant | Idea | How it differs | Source |
|---|---|---|---|
| A | Belfry Toll (Набат колокола) | Direct echo of `Sonar.aseprite`: swinging bronze bell tolls twice at center, radiating silvery-white acoustic rings; each mine resonates with a golden ring + glint before flagging. | A_bell |
| B | Radar Sweep (Радарный луч) | Tactical instrument: circular phosphor-lime grid and rotating 360° beam detect mines in angular clockwise order with locking reticle brackets and bright radar blips. | B_radar |
| C | Bat Echo (Эхо летучей мыши) | Living night scout (matching Falcon & Hound): swooping bat sends directional amethyst/cyan ultrasound arcs to each mine and catches bright return echoes before departing. | C_bat |
| D | Tuning Ripple (Камертон и рябь) | Pure wave interference: vibrating steel tuning fork sends a fast cyan ripple across the tiles while each detected mine bounces back a high-contrast crimson counter-echo ring. | D_ripple |

Choice: B, Radar Sweep (Радарный луч). Selected in Lightbox. 
