---
task: dynamic_backgrounds
updated: 2026-12-25 06:07
---

# Decisions taken without the user

## Session 2026-12-25 05:56
Start: e6cf8d73, uncommitted lobby UI edits on working tree (unrelated, untouched), Unity: none, cluster: yes (7303 returns 302)

### Needs attention
- Review the implemented Menu (`M4` + tab transitions + matchmaking search/match-found animations) and Gameplay (`G3`) backgrounds in Unity Play mode and commit when satisfied (commits/push postponed per `/auto` rules).

### Decisions
| # | Time | Question | Decision | Alternatives | Why | How to roll back |
|---|------|----------|----------|--------------|-----|------------------|
| 1 | 05:56 | Output directory for visual research | `docs/media/research/dynamic_backgrounds/` (`menu/`, `gameplay/`, `overlays/`) | `docs/tasks/current/` | Follows `visualize` skill Step 2 cleanly without touching `client/Assets/` | Delete `docs/media/research/dynamic_backgrounds/` |
| 2 | 05:56 | Output media format for animated dynamic backgrounds | Seamless looping 1024x576 (2x integer scale of native 512x288) 30fps H.264 MP4 videos (5.0s, 150 frames), plus still keyframes and contact sheets | GIF (256-color banded, heavy), PNG frame folders | Lightbox plays MP4 natively on a synced timeline with zero GIF banding for iridescent gradients and crisp 2x integer sharpness for pixel-art shaders | Re-encode frames as GIF |
| 3 | 05:56 | Context UI overlays on previews | Extracted exact 512x288 Menu Play UI (`B_stone_bastion.png` pixel-exact subtraction) and built authentic 512x288 Gameplay UI from real Aseprite sprites (`Game_Cells`, `Game_Cards`, `Game_UI_Portraits`, real card icons) | Naked backgrounds without UI | Readability, luminance contrast, and harmony with crimson/emerald boards and stone/gold UI must be verified in-place | Re-run scripts without overlay |
| 4 | 05:56 | Strict Apollo palette vs smooth gradients | Included both strict Bayer-dithered Apollo pixel shaders (8 variants) and smooth Apollo-anchored iridescent/liquid shaders (4 variants) | Only strict Apollo; only smooth HD | Directly answers the user's brief ("переливающиеся градиенты", "физика воды", "самые смелые идеи") while respecting Mines Leader's pixel-art identity | Pick preferred style in Lightbox |
| 5 | 06:01 | Iteration 2 Menu refinements after visual inspection | Upgraded `M1` to iterative Balatro domain-fold swirl; smoothed `M2` PDE drops and removed chunky flat yellow specular cutouts; added center UI dark cradle to `M3`; refined `M4` into multi-thickness filigree gold veins; removed muddy green ramp step in `M5`; fixed `M6` derivative scale and tuned thin-film colors to dark black-opal jewel sheen | Stop after Iteration 1 | Iteration 1 had harsh yellow patches on M2, overly dark M6, single orange stripe on M1, and muddy green dip in M5 | Git/file history or parameter tweak in `generate_menu.py` |
| 6 | 06:04 | Iteration 2 Gameplay refinements after visual inspection | Narrowed `G1` clash seam from thick orange blob to razor-thin gold tension filament; removed patchy white specular cutouts in `G2`; enriched `G3` silk saturation; replaced thick red/green donut in `G4` with razor-thin translucent cyan sonar wavefront + contour amber echoes; added secondary hairline veins in `G5`; calmed center HUD glare in `G6` | Keep Iteration 1 Gameplay renders | Iteration 1 had distracting center blobs in G1 and G4 and blotchy speculars in G2 | Parameter tweak in `generate_gameplay.py` |
| 7 | 06:07 | Lightbox presentation of 6 Menu + 6 Gameplay variants | Open one unified `lightbox-pick` with all 12 MP4 loops labelled `M1`–`M6` (Menu) and `G1`–`G6` (Gameplay) | Two sequential `lightbox-pick` calls | Lets the user inspect all 6 Menu + 6 Gameplay variants simultaneously on return (with checkboxes for multi-select) and complies with `lightbox.md` single-pick rule | Run separate `lightbox-pick` calls if preferred |
| 8 | 06:30 | Round 2 redesign from Lightbox user feedback | Created `docs/media/research/dynamic_backgrounds_v2/` with 12 brand-new calm, low-contrast, 100% strict Apollo pixel-art 6.0s loops (`verify_apollo` enforced on every variant, luminance capped to deep Apollo shadow tones, integer 2x nearest upscale, zero smooth gradients) | Tweaking v1 brightness only | User rejected v1 as too distracting and required strictly pixel-art non-distracting backgrounds | Keep v1 intact in `docs/media/research/dynamic_backgrounds/` |
| 9 | 06:37 | Implementation of chosen `M4` + `G3` and tab/matchmaking transitions | Built `MenuBackground.shader` (`Game/UI/MenuLivingDiamond`) and `GameplayBackground.shader` (`Game/UI/GameplayDuelLattice`) on native 288px-tall screen grid with bit-arithmetic Bayer 4x4 dithering; added `client/Assets/Menu/Background/` (`MenuTab`, `MenuBackgroundTheme`, `IMenuBackground`, `MenuBackground`) driving smooth per-tab Apollo color transitions (Play, Unlocks, Decks, Profile, Settings), matchmaking search ripple + palette shift, and match-found radial shockwave; assigned materials in `Menu.unity` and `Game_Field.unity` | Separate materials per tab; hard-cut tinting | Shared runtime material instance + screen-space pixel grid keeps waves 100% continuous with zero jump across tab switches and works in Linear color space & WebGL | Revert `MenuBackground.*`, `GameplayBackground.*`, `client/Assets/Menu/Background/`, and material assignments in `Menu.unity` & `Game_Field.unity` |

### Incidents
| Time | What crashed / hung | Signs | What was done | Result |
|------|---------------------|-------|---------------|--------|
| 06:05 | NaN warning in `M6` and `G6` thin-film power exponent | `RuntimeWarning: invalid value encountered in power` when `0.48 + 0.52*cos < 0` | Clamped cosine base with `np.maximum(0.0, ...)` and re-rendered both `M6` and `G6` cleanly | Zero warnings, verified clean renders |

### Postponed for the user
- Committing the implemented background shaders/service and scenes (`git commit` / `git push` forbidden under `/auto` without explicit request).
- Optional cleanup of research folders via `/media-cleanup`.

### Final Verification (06:44)
- `tools/scripts/run-tests.sh --skip-backend`: **ALL PASSED** (`format` PASS, `generator` PASS, `unity` EditMode PASS 973/0/47, `client` build PASS).
