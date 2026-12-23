# MinefieldScout — visual direction studies

Brief: Four distinct directions for `MinefieldScout` / `MinefieldScout_Max` (scans a horizontal or vertical line of closed cells, opens safe cells, safely flags mines, and triggers the standard secondary cascade highlight + rupture on any extra `OpenedCells \ TargetCells`). Real 12-PPU board (`132 × 108` px = `11 × 9` tiles), 88 frames at 50 fps (20 ms/frame, 1.76 s). Strict Apollo palette for custom VFX; unmodified game tiles, `Highlight_Select` (300 ms), `Flag_Show` (180 ms), `Highlight_Show` (300 ms), and `Open` (100 ms).

Sheet: `minefield_scout_variants.png`, `minefield_scout_variants.gif`. Run `uv run render.py && bash compose.sh` to reproduce.

Fixture: Horizontal 5-cell line at row 4, cols 3–7: `(3,4)` safe `2`, `(4,4)` mine (flagged), `(5,4)` safe `0` (opens 4-cell cascade `(5,3)`, `(4,5)`, `(5,5)`, `(6,5)`), `(6,4)` mine (flagged), `(7,4)` safe `1`. All four variants share identical primary yellow selection (frames 0–14) and identical secondary white outline + rupture on the 4 cascade cells (frames 54–73).

Tools:
- Game tiles & cell strips: `../chain_reaction/parts/tiles.png`, `../erosion_dozer/round2/parts/Highlight_Select.png`, `../erosion_dozer/parts/Highlight_Show.png`, `../erosion_dozer/parts/Open.png`, `parts/Flag_Show.png` (exported from `Game_Cells_Flag_Show.aseprite`).
- Existing PixelLab VFX sheets remapped to Apollo: `hit_star`, `spark_burst`, `shockwave_ring` (`../chain_reaction/parts`), `dust_kick` (`../erosion_dozer/round2/parts`).
- Procedural 12-PPU pixel-art props in Apollo palette (`render.py`): 3-pose white scout falcon echoing `MinefieldScout.aseprite` (A), angled steel sapper prod (B), brass surveyor rule & crosshair optical lens (C), curved cyan scanner wave front (D).
- Tool gaps: no in-game generator animates line-scan VFX or staggered per-cell flag/open reveal along a line. Runtime implementation will add a dedicated `MinefieldScout` prefab + timeline supporting horizontal and vertical lines of any length (including Max and gaps).

| Variant | Idea | How it differs | Source |
|---|---|---|---|
| A | Falcon Flyby (Соколиный облёт) | Echoes the white falcon on `MinefieldScout.aseprite`: swooping bird with ground shadow and wind trail; white feathers burst on safe opens, golden sight-ring + star marks mines before flagging. | A_falcon |
| B | Sapper Probe (Сапёрный щуп) | Grounded tactical tool: angled steel prod rapidly jabs each cell along the line; dust kick on safe cells, bright orange-white metallic clink sparks + recoil on mines before flagging. | B_probe |
| C | Spyglass Sweep (Линза разведчика) | Cartographic optics: brass surveyor rule draws along the line as a circular crosshair lens glides across; cyan glint on safe opens, crimson lock brackets on mines. | C_spyglass |
| D | Scanner Wave (Импульс сканера) | Pure high-speed energy VFX (no birds/tools): curved cyan-mint scan front sweeps the line, leaving cyan flashes on safe opens and crimson sonar echo rings on mines. | D_wave |

Choice: A, Falcon Flyby (Соколиный облёт). Selected in Lightbox.
