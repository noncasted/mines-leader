# Gravedigger — visual direction studies

Brief: Four distinct directions for `Gravedigger` (returns 1 card from Stash to Hand), composed on the real native 12-PPU game backdrop (`184 × 176` crop of `512 × 288`, center table pit + edges of both boards + local hand). 56 frames at 25 fps (40 ms/frame, 2.24 s). Strict Apollo palette for all custom VFX sprites and remapped effects; untouched game backdrop and real `Game_Cards.aseprite` card sprites.

Sheet: `gravedigger_variants.png`, `gravedigger_variants.gif`. Run `uv run render.py && bash compose.sh` to reproduce.

Tools:
- Backdrop & card sprites: real game frame (`parts/backdrop_crop.png`), `client/Assets/Art/Game/Cards/Game_Cards.aseprite` (`parts/game_cards_sheet.png`), `Gravedigger.aseprite` and `Trebuchet.aseprite` icons.
- Remapped PixelLab VFX sheets already in the task workspace: `debris_burst`, `ground_cracks`, `square_sigil` (`../trebuchet/parts`), `smoke_puff`, `flash_burst` (`../bloodhound/parts`), `dust_kick`, `landing_dust` (`../erosion_dozer/round2/parts`), `magic_orb`, `star_burst` (`../zip_zap/parts`).
- Procedural 12-PPU pixel-art props in Apollo palette (`render.py`): tombstone, earthen mound, shovel (A); articulated 4-pose ghostly cyan hand (B); carved granite crypt doors and golden relic shaft (D).
- Tool gaps: no in-game generator draws card-recovery VFX or spawns a `CardAdd` directly out of a custom grave origin. Runtime implementation will add a dedicated `Gravedigger` prefab + `CardGravediggerAction` sync + synchronized spawn origin (keeping opponent cards face-down).

| Variant | Idea | How it differs | Source |
|---|---|---|---|
| A | Fresh Mound (Могильный холм) | Physical excavation: mound + tombstone appear, shovel digs twice throwing dirt clods, card pops out dusty and shakes off crumbs before landing in hand. Earth/stone Apollo ramp. | A_mound |
| B | Undead Reach (Рука из склепа) | Direct echo of the Gravedigger card icon: glowing necro-green fissure opens, ghostly cyan skeletal hand reaches out, grips and hauls up the green-rimmed card, splays to release it, then snaps back underground. | B_grasp |
| C | Soul Lantern (Зов душ) | Pure arcane summoning (no dirt/bones): rotating amethyst sigil ignites while 3 glowing wisps fly in from the bottom-left Stash side, spiral together, and materialize the card out of light and stars. | C_wisps |
| D | Crypt Vault (Каменный саркофаг) | Architectural relic: two carved granite tomb slabs slide apart with rumble, a warm golden light beam lifts the card out of the dark vault with a sheen sweep, then the slabs slam shut with stone dust. | D_vault |

Choice: A, Fresh Mound (Могильный холм). Selected in Lightbox.
