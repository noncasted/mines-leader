# Gameplay Architecture: Mines Leader

Reference for game flow, board system, card system, snapshot sync, and bot AI.

## Quick Navigation

| Looking for... | Go to section |
|----------------|---------------|
| Game flow (who calls what) | Game Flow |
| Board, cells, mine/flag state | Board System |
| ICard interface, all card types | Card System |
| Client↔backend sync protocol | Snapshot Sync |
| Bot AI, card strategies | Bot System |
| Key file paths | Key Files |

---

## Project Layout

```
mines-leader/
├── client/          # Unity3D (framework DI container, UniTask, reactive/lifetime framework)
│   └── Assets/
│       ├── GamePlay/    # Boards, Cards, Players, Sync, UI, Loop
│       ├── Meta/        # Matchmaking, Auth, Deck management
│       ├── Menu/        # Main menu, deck editor
│       └── Common/      # Shared utilities, animations
├── backend/         # .NET Orleans (distributed actor model)
│   ├── Game/        # Core game logic (Orleans grains)
│   ├── Meta/        # Users, Matches, Matchmaking, Bots
│   ├── Infrastructure/  # Persistence, messaging, execution loop
│   └── Orchestration/   # HTTP gateways (GameGateway, MetaGateway), Console UI
└── shared/          # Protocol, domain models, configs (used by both sides)
    ├── Game/        # GameState, BoardState, CellState, MoveSnapshot
    ├── Domain/      # CardType, GameMatchType enums
    ├── Protocol/    # Network message definitions
    └── Configs/     # CardConfigOptions, GameModeOptions, BotConfigOptions
```

---

## Game Flow

```
GameFlow.Process()
    └─> GameRound.Process()              # loops turns until winner found
            └─> RoundActionService       # executes one player's turn
                    ├─> OpenCellCommand      # player opens cell
                    ├─> CardUseCommand       # player uses card
                    ├─> PlayerReadyCommand   # player signals end of turn
                    └─> MoveSnapshot         # records all board changes for sync
```

**GameFlow** (`backend/Game/GamePlay/Context/GameFlow.cs`):
- Orchestrates entire match: Setup → rounds loop → rematch check
- Holds references to both players' Board grains

**GameRound** (`backend/Game/GamePlay/Context/Rounds/`):
- `TimeLimitedRound` — round ends after time limit
- `LastManStandingRound` — elimination round
- `LastManStandingTurnBasedRound` — same LMS rules without a wall-clock timer (`GameMatchType.LastManStandingTurnBased = 31`). Client reuses `LastManStandingRound`. Used by agent play, not in the production menu.

**RoundActionService** (`backend/Game/GamePlay/Context/RoundActionService.cs`):
- Executes single player's turn actions
- Validates commands, applies to board, records in MoveSnapshot

---

## Board System

### Cell States

```
CellState:
  Free     — not yet revealed (default; contains mine or safe)
  Taken    — revealed safe cell (HasMine=false, MinesAround=0..8)
```

**Key cell fields** (`shared/Game/` + `backend/Game/GamePlay/Board/`):
- `HasMine` — whether the cell contains a mine
- `MinesAround` — count of adjacent mines (0–8)
- `IsFlagged` — player flagged this cell as suspected mine
- `Position` — (x, y) on the board grid

### Board Operations

| Operation | Class | Notes |
|-----------|-------|-------|
| Generate mines | `BoardGenerator` | Procedural placement, seeds per match |
| Scan neighbors | `BoardMinesScanner` | Fills `MinesAround` for all cells |
| Reveal cell | `BoardRevealer` | Flood-fill for safe zones |
| Flag cell | `RemoveFlagAction` / `CellFlagAction` | Toggle flag |
| Open cell | `OpenCellCommand` | Validates → reveals → checks win |

### BoardRevealer Flood-Fill (Corrected Algorithm)

When a safe cell (MinesAround=0) is opened, adjacent safe cells auto-reveal:

```
For each Taken neighbor of target cell:
    Check if that Taken neighbor has Free neighbors with MinesAround == 0
    If yes → add target to flood fill → recurse
```

**Critical:** Check is based on neighbors' MinesAround, NOT on HasMine of the cell itself.
Wrong approach: expanding from current cell checking if neighbors have mines.
Correct approach: reverse neighbor check — find Taken cells whose Free neighbors have 0 mines around.

---

## Card System

### ICard Interface

```csharp
public interface ICard {
    CardType Type { get; }
    UniTask<CardUseResult> Use(IGameContext context);
}

public class CardUseResult {
    public required EmptyResponse Result { get; init; }
    public required ICardActionData? ActionData { get; init; }
}
```

`ActionData` — data passed to client snapshot handlers to play visual effects.

### Card Design Documentation

Card ideas, statuses, and validation rules are in `docs/obsidian/game/cards/`:
- `implemented/` — cards currently in the game (26 cards)
- `queue/` — approved for implementation (30 cards)
- `ideas/` — in concept stage (12 cards)
- `fail/` — rejected cards (80+) with `fail_reasons.md` — **mandatory validation checklist for new card ideas**

When designing a new card, always validate against `fail/fail_reasons.md` first.

### CardType Enum (all values in `shared/Domain/`)

| Card | Effect |
|------|--------|
| `Bloodhound` | Clears mines and opens an area on the player's board |
| `ErosionDozer` | Clears mines and opens part of a connected covered area on the player's board |
| `ZipZap` | Defuses a chain of unflagged mines and opens the resulting area |
| `Trebuchet` | Closes open cells on the opponent's board and plants mines |
| `TrebuchetAimer` | Boosts next Trebuchet if opponent is ahead |
| `OpponentBomb` | Forces opponent to open cells in an area |
| `OpponentFlagErase` | Removes flags from opponent's board |
| `OpponentFlagReshuffle` | Reshuffles flag positions on opponent's board |
| `GraveDigger` | Draws cards from discard stash |
| `Smoke` | Conceals revealed cells on opponent's board |

Cards with a `_Max` entry in `CardType` share the base card's snapshot handler.

### Card Lifecycle (Backend)

```
CardUseCommand.Execute() on success
    ├─> Card action writes CardUse and its side effects in the order chosen by Use()
    ├─> Mana.Use and Moves.OnUsed update buffered resources
    ├─> Hand.Remove and RecordCardRemove
    └─> Stash.Add, RecordCardAdd(isStash: true) and RecordStashUpdate
MoveSnapshot.Collect()
    ├─> Ordered records including CardUse, modifier changes and hand changes
    └─> Final mana, health and moves records in first-touch order
```

`MoveSnapshot.AppendResource` retains one final value per player and resource. A gain and the cost of the same play
can therefore arrive as one update. Modifier records remain in the ordered stream and can precede CardUse. MirrorMatch
folds the copied action into its own CardUse via `TakeCardUseFrom`, leaving the other records in place.

`CardUseResult` carries only `EmptyResponse Result`. Cards that need an `ICardActionData` payload call `context.Snapshot.RecordCardUse(invoker.User.Id, context.CardId, new CardActionSnapshot.X(...))` **inside** `Use()`. Cards must validate before any mutation — if they return `Fail`, the snapshot must remain empty of side-effects.

**Reveal cards** (Bloodhound, ChaosDiamond, ChaosScout, ErosionDozer, Excavator, ZipZap, MinefieldScout, OpponentBomb) call `board.Revealer.Reveal(positions)` directly — the reveal is **not** recorded as `CellFree`/`MinesAround`, and the card does **not** call `snapshot.RecordMines(...)`. The opened cells travel to the client through two parallel fields on the concrete `CardActionSnapshot.X` (not on `ICardActionData`, which only has `TargetPlayer`): `OpenedCells` — cells that became Free (including former mine tiles the card cleared); `UpdatedFreeCells` — `OpenedCells` ∪ free neighbours whose `MinesAround` changed. Each `ICardActionSync` drives animations itself via `IBoardCellsAnimator` (`PlayTargetAnimation` / `PlayActionAnimation` / `OpenCells` / `FlagCell` / …). For cards without neighbour side-effects (OpponentBomb, MinefieldScout, Excavator, ChaosDiamond, ChaosScout) `UpdatedFreeCells = OpenedCells`. Only Bloodhound / ErosionDozer / ZipZap add `board.GetFreeNeighbours(...)` into `UpdatedFreeCells`. `SnapshotApplier.ApplyCardUseReveals` reads `UpdatedFreeCells` / `OpenedCells` by reflection on the concrete snapshot type.

### Card Lifecycle (Client)

```
CardAddSnapshotHandler    → CardFactory.Create(lifetime, isLocal, cardId, type) for hand additions
CardActionSnapshotHandler → Hand.Remove → Reveal (remote only) → Drop.Enter
    → CardDropMotion.Play → Dispatch → ICardActionSync.Sync → Table.Add → Dropped.Enter
CardsStashedSnapshotHandler → Table.Collect → Stash.Enter → Destroy
```

`CardActionSnapshotHandler` does **not** play cell animations. `ICardActionSync` owns the full sequence through injected `IBoardCellsAnimator` (`BoardCellsAnimator` in gameplay, `MenuBoardCellsAnimator` in menu preview).

Menu previews dispatch supported board actions directly. `MenuScopeExtensions` loads both `GamePlayPrefabs.Group`
and `GamePlayAssets.Group` because `ZipZapAnimation` reads `GamePlayAssets.ZipZapOptions`.
All previews share one board. `MenuCardPreviewPlayer` ends the previous playback before starting another
and binds `ResetPreview` to the playback lifetime so cancellation clears the board immediately.

#### Board selection and opening

Apply the same rules in matches and supported previews, including `_Max` variants and copied actions.

1. Mark direct targets once. Use `ShowTargets` for the standard primary selection
   (`GameCellsHighlightSelect`). Skip it when a dedicated effect already identifies each target,
   such as Bloodhound's claws, ZipZap's contacts, Trebuchet's sinking tiles or ChainReaction's impacts.
2. For a reveal, await `ShowCascade` on the playback lifetime. It plays the standard secondary outline
   (`GameCellsHighlightShow`) once per distinct position in `OpenedCells` outside `TargetCells`.
   `ShowReveal` combines the primary and secondary steps for cards using both standard animations.
3. After the outline finishes, use `OpenCells` for the standard tile rupture on newly opened cells.
   `EnsureFree()` animates the transition from covered to open. Reserve `animate: false` for direct
   targets with a custom opening effect. Never outline or break a neighbour whose count alone changed.
   Keep count updates from `UpdatedFreeCells` and check cancellation before applying results.

ZipZap hits the mines in `TargetCells` order every 350 ms, starting at 350 ms. A shared bolt strikes
the middle mine 200 ms after the last contact. At 600 ms after that contact, `ZipZapAnimation`
releases the pooled views. `CardZipZapAction.Snapshot` awaits the cascade outline and then applies
`UpdatedFreeCells` once through `OpenCells`. Cancelling either phase skips the update.

#### Per-card pixel-art VFX

Every playable card family (51/51 playable families; `Dud` is unplayable) has a dedicated Apollo 12-PPU atlas (`client/Assets/Art/Game/Vfx/*.png`), prefab (`client/Assets/GamePlay/Assets/Prefabs/Vfx/*.prefab`, catalogued in `GamePlayPrefabs`), and `[DisallowMultipleComponent]` view registered via `builder.Injectable<*View>()` in `CardActionSyncRegistrationExtensions`.

- **Board VFX** use the `Field` sorting layer (`order = 4`) and drive cell transitions via `IBoardCellsAnimator`.
- **HUD / player-side VFX** (buffs, resources, hand/deck, `Gravedigger`) use the `UI` sorting layer (`order = 5000`, between `DroppedOrder = 100` and `HandOrder = 10000`) and resolve anchors through `PlayerHudAnchor` (`Center`, `King`, `Buffs`) / `GravediggerPosition` so they work in both matches and Menu shared-board previews.
- Each `Snapshot.Sync` spawns view layers on a child lifetime (`var effect = lifetime.Child(); ... finally { effect.Terminate(); }`) and checks `if (lifetime.IsTerminated == true) return;` after awaiting `PlayCoinFlip`, `PlayDiceRoll`, or `MirrorMatch`'s pre-copy flash.

Client card classes:
- `LocalCard` — own cards, drag+drop interaction
- `RemoteCard` — opponent's cards, display only
- `CardLocalDrag` / `CardLocalDrop` — drag and play animation
- `CardZipZapAction`, `CardBloodhoundAction`, etc. — visual effect per card type

### Card icons

`CardsRegistry` maps `CardType` to `Sprites.CardsIcons`. Preserve the aliases `BloodPact → Devil`, `CoinToss → CoinFlip` and `ManaFountain → ManaFontain`.
After reimport, check `sprite.rect.size / sprite.pixelsPerUnit` against the 2.67 × 1.75 world-unit window in `Game_Card` (32×21 at 12 PPU or 64×42 at 24 PPU). Verify deck selection, hand and opponent reveal.

### Card ID System

Cards use `Guid Id` (not integer EntityId). `CardFactory.Create(lifetime, isLocal, cardId, type)`.

---

## Snapshot Sync

MoveSnapshot is the client-server sync protocol for board state changes.

### How It Works

```
Backend action (e.g. OpenCellCommand, Card.Use, round start/end)
    └─> MoveSnapshot.Record*(data)         # explicit, per-mutation write
            └─> (optional) SnapshotDiffGuard.Validate(pre, records, post)
            └─> snapshot serialized → sent to both clients
                    └─> client SnapshotHandler.Handle(snapshot)
                            └─> update Board / Card visuals
```

**Manual-only API.** `MoveSnapshot` has no implicit subscription to engine events —
every cell/mana/health/moves/modifier mutation must be paired with a matching
`snapshot.Record*` call. The record order is the client playback order — cards
use this to choreograph animations (flash → explosion → cell open → mana refill).

### Record API

| Method | What it records |
|--------|----------------|
| `RecordCellTaken(board, pos)` / `RecordCellFree(board, pos)` | Cell status change (resets flag/effects/mines) |
| `RecordFlag(board, pos, isFlagged)` | Flag toggle |
| `RecordMines(board, pos, count)` | `MinesAround` recalculation |
| `RecordExplosion(board, pos)` | Visual-only (no state change) |
| `RecordEffectAdded/Removed(board, pos, ...)` | Cell effect add/remove |
| `RecordManaUpdate(player)` / `RecordHealthUpdate` / `RecordMovesUpdate` | Resource change |
| `RecordModifierUpdate(player, overview)` | Modifier source add/update/remove (`DurationalModifierOverview`) — **required** when a modifier affects derived `Max` |
| `RecordCardAdd(playerId, cardId, type, isStash)` | Card lands in hand (default) or stash (`isStash: true`) |
| `RecordCardRemove / RecordCardUse(...)` | Card leaves hand / card-use notification with `ICardActionData` |
| `RecordCardsStashed(player)` | Send the played cards on the table to the stash |
| `RecordReveal(board, positions)` *(extension)* | **Non-card sites only** (OpenCellCommand, BotCellAction): reveal + `CellFree` + `MinesAround` records. Cards call `board.Revealer.Reveal` without recording. |

### SnapshotDiffGuard (dev/test)

`SnapshotDiffGuard` captures game state **before** each snapshot block, applies the
collected records to that snapshot via `SnapshotApplier`, and compares the result
against the **actual** post-mutation state. On divergence it throws
`SnapshotDiffException` with a per-field diff — "Player X Mana: expected 3/5, got 7/5" —
pointing directly at the card/command that forgot a `Record*` call.

- Toggle from the Console (Features page) via `ClusterFeaturesState.SnapshotDiffGuardEnabled`,
  exposed on `IClusterFlags.SnapshotDiffGuardEnabled`.
- Guard call sites: `GameCommand.Execute`, `BotCommandUtils.WithSnapshot`,
  round snapshot blocks (init / round-start / round-end).
- Enabled by default in the Orleans test cluster.

### Cheats and the agent oracle (dev only)

The cheat commands (`GameCheatContexts`, `backend/Game/GamePlay/Commands/Cheats`) derive from `CheatCommand<T>` and
run only when `ICheatsAccess.IsAllowed`: game flag `Cheats` (`IGameFlags.CheatsEnabled`, switched at runtime in the
Console) **and** a Development host of the game server (fixed at start). A refused cheat throws
`SessionRequestException(Forbidden)` - the client gets `ErrorResponse` Forbidden - and writes `[Cheat] Refused ...` to
the session log; nothing is executed. They are registered in every match (`AddCheatCommands`) so the refusal is explicit,
not an unknown command. The Coordinator turns the flag on at start in Development only.

The oracle of the agent observation (`HasMine` of closed cells, the opponent hand) needs the same `ICheatsAccess` and a
match against a bot (`AgentObservationPublisher`); a PvP observation never carries hidden state.

The client side of both is dev only: `AddGameAgent` (`client/Assets/GamePlay/Agent`) and `AddGameCheats`
(`client/Assets/GamePlay/Cheats`) register their services and compile their classes under
`UNITY_EDITOR || DEVELOPMENT_BUILD`; a release build has neither. The match state of the agent lives in scope services
(`GameAgent`, `AgentObservations`); the only static is one field per feature, `GameAgentAccess.Current` /
`GameCheatsAccess.Current`, set on the scope lifetime: MCP for Unity calls a tool through a `public static
HandleCommand(JObject)` found by reflection, and the cheats window is an `EditorWindow`, both outside every container
(why not the live container: `docs/tasks/plan/agent_bridges.md` § Result). A release client that got a
`SharedAgentObservation` would log `No command for ...`; the server sends it only in `LastManStandingTurnBased`, which
only `GameMock` starts.

### Snapshot Handlers (Client)

`SnapshotReceiver` plays most records through an animation queue: a record waits for the one before it (a card
animation), the player resources (mana, moves, health) included. The queue is woken by `Enqueue` (no per-frame poll) and
starts on the next player loop, after the whole received snapshot is dispatched. These records skip the queue:

- `BoardSnapshotRecord.Flag` — flag toggle, at once (the rest of the board snapshot is queued)
- `TimeLimitedRoundRecord` / `LastManStandingRoundRecord` of the same player — at once; a switch of the player waits for
  the queue so the pile is not reset mid-turn

A handler of a record applied at once must complete synchronously (a pending `UniTask` is an error). The end of the match
scope stops the queue: the records left in it are not applied, an animation canceled by it is not an error. Any other
failure - a handler throws (in the queue or at once), a record has no handler - ends the match with an error:
`[Snapshot] A record failed to apply` is logged through `ILog` (so it reaches the client telemetry as an exception of
`GamePlay.Services.SnapshotReceiver`), `IGameState.OnFailed()` completes the match as `MatchResultType.Failed` (no boards
reveal, `match.end` result `failed`), `GameFailureNotice` shows the attention plate of the pause with "Match error" and
one Menu button, then the loop goes to the menu. Snapshots after the failure are not applied.

| Handler | Triggers on |
|---------|------------|
| `BoardSnapshotHandler` | Cell state changes (revealed, flagged) |
| `CardAddSnapshotHandler` | New card added to hand |
| `CardActionSnapshotHandler` | Remove from hand, reveal remote card, drop, dispatch the action and add to table |
| `PlayerModifierSnapshotHandler` | Applies `DurationalModifierOverview` into `PlayerModifiers.Overviews` |

`CardRemoveSnapshotHandler` skips the later removal of a played card already on the table. An actual discard from
the hand has its own flight. The played card stays visible until `CardsStashed`, even after `CardAdd(isStash: true)`.

---

## Bot System

Architecture in `backend/Game/GamePlay/Bot/`. Config: `BotConfigOptions` (shared).

### Profile Architecture

Three difficulty profiles via `IBotProfileStrategy`:

| Profile | `ConstraintDepth` | Flag limit | Cell limit | Card limit | Behavior |
|---------|-------------------|------------|------------|------------|----------|
| **Easy** | 1 | 2 | 3 | 1 | Random card selection, random cell opening when no safe cells |
| **Medium** | 2 | 5 | 2 | 2 | Level-1 + Level-2 constraint-solving, utility-based cards |
| **Hard** | 2 | 50 | 1 | 2 | Full constraint-solving, probabilistic cell opening, optimal cards |

```csharp
public interface IBotProfileStrategy {
    BotProfile Profile { get; }          // Easy / Medium / Hard
    int ConstraintDepth { get; }         // 1 = single-cell, 2 = overlapping subsets
    Task ExecuteTurn(IReadOnlyLifetime lifetime);
}
```

**Phase-based turn** (Flags → Cards → Solve loop):
```csharp
var flagBudget = new FlagBudget(profileConfig.FlagsPerRound); // one budget for the whole turn

// Phase 1: Flags — constraint-solving (free, limited by FlagsPerRound)
await RunFlagPhase(flagBudget, ...);

// Phase 2: Cards — utility-based selection, no per-round cap: limited only by mana and Moves
await RunCardPhase(...);

// Phase 3: Solve loop — flags after cards, then open a proven-safe cell / chord (uses Moves)
// and re-run the flag solver after every open, until Moves run out or nothing is provable
await RunSolveLoop(flagBudget, ...);
```

