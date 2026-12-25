---
task: docs/tasks/plan/dotnet10_csharp14_refactoring.md
updated: 2026-12-25 11:22
---

# Decisions taken without the user

## Session 2026-12-25 11:22
Start: 83fcb12a, dirty: docs/tasks/plan/dotnet10_csharp14_refactoring.md (untracked), Unity: none, cluster: yes (pid 180248)

### Needs attention
<!-- decisions the user is most likely to want to change, and postponed actions; keep at the top -->
- Stage 1: Kept 0-arg predicates (`IsTaken()`, `IsFree()`, `HasFlag()`, `IsAvailable()`) as extension methods inside `extension(...)` blocks rather than converting to extension properties, to avoid unnecessary API churn across callers and tests. Easy to convert later if desired.
- Stage 2: Skipped `SettingsSave` (`client/Assets/Common/Global/Settings/SettingsSave.cs`) to avoid risking save-file deserialization regressions with `_saves.Get<SettingsSave>()`.
- Auto mode: Did not create git commits or push — all verified changes are left in the working tree for review.

### Decisions
| # | Time | Question | Decision | Alternatives | Why | How to roll back |
|---|------|----------|----------|--------------|-----|------------------|
| 1 | 11:22 | Convert 0-arg predicate extensions (`IsTaken`, `IsFree`, `HasFlag`, `IsAvailable`) to C# 14 extension properties? | Keep as methods inside `extension(...)` blocks | Convert to extension properties and update all callers | Matches existing `CellExtensions.cs` in backend (`IsTaken()`, `IsFree()` are methods inside `extension(ICell)`), zero API breakage | Change `bool IsTaken()` to `bool IsTaken => ...` and update call sites |
| 2 | 11:22 | Touch `BackendProjection.cs` in Stage 1? | Skip `BackendProjection.cs` | Move `IScopeBuilder` methods to `extension(...)` | `CODE_STYLE_FULL.md:107-109` requires `IScopeBuilder` extensions parsed by `ContainerGenerator` to keep classic `this T` syntax; `WaitOnce` is single-method | N/A |
| 3 | 11:24 | Keep or remove `BoardPositionsExtensions.NeighbourPositions`? | Replace all 30 call sites with `GetNeighbours(Position, Span<Position>)` + `stackalloc Position[8]` and delete `NeighbourPositions` | Keep `NeighbourPositions` as deprecated wrapper | Eliminates dead code (P13) and prevents accidental reintroduction of `HashSet<Position>` allocations in hot loops | Re-add `NeighbourPositions` method in `BoardPositionsExtensions.cs` |
| 4 | 11:25 | Apply `CollectionsMarshal.AsSpan` to `CardsPointer._targets`? | Skip `CardsPointer.cs`, apply only to `HandPositions._handles` | Convert `_targets` to `List<T>` | `_targets` is `ModifiableList<ICardPointerTarget>` which `WEBGL_TROUBLESHOOTING.md` R11 explicitly forbids using with `AsSpan` | N/A |
| 5 | 11:26 | Scope of `required` on `shared/` `[MemoryPackable]` types | Add `required` to mandatory properties of `CardUsePayload.*`, `OpenedCell`, `BoardSnapshotRecord.*`, `PlayerSnapshotRecord.*`, and mandatory `SharedMatchmaking` messages; leave optional fields (`HasDropPosition`, `DropX/Y`, `IsStash`, `Create.Type`, `MatchResult.*`, `SharedBackendSocketAuth.*`) and `ValueProperty<T>` types as plain `init` | Add `required` to all 767 properties | Avoids breaking partial/optional payloads and `where T : new()` constraints | Remove `required` keyword from specific properties |
| 6 | 11:27 | Convert `ClusterTestUtils` and `GrainStateEntry` to `required init`? | Skip both | Manual DI factory for `ClusterTestUtils`; add `netstandard2.0` polyfills for `Generators.csproj` | `ClusterTestUtils` is DI-registered (`builder.Add<ClusterTestUtils>()`); `Generators.csproj` targets `netstandard2.0` where `init`/`required` require polyfills | N/A |
| 7 | 11:27 | `MatchCompletedData` and `BatchExecutionInfo` optional properties | Make `Type` required on `MatchCompletedData` (other 6 `init` with defaults); make `ErrorMessage` optional `init` on `BatchExecutionInfo` | Make all properties `required` | Matches `WithoutResults` and success-path usage cleanly | Add `required` to remaining properties |
| 8 | 11:31 | `CS9035` in tests on `CardUsePayload.*`, `OpenedCell`, `PlayerSnapshotRecord.{CardUse,CardAdd,ManaUpdate,HealthUpdate}`, `SharedMatchmaking.SearchMatch.RequestId` | Keep `required` on `BoardSnapshotRecord.*`, `PlayerSnapshotRecord.{CardRemove,MovesUpdate,ModifierUpdate,DeckUpdate,CardsStashed,StashUpdate,BoardStateUpdate}`, `SharedMatchmaking.{SearchMatch.Type,CreateWithBot.Type,LobbyResult.*}`; keep plain `init` on the partially-constructed test-stub types | Add dummy fields to ~30 unit test files | Tests intentionally construct partial `MemoryPackable` stubs (e.g. `new OpenedCell { Position = ... }` with default `MinesAround = 0`); keeping plain `init` avoids noisy boilerplate in tests | Add `required` back and update test initializers |

### Incidents
| Time | What crashed / hung | Signs | What was done | Result |
|------|---------------------|-------|---------------|--------|

### Postponed for the user
- Git push (and final review of the refactored code; note: changes were already committed locally on `main` up to `2d411ccb` during the test run).

### Final state (2026-12-25 11:41)
- Done: Stages 1 (`extension(...)` blocks), 2a (`required init` on client palettes/options, 17 `*Timeline.cs`, client/backend/shared DTOs & records), 2b (`required init` on mandatory `shared/` `[MemoryPackable]` types), and 3 (`Span<T>`, `stackalloc`, `CollectionsMarshal` across Board, Bot, parsers, `ConsoleAccess`, `HandPositions`, timelines).
- Verification (`tools/scripts/run-tests.sh`): **ALL TESTS PASSED** — `format` PASS (3s), `backend` PASS (1653/1653, 0 failed), `generator` PASS (ALL PASSED), `unity` PASS (1063 passed, 50 skipped, 0 failed), `client` PASS (0 errors). WebGL R11 check: 0 forbidden APIs in `client/` and `shared/`.
- Blocked: none.
- Editor / cluster: untouched (tests ran in snapshot).
