## Задача: Интерфейсы эффектов и визуала клетки (IBoardCell без кастов)

### Цель
- Убрать касты `IBoardCell` к `CellView` в синке снапшотов и аниматорах клеток: добавить `ICellVisuals` и `ICellEffects` по образцу `ICellSelectionView Selection` (вариант A исследования).
- Исправить баг: `CellView.Inspect()` всегда возвращает пустой список `Effects` (`client/Assets/GamePlay/Boards/Cells/CellView.cs:64`), и инструмент агента не видит эффектов клетки.
- Исправить баг: `CellEffects.Clear()` завершает lifetime эффектов, но не очищает `_active` (`client/Assets/GamePlay/Boards/Cells/Effects/CellEffects.cs:44-48`), поэтому словарь копит устаревшие записи.

### Контекст
- Выбран пользователем вариант A из исследования `IBoardCell` (2026-11-25). Вариант B (эффекты как состояние клетки, на которое подписывается view) отложен; A — его первая половина, интерфейсы из A переиспользуются в B.
- Почему каст появился: реализация `IBoardCell` одна (`CellView`), моков и тестов нет. Интерфейс — граница API для карт. `CellVisuals` и `CellEffects` добавили конкретными MonoBehaviour и интерфейс не расширили. Образец правильного решения уже есть: `ICellSelectionView` (`client/Assets/GamePlay/Boards/Cells/Selection/CellSelectionView.cs:5`, `IBoardCell.cs:15`).
- Сейчас ветка без `CellView` молча ничего не делает — это нарушает fail fast (P8).
- Аналог в pixel-swarm: корень сущности открывает компоненты интерфейсами (`/projects/pixel-swarm/client/Assets/GamePlay/Players/Entity/Root/IPlayer.cs:34-36`), одноразовые эффекты вида — интерфейс-команда (`Players/Entity/Components/Health/PlayerHitView.cs:7-14`).
- Задачи рядом: `error_handling_consistency.md` (касты оттуда переходят сюда), `client_tests.md` (фейк `IBoardCell` станет проще), `board_cells_performance.md`.

### Шаги реализации

**1. Эталон до изменений (P10)**
  1.1. Снять дамп `Inspect` по клеткам после проигрывания снапшота с эффектами (через agent bridge в матче против бота) — для сравнения «до / после»; в «после» список эффектов должен заполниться (это и есть исправление бага).

**2. Интерфейс визуала клетки**
  2.1. `ICellVisuals { UniTask PlaySelection(IReadOnlyLifetime); UniTask PlayCellAction(IReadOnlyLifetime); }` — в `CellVisuals.cs` рядом с классом, как `ICellSelectionView`; `CellVisuals : ICellVisuals` — `client/Assets/GamePlay/Boards/Cells/CellVisuals.cs`

**3. Интерфейс эффектов клетки и два бага**
  3.1. `ICellEffects { void Add(Guid effectId, CellEffectType type); void Remove(Guid effectId); IReadOnlyCollection<CellEffectType> Active { get; } }`; `CellEffects : ICellEffects` (переименовать `AddEffect` / `RemoveEffect` или оставить имена — одно решение для всех вызовов) — `client/Assets/GamePlay/Boards/Cells/Effects/CellEffects.cs`
  3.2. `_active` хранит и lifetime, и тип эффекта (для `Active`) — `CellEffects.cs:14`
  3.3. Баг `Clear()`: после завершения lifetime очищать `_active` — `CellEffects.cs:44-48`
  3.4. Повторный `Add` с тем же `effectId` — решить: исключение или завершение прежнего lifetime; сейчас прежний lifetime теряется без `Terminate` — `CellEffects.cs:30-31`

**4. IBoardCell**
  4.1. Добавить `ICellVisuals Visuals { get; }` и `ICellEffects Effects { get; }` — `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs`
  4.2. В `CellView` свойства возвращают интерфейсы; убедиться, что внешние вызовы конкретных `CellVisuals` / `CellEffects` не нужны (`Clear()` вызывается только изнутри `CellView`) — `client/Assets/GamePlay/Boards/Cells/CellView.cs:35-36`, `:104`, `:118`