Profile selection: `BotProfileStrategyProvider` resolves strategy from `IBotConfig.CurrentProfile`. Config holds `Dictionary<BotProfile, BotProfileConfig>` — each profile has its own `FlagsPerRound`, `Min/MaxRoundTime`, and `List<BotDeck> Decks`.

### BotRunner (Orchestrator)

```csharp
_round.CurrentPlayer.ViewNotNull(botLifetime, (roundLifetime, player) => {
    if (player.User.Id != user.Id) return;
    if (player.Moves.IsAvailable == false) return; // guard against init trigger
    var profile = _profileProvider.GetStrategy(_config.Value.CurrentProfile);
    Task.Run(() => profile.ExecuteTurn(roundLifetime));
});
```

### BotFlagAction

Constraint-solving with configurable depth:
- **Level 1**: Single Free cell — if `MinesAround == flaggedCount + unflaggedCount`, all unflagged neighbors are mines.
- **Level 2** (`ConstraintDepth >= 2`): Overlapping Free cells — subset reasoning. If neighbors of B are a subset of neighbors of A, derive mine/safe status of the difference set.

Logs decision reason for every flag placement.

### BotCellAction

Proven-safe opening via constraint-solving (no random fallback):
- **Level 1**: Free cell where `MinesAround == flaggedCount` → all unflagged neighbors are safe.
- **Level 2** (`ConstraintDepth >= 2`): Subset reasoning on overlapping Free cells to find additional safe cells.
- **Hard probabilistic fallback**: If no constraint-proven safe cells, opens the cell with lowest mine probability (computed from local constraints). Only Hard uses this; Easy/Medium stop if no safe cells.

Easy profile falls back to random opening if no safe cells found (simulates beginner mistakes).

### BotCardAction

Algorithm:
1. Filter hand cards by mana cost
2. Call `strategy.Evaluate()` → get base utility (0–10)
3. Add mana-efficiency bonus: `(1 - manaCost/6) * 1.5` — cheaper cards score higher
4. Try cards in descending utility order
5. If Execute() fails → try next candidate (not give up)

### IBotCardStrategy

```csharp
public interface IBotCardStrategy {
    IReadOnlyList<CardType> TargetCards { get; }   // includes _Max variants
    float Evaluate(CardType type);                  // 0-10 utility score
    bool Execute(Guid cardId, CardType cardType);
}
```

### BotDeck & CardPool

Each profile has a list of `BotDeck` (name + `List<CardType>`). `BotFactory` picks a random deck from the current profile and deals it to the bot. Empty deck list = all cards available.

```csharp
public class BotDeck {
    public string Name { get; set; }
    public List<CardType> Cards { get; set; }
}
```

`BotCardAction` filters hand cards against the bot's deck before evaluating utility.

Strategy utilities (gradient, not binary):
- **Bloodhound**: `3 + closedRatio * 7.5` — cheap (2 mana), good info, prioritized
- **ErosionDozer**: `2 + closedRatio * 8` — slightly lower than Bloodhound, more expensive
- **ZipZap**: `4 + closedRatio * 6.5` — destroys mines, always high if target exists. Returns 0 if no valid target (HasValidTarget check). Passes MINE position to card.
- **TrebuchetAimer**: 8 if Trebuchet in hand AND opponent ahead; 1 if boost active
- **Trebuchet**: 10 if boost active; 7 if opponent more open; 2 if ahead
- **OpponentBomb**: 7 if opponent opened >70%. 0 if opponent HP <= 1 (no finishing). Searches OPPONENT's board.
- **OpponentFlagErase**: 7 if >10 flags, 5 if >5, 3 otherwise
- **Smoke**: 6 if opponent openRatio > 60%, 4 if > 30%, 2 otherwise
- **Gravedigger**: `min(3 + stash*2 + handBonus, 9)` — scales with stash size

### IBotCommandUtils

Wraps board changes in MoveSnapshot for client sync:
```csharp
WithSnapshot(Action action)                     // simple operations
WithSnapshot(Action<MoveSnapshot> action)       // operations needing snapshot reference
bool UseCard(IPlayer bot, Guid cardId, ICardUsePayload payload)  // execute card via service provider
```

### BotBoardUtils

