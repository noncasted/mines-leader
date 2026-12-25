# dynamic_backgrounds - variants

Brief: Dynamic animated backgrounds for Mines Leader (6 Menu variants `M1`–`M6` + 6 Gameplay variants `G1`–`G6`) replacing the flat static diamond-crosshatch tiles. Explores iridescent flowing gradients, real 2D shallow-water wave physics, curl-noise Suminagashi marbling, underwater Voronoi caustics, Balatro-style iterative pixel swirls, and thin-film liquid obsidian optics. Native art grid 512x288, rendered as seamless 5.0s 30fps 1024x576 H.264 MP4 loops with authentic Menu Play and 1v1 Gameplay UI composited on top.
Sheets: `menu/menu_backgrounds_variants.png`, `gameplay/gameplay_backgrounds_variants.png`
Tools: `bg_core.py`, `generate_menu.py`, `generate_gameplay.py` (numpy + OpenCV + ffmpeg; 2D shallow-water PDE, divergence-free curl advection, iterative Balatro domain-warp, periodic Voronoi caustics, thin-film Fresnel optics, Apollo Bayer 4x4 ordered dithering). Every variant maps cleanly to a lightweight Unity URP/Sprite HLSL fullscreen shader (plus optional low-res R16F ping-pong RenderTexture for `M2`/`G2` water PDE).
Gaps: Project has no procedural background shader yet — all 12 variants are Python/NumPy prototypes; chosen Menu and Gameplay variants will be implemented as HLSL shaders under `client/Assets/Common/Rendering/` (or `Art/Menu/` & `Art/Game/Field/`) and assigned to the Menu and Game_Field backgrounds.

## Menu Variants (`M1`–`M6`)

| Variant | Idea | How it differs | Source |
|---------|------|----------------|--------|
| M1 | Arcane Vortex (Balatro-style pixel swirl) | Chunky 2x2 pixel-art iterative fluid swirl strictly quantized + Bayer-dithered to Apollo obsidian, sapphire, amethyst, and crimson with fine gold crest glints | `menu/M1_arcane_vortex.mp4` |
| M2 | Abyssal Water Ripples (2D Wave PDE) | Real 2D shallow-water wave equation (`d2h/dt2 = c2*laplacian(h)`) with serene periodic drops refracting a submerged obsidian diamond tile mosaic + pinpoint moonlight glints | `menu/M2_abyssal_water.mp4` |
| M3 | Iridescent Silk Aurora (Smooth gradient) | Velvety 1024x576 flowing iridescent silk curtains shifting between cobalt, turquoise, royal magenta, and warm brass over a deep obsidian base with darkened center UI cradle | `menu/M3_iridescent_aurora.mp4` |
| M4 | Suminagashi Ink & Molten Gold (Fluid marbling) | Multi-step divergence-free curl-noise marbling of dark Prussian-indigo water laced with varied-width liquid gold filigree threads (matches Altar of Unlocks aesthetic) | `menu/M4_suminagashi_gold.mp4` |
| M5 | Abyssal Voronoi Caustics (Underwater depths) | Double-layer animated Voronoi water caustics with chromatic intersection glints, diagonal underwater sunbeams, and rising bioluminescent bubbles | `menu/M5_caustic_depths.mp4` |
| M6 | Black Opal Liquid Prism (Thin-film physics) | Viscous rolling obsidian liquid surface lit by physical thin-film interference iridescence (dark jewel tones: sapphire, amethyst, teal, burnished gold) | `menu/M6_liquid_prism.mp4` |

## Gameplay Variants (`G1`–`G6`)

| Variant | Idea | How it differs | Source |
|---------|------|----------------|--------|
| G1 | Dual-Tide Clash (Pixel fluid duality) | Opposing Balatro-style pixel currents (crimson-plum left enemy territory vs jade-cobalt right player territory) colliding along a razor-thin shimmering gold frontline in the center channel | `gameplay/G1_dual_tide_clash.mp4` |
| G2 | Calm Water Table (2D Wave PDE + boards) | Real 2D wave-equation basin where the two minesweeper boards act as physical stone obstacles reflecting gentle ripples across the center channel and refracting submerged floor tiles | `gameplay/G2_water_table.mp4` |
| G3 | Iridescent Obsidian Drift (Calm smooth gradient) | Maximum-focus smooth 1024x576 flowing obsidian gradient with subtle wine-plum warmth on the enemy flank and teal-cobalt depth on the player flank | `gameplay/G3_obsidian_drift.mp4` |
| G4 | Naval Sonar & Caustics (Minesweeper theme) | Submarine underwater Voronoi caustics, faint bathymetric depth contours, slow radar sweep, and razor-thin expanding sonar wavefronts sparking tiny amber echoes | `gameplay/G4_sonar_caustics.mp4` |
| G5 | Volcanic Ember vs Frost-Sea (Dual marbling) | Divergence-free curl-advected Suminagashi marbling splitting the arena into dark volcanic obsidian + ember-gold veins (left) vs deep arctic sea + jade-cyan veins (right) | `gameplay/G5_ember_vs_sea.mp4` |
| G6 | Liquid Obsidian & Tactile Hex (Liquid metal) | Dark glossy rolling liquid-metal waves with subtle jewel thin-film sheen that reveal a submerged isometric diamond-hex grid strictly along lit wave crests | `gameplay/G6_liquid_mercury.mp4` |

## Recommendations

- **Menu**: `M4` (Suminagashi Ink & Molten Gold) or `M1` (Arcane Vortex) for 100% Apollo pixel-art cohesion with Altar of Unlocks; `M2` (Abyssal Water) if prioritizing tangible water physics; `M6` (Black Opal Liquid Prism) for the boldest modern iridescent liquid look.
- **Gameplay**: `G5` (Ember vs Frost-Sea) or `G4` (Naval Sonar & Caustics) for unmistakable theme + crisp readability; `G2` (Calm Water Table) for physical water reacting around the boards; `G3` (Iridescent Obsidian Drift) for pure minimal focus.

Choice:
