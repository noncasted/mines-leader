# Throw inputs

The ten card actions use the board side selected by `Self.Id == payload.TargetPlayer`. For the two cross-board attacks the target owns the opposing board. Coin Toss, Double or Nothing, Mana Fountain and the winning branch of Gambler’s Ruin pass the returned position as the floating text origin. Mystic Draw and hand changes from Gambler’s Ruin use the card add/remove handlers for hand effects.

Paths in the table are relative to `client/Assets/GamePlay/Cards/Entities/Actions/` and `backend/Game/GamePlay/Cards/`. Configuration lines refer to `backend/Orchestration/Services/Coordinator/config.cards.json`. Values agree with the defaults in `shared/Configs/Cards/CardConfigOptions.{Buff,Scout,Attack}.cs`. All ten cards have only normal variants in `CardConfigOptions.cs`. The server draws both endpoints inclusively in `backend/Game/GamePlay/Context/GameRandom.cs:23–26`.

| Client call | Server draw and snapshot | Payload input | Current values | Config line |
|---|---|---|---|---|
| Buff/CardCoinTossAction.cs | Buff/CoinToss.cs:30–36 | IsHeads | true, false | — |
| Hand/CardMysticDrawAction.cs | Hand/MysticDraw.cs:25–31 | IsHeads | true, false | — |
| Resource/CardDoubleOrNothingAction.cs | Resources/DoubleOrNothing.cs:23–39 | IsHeads | true, false | — |
| Resource/CardGamblersRuinAction.cs | Resources/GamblersRuin.cs:27–33 | IsHeads | true, false | — |
| Resource/CardManaFountainAction.cs | Resources/ManaFountain.cs:27–33 | RolledAmount | 1–5 | 292 |
| Scout/CardChaosDiamondAction.cs | Scout/ChaosDiamond.cs:28–69 | ActualSize | 2–5 | 398 |
| Scout/CardChaosScoutAction.cs | Scout/ChaosScout.cs:28–75 | ActualLength | 3–7 | 407 |
| CrossBoard/CardFortuneBlastAction.cs | CrossBoard/FortuneBlast.cs:31–56 | ActualSize | 1–4 | 448 |
| CrossBoard/CardChaosFogAction.cs | CrossBoard/ChaosFog.cs:37–59 | ActualSize | 1–4 | 457 |
| Scout/CardFortuneCookieAction.cs | Scout/FortuneCookie.cs:33–69 | RevealedMines.Count | 1–3, capped by available mines | 503 |

The three size fields and the length field preserve the rolled dimension even when a pattern clips at the board edge. Mana Fountain sends the original roll. Fortune Cookie rejects an empty board of eligible mines and caps its draw before recording the list. Its snapshot in `shared/Game/Snapshots/CardActionSnapshot.Scout.cs:102` has no raw draw field. The revealed count is the only confirmed result the client can show. A roll of three with one hidden mine produces a displayed one. Recovering the original roll would require changes beyond the visual task. Keep all ten call arguments unchanged.

## Menu previews

In `backend/Game/GamePlay/CardPreviews/`, `CardPreviewRandomScenarios.cs` and `CardPreviewRunner.cs:146–163` cover Chaos Diamond (5), Chaos Scout (7), Fortune Blast (4) and Chaos Fog (4). `PreviewGameRandom.cs:11` chooses the maximum. These scenarios do not exercise either coin side, the other die values or Fortune Cookie clipping.
