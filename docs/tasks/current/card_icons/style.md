# Card art pilot

[Preview at hand scale](pilot.png)

## Visual rules

- Draw a small full scene in Apollo, using up to 18 of the 46 colors in `docs/media/research/card_visual_chain_reaction/apollo.txt` per icon. Use the round 7 C Chain Reaction scene for lighting and shading. Keep background shapes quiet.
- Use one dominant silhouette, usually 18–26 pixels across on a 32 × 21 grid. Separate it from the background by a dark one-pixel edge or strong value change. Reserve the upper right 8 × 8 pixels for the cost badge. Put action details in the center or lower half. Scale these measurements proportionally for denser sources.
- Light the top left of solid objects and let sparks, lenses or spells supply local highlights. Prefer warm burnt orange for attacks, lime beams for scouting and cyan energy for mana.
- Keep the same subject and perspective across each pair. Give Max added hardware or extra visible action strokes and a gold highlight. The distinction must survive loss of color.
- Match the imported visible rectangle, alpha and source placement. Keep the existing pixel density and point sampling.

## Selected candidates

PixelLab MCP `create_image_pro`, 32 × 21, Apollo, with the original Chain Reaction style reference. Candidate indices start at zero. Each selected image is fully opaque like its predecessor.

| CardType | Job | Index | Colors | Read at hand scale |
|---|---|---:|---:|---|
| MineCluster | 51b6458e-42b5-4313-8422-00a729ef2a6a | 18 | 13 | Four satellites and a central mine make the cross clear on warm rock. |
| MinefieldScout | b000316b-0e1e-47ea-b684-dc125aa31383 | 11 | 10 | Binoculars and a straight green scanning beam show line scouting. |
| MinefieldScout_Max | 0a2893a2-4a68-4e48-bd72-1faff959ed0e | 53 | 15 | Gold housing and multiple projecting beams distinguish the upgraded tool. |
| ManaSurge | 1c6d1793-a30f-4715-a092-0d570bc97c1e | 30 | 14 | An open blue flask releases a burst of mana. A lightning-only trial looked too similar to ZipZap. |

The Max beams indicate an upgrade. The card still scans a single line. The current backend Scout implementation uses the normal size. This art task leaves balance and code unchanged.

## Comparison method

The preview is a cropped composite of the visible top of each card. It uses the front plate from `Game_Cards.aseprite` over the image, both field tiles from `Game_Field_Background_Tiles.aseprite`, and representative cost text. The 1920 × 1080 reference and orthographic size 12 in `Game_Field.unity` give 45 screen pixels per world unit. At idle scale 1 in `CardIdleOptions.asset`, the 2.667 × 1.75 image in `Game_Card.prefab` occupies roughly 120 × 79 screen pixels. The last column also compares native source pixels. The Unity check follows reimport.
