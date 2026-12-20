## Задача: Клиентские тесты геймплея

### Цель
- Покрыть EditMode-тестами логику клиента, которая сейчас не тестируется: применение снапшотов к доске, порядок очереди снапшотов, геометрия доски и фигуры карт.
- Тесты пишутся на текущем коде до рефакторингов `snapshot_receiver` и `board_cells_performance` и служат для них эталоном «до» (P10).

### Контекст
- Найдено на код-ревью (2026-11-25): в клиенте 8 тестовых файлов (метрики, протокол, телеметрия GameLoop), геймплей клиента без тестов. Бэкенд (167) и фреймворк (120) покрыты.
- Unity-тесты не запускаются в CI (`.github/workflows/ci.yml` — только бэкенд); локально их гоняет `tools/scripts/run-tests.sh`.
- Сборки тестов: `GamePlay.Metrics.Tests`, `Flow.Tests`, `Internal.Content.Tests`; образец набора — `client/Assets/GamePlay/Metrics/Tests/MetricsTestKit.cs`.

### Шаги реализации

**1. Сборка тестов геймплея**
  1.1. Новая EditMode-сборка `GamePlay.Tests` рядом с фичами (по P12 тесты в папке фичи или общая `GamePlay/Tests`) — [новый asmdef + файлы]
  1.2. Фейки доски и клеток без MonoBehaviour, если `IBoard` / `IBoardCell` это позволяют (после `board_cell_interface.md` фейку хватит интерфейсов `ICellVisuals` / `ICellEffects`)

**2. Геометрия доски и фигуры**
  2.1. `WorldToBoardPosition`, `IsInside`, `GetBoardWorldBounds`, `GetClosedShape` — `client/Assets/GamePlay/Boards/Root/IBoard.cs`
  2.2. `Rhombus`, `Line`, `Cross`, `SelectTaken` / `SelectFree` у края поля — `client/Assets/GamePlay/Cards/Entities/Actions/Common/PatternShapes.cs`

**3. Применение снапшотов доски**
  3.1. Каждая запись `BoardSnapshotRecord` (Generated, CellTaken, CellFree, Flag, MinesAround, Explosion, EffectAdded/Removed) меняет состояние клетки как ожидается — `client/Assets/GamePlay/Services/Sync/BoardSnapshotHandler.cs`

**4. Очередь снапшотов**
  4.1. Флаги применяются сразу, остальное в очереди; смена игрока раунда ждёт очереди; ресурсы игрока после анимации — `client/Assets/GamePlay/Services/Sync/SnapshotReceiver.cs`
  4.2. Отмена lifetime во время обработки записи завершает цикл без ошибки

**5. Видимый гейт тестов (без CI)**
  5.1. Unity-тесты в CI не переносятся — решение пользователя (долгий запуск на раннерах GitHub, слабые VM, лицензия, Unity 7000 alpha); обоснование пишется в `architecture_decisions.md`
  5.2. `run-tests.sh` пишет краткий отчёт (число тестов по сборкам, прошли / упали, время) в файл рядом с результатами; `/deploy-client` показывает его в итоге выкладки — `tools/scripts/run-tests.sh`, `.claude/skills/deploy-client/SKILL.md`
  5.3. Строка в README: сколько EditMode-тестов и что они — гейт перед каждой выкладкой — `README.md`

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Services/Sync/SnapshotReceiver.cs` | очередь снапшотов |
| `client/Assets/GamePlay/Services/Sync/BoardSnapshotHandler.cs` | применение записей доски |
| `client/Assets/GamePlay/Boards/Root/IBoard.cs` | геометрия доски |
| `client/Assets/GamePlay/Cards/Entities/Actions/Common/PatternShapes.cs` | фигуры карт |
| `client/Assets/GamePlay/Metrics/Tests/MetricsTestKit.cs` | образец тестового набора |
| `tools/scripts/run-tests.sh` | локальный прогон |

### Документация к прочтению
- `.claude/docs/TESTING.md` — запуск, логи, Unity batchmode
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P10 (эталон до рефакторинга), P12
- `tools/framework/.claude/docs/COMMON_LIFETIMES.md` — lifetime в тестах
- `.claude/docs/GAMEPLAY.md` — доска, снапшоты
- память: Headless client build validates DI

### Риски
- `CellView` — MonoBehaviour с сериализованными ссылками: без фейка `IBoardCell` тесты снапшотов потребуют префаб и PlayMode. Порядок: сначала `board_cell_interface.md`.
- Тесты очереди зависят от `UniTask.Yield` и кадров: в EditMode нужен ручной шаг цикла или ожидание с таймаутом.
