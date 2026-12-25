# card_fly_visual - variants

Brief: Visual variants for the card fly-out animation on use (replacing the current flat 360-degree Z-spin along a quadratic Bezier with a static 1.3x hover in `CardDropMotion.cs` / `CardLocalDropOptions.asset`). Strict Apollo 32-color palette, native 512x288 pixel art (upscaled 2x nearest-neighbor to 1024x576 @ 30fps, 2.2s loop), composited on the chosen `G3_living_duel_lattice` gameplay background and `gameplay_ui_overlay.png`.

Sheet: `card_fly_visual_variants.png`, `card_fly_visual_variants.gif`

Tools: `generate_variants.py` (strict Apollo pixel-art sprite blitting, Bayer ordered dither transparency/shadows, procedural pixel VFX, ffmpeg H.264 MP4 + GIF); gaps: current `CardDropMotion.cs` only drives 2D `Position`, `Rotation`, and `Scale` curves with no 3D Y-flip, drop shadow, trail, dissolve shader, or target-cell link VFX — the chosen variant will define which of those primitives to add in Unity (`CardDropMotion`, `CardRenderer` / `CardView`, and `CardVfxFactory`).

| Variant | Idea | How it differs | Source |
|---------|------|----------------|--------|
| A | Tactile Table Slam | Physical anticipation dip, height-driven drop shadow, snappy arc and squash-stretch slam onto the center slot with pixel dust ring and 2px micro-shake (no spin, no beam) | `A_table_slam.mp4` |
| B | Target Lock & Snap-Back | Card dashes straight into the target cell on the board with cyan dithered afterimages, 4-frame hit-stop + star spark burst on impact, then ricochets briskly back into the center slot | `B_target_strike.mp4` |
| C | 3D Flip & Energy Bolt | Graceful arc to center with a horizontal 3D Y-axis card flip (`cos(theta)` foreshortening + card back), diagonal gold-white glint sweep across the face, and a tapered cyan-white energy bolt into the target cell | `C_flip_energy_bolt.mp4` |
| D | Arc Toss + Burn Dissolve | Fast upward showcase arc with white-gold activation flash, short readable hold, then bottom-to-top pixel fire dissolve into rising Apollo embers and a spark stream to the target (keeps center uncluttered) | `D_burn_dissolve.mp4` |
| E | Tactical Slide & Stamp Seal | Ultra-fast 9-frame rail slide straight up with pixel speed-lines, instant expanding gold rectangular activation seal, and a dotted tactical trajectory line locking onto the target cell | `E_tactical_slide_seal.mp4` |
| F | Hover Showcase & Ribbon Orb | Smooth sweeping arc leaving a tapered pixel ribbon trail, floating hover showcase with 4 corner sparkles and a glowing orb arcing into the target cell, then a soft tilted tuck into the dropped pile | `F_ribbon_showcase.mp4` |

Choice: A (Tactile Table Slam — anticipation dip, height-driven drop shadow, snappy arc, squash-stretch slam, 2px micro-shake, pixel dust ring)
