## Задача: Рефакторинг кодовой базы под .NET 10 и C# 14

### Цель
Провести поэтапную модернизацию всех трёх кодовых баз игры (`shared/`, `backend/`, `client/Assets/` — ~1 442 `.cs`-файла) на возможности .NET 10 и C# 14, доступные после обновления фреймворка (`v0.27.0`) и перехода Unity на `7000.0.0b1` (CoreCLR / .NET 10 / C# 14):
1. **C# 14 `extension(...)` блоки** — перевести все мультиметодные группы расширений на единый синтаксис `extension(T receiver)` (и рассмотреть перевод 0-аргументных предикатов в extension-свойства, где это уместно).
2. **`required` + `init` вместо бойлерплейт-конструкторов** — убрать громоздкие позиционные конструкторы у DTO, структур таймлайнов, тем/палитр, опций и записей (records), где инициализатор объекта читаемее и защищает от перепутывания параметров, а также проставить `required` на обязательных `[MemoryPackable]`-полях в `shared/`.
3. **Оптимизации на `Span<T>` / `ReadOnlySpan<T>` / `stackalloc` / `CollectionsMarshal`** — убрать аллокации в горячих путях (обход соседей на поле, сканер мин, ИИ бота, парсеры строк/раскладок/URL, проверка токена консоли, двойные lookup'ы в словарях).

Вне скоупа: сабмодуль `tools/framework/` (правится отдельно в репозитории фреймворка), сгенерированные файлы (`*.g.cs`, `Generated/`) и сторонние плагины (`client/Assets/Plugins/`).

---

### Контекст и жёсткие ограничения проекта

Перед выполнением любого этапа учитывать правила и ограничения из документации фреймворка:

1. **`extension(...)` блоки (`tools/framework/.claude/docs/CODE_STYLE_FULL.md:107-109`):**
   - Используются для **мультиметодных групп** (>= 2 метода) на одном типе-получателе.
   - **Не трогать:** однометодные extension-классы (52 файла) и любые расширения на `IScopeBuilder`, `IBuilder`, `IEntityBuilder` (22 файла) — их парсит `ContainerGenerator`, для них обязателен классический синтаксис `this T`.
   - 12 файлов в `backend/` уже переведены на `extension(...)` (образец стиля: `backend/Game/GamePlay/Board/Extensions/CellExtensions.cs`).

2. **`required` + `init` (`tools/framework/.claude/docs/CODE_STYLE_FULL.md:75-99`):**
   - Оба рантайма (`Unity 7000.0.0b1+` и `net10.0`) поддерживают `init` и `required` нативно без полифиллов.
   - **Не трогать:**
     - конструкторы DI-сервисов (`IScopeSetup`, `ISceneService`, Orleans Grains, контроллеры, команды, хендлеры);
     - `[Serializable]`-типы для `UnityEngine.JsonUtility` (он не видит свойства и `init`, только поля);
     - типы под ограничением `where T : new()` (в частности `ValueProperty<T>`: `BoardState`, `PlayerDeckState`, `PlayerHandState`, `PlayerModifiersState`, `PlayerStashState`) — `required` нарушает `where T : new()` (CS9040);
     - компактные 2-параметровые value-типы (`Position(int x, int y)`, `BoardOpening`, `CardActionResult`, `CardDropResult`, `CardDropSlot`, `Arm`, `GuestCredentials`, `LineShape`) — позиционный конструктор или фабричные методы (`Success`/`Failed`) для них короче и удобнее.
   - Для хранимых состояний Orleans (`State<T>`) свойства `{ get; init; }` не требуют `[JsonProperty]` (в отличие от `{ get; private set; }`), но добавлять `required` на Orleans-стейты нельзя, если `State<T>` конструирует их через `new T()`.

3. **WebGL IL2CPP ловушки (`tools/framework/.claude/docs/WEBGL_TROUBLESHOOTING.md` R11):**
   - В `client/` и `shared/` **запрещены**:
     - `FrozenDictionary` / `FrozenSet` (`+33.25 KiB` gzip, в 7x медленнее построение);
     - `Dictionary.GetAlternateLookup<ReadOnlySpan<char>>` (в 14.4x медленнее на WebGL);
     - `ReadOnlySpan<char>.Split(...)` (в 2.05x медленнее на WebGL из-за скалярного фолбэка без SIMD — вместо него использовать ручной цикл `IndexOf` + `Slice`).
   - В `client/` и `shared/` **рекомендуются**:
     - `CollectionsMarshal.AsSpan(list)` (`-58.3%` времени, но **никогда** на списках, которые могут мутироваться во время обхода колбэками: `ModifiableList`, `EventSource`, `Lifetime.Terminate`, `Updater`);
     - `CollectionsMarshal.GetValueRefOrAddDefault` (`-43.5%` времени);
     - `stackalloc` + `Span<T>` / `ReadOnlySpan<T>` для малых буферов фиксированного размера.
   - На `backend/` (CoreCLR) ограничений WebGL нет — там безопасны `ReadOnlySpan<char>.Split`, `FrozenDictionary` и `GetAlternateLookup`.

---

### Этап 1. Перевод расширений на C# 14 `extension(...)` блоки

Всего по кодовой базе: 12 файлов уже используют `extension(...)`, 22 файла относятся к `ContainerGenerator` (не трогаем), 52 файла содержат по 1 методу на получателя (не трогаем). К переводу — **14 файлов**.

#### 1.1. Backend (5 файлов)
1. `backend/Game/GamePlay/Board/Extensions/BoardPositionsExtensions.cs`
   - В файле уже есть блок `extension(IBoard board)` (`:19-103`), но метод `GetClosedShape(this IBoard board, Position start)` (`:203`) остался снаружи в классическом синтаксисе — перенести внутрь `extension(IBoard board)`. (`CleanupAround(this IReadOnlyList<ICell>)` одиночный — оставить как есть.)
2. `backend/Game/GamePlay/Commands/GameCommandsExtensions.cs`
   - `extension(IServiceCollection services)` для `AddGameCommands`, `AddCheatCommands` (2 метода).
3. `backend/Tools/Benchmarks/TestsExtensions.cs`
   - `extension(BenchmarkNodeHandle handle)` для 2 перегрузок `RunConcurrentIterations`.
4. `backend/Tools/Tests/Fixtures/SideEffectTestPipeline.cs` (`DrainResultExtensions`)
   - `extension(DrainResult result)` для `AssertDrainedSuccessfully`, `AssertDrainedWithWork`, `AssertAllSucceeded` (3 метода).
5. `backend/Tools/Tests/Game/PlayerCardTests.cs` (`CardTestExtensions`)
   - `extension<TPayload>(ICard<TPayload> card)` для 2 перегрузок `Use` и `UseCapture` (3 метода). (`GetLastCardAction(this MoveSnapshot)` одиночный — оставить или вынести в отдельный блок.)

#### 1.2. Client (9 файлов)
6. `client/Assets/Meta/Connection/BackendEndpoints.cs`
   - Самая крупная группа в проекте: `extension(IMetaBackend backend)` на **13 методов** (`SearchGame`, `CancelSearch`, `CreateGame`, `CreateGameWithBot`, `SearchLobby`, `CreatePrivateLobby`, `CancelPrivateLobby`, `JoinPrivateLobby`, `GetMatchHistory`, `GetMatchDetails`, `GetAchievementRewardOptions`, `ClaimAchievementReward`, `ExecuteCommand`).
7. `client/Assets/GamePlay/Boards/Root/IBoard.cs` (`BoardExtensions`)
   - `extension(IBoard board)` для **5 методов**: `IsInside`, `WorldToBoardPosition`, `TryGetCellAt`, `GetSyncedCell`, `GetClosedShape`.
8. `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardBoardPlayback.cs`
   - `extension(IBoardCellsAnimator animator)` для **4 методов**: `ShowTargets`, `ShowReveal`, `ShowCascade`, `ExplodeMines`.
9. `client/Assets/GamePlay/Cards/Entities/Actions/Common/PatternShapes.cs`
   - `extension(IPattenShape shape)` для **4 методов**: `SelectTaken`, `SelectFree`, `All`, `Select`.
10. `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs` (`BoardCellExtensions`)
    - `extension(IBoardCell cell)` для **3 методов**: `IsTaken`, `IsFree`, `HasFlag`.
11. `client/Assets/GamePlay/Players/Entity/Moves/PlayerMoves.cs` (`PlayerTurnsExtensions`)
    - `extension(IPlayerTurns turns)` для **2 методов**: `IsAvailable`, `CanSpend`.
12. `client/Assets/GamePlay/Loop/GamePlayScopeExtensions.cs`
    - `extension(IServiceScopeLoader loader)` для **2 методов**: `LoadPvp`, `LoadPvPMock`. (Важно: `internal static void RequestGamePlayContent(this IScopeBuilder ...)` оставить в классическом синтаксисе для `ContainerGenerator`!)
13. `client/Assets/Menu/Common/MenuScopeExtensions.cs`
    - `extension(IServiceScopeLoader loader)` для **2 методов**: `LoadMenu`, `LoadMenuMock`.
14. `client/Assets/Meta/Connection/BackendProjection.cs` (`BackendProjectionExtensions`)
    - Проверить: `RegisterBackendProjection` и `RegisterBackendResponse` принимают `IScopeBuilder` — **оставить в классическом синтаксисе** (парсится `ContainerGenerator`), `WaitOnce` одиночный. Исключить из перевода, если `ContainerGenerator` их сканирует.

#### 1.3. Опционально: Extension-свойства (решение перед реализацией)
C# 14 позволяет объявлять extension-свойства внутри `extension(...)`. Кандидаты (требуют правки всех мест вызова `x.IsTaken()` -> `x.IsTaken`, поэтому выносить в отдельный коммит, только если согласовано):
- `backend/Game/GamePlay/Board/Extensions/CellExtensions.cs`: `ICell.IsTaken`, `ICell.IsFree`.
- `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs`: `IBoardCell.IsTaken`, `IBoardCell.IsFree`, `IBoardCell.HasFlag`.
- `client/Assets/GamePlay/Players/Entity/Moves/PlayerMoves.cs`: `IPlayerTurns.IsAvailable`.

---

### Этап 2. Замена бойлерплейт-конструкторов на `required` + `init`

Приоритет отдан типам с >= 3–4 параметрами (особенно с однотипными параметрами подряд: `Color`, `Sprite`, `bool`, `int`, `string`), где позиционный конструктор затрудняет чтение и провоцирует ошибки порядка аргументов.

#### 2.1. Client — Палитры, опции и темы с однотипными параметрами (максимальный выигрыш читаемости)
1. `client/Assets/Menu/Background/MenuBackgroundTheme.cs` — `readonly struct MenuBackgroundTheme` (**11 параметров**: 10 `Color` + `float`). Сейчас вызовы вида `new(Ink0, Ink1, Blue0, Ink2, ...)` нечитаемы без подсказок IDE. Перевести поля в `public required Color BaseInk0 { get; init; }` и удалить 25-строчный конструктор.
2. `client/Assets/GamePlay/Players/UI/Resource/PlayerResourceOptions.cs` — `PlayerResourceOptions` (**8 параметров**, все `Sprite`).
3. `client/Assets/Menu/Unlocks/UnlockOptionPalette.cs` — `readonly struct UnlockOptionPalette` (**5 параметров**: `string` + 4 `Color`).
4. `client/Assets/Common/Global/Background/BackgroundPulse.cs` — `readonly struct BackgroundPulse` (**4 параметра**: `Vector2`, `Color`, `float`, `float`).
5. `client/Assets/Menu/Unlocks/UnlockSeriesVisuals.cs` — `readonly struct UnlockSeriesVisuals` (**3 параметра**: `int`, 2 `Color`).
6. `client/Assets/GamePlay/Players/UI/Resource/PlayerResourceRow.cs:137` — `readonly struct Elements` (**4 параметра**).

#### 2.2. Client — Структуры таймлайнов анимаций карт (17 файлов, единый паттерн)
Все `*Timeline.cs` объявляют вложенные `readonly struct` с 3–8 параметрами (включая по 2–3 `bool` и `int` подряд) и бойлерплейт-конструктором на 20–30 строк:
- **8 параметров:** `client/Assets/GamePlay/Cards/Entities/Actions/Scout/ExcavatorTimeline.cs` (`Target`)
- **7 параметров:** `client/Assets/GamePlay/Cards/Entities/Actions/Scout/ChaosDiamondTimeline.cs` (`Target`)
- **6 параметров:**
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/BlackoutTimeline.cs` (`SwarmCell`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/Scout/ChaosScoutTimeline.cs` (`Target`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/Scout/MinefieldScoutTimeline.cs` (`Target`)
- **5 параметров:** `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/FrostTimeline.cs` (`IceCell`)
- **4 параметра:**
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/ChaosFogTimeline.cs` (`BreachCell`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/FogOfWarTimeline.cs` (`MistCell`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/FortuneBlastTimeline.cs` (`CoinDrop`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/MineClusterTimeline.cs` (`Target`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/OpponentFlagEraseTimeline.cs` (`BurnTarget`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/SmokeTimeline.cs` (`VentCell`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/Scout/FortuneCookieTimeline.cs` (`PillarMine`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/Scout/SonarTimeline.cs` (`Mine`)
- **3 параметра:**
  - `client/Assets/GamePlay/Cards/Entities/Actions/Buff/PurgeTimeline.cs` (`CleansedCell`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/CarpetBombTimeline.cs` (`Target`)
  - `client/Assets/GamePlay/Cards/Entities/Actions/Scout/ThermalVisionTimeline.cs` (`Mine`)

Удаление конструкторов и переход на `required init` уберёт ~350 строк повторяющегося кода и сделает создание каждой цели таймлайна самодокументируемым.

#### 2.3. Client — DTO, определения реестров, данные матча и профиля (13 файлов)
1. `client/Assets/GamePlay/Agent/CellInspect.cs` — `CellInspect` (**8 параметров**).
2. `client/Assets/Meta/User/Profile/ProfileMatchDetails.cs` — `ProfileMatchDetails` (**8 параметров**).
3. `client/Assets/GamePlay/Loop/Context/MatchCompletedData.cs` — `MatchCompletedData` (**7 параметров**, часть с дефолтами -> `required init` для обязательных + `init` для опциональных).
4. `client/Assets/Meta/User/Profile/ProfileMatchEntry.cs` — `ProfileMatchEntry` (**6 параметров**).
5. `client/Assets/Meta/Registries/Cards/CardDefinition.cs` — `CardDefinition` (**5 параметров**).
6. `client/Assets/Meta/Registries/GameModes/GameModeDefinition.cs` — `GameModeDefinition` (**4 параметра**).
7. `client/Assets/Meta/Registries/Modifiers/ModifierDefinition.cs` — `ModifierDefinition` (**4 параметра**).
8. `client/Assets/GamePlay/Players/Entity/Root/GamePlayerInfo.cs` — `GamePlayerInfo` (**3 параметра**).
9. `client/Assets/Meta/Lobbies/ActivePrivateLobby.cs` — `ActivePrivateLobby` (**3 параметра**).
10. `client/Assets/Meta/Matchmaking/SessionData.cs` — `SessionData` (**3 параметра**).
11. `client/Assets/Meta/User/Achievements/AchievementTier.cs:86` — `AchievementRow` (**3 параметра**).
12. `client/Assets/GamePlay/Boards/Cells/BoardCellExplosion.cs` — `BoardCellExplosion` (**3 параметра**).
13. `client/Assets/GamePlay/Cheats/CheatCardInfo.cs` — `CheatCardInfo` (**3 параметра**).
*(Примечание: `client/Assets/Common/Global/Settings/SettingsSave.cs` (5 параметров) — проверить совместимость с системой сохранений `_saves.Get<SettingsSave>()` перед изменением; `GamePlayer` (9 параметров) — это DI-контейнер сущности, оставить конструктор.)*

#### 2.4. Backend — DTO, записи (records) и внутренние модели (8 файлов)
1. `backend/Meta/Matches/MatchSetup.cs` — позиционный `record MatchSetup` (**6 параметров**, 3 словаря/списка с `Guid`) -> `public sealed record MatchSetup` с `public required ... { get; init; }` и `public bool IsRanked { get; init; } = true;`.
2. `backend/Tools/Generators/StatesLookupGenerator.cs:262` — `GrainStateEntry` (**6 параметров**, 5 `string` подряд!).
3. `backend/Orchestration/MetaGateway/Lobbies/PrivateLobbyEntry.cs` — `PrivateLobbyEntry` (**4 параметра**).
4. `backend/Orchestration/MetaGateway/Matchmaking/SearchQueueEntry.cs` — `SearchQueueEntry` (**3 параметра**).
5. `backend/Meta/Matches/Players/MatchPlayerMoment.cs` — позиционный `record MatchPlayerMoment` (**4 параметра**).
6. `backend/Tools/Tests/Fixtures/SideEffectTestPipeline.cs` — позиционный `record BatchExecutionInfo` (**4 параметра**).
7. `backend/Tools/Benchmarks/Common/ClusterTestUtils.cs` — 6 `public readonly` полей -> `required init` свойства (убирает длинный конструктор и позиционную сборку в тестах/бенчмарках).
8. `backend/Game/GamePlay/Bot/Actions/BotOpenPlan.cs` — позиционный `record BotOpenPlan` (3 параметра — опционально, проверить читаемость вызовов).
*(Примечание: `GameCommandUtils`, `LastManStandingTurnBasedRound`, `Player` — это DI/композиция сервисов, конструкторы сохраняем.)*

#### 2.5. Shared — Аудит `required` на `[MemoryPackable]` типах (292 типа)
После коммита `d269f35e` все 292 `[MemoryPackable]`-типа в `shared/` переведены с `{ get; set; }` на `{ get; init; }` (767 свойств), но модификатор `required` проставлен только на 8 свойствах.
- Пройти по группам типов и проставить `required` на гарантированно обязательных свойствах (в соответствии с `CODE_STYLE_FULL.md:85-87`):
  - `shared/Game/Cards/CardUsePayload.*.cs` (всегда обязательны `Type` и `Position` для `IBoardCardUsePayload`);
  - `shared/Game/Snapshots/BoardSnapshotRecord.cs`, `PlayerSnapshotRecord.cs`, `CardActionSnapshot.*.cs`, `GameFlowRecords.cs`, `OpenedCell.cs`;
  - `shared/Backend/SharedBackendUser.cs`, `SharedMatchmaking.cs`, `SharedBackendSocketAuth.cs`;
  - `shared/Game/Agent/AgentCardCatalog.cs:18` (`AgentCardInfo`: 3 параметра -> `required init`);
  - **Исключить:** `BoardState`, `PlayerDeckState`, `PlayerHandState`, `PlayerModifiersState`, `PlayerStashState` (ограничение `ValueProperty<T> where T : new()`), а также опциональные/дефолтные поля конфигов в `shared/Configs/`.
- Важно: проверить на этапе сборки, что сгенерированный код `MemoryPack` корректно компилируется с `required init` (MemoryPack 1.22.0 поддерживает `required init` и `[SetsRequiredMembers]` — прогнать `ProtocolBytesTests` и `ProtocolSchemaTests`).

---

### Этап 3. Оптимизации на `Span<T>` / `ReadOnlySpan<T>` / `stackalloc` / `CollectionsMarshal`

Сейчас `Span`/`ReadOnlySpan` используется только в одном файле из 1 442 (`backend/Meta/Users/Auth/GuestSecrets.cs`). При этом найдены конкретные горячие пути с большими паразитными аллокациями.

#### 3.1. Критический горячий путь: обход соседей на доске (`backend/Game/GamePlay/Board/`)
- **Проблема:** `BoardPositionsExtensions.NeighbourPositions(Position)` (`backend/Game/GamePlay/Board/Extensions/BoardPositionsExtensions.cs:21-43`) на **каждый вызов** аллоцирует `new HashSet<Position>` на 8 элементов + замыкание в `RemoveWhere(...)`. Метод вызывается в **30 местах** across `BoardMinesScanner`, `BoardGenerator`, `BoardPositionsExtensions` и всех алгоритмах бота.
- Кроме того, `BoardPositionsExtensions.Directions` (`:7`) и `client/Assets/GamePlay/Boards/Root/IBoard.cs:37` (`BoardExtensions.Directions`) объявлены как `IReadOnlyList<Position> = new List<Position>()` — каждый `foreach` по `IReadOnlyList` боксит энумератор на куче!
- **Решение:**
  1. Заменить `Directions` на `public static ReadOnlySpan<Position> Directions => [ ... ];` (в C# 12+/14 коллекция-литерал `ReadOnlySpan<Position>` или `private static readonly Position[] _directions` + `ReadOnlySpan<Position> Directions => _directions;` — без аллокаций и без боксинга энумератора). Аналогично для `BoardExtensions.Directions` на клиенте (`ReadOnlySpan<Vector2Int>`).
  2. Добавить в `extension(IBoard board)` метод заполнения буфера без аллокаций:
     ```csharp
     public int GetNeighbours(Position position, Span<Position> buffer)
     ```
     (записывает до 8 валидных координат в `buffer` через простой цикл по `Directions` и проверку `x >= 0 && x < bounds.x && y >= 0 && y < bounds.y`, возвращает `count` — **0 байт аллокаций**).
  3. Перевести `IterateNeighbours`, `HasMinesAround`, `GetFreeNeighbours` и `BoardMinesScanner.GetAround` (`backend/Game/GamePlay/Board/BoardMinesScanner.cs:105-122`) на `Span<Position> neighbours = stackalloc Position[8]; var count = board.GetNeighbours(position, neighbours);`.
  4. В `BoardMinesScanner.RecalculateCore` (`:58-59`) объединить два полных прохода по `cells` (`GetTotalMines()` и `GetTotalFlags()`) в один проход (или совместить с основным циклом по `cells`).
  5. Перевести все вызовы в `BoardGenerator.cs` и у бота (см. 3.2), а старый `NeighbourPositions` удалить после перевода всех 30 вызовов и тестов (`BoardGenerationTests`, `BoardUtilsTests`) — P13.

#### 3.2. Критический горячий путь: ИИ бота (`backend/Game/GamePlay/Bot/`)
- **Проблема:** В `BotProvenSafeCells.cs`, `BotFlagAction.cs`, `BotMineGuess.cs`, `BotOpenCascade.cs`, `BotOpenPlans.cs`, `BotCardTargeting.cs`, `BotBoardUtils.cs` на каждый ход бота запускаются вложенные циклы с `NeighbourPositions` + цепочками LINQ (`.Where().Select().ToList()`, `.Except().ToList()`).
  - В частности, `BotProvenSafeCells.Collect` (`:44-90`, `depth >= 2`) — квадратичный цикл $O(N^2)$ по всем свободным клеткам, который на каждой паре `(a, b)` аллоцирует `HashSet<Position>` + 3 `List` + LINQ-итераторы (тысячи аллокаций за один ход бота).
- **Решение:**
  1. Заменить все вызовы `NeighbourPositions` на `Span<Position> buffer = stackalloc Position[8]` + `board.GetNeighbours(...)`.
  2. В `BotProvenSafeCells.cs` (и аналогично в `BotFlagAction.cs`, `BotMineGuess.cs`):
     - `neighborsA`, `neighborsB`, `diff` имеют длину <= 8 — хранить их в `stackalloc Position[8]` (и `Span<Position>`), проверку подмножества и разности делать простыми циклами по `ReadOnlySpan<Position>` (0 аллокаций на всю $O(N^2)$ секцию!).
     - Ручной Fisher-Yates shuffle (`BotProvenSafeCells.cs:95-99`) заменить на `Random.Shared.Shuffle(CollectionsMarshal.AsSpan(result))`.
  3. Перевести `BotCardTargeting.cs`, `BotOpenCascade.cs`, `BotOpenPlans.cs`, `ErosionDozerStrategy.cs`, `ZipZapStrategy.cs` на `stackalloc Position[8]` + `GetNeighbours`.

#### 3.3. Парсеры строк и криптография (zero-alloc `ReadOnlySpan<char>` / `Span<byte>`)
1. **`backend/Orchestration/Extensions/ConsoleAccess.cs:46-72`**
   - Сейчас на каждый HTTP-запрос к консольным/внутренним эндпоинтам: `header[prefix.Length..].Trim()` аллоцирует 2 строки, а `Encoding.UTF8.GetBytes(token)` аллоцирует `byte[]`.
   - Перевести `IsValid(ReadOnlySpan<char> token)` на `stackalloc byte[256]` + `Encoding.UTF8.TryGetBytes(token, buffer, out var written)` + `CryptographicOperations.FixedTimeEquals(buffer[..written], _token)` (с фолбэком на массив, если токен длиннее буфера). В `IsAuthorized` передавать `header.AsSpan(prefix.Length).Trim()`.
2. **`client/Assets/Meta/Lobbies/LobbyLinkParser.cs:47-100`**
   - Сейчас `TryExtractFromQuery` и `StripQueryAndFragment` делают 6 вызовов `.Substring(...)` и `.Split('&')`.
   - Перевести на `ReadOnlySpan<char>` с ручным `IndexOf('&')` / `Slice` (**не** `Span.Split`, т.к. файл в `client/` — см. WebGL R11!).
3. **`backend/Game/GamePlay/Boards/BoardLayoutParser.cs:227-237` и `backend/Tools/Tests/Game/BoardParser.cs`**
   - Сейчас `ParseRows` делает `.Split('\n').Select(Trim).Where(...).Select(Split(' ').Select(...).ToArray()).ToList()`.
   - На бэкенде (CoreCLR) можно разобрать `ReadOnlySpan<char>` через `layout.AsSpan().EnumerateLines()` (из .NET 6+/10) без промежуточных массивов строк и `char[]`.
4. **`backend/Game/GamePlay/Board/Extensions/CellExtensions.cs:38-87`**
   - `SelectTaken`: сейчас `.Select(board, center, ...).Select(t => t.ToTaken()).ToList()` (лишняя промежуточная коллекция и LINQ-аллокации), и внутри `Select` на строке `:82` делается повторный lookup `board.Cells[position]` вместо добавления уже найденной `cell` из `TryGetValue` (`:76`).

#### 3.4. `CollectionsMarshal` — устранение двойных lookup'ов и ускорение обхода `List<T>`
1. **Двойные lookup'ы в `Dictionary` -> `CollectionsMarshal.GetValueRefOrAddDefault` (одобрено для WebGL R11, `-43.5%`):**
   - `client/Assets/GamePlay/Cards/Entities/Actions/Scout/ExcavatorTimeline.cs:209-210` (`xCounts`, `yCounts` — сейчас `TryGetValue` + indexer set).
   - `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/MineClusterTimeline.cs` (аналогичный подсчёт частот).
   - `backend/Game/GamePlay/Snapshots/SnapshotDiffGuard.cs` (4 места `ContainsKey` + `[]`).
   - `backend/Game/GamePlay/Context/MoveSnapshot.cs`, `backend/Game/GamePlay/Players/Modifiers.cs` (проверить `ContainsKey` + `[]` -> `GetValueRefOrAddDefault`).
   - `client/Assets/GamePlay/Boards/Cells/Effects/CellEffects.cs`, `CellEffectsState.cs` (проверить `ContainsKey` + `[]`).
2. **Обход горячих `List<T>` -> `CollectionsMarshal.AsSpan` (одобрено для WebGL R11, `-58.3%`):**
   - `client/Assets/GamePlay/Cards/Hand/Position/HandPositions.cs` (кадровый `OnUpdate` с `foreach` по спискам).
   - `client/Assets/GamePlay/Cards/Services/CardsPointer.cs` (кадровый `OnUpdate`).
   - Проверить перед заменой, что ни один из этих списков не мутируется внутри тела цикла!

#### 3.5. Опционально: `shared/Game/Cards/PatternShapes.cs`
- Сейчас `IPattenShape.Positions` — `IReadOnlyList<IReadOnlyList<bool>>` (jagged array `bool[][]` + двойная интерфейсная индексация в циклах на клиенте и сервере).
- Можно либо оставить публичный интерфейс и кэшировать предвычисленные `Position[]` смещений (или плоский `ReadOnlySpan<bool>` + `Size`), если профилирование покажет горячесть паттернов карт. Выносить отдельной подзадачей, т.к. меняет `IPattenShape`.

---

### Порядок выполнения и верификация (P10: Behaviour is preserved and proven)

Разбить рефакторинг на независимые PR / коммиты по этапам, чтобы каждый шаг легко ревьюился и проверялся:

1. **PR 1 — Этап 1 (`extension(...)` блоки):**
   - Сначала 5 файлов `backend/`, затем 8 файлов `client/Assets/`.
   - Проверка: `dotnet build backend/backend.slnx`, `tools/scripts/run-tests.sh` (backend + ContainerGenerator + Unity EditMode).
2. **PR 2 — Этап 2.1–2.4 (`required init` на клиенте и бэкенде):**
   - Палитры/опции -> 17 `*Timeline.cs` -> DTO клиента -> DTO/records бэкенда.
   - Проверка: `tools/scripts/run-tests.sh`, ручная/агентная проверка UI меню (фоны, профиль, анлоки) и проигрывания анимаций карт.
3. **PR 3 — Этап 2.5 (`required` на `[MemoryPackable]` в `shared/`):**
   - Поэтапно по подпапкам `shared/Game/Cards`, `shared/Game/Snapshots`, `shared/Backend`.
   - Проверка: `ProtocolBytesTests`, `ProtocolSchemaTests`, полный `tools/scripts/run-tests.sh`.
4. **PR 4 — Этап 3 (`Span<T>`, `stackalloc`, `CollectionsMarshal`):**
   - До правок: зафиксировать прохождение всех тестов доски/бота (`BoardGenerationTests`, `BoardUtilsTests`, `Bot*Tests`, `Card*Tests`) и, при необходимости, добавить бенчмарк в `backend/Tools/Benchmarks/` для замера `BoardMinesScanner.Recalculate` и `BotProvenSafeCells.Collect` до/после.
   - Применить 3.1 (Board) -> 3.2 (Bot) -> 3.3 (Parsers/ConsoleAccess) -> 3.4 (`CollectionsMarshal`).
   - Проверка: `tools/scripts/run-tests.sh`, проверка отсутствия запрещённых WebGL-API (R11) в `client/` и `shared/`.

---

### Риски и точки внимания
- **`ContainerGenerator`:** перевод любого `IScopeBuilder`/`IBuilder`/`IEntityBuilder` расширения на `extension(...)` сломает генерацию DI-контейнера. Обязательно прогонять тесты генератора в `run-tests.sh` после Этапа 1.
- **`MemoryPack` + `required init`:** не добавлять `required` на 5 типов `ValueProperty<T>` (`BoardState`, `PlayerDeckState`, `PlayerHandState`, `PlayerModifiersState`, `PlayerStashState`) и на опциональные поля конфигов, которые могут конструироваться частично в тестах или редакторе Консоли.
- **`SettingsSave`:** проверить сериализатор сохранений фреймворка перед изменением конструктора/свойств, чтобы не сломать существующие сохранения игроков.
- **`CollectionsMarshal.AsSpan`:** убедиться, что внутри цикла нет колбэков, способных изменить размер `List<T>` (иначе `Span` будет указывать на старый массив).
- **WebGL-ограничения (R11):** не использовать `FrozenDictionary`, `GetAlternateLookup<ReadOnlySpan<char>>` и `ReadOnlySpan<char>.Split` в `client/` и `shared/`.
