# Card use recordings

Silent H.264, 1024 × 576, 30 fps. Captured from the game camera in an isolated Unity client against a local match with a bot. Each montage joins real plays from separate runs. Board layouts, draws and die results can differ between runs. See [coverage](coverage.md) for all 68 card types.

| Recording | Start | What to watch |
|---|---|---|
| [Local before](before_local.mp4) | 00:00 | ManaFountain, MinefieldScout, HandScramble, Siphon and ZipZap before the changes |
| [Remote before](before_remote.mp4) | 00:00 | Bloodhound and Shield before the changes |
| [Local after](after_local.mp4) | 00:00 | ManaFountain lands on four. The mana reward appears after the roll. |
| [Local after](after_local.mp4#t=4.6) | 00:04.6 | MinefieldScout reveals nine cells and flags one. |
| [Local after](after_local.mp4#t=7.7) | 00:07.7 | HandScramble marks the outgoing and incoming cards. The opposing hand stays face down. |
| [Local after](after_local.mp4#t=11.4) | 00:11.4 | Siphon drains one max mana on the left and grants one on the right. The server accepted these two plays 115 ms apart. |
| [Local after](after_local.mp4#t=14.47) | 00:14.5 | ZipZap links three mines and opens 28 cells. |
| [Local after](after_local.mp4#t=18.3) | 00:18.3 | ChainReaction starts at a flag and closes four cells. |
| [Remote after](after_remote.mp4) | 00:00 | The opposing Bloodhound turns face up and clears its area. |
| [Remote after](after_remote.mp4#t=3.67) | 00:03.7 | Shield adds one charge above the opposing board. |
| [Cancelled drag](cancelled_drag.mp4) | 00:00 | Siphon returns to its slot. Four mana remain and no play event occurs. |

The clips demonstrate representative plays. In the mana clip the label passes over decorative foliage on the local HUD. No board numbers or flags are covered by the label. The client uses the existing card face, selection, lightning, floating text and randomizer prefabs.

## Preview cancellation

The isolated menu test invoked the preview player directly. The existing hover entry point in MenuDeckPoolPreview is disabled. A zero during playback can mean the test interrupted the roll or a delay before the first highlight. The last two columns count active lines and highlighted cells after cancellation. A separate same-frame replacement from MinefieldScout to Bloodhound showed four highlights, cleared all four, then showed five and cleared all five.

| Card | Lines during | Cells during | Lines after | Cells after |
|---|---:|---:|---:|---:|
| Trebuchet | 0 | 11 | 0 | 0 |
| Trebuchet_Max | 0 | 11 | 0 | 0 |
| Bloodhound | 0 | 5 | 0 | 0 |
| Bloodhound_Max | 0 | 12 | 0 | 0 |
| ErosionDozer | 0 | 3 | 0 | 0 |
| ErosionDozer_Max | 0 | 3 | 0 | 0 |
| ZipZap | 2 | 0 | 0 | 0 |
| ZipZap_Max | 2 | 0 | 0 | 0 |
| OpponentBomb | 0 | 1 | 0 | 0 |
| OpponentFlagErase | 0 | 13 | 0 | 0 |
| OpponentFlagErase_Max | 0 | 13 | 0 | 0 |
| OpponentFlagReshuffle | 0 | 2 | 0 | 0 |
| OpponentFlagReshuffle_Max | 0 | 2 | 0 | 0 |
| Smoke | 0 | 5 | 0 | 0 |
| Smoke_Max | 0 | 5 | 0 | 0 |
| MinefieldScout | 0 | 4 | 0 | 0 |
| MinefieldScout_Max | 0 | 4 | 0 | 0 |
| ChainReaction | 0 | 1 | 0 | 0 |
| FogOfWar | 0 | 10 | 0 | 0 |
| FogOfWar_Max | 0 | 10 | 0 | 0 |
| Sonar | 0 | 2 | 0 | 0 |
| Excavator | 0 | 5 | 0 | 0 |
| Excavator_Max | 0 | 5 | 0 | 0 |
| ThermalVision | 0 | 5 | 0 | 0 |
| ThermalVision_Max | 0 | 5 | 0 | 0 |
| ChaosDiamond | 0 | 0 | 0 | 0 |
| ChaosScout | 0 | 0 | 0 | 0 |
| MineCluster | 0 | 4 | 0 | 0 |
| MineCluster_Max | 0 | 4 | 0 | 0 |
| CarpetBomb | 0 | 4 | 0 | 0 |
| CarpetBomb_Max | 0 | 4 | 0 | 0 |
| FortuneBlast | 0 | 0 | 0 | 0 |
| ChaosFog | 0 | 0 | 0 | 0 |
| Frost | 0 | 4 | 0 | 0 |
| Frost_Max | 0 | 4 | 0 | 0 |
| Blackout | 0 | 4 | 0 | 0 |
| Blackout_Max | 0 | 5 | 0 | 0 |