**5. Баг `Inspect()`**
  5.1. Заполнять `Effects` из `_effects.Active` (строковые имена типов, как ждёт `CellInspect`) — `client/Assets/GamePlay/Boards/Cells/CellView.cs:64`, `client/Assets/GamePlay/Boards/Cells/CellInspect.cs`
  5.2. Проверить потребителя на стороне агента: `tools/scripts/game-agent.py` читает `effects` клетки

**6. Убрать касты**
  6.1. `BoardSnapshotHandler.EffectAdded` / `EffectRemoved` → `_board.Cells[vector].Effects.Add/Remove` — `client/Assets/GamePlay/Services/Sync/BoardSnapshotHandler.cs:219`, `:239`
  6.2. `BoardCellsAnimator` — `client/Assets/GamePlay/Boards/Cells/BoardCellsAnimator.cs:37`, `:60`, `:96`
  6.3. `MenuBoardCellsAnimator` — `client/Assets/Menu/Decks/Preview/Sync/MenuBoardCellsAnimator.cs:34`, `:57`, `:92`

**7. Проверка**
  7.1. `dotnet build client.sln` (headless, валидирует DI), EditMode-тесты `tools/scripts/run-tests.sh --skip-backend`
  7.2. Матч против бота: карты с эффектами клеток (Frost, Smoke, Fog of War, Blackout), смена Taken/Free снимает эффекты; дамп `Inspect` после — эффекты видны
  7.3. Превью карт в меню: те же карты проигрываются

### Вне варианта A (остаются касты, не делать в этой задаче)
- `GameAgentBridge.cs:208` (`Inspect()`), `:419` (`IsAnimating`) — уходят при переносе `Inspect` в инструмент агента (общий шаг исследования).
- `MenuBoard.cs:48` (`Setup`), `:116` (`GetComponentsInChildren<CellView>` для `ResetState`) — меню работает с конкретными вью доски.
- Слияние `BoardCellsAnimator` и `MenuBoardCellsAnimator` (почти копии, P13) — отдельно.

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs` | интерфейс клетки, новые свойства |
| `client/Assets/GamePlay/Boards/Cells/CellView.cs` | единственная реализация, баг `Inspect` |
| `client/Assets/GamePlay/Boards/Cells/CellVisuals.cs` | анимации выделения и действия |
| `client/Assets/GamePlay/Boards/Cells/Effects/CellEffects.cs` | эффекты клетки, баг `Clear` |
| `client/Assets/GamePlay/Boards/Cells/Selection/CellSelectionView.cs` | образец интерфейса рядом с MonoBehaviour |
| `client/Assets/GamePlay/Services/Sync/BoardSnapshotHandler.cs` | касты в синке эффектов |
| `client/Assets/GamePlay/Boards/Cells/BoardCellsAnimator.cs` | касты в аниматоре матча |
| `client/Assets/Menu/Decks/Preview/Sync/MenuBoardCellsAnimator.cs` | касты в аниматоре превью |
| `client/Assets/GamePlay/Boards/Cells/CellInspect.cs` | модель инспекции для агента |

### Документация к прочтению
- `tools/framework/.claude/docs/GAMEPLAY_ARCHITECTURE.md` — компоненты сущности за интерфейсами
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P14, P10
- `tools/framework/.claude/docs/COMMON_LIFETIMES.md` — lifetime эффектов
- `tools/framework/.claude/docs/CODE_STYLE_FULL.md` — один тип на файл (интерфейс рядом с классом — как у `ICellSelectionView`, решить единообразно)
- `.claude/docs/GAMEPLAY.md` — доска, эффекты клеток, снапшоты

### Риски
- `CellEffects._effects` — сериализуемый `Dictionary`: не менять тип поля, иначе потеряются ссылки в префабе клетки.
- Пересечение с `error_handling_consistency.md` (шаг 1 там трогает `BoardCellsAnimator`): делать эту задачу первой или согласовать порядок, чтобы не править одни и те же строки дважды.
