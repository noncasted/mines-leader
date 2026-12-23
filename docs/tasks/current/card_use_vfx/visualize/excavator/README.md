# Excavator — visual direction studies

Brief: Four distinct directions for `Excavator` / `Excavator_Max` (cross-shaped `+` clearance on own board: opens safe cells, safely flags mines, and plays the mandatory shared secondary cascade white outline + rupture on `OpenedCells \ TargetCells`). Real 12-PPU board (`132 × 108` px = `11 × 9` tiles), 90 frames at 50 fps (20 ms/frame, 1.80 s). Strict Apollo palette for custom VFX; unmodified game tiles, `Highlight_Select` (300 ms), `Flag_Show` (180 ms), `Highlight_Show` (300 ms), and `Open` (100 ms).

Sheet: `excavator_variants.png`, `excavator_variants.gif`. Run `uv run render.py && bash compose.sh` to reproduce.

Fixture: Cross centered at `(5, 4)` with `Size = 2` (9 targets): center `(5, 4)` safe `1`; left `(4, 4)` safe `0` (opens 3-cell cascade `(3, 3)`, `(4, 3)`, `(4, 5)`), `(3, 4)` mine (flagged); right `(6, 4)` safe `2`, `(7, 4)` mine (flagged); up `(5, 3)` safe `1`, `(5, 2)` safe `1`; down `(5, 5)` mine (flagged), `(5, 6)` safe `1`. All four variants share identical primary yellow selection (frames 0–14) and identical secondary white outline + rupture on the 3 cascade cells (frames 56–75).

Tools:
- Game tiles & cell strips: `../chain_reaction/parts/tiles.png`, `../erosion_dozer/round2/parts/Highlight_Select.png`, `../erosion_dozer/parts/Highlight_Show.png`, `../erosion_dozer/parts/Open.png`, `../minefield_scout/parts/Flag_Show.png`.
- Existing PixelLab VFX sheets remapped to Apollo: `debris_burst` (`../trebuchet/parts`), `dust_kick`, `landing_dust` (`../erosion_dozer/round2/parts`), `hit_star`, `spark_burst`, `shockwave_ring` (`../chain_reaction/parts`).
- Procedural 12-PPU pixel-art props in Apollo palette (`render.py`): 4-frame spinning steel auger + churning soil crests (A), 2-step digging moles + `!` alert icon (B), serrated iron spade from `Excavator.aseprite` (C), jagged amber tectonic cross fissures (D).

| Variant | Idea | How it differs | Source |
|---|---|---|---|
| A | Core Auger (Бур в сердцевину) | Engineering/radial: spinning steel drill plunges into cross center and drives 4 churning soil crests outward along the arms; safe tiles rupture with dust, mines spark with metallic clinks before flagging. | A_auger |
| B | Burrow Moles (Кроты-разведчики) | Living scouts (matching Falcon & Hound): 4 burrowing moles race out of a central hole along the 4 arms; on sniffing a mine, a crisp `!` pops above them and they recoil before the flag unfurls. | B_moles |
| C | Trench Shovel (Ковш крест-накрест) | Direct echo of `Excavator.aseprite`: toothed iron spade makes two crisp perpendicular trench cuts (horizontal then vertical), opening safe cells and sparking over mines to flag them. | C_shovel |
| D | Seismic Cross (Сейсмический крест) | Pure elemental VFX (no tools/creatures): center shock stamp shoots 4 jagged amber tectonic fissures along the `+` arms, with crimson seismic echo rings on mines. | D_seismic |

Choice: A, Core Auger (Бур в сердцевину). Selected in Lightbox. 
