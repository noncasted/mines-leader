## Задача: Последовательная обработка ошибок на клиенте

### Цель
- Привести клиент к собственному правилу fail fast (CLAUDE.md, P8): неожиданное состояние бросает исключение, а не пропускается молча.
- Разобрать каждое место с тихим `return` / `continue` / `?.` / широким `catch` и решить: ожидаемая ситуация (оставить и прокомментировать почему) или ошибка (бросить).
- Отладочные бриджи агента и читов в эту задачу не входят: `agent_bridges.md`.
- `SnapshotReceiver` в эту задачу не входит, он правится отдельно (`snapshot_receiver.md`).

### Контекст
- Найдено на код-ревью (2026-11-25): заявленный fail fast расходится с кодом, из-за чего рассинхрон клиента и сервера проходит незаметно.
- Касты `IBoardCell` к `CellView` (`BoardSnapshotHandler.cs:219`, `:239`, `BoardCellsAnimator.cs:37`, `:60`, `:96`) убираются в задаче `board_cell_interface.md` (выбран вариант A): здесь их не трогать.
- Не каждый `TryGetValue ... continue` ошибка: фигура карты у края поля законно выходит за доску (`PatternShapes.cs:58`), указатель вне клеток законно даёт `null`.

### Шаги реализации

**1. Пропуски клеток при синхронизации (сервер прислал позицию, которой нет на доске — ошибка)**
  1.1. `TryGetValue ... return/continue` заменить на индексатор или исключение с позицией и владельцем доски — `client/Assets/GamePlay/Boards/Cells/BoardCellsAnimator.cs:34`, `:57`, `:79`, `:93`, `:105`, `:116`, `:126`, `:137`
  1.2. Проверки `positions == null` / `cells == null` — решить, может ли протокол прислать `null`; если нет, убрать — `BoardCellsAnimator.cs:24`, `:47`, `:70`
  1.3. То же в синке карт — `client/Assets/GamePlay/Cards/Entities/Actions/ZipZap/CardZipZapAction.cs:91`, `client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/CardDimensionRiftAction.cs:78`, `client/Assets/GamePlay/Boards/Reveal/BoardsReveal.cs:63`
  1.4. Повторить для меню-превью — `client/Assets/Menu/Decks/Preview/Sync/MenuBoardCellsAnimator.cs:31`, `:54`, `:67`

**2. Фабрики и вью**
  2.1. `prefab == null` → исключение вместо `LogError` + `return null` — `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardVfxFactory.cs:31-35`
  2.2. `if (board != null)` и `as Component` → явный тип или исключение — `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewVfxFactory.cs:41-45`
  2.3. Проверки сериализованных ссылок (`_turnsText == null`, `_canvas == null`, `_camera == null`, `_avatar == null`) — убрать, ссылки обязаны быть в префабе — `client/Assets/GamePlay/Players/UI/Buffs/PlayerBuffView.cs:28`, `PlayerBuffInfo.cs:44`, `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewGameCamera.cs:32`, `client/Assets/Menu/Profile/MenuProfileStats.cs:29`, `MenuProfileMatch.cs:93`
  2.4. Отсутствие префаба для типа эффекта клетки — исключение вместо `LogWarning` + `return` — `client/Assets/GamePlay/Boards/Cells/Effects/CellEffects.cs:24-28` (после `board_cell_interface.md`; проверить все `CellEffectType` в префабе клетки)
  2.5. Остальные места из списка ниже разобрать по одному (ожидаемо / ошибка): `GamePlay/Boards/Actions/CellFlagAction.cs:37`, `CellOpenAction.cs:44`, `CellMultipleOpenAction.cs:59`, `GamePlay/Loop/GameRoundVisuals.cs:43`, `GamePlay/Loop/Context/GameState.cs:72`, `GamePlay/Services/Sync/CardRemoveSnapshotHandler.cs:27`, `GamePlay/UI/End/GameResults.cs:56`, `Menu/Decks/Preview/MenuCardPreviewProjectionHandler.cs:28`, `Menu/Play/MenuPlay.cs:92`, `Menu/Profile/MenuProfileMatch.cs:101`, `GamePlay/Cards/Entities/Actions/Common/CardActionSyncDispatcher.cs:37`, `GamePlay/Cards/Entities/Actions/Hand/CardMirrorMatchAction.cs:45`

**3. Широкие catch**
  3.1. Проверить, что `catch (Exception)` стоит на настоящей границе (сеть, верх неожидаемой задачи) — `client/Assets/Menu/Play/MenuPlay.cs:188`, `client/Assets/Menu/Unlocks/MenuUnlockSelection.cs:160`. Сетевые catch `MetaLoop` — осознанная граница переподключения, не трогать
  3.2. `MenuUnlockSelection.cs:160` — сузить до сетевых исключений по образцу `client/Assets/Meta/User/Achievements/AchievementRewards.cs:40`

**4. Проверка**
  4.1. Headless-сборка `dotnet build client.sln` (валидирует DI), EditMode-тесты через `tools/scripts/run-tests.sh --skip-backend`
  4.2. Сыграть матч против бота и проверить консоль на новые исключения

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Boards/Cells/BoardCellsAnimator.cs` | основная концентрация тихих пропусков |
| `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardVfxFactory.cs` | `LogError` + `return null` |
| `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewVfxFactory.cs` | `as Component` + `if != null` |

### Документация к прочтению
- `tools/framework/.claude/docs/CODE_STYLE_FULL.md` — правила catch и исключения из P6
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P8, P6
- `.claude/docs/CLAUDE_MISTAKES.md` — известные ошибки
- `.claude/docs/ERRORS.md` — таблица ошибок, дополнить новыми исключениями

### Риски
- Исключение там, где раньше было молчание, может вскрыть реальный рассинхрон: перед мерджем сыграть несколько матчей (PvP mock и против бота) и все новые исключения разобрать, а не глушить обратно.
- Меню-превью карт проигрывает те же синки на урезанной доске: там пропуск клеток может быть ожидаемым.
- Пересечение с задачами `board_cell_interface`, `snapshot_receiver` и `agent_bridges` — эти места не трогать; `board_cell_interface` лучше сделать раньше, она правит те же строки `BoardCellsAnimator`.
