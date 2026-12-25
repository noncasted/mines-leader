# dynamic_backgrounds_v2 - variants (Calm Strict Pixel-Art Edition)

Brief: Revision after Round 1 Lightbox feedback ("не подходит. это все таки должен быть бекграунд, который особо не отвлекает на себя внимания. и обязательно пиксельный"). All 12 variants (6 Menu `M1`–`M6`, 6 Gameplay `G1`–`G6`) are strictly native pixel art (`512x288` or `256x144` integer nearest-neighbor 2x -> `1024x576`), strictly verified against the Apollo 46-color palette (`verify_apollo` passes with 0 non-Apollo pixels), strictly constrained to the deepest low-contrast shadow tones (luma 11–56, occasional 1px accent up to 70), and animated as calm, slow 6.0s seamless 30fps MP4 loops.
Sheets: `menu/menu_backgrounds_v2_variants.png`, `gameplay/gameplay_backgrounds_v2_variants.png`
Tools: `bg_core.py`, `generate_menu_v2.py`, `generate_gameplay_v2.py` (strict Apollo Bayer 4x4 dithering, 2D shallow-water PDE, curl advection, Voronoi caustics, native 24x24 pixel diamond tapestry, integer 2x nearest upscale).
Gaps: Project has no procedural background shader yet — all 12 map cleanly to lightweight Unity URP/Sprite HLSL shaders snapped to the native 512x288 / 256x144 pixel grid with a 1D/3D Apollo Bayer-dither LUT.

## Menu Variants (`M1`–`M6`)

| Variant | Idea | How it differs | Source |
|---------|------|----------------|--------|
| M1 | Quiet Dither Gradient | Slow breathing Bayer-dithered gradient waves in dark obsidian, sapphire, and muted plum | `menu/M1_quiet_dither_gradient.mp4` |
| M2 | Still Water & Tiles (2D PDE) | Real 2D shallow-water ripples (3 sparse gentle drops / 6s) softly refracting a submerged dark diamond tile floor in nocturnal indigo | `menu/M2_still_water_tiles.mp4` |
| M3 | Slow Dark Ink Swirl | Chunky 256x144 Balatro-style iterative fluid swirl kept strictly in deep shadow Apollo tones (zero bright stripes) | `menu/M3_slow_balatro_ink.mp4` |
| M4 | Living Diamond Weave | Direct evolution of `Menu_Backgrounds.aseprite`: crisp 24x24 pixel diamond crosshatch with quiet dark-jewel shimmer waves gliding along the 1px threads | `menu/M4_living_diamond_weave.mp4` |
| M5 | Dark Caustic Pool | Whisper-quiet underwater Voronoi caustics in deep midnight sapphire-slate + sparse slow 1px dark-slate rising motes | `menu/M5_dark_caustic_pool.mp4` |
| M6 | Obsidian Ink & Bronze | Curl-advected dark lacquer marbling laced with ultra-muted antique bronze hairline threads | `menu/M6_obsidian_ink_waves.mp4` |

## Gameplay Variants (`G1`–`G6`)

| Variant | Idea | How it differs | Source |
|---------|------|----------------|--------|
| G1 | Quiet Duel Gradient | Calm Bayer-dithered split gradient (dark wine-plum left enemy flank vs dark navy-pine right player flank) | `gameplay/G1_quiet_duel_gradient.mp4` |
| G2 | Quiet Water Basin (2D PDE) | Calm 2D wave-equation pool where both minesweeper boards act as physical stone obstacles reflecting gentle nocturnal ripples | `gameplay/G2_quiet_water_basin.mp4` |
| G3 | Living Duel Lattice | Direct evolution of `Game_Field_Background_Tiles.aseprite`: native 24x24 crosshatch with slow quiet crimson/teal waves travelling through the 1px lines | `gameplay/G3_living_duel_lattice.mp4` |
| G4 | Quiet Pixel Tides | Chunky 256x144 low-contrast opposing dark pixel tides (burgundy left vs deep pine-navy right) separated by a dark obsidian trench | `gameplay/G4_quiet_pixel_tides.mp4` |
| G5 | Abyssal Caustic Floor | Peaceful dark underwater Voronoi caustics + faint static bathymetric depth contours (zero bright flashes) | `gameplay/G5_abyssal_caustic_floor.mp4` |
| G6 | Dark Slate & Hex Ripples | Slow diagonal dark-slate liquid wave relief softly illuminating a crisp 1px submerged isometric hex-diamond mesh only on wave crests | `gameplay/G6_dark_slate_ripples.mp4` |

Choice: M4 (Menu — Living Diamond Weave + animated gradient & color transitions on tab switch, matchmaking search start, and match found) + G3 (Gameplay — Living Duel Lattice)