Stateless board analysis (injected into strategies via constructor):
- `FindRandomClosedCell()` — find unrevealed cell
- `FindClosestUnflaggedMine()` — nearest discovered mine
- `FindRandomFlaggedPosition(opponent?)` — flagged cell (own or opponent)
- `HasFlaggedCells(opponent?)` — check flag presence

### Console Config Editors

Blazor editors in `backend/Console/Game/Configs/`:
- **`BotConfigEditor.razor`** — Tabs Easy/Medium/Hard with numeric fields (FlagsPerRound, CellsOpenPerRound, Min/MaxRoundTime) + deck builder
- **`BotDeckBuilder.razor`** — List of decks per profile, Add/Delete/Edit
- **`BotDeckEditor.razor`** — Deck name + card grid (green border toggle for inclusion), validates count == DeckSize

### Session Logging

`ISessionLogger` logs all bot decisions to `backend/.telemetry/logs-games/{date}/{sessionId}.log`:
- Player labels: `Human`/`Bot` instead of GUIDs (via `RegisterPlayers`)
- Round separators: `-------- Round N Start/End PLAYER --------`
- Bot state at turn start: mana, moves, hand, health, **active profile**
- Card evaluation: all candidates with utility, skipped cards with reasons (no mana, zero utility, no strategy, **not in deck**)
- Flag/cell decisions: position + constraint-solve reason + **constraint depth**
- Mana changes at round end

---

## Matchmaking Flow

```
Client: SearchGame() or CreateGameWithBot()
    └─> MetaGateway/Matchmaking.cs
            ├─> Add to search queue with joinedAt timestamp
            ├─> Loop() checks wait time vs BotConfigOptions.MatchmakingApplyThreshold (default 20s)
            └─> If wait exceeded AND user connected → MatchFactory.CreateWithBot(userId, type)

MatchFactory.CreateWithBot():
    └─> Pick random bot from BotCollection (AddressableDictionary)
    └─> Fallback to Guid.Empty + warning if no bots available
```

---

## Testing Conventions

### BoardParser — visual board layout for all gameplay tests

ALL gameplay tests MUST use `BoardParser` for boards — never `TestBoardBuilder` directly.

```csharp
// 1. Create initial board from ASCII
var board = BoardParser.Parse("""
    . . . .
    . ? . .
    . . M .
    . . . .
""");

// 2. Perform action
card.Use(...);

// 3. Verify result via ASCII diff
BoardParser.AssertBoard(board, """
    . . . .
    . 1 . .
    . . X .
    . . . .
""");
```

**Why:** programmatic board construction hides what the board actually looks like. `BoardParser` gives a visual, readable representation matching the real game. Reference tests: `OpponentBombTests.cs`, `BloodhoundTests.cs`.

`TestBoardBuilder` is internal — used only inside `BoardParser`, never in test methods directly.

---

## Key Files

### Backend

| File | Purpose |
|------|---------|
| `backend/Game/GamePlay/Context/GameFlow.cs` | Match orchestrator |
| `backend/Game/GamePlay/Context/RoundActionService.cs` | Turn execution + `IRoundAction.Tick()` |
| `backend/Game/GamePlay/Context/Rounds/LastManStandingTurnBasedRound.cs` | LMS without timer (agent play) |
| `backend/Game/GamePlay/Players/Modifiers.cs` | Modifier sources (`IModifierSource`) |
| `backend/Game/GamePlay/Board/Board.cs` | Board state + events |
| `backend/Game/GamePlay/Board/BoardRevealer.cs` | Flood-fill reveal algorithm |
| `backend/Game/GamePlay/Cards/ICard.cs` | Card interface |
| `backend/Game/GamePlay/Commands/OpenCellCommand.cs` | Open cell command |
| `backend/Game/GamePlay/Commands/CardUseCommand.cs` | Card use command |
| `backend/Game/GamePlay/Context/MoveSnapshot.cs` | Sync protocol for board changes |
| `backend/Game/GamePlay/Bot/BotRunner.cs` | Bot orchestrator |
| `backend/Game/GamePlay/Bot/CardStrategies/BotCardStrategies.cs` | Strategy factory (CardType → IBotCardStrategy) |
| `backend/Meta/Bots/BotCollection.cs` | Bot user registry (Orleans grain) |
| `backend/Meta/Matches/MatchFactory.cs` | Creates matches, assigns bots |
| `backend/Orchestration/MetaGateway/Matchmaking/Matchmaking.cs` | Queue + timeout logic |

