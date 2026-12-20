## Задача: Производительность работы с клетками

### Цель
- Убрать перебор всех клеток доски на каждый кадр в режиме прицеливания карты и в выделении клетки под указателем.
- Убрать аллокации на кадр в `GetDropData` / `SelectTaken`.
- Удалить мёртвый код геометрии доски.

### Контекст
- На код-ревью (2026-11-25) были указаны аллокации и O(n²) в `NeighbourPositions`. Перепроверка показала: `NeighbourPositions`, `IterateNeighbours`, `RandomPosition` (и через них `GetBoardBounds`) в клиенте никем не вызываются — это мёртвый код, а `Directions` используется в `GetClosedShape`. Реальный горячий путь другой — он ниже.
- Каждый кадр прицеливания (`CardDropArea`, `RunUpdateAction`):
  - `GetSelectedBoard` → `IsInside` → `GetBoardWorldBounds` перебирает все 256 клеток каждой доски;
  - `WorldToBoardPosition` перебирает их ещё раз;
  - `pattern.GetDropData` создаёт новый `List`, а ZipZap ещё и новый `RhombusShape` на кадр (`CardZipZapAction.cs:155`);
  - `dropData.Contains` / `selected.Contains` — поиск по списку.
- `CellsSelection` каждый кадр перебирает все клетки обеих досок и для каждой вызывает `PointerHandler.IsInside` (`CellsSelection.cs:68-76`), хотя позиция клетки вычисляется из координат за O(1).
- Доска фиксирована после построения: границы и размер клетки можно вычислить один раз.

### Шаги реализации

**1. Эталон до изменений (P10)**
  1.1. Тесты геометрии из `client_tests.md` (шаг 2) должны быть зелёными на старом коде
  1.2. Замер «GC Allocated In Frame» и времени кадра при прицеливании картой (ProfilerRecorder, Editor)
  1.3. Замер на WebGL через skill `device-lab`: сборка «до» на headless-стенде (эмуляция телефона, троттлинг CPU), сценарий — удержание карты над полем с движением указателя по обеим доскам; CPU-профиль wasm с именами функций, время кадра. Сборку «до» сохранить для A/B

**2. Границы доски считаются один раз**
  2.1. Мировые границы и размер — свойство доски после построения (кэш в `Board` / `IBoardConstructionData`), `IsInside` и `WorldToBoardPosition` без перебора — `client/Assets/GamePlay/Boards/Root/IBoard.cs:99-163`, `client/Assets/GamePlay/Boards/Root/BoardConstructor.cs`

**3. Выделение под указателем**
  3.1. Вместо перебора клеток: `WorldToBoardPosition` + `Cells.TryGetValue` — `client/Assets/GamePlay/Boards/Cells/Selection/CellsSelection.cs:40-79`
  3.2. Проверить, что форма зоны клика `PointerHandler.IsInside` совпадает с прямоугольником клетки (если нет — оставить точную проверку только для найденной клетки)

**4. Прицеливание карты**
  4.1. Пересчитывать `GetDropData` только при смене клетки под указателем — `client/Assets/GamePlay/Cards/Entities/Components/DropAreas/CardDropArea.cs:55-89`
  4.2. Фигуры создавать один раз (поле, как в остальных картах), не на кадр — `client/Assets/GamePlay/Cards/Entities/Actions/ZipZap/CardZipZapAction.cs:151-158`
  4.3. `selected` / `dropData` — `HashSet` или переиспользуемый буфер вместо `List.Contains` — `CardDropArea.cs:74-87`
  4.4. `PatternShapes.Select` — заполнение переданного буфера вместо нового `List`; двойной поиск `TryGetValue` + `board.Cells[position]` → один — `client/Assets/GamePlay/Cards/Entities/Actions/Common/PatternShapes.cs:40-66`

**5. Мёртвый код**
  5.1. Удалить `NeighbourPositions`, `IterateNeighbours`, `RandomPosition`, `GetBoardBounds` после grep по клиенту, `shared/` и меню-превью — `IBoard.cs:45-97`, `:129-133`

**6. Проверка**
  6.1. Тесты геометрии зелёные, замер после в Editor — сравнить с эталоном
  6.2. A/B сборок «до» и «после» на стенде `device-lab` (`stand/batch.sh`, чередование, медиана и разброс), в профиле wasm не должно остаться `GetBoardWorldBounds` и перебора клеток в `CellsSelection`
  6.3. Прицеливание всеми типами фигур (Rhombus, Line, Cross, ChaosScout, ZipZap) у краёв поля в матче и в превью меню

**7. Опубликовать результат**
  7.1. Цифры «до / после» (время кадра и аллокации при прицеливании в Editor, медиана и разброс A/B на стенде с условиями: эмуляция, троттлинг) — `docs/obsidian/architecture/` (заметка о производительности клиента) и строкой в `architecture_decisions.md` / README

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Boards/Root/IBoard.cs` | геометрия доски, мёртвый код |
| `client/Assets/GamePlay/Cards/Entities/Components/DropAreas/CardDropArea.cs` | горячий путь прицеливания |
| `client/Assets/GamePlay/Boards/Cells/Selection/CellsSelection.cs` | перебор всех клеток на кадр |
| `client/Assets/GamePlay/Cards/Entities/Actions/Common/PatternShapes.cs` | фигуры, аллокации |
| `client/Assets/GamePlay/Cards/Entities/Actions/ZipZap/CardZipZapAction.cs` | фигура на кадр |
| `client/Assets/GamePlay/Boards/Root/BoardConstructor.cs` | построение доски, где считать границы |

### Документация к прочтению
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P2 (подписка вместо опроса), P10, P13
- `tools/framework/.claude/docs/COMMON_REACTIVE_BASICS.md` — если клетка под указателем станет `ViewableProperty`
- `.claude/docs/GAMEPLAY.md` — доска и карты
- память: Unity Mono allocation meter
- `.claude/skills/device-lab/SKILL.md`, `stand.md`, `profile.md` — стенд, сценарий через JS API игры, A/B, профиль wasm

### Риски
- Не проверено, умеет ли JS API игры на стенде держать карту над полем и водить указатель: если нет, сценарий придётся добавить (это часть шага 1.3).
- Стенд шумный: A/B только на тихой машине (нагрузка ниже 12), один стенд за раз; разница меньше разброса — не результат.
- Меню-превью строит свою доску (`MenuBoardCellsAnimator`, `IMenuBoard`): кэш границ должен работать и там.
- Камера или доска могут двигаться (анимация появления, тряска камеры): кэшировать границы в локальных координатах доски, а не в мировых, или пересчитывать при движении.
