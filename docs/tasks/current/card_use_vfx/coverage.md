# Card use coverage

This is a source review and a visual acceptance checklist. It does not claim that every row has been recorded. Each row describes a successful play except for Dud. Read **P** as the player in `CardUse.PlayerId` and **O** as the other player. For a local play P is self, for a remote play P is the opponent. In both cases the source is the specific card in P's hand, face up only after confirmation for a remote play. Keep the existing face and icon through landing. Show one accent per confirmed play, including MirrorMatch.

The baseline column describes what the client did **before** this task. “Empty” means no result cue inside the card's own `Sync`. Other records may still change the HUD, deal cards or move them to the stash. “Early” means that the target or outcome was shown before the awaited die completed.

| CardType | Source | Target | Visible result to check | Baseline |
|---|---|---|---|---|
| `Trebuchet` | P | O open diamond | Close selected cells, refresh adjacent numbers. Mines at row edges stay concealed. | Area pulse and close |
| `Trebuchet_Max` | P | O open diamond | Close the reported area, refresh numbers, preserve hidden mines. | Area pulse and close |
| `Bloodhound` | P | P closed diamond | Detonate mines, open selected cells and show revised counts. | Area, explosions and opening |
| `Bloodhound_Max` | P | P closed diamond | Detonate and open the Max footprint, refresh counts. | Area, explosions and opening |
| `TrebuchetAimer` | P | P boost | Show a gain of Trebuchet boost on P. | Empty |
| `TrebuchetAimer_Max` | P | P boost | Show the granted boost on P. | Empty |
| `ErosionDozer` | P | P connected closed cells | Clear the nearest cells, explode mines and update numbers. | Area, explosions and opening |
| `ErosionDozer_Max` | P | P connected closed cells | Clear the reported set, explode mines and update numbers. | Area, explosions and opening |
| `Gravedigger` | P | P stash to hand | One recovered card enters the hand. | Empty, then deal |
| `ZipZap` | P | P unflagged mines | Lightning travels between mines in order, cells open and numbers change. | Linked strikes |
| `ZipZap_Max` | P | P unflagged mines | Follow the actual chain, open cleared cells and refresh counts. | Linked strikes |
| `OpponentBomb` | P | O closed cell | Open the target. On a mine, show explosion and HP loss. | Impact and opening, health record |
| `OpponentFlagErase` | P | O flagged cells in diamond | Remove affected flags and refresh numbers. | Area then unflag |
| `OpponentFlagErase_Max` | P | O flagged cells in diamond | Remove only the reported flags and refresh numbers. | Area then unflag |
| `OpponentFlagReshuffle` | P | O closed diamond | Distinguish old and new flag positions. | Area then unflag and flag |
| `OpponentFlagReshuffle_Max` | P | O closed diamond | Show departing and arriving flags at the reported positions. | Area then unflag and flag |
| `Smoke` | P | O diamond | A smoke cover appears and later expires. | Area and smoke |
| `Smoke_Max` | P | O diamond | Show temporary smoke on the affected cells. | Area and smoke |
| `Medic` | P | P health | Show HP restored up to the cap. | Configured heal text |
| `MinefieldScout` | P | P closed line | Open safe cells and flag mines along the selected axis. | Line and reveal |
| `MinefieldScout_Max` | P | P closed line | Open safe cells and flag mines over the reported length. | Line and reveal |
| `Siphon` | P | O to P mana capacity | Show a loss of maximum mana for O and gain for P. | Two signed mana labels |
| `ChainReaction` | P | O chain of mines | Follow successive seeds and spread to new cells. Close affected open cells, update numbers. | Simultaneous seeds, then close |
| `Overclock` | P | P moves | Show added moves this turn. | Signed moves |
| `FogOfWar` | P | O open diamond | Fog temporarily obscures open cells. | Area and fog |
| `FogOfWar_Max` | P | O open diamond | Fog temporarily obscures the affected open cells. | Area and fog |
| `Scavenger` | P | P deck to hand | Show each card actually drawn from the remaining deck. | Empty, then deals |
| `HandScramble` | P | O hand and deck | The hand leaves, then replacements arrive after the shuffle. | Empty, then stash flights and deals |
| `Lockdown` | P | O moves | Show the reduction on O for the modifier duration. | Signed moves |
| `Sonar` | P | P unflagged mines in diamond | Newly located mines get flags, numbers update. | Target and flags |
| `Purge` | P | P board effects | Show cleansing and remove existing cell effects by ID. | Empty, then effect removals |
| `Adrenaline` | P | P moves | Show the current turn's extra moves. | Signed moves |
| `ManaSurge` | P | P mana | Show temporary mana gained. | Signed mana |
| `BloodPact` | P | P health, mana and moves | Show HP spent, mana gained and extra moves separately. | Three staggered labels |
| `CoinToss` | P | P moves | After the flip, show moves gained on heads or lost on tails. | Coin and signed moves |
| `ManaFountain` | P | P mana | After the die, show the rolled mana gain. | Die and signed mana |
| `Focus` | P | P next card cost | A discount applies to the next play. | Empty |
| `Shield` | P | P protection | Gain one shield charge against opening a mine. | Empty |
| `PowerSurge` | P | P card costs | Show a discount across the hand for this turn. | Empty |
| `Embargo` | P | O card costs | Show the temporary cost increase on O. | Empty |
| `Recycler` | P | P hand, stash and deck | An available discard leaves, then actual replacements enter. | Empty, then flights and deals |
| `MysticDraw` | P | P deck and hand | After the flip draw on heads, return cards on tails. | Coin, configured count and hand records |
| `DoubleOrNothing` | P | P mana | After the flip show mana doubled or reduced to zero. | Coin and multiplier |
| `GamblersRuin` | P | P hand and mana | After the flip show draws and mana on heads or actual discards on tails. | Coin, configured amounts and records |
| `Excavator` | P | P closed cross | Open safe cells and flag mines along both axes. | Cross and reveal |
| `Excavator_Max` | P | P closed cross | Open and flag the reported cross. | Cross and reveal |
| `ThermalVision` | P | P closed diamond | Highlight mines temporarily without placing flags. | Area and mine highlights |
| `ThermalVision_Max` | P | P closed diamond | Highlight the reported mines temporarily without placing flags. | Area and mine highlights |
| `ChaosDiamond` | P | P closed diamond | After the die show the rolled area, reveal safe cells and flag mines. | Early area and action pulse |
| `ChaosScout` | P | P closed line | After the die show the rolled length, reveal safe cells and flag mines. | Early line |
| `MineCluster` | P | O open cross | Close the cross over new mines and refresh counts. | Area then close |
| `MineCluster_Max` | P | O open cross | Close the affected cells over new mines and refresh counts. | Area then close |
| `CarpetBomb` | P | O open line | Close cells along one axis over new mines, update counts. | Line then close |
| `CarpetBomb_Max` | P | O open line | Close the reported line over new mines, update counts. | Line then close |
| `FortuneBlast` | P | O open diamond | After the die close the rolled area over new mines, refresh numbers. | Early area |
| `ChaosFog` | P | O diamond | After the die show the rolled area of temporary smoke. | Early area |
| `Frost` | P | O diamond | Temporary ice marks frozen cells. | Area and frost |
| `Frost_Max` | P | O diamond | Ice marks the reported frozen cells until expiry. | Area and frost |
| `Blackout` | P | O diamond | Temporarily obscure the affected mine counts. | Area and blackout |
| `Blackout_Max` | P | O diamond | Obscure counts over the Max area for the configured duration. | Area and blackout |
| `FortuneCookie` | P | P scattered mines | After the die show that many temporary highlights without placing flags. | Early positions |
| `Salvage` | P | P deck to hand | Only the chosen card enters the hand. Keep other choices hidden. | Empty, then deal |
| `CardThief` | P | O hand to P hand | One card leaves O and a replacement of that type reaches P. | Empty, then stash flight and deal |
| `SabotageDeck` | P | O deck | The shuffled deck gains one Dud. Keep the draw order hidden. | Empty, then deck update |
| `Dud` | P attempts | None | Rejected use has no successful play or target cue. | Backend records a use before returning failure |
| `SoulLink` | P | P linked to O | P gains the link. A later unshielded mine hit on P can damage both. | Empty |
| `MirrorMatch` | P | Copied action's target | Play O's last effect from P once, without a second drop. | Nested dispatch |
| `DimensionRift` | P | Matching diamonds on P and O | Both areas swap cell states. Check openings, closures, flags and numbers on each. | Paired target pulses and updates |

