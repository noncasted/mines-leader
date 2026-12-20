## Задача: Эффекты клетки как состояние (вариант B по IBoardCell)

### Цель
- Эффекты клетки хранит состояние (plain-класс в папке эффектов), view эффектов на него подписывается (P2). Синк снапшотов и аниматоры пишут только в состояние, а не во view.
- Инструмент агента читает эффекты из состояния.

### Контекст
- Вариант B исследования `IBoardCell` (2026-11-25). Сначала делается вариант A — `board_cell_interface.md` (интерфейсы `ICellVisuals`, `ICellEffects`, два бага); эта задача — следующий шаг поверх него, интерфейс `ICellEffects` превращается в состояние.
- Почему эффекты — состояние: их добавляют и снимают по `Guid`, при смене Taken/Free они очищаются (`CellView.cs:104`, `:118`), снапшот их воспроизводит.
- Анимации (`ICellVisuals`) остаются одноразовыми командами, их это не касается.
- Полный раскол клетки на модель и view не делается: `CellTakenState` уже связан с `CellTakenView` (`client/Assets/GamePlay/Boards/Cells/Taken/CellTakenState.cs:7`), выгоды нет.
- Аналог: pixel-swarm — вид подписывается на состояние компонента (`/projects/pixel-swarm/client/Assets/GamePlay/Players/Entity/Components/Revive/PlayerReviveView.cs:10-39`).

### Шаги реализации

**1. Проверка фреймворка**
  1.1. Есть ли реактивный словарь (`IViewableDictionary` упомянут в `ARCHITECTURE_PATTERNS.md`, C-RX-1) — `tools/framework/common/Reactive/DataTypes`; если нет — `ViewableList` записей или решение на `EventSource` добавления/снятия

**2. Состояние эффектов**
  2.1. `ICellEffectsState` (`Active`, `Add`, `Remove`, `Clear`) и `CellEffectsState` — `client/Assets/GamePlay/Boards/Cells/Effects/` [новые файлы]
  2.2. Создание состояния вместе с клеткой; `EnsureTaken` / `EnsureFree` вызывают `Clear()` состояния — `client/Assets/GamePlay/Boards/Cells/CellView.cs`

**3. View эффектов**
  3.1. `CellEffects` подписывается на `Active` и включает/выключает эффекты по lifetime записи, ручной `_active` уходит — `client/Assets/GamePlay/Boards/Cells/Effects/CellEffects.cs`

**4. Потребители**
  4.1. `IBoardCell.Effects` отдаёт `ICellEffectsState` — `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs`
  4.2. Синк и аниматоры пишут в состояние — `client/Assets/GamePlay/Services/Sync/BoardSnapshotHandler.cs`, `client/Assets/GamePlay/Boards/Cells/BoardCellsAnimator.cs`
  4.3. `Inspect` / инструмент агента читает `Active` — `client/Assets/GamePlay/Boards/Cells/CellView.cs:54-80` (или место, куда инспекцию перенесёт `agent_bridges.md`)

**5. Проверка**
  5.1. Эталон до (P10): дамп `Inspect` по клеткам после снапшотов с эффектами — тот же после
  5.2. Тест: эффекты состояния после последовательности Add/Remove/смены статуса (фейк клетки из `client_tests.md`)
  5.3. Матч и превью меню: Frost, Smoke, Fog of War, Blackout

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Boards/Cells/Effects/CellEffects.cs` | view эффектов |
| `client/Assets/GamePlay/Boards/Cells/CellView.cs` | создание состояния, очистка при смене статуса |
| `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs` | тип свойства `Effects` |
| `client/Assets/GamePlay/Services/Sync/BoardSnapshotHandler.cs` | запись эффектов из снапшота |

### Документация к прочтению
- `tools/framework/.claude/docs/GAMEPLAY_ARCHITECTURE.md` — состояние и view в папке фичи, без слоёв
- `tools/framework/.claude/docs/COMMON_REACTIVE_COLLECTIONS.md` — реактивные коллекции
- `tools/framework/.claude/docs/COMMON_LIFETIMES.md` — lifetime записи коллекции
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P1, P2, P12

### Риски
- Зависит от `board_cell_interface.md`: делать строго после.
- Порядок «очистка при смене статуса → эффект из того же снапшота» должен сохраниться: эффект, добавленный после `EnsureFree` в одном снапшоте, не должен стираться.