### Client

| File | Purpose |
|------|---------|
| `client/Assets/GamePlay/Loop/Context/GameContext.cs` | Client game session context |
| `client/Assets/GamePlay/Loop/Context/MatchEventLoop.cs` | Listens for match updates |
| `client/Assets/GamePlay/Boards/Root/Board.cs` | Client board representation |
| `client/Assets/GamePlay/Boards/Cells/CellView.cs` | Cell visual component |
| `client/Assets/GamePlay/Boards/Cells/Effects/CellEffectsState.cs` | Effects of a cell by effect id (`IBoardCell.Effects`, a `ViewableDictionary`); sync and animators write here, a status change clears it, the `CellEffects` view shows an effect for the lifetime of its entry |
| `client/Assets/GamePlay/Boards/Cells/CellAnimator.cs` | Cell reveal/flag animations |
| `client/Assets/GamePlay/Boards/Cells/IBoardCellsAnimator.cs` | Card-driven cell animations (`PlayTargetAnimation` / `PlayActionAnimation`) |
| `client/Assets/GamePlay/Cards/Services/CardFactory.cs` | Creates card visuals |
| `client/Assets/GamePlay/Cards/Entities/View/CardView.cs` | Card visual component |
| `client/Assets/GamePlay/Services/Sync/BoardSnapshotHandler.cs` | Syncs board state |
| `client/Assets/GamePlay/Services/Sync/CardAddSnapshotHandler.cs` | Creates cards from snapshot |
| `client/Assets/GamePlay/Services/Sync/CardActionSnapshotHandler.cs` | Applies card effects |
| `client/Assets/Meta/Matchmaking/Matchmaking.cs` | Client matchmaking service |

### Shared

| File | Purpose |
|------|---------|
| `shared/Domain/CardType.cs` | CardType enum (all card values + _Max) |
| `shared/Domain/GameMatchType.cs` | Match type enum |
| `shared/Configs/BotConfigOptions.cs` | Bot behavior thresholds |
| `shared/Protocol/` | Network message definitions |

## Local gameplay tutorial

Play → Tutorial sends `GameLoadData.Tutorial` through `MenuLoop` and `GameLoop` to `GamePlayLoader.LoadTutorial`.
`TutorialScopeExtensions` under `client/Assets/GamePlay/Tutorial/Services` creates a fresh local scope without
matchmaking. `TutorialRequests` routes moves to `TutorialScenario`. The normal hand and card effects show the
confirmed plays. Exit returns to the menu and discards the lesson state.

The selected panel design (D) shows progress, a gold title, a hint and a green instruction. `TutorialGuidance`
binds the outline and moving arrow to the current `TutorialFocus`. A focus change ends the step lifetime.
A retry keeps the same target. Click or tap the indicated object for each inspection (steps 1, 2, 3 and 5).
`TutorialScenario.Inspect` accepts only the current focus. Inspections spend no mana or turns and reveal no cells.

| Step | Player action | Result |
|------|---------------|--------|
| 1 | Tap anywhere on the board | Identify the play area while all squares stay covered. |
| 2 | Tap the Mana counter | Learn that cards cost mana. |
| 3 | Tap the Turns counter | Learn that opening a square or playing a card costs one turn. |
| 4 | Open the marked square | Reveal the starting area. |
| 5 | Tap the highlighted 1 | Read the number of nearby mines, including diagonals. |
| 6 | Right-click the mine or hold the same cell for 0.45 seconds | Flag the only covered neighbour of the 1. |
| 7 | Open a safe neighbour of a 1 touching the flag | Receive Bloodhound in the empty hand. |
| 8 | Drag Bloodhound from the hand to the marked square | Clear an area and receive ZipZap. |
| 9 | Drag ZipZap to its marked square | Clear a chain of nearby unflagged mines. |
| 10 | Open another safe square without a pointer | Finish the lesson and follow the arrow to Menu. |

The arrow follows the available card in hand, switches to its drop target while pressed and returns to the card
on cancellation. A cancelled drag preserves the card. Only a confirmed play advances the lesson.

EditMode coverage lives in `TutorialScenarioTests`, `TutorialInputTests` and
`GameLoopTelemetryTests.TutorialCanBeRepeatedBeforeStartingAMatch`.