## Evidence and edge cases

- [Enum](../../../../shared/Domain/CardType.cs) and [client registration](../../../../client/Assets/GamePlay/Cards/Entities/States/CardStatesExtensions.cs) define 52 base cards and 16 Max entries. Each Max shares its base action. Only Bloodhound and Blackout explicitly select Max config in the corresponding [backend actions](../../../../backend/Game/GamePlay/Cards). Use the reported cells and actual modifiers for the other variants.
- Compare each backend action with [client actions](../../../../client/Assets/GamePlay/Cards/Entities/Actions) under Buff, CrossBoard, Hand, Resource (backend Resources) and Scout. ZipZap lives under Scout on the server and ZipZap on the client. Gravedigger is spelled GraveDigger on the server. No balance or protocol changes are implied.
- [CardUseCommand](../../../../backend/Game/GamePlay/Commands/CardUseCommand.cs) appends cost and removal records after a successful action. Modifier records can precede CardUse. MoveSnapshot.Collect emits final HP, moves and mana last, with costs and gains combined. [Client handlers](../../../../client/Assets/GamePlay/Services/Sync) remove the played card at CardUse and ignore its later removal while on the table. Preserve that order. For actual draws and discards, follow card IDs in CardAdd and CardRemove. A configured count may exceed the available cards. Keep remote hands face down.
- TrebuchetAimer originally left TargetPlayer unset. It now reports the invoker. Dud no longer emits CardUse on rejection. SoulLink points to O but P receives the modifier. Neither TargetPlayer nor a guessed side reliably identifies the source. MirrorMatch wraps the copied payload and can put its side effects before the outer use. A menu preview can dispatch an action without a hand or confirmed drop.
