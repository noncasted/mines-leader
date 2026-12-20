---
task: card_icons
updated: 2026-12-20
---
## Snapshot

| Step | Status | Evidence | Blocker |
|------|--------|----------|---------|
| 1 | completed | 68 types, 16 Max, 72 resolved catalogue entries, 4 preserved extras. Aseprite baseline verified. | — |
| 2 | completed | PixelLab pilot reviewed at 32×21 and hand scale on both fields. Max has brass lenses and multiple beams. | — |
| 3 | completed | All 68 active Aseprite sources replaced. Confirmed 16 full 64×64 cels retained, 50 at 32×21, one 64×42 and one 31×21. | — |
| 4 | completed | Verified 72 source and metadata hashes, 68 unique replacements and no overlap with baseline. | — |
| 5 | completed | Unity reimported 72 sprites, retained all identities and passed 204 prefab checks. ThermalVision fits. | — |
| 6 | completed | Documented aliases, current exporter limitations and sprite sizing. | — |
| 7 | completed | Verified 66 selected files against their Lightbox answers. Both original Bloodhounds restored by chat request. | — |
| 8 | completed | 72 identities, 204 bindings. Only Bloodhound and Bloodhound_Max unchanged in deck, hand and reveal. | — |
| 9 | completed | Final sheet and 72 inventory rows verified against 68 choices, including two restorations. | — |
| 10 | completed | Local Play Mode bot match loaded all 68 reviewed registry sprites via normal startup and rendered six hand cards. | — |
## Notes

- 2026-12-20 08:48 Step 5 in_progress. Baseline inspection started before editing art.

- 2026-12-20 08:50 Step 1 completed. 68 types, 16 Max, 72 resolved catalogue entries, 4 preserved extras. Aseprite baseline verified.

- 2026-12-20 08:52 Step 2 completed. PixelLab pilot reviewed at 32×21 and hand scale on both fields. Max has brass lenses and multiple beams.

- 2026-12-20 08:52 Step 3 in_progress. Unity measured ThermalVision at 9.33×8.50 world units. Normalize its canvas to 32×21 while retaining settings.

- 2026-12-20 08:52 Step 5 in_progress. Baseline verified on 3 prefabs, 204 bindings. ThermalVision overflows the frame.

- 2026-12-20 08:56 Step 3 in_progress. Reviewed first 19 staged renders. Single-scene art uses one Main layer. ThermalVision under test in isolated Unity.

- 2026-12-20 09:01 Step 3 completed. 68 distinct PixelLab jobs rendered in Aseprite. 19 previously multilayer sources flattened. ThermalVision derived sizes synchronized.

- 2026-12-20 09:01 Step 4 in_progress. Comparing final sources to baseline.

- 2026-12-20 09:01 Step 5 in_progress. Final isolated Unity reimport and prefab checks.

- 2026-12-20 09:02 Step 6 in_progress. Record verified importer and exporter pitfalls.

- 2026-12-20 09:02 Step 6 completed. Documented aliases, current exporter limitations and sprite sizing.

- 2026-12-20 09:02 Step 3 in_progress. Unity found 16 changed cel rectangles. Restore full transparent cel padding without changing displayed pixels.

- 2026-12-20 09:02 Step 4 in_progress. First comparison passed. Refresh final hashes after cel layout fix.

- 2026-12-20 09:03 Step 3 completed. All 68 active Aseprite sources replaced. Confirmed 16 full 64×64 cels retained, 50 at 32×21, one 64×42 and one 31×21.

- 2026-12-20 09:04 Step 4 completed. Verified 72 source and metadata hashes, 68 unique replacements and no overlap with baseline.

- 2026-12-20 09:04 Step 5 completed. Unity reimported 72 sprites, retained all identities and passed 204 prefab checks. ThermalVision fits.

- 2026-12-20 09:45 Step 7 in_progress. Trebuchet A, Trebuchet_Max D, both Bloodhound originals. Initial reports describe the first pass.

- 2026-12-20 09:47 Step 7 in_progress. Applied choices 1–6, including both original Bloodhound sprites. User requests medieval themes. Rework ErosionDozer.

- 2026-12-20 10:08 Step 7 in_progress. 20/68 confirmed and applied. Medieval visual direction. Next is the upgraded falcon.

- 2026-12-20 10:13 Step 7 in_progress. 45/68 confirmed and applied, through Excavator. ChainReaction has a logical 32×21 grid at its original 24 PPU.

- 2026-12-20 10:14 Step 8 in_progress. Prepare isolated Unity harness, final pass follows review.

- 2026-12-20 10:23 Step 7 in_progress. 65/68 confirmed and applied. Awaiting SoulLink, MirrorMatch and DimensionRift.

- 2026-12-20 10:23 Step 9 in_progress. Prepare selected source checks and final sheet.

- 2026-12-20 10:28 Step 7 completed. Verified 66 selected files against their Lightbox answers. Both original Bloodhounds restored by chat request.

- 2026-12-20 10:28 Step 9 completed. Final sheet and 72 inventory rows verified against 68 choices, including two restorations.

- 2026-12-20 10:30 Step 8 completed. 72 identities, 204 bindings. Only Bloodhound and Bloodhound_Max unchanged in deck, hand and reveal.

- 2026-12-20 10:30 Step 10 in_progress. Verify actual client loading before the requested all-changes commit.

- 2026-12-20 10:34 Step 10 completed. Local Play Mode bot match loaded all 68 reviewed registry sprites via normal startup and rendered six hand cards.
