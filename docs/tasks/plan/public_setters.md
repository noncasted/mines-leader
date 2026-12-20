## Задача: Публичные сеттеры в клиенте

### Цель
- Убрать публичные сеттеры в рантайм-коде клиента, которые не попадают под исключения `CODE_STYLE_FULL.md:85-93` (P6): значения, заданные при создании, — через конструктор и `{ get; }`, изменяемое состояние — через методы-намерения.
- Убрать мутацию результата снаружи: `useResult.Payload.Type = _definition.Type` (`client/Assets/GamePlay/Cards/Entities/States/Local/Drag/CardLocalDrag.cs:102`).
- Решить спорные случаи (`CellInspect`, `SettingsSave`): исправить или уточнить формулировку исключения в правилах.

### Контекст
- Найдено на код-ревью (2026-11-25). В ревью было «около 73 сеттеров» — цифра посчитана без исключений правила; реальных нарушений в рантайме около дюжины типов.
- Не входят: именованные аргументы атрибута `McpForUnityToolAttribute` (исключение правила), Editor-DTO в `GameAgentMcpTools` (код инструмента, не рантайм), `[MemoryPackable]` типы протокола (исключение правила). `GameCheatsBridge.IsActive` — в задаче `agent_bridges.md`.
- Unity не поддерживает `init` без полифилла (`IsExternalInit`), а правило запрещает добавлять полифилл: значения — в конструкторе (`CODE_STYLE_FULL.md`, раздел о публичных сеттерах).

### Шаги реализации

**1. Результаты действия карты и прицеливания**
  1.1. `CardActionResult` (`IsSuccess`, `Payload`) → `readonly struct` с конструктором или фабриками `Success(payload)` / `Failed` — `client/Assets/GamePlay/Cards/Entities/Actions/Common/ICardAction.cs:25-26`; около 52 мест создания в действиях карт (`client/Assets/GamePlay/Cards/Entities/Actions/**`)
  1.2. `CardDropResult` (`IsSuccess`, `Position`) — то же — `client/Assets/GamePlay/Cards/Entities/Components/DropAreas/CardDropArea.cs:14-15`
  1.3. `Payload.Type` задаётся там, где payload создаётся (действие карты знает свой `ICardDefinition`), а не в `CardLocalDrag` — `CardLocalDrag.cs:102`; `ICardUsePayload` — MemoryPackable, его сеттер разрешён, убираем только мутацию снаружи

**2. Состояние внутри классов**
  2.1. `Pattern.LastPointer` пишется только внутри и нигде не читается — удалить (P13) или сделать приватным — `client/Assets/GamePlay/Cards/Entities/Actions/ZipZap/CardZipZapAction.cs:149`, `:153`

**3. DTO меню и матча**
  3.1. `ProfileMatchEntry`, `ProfileMatchDetails` → конструктор + `{ get; }` — `client/Assets/Meta/User/Profile/Profile.cs:14-34`
  3.2. `MatchCompletedData` (7 свойств, часть со значениями по умолчанию) — `client/Assets/GamePlay/Loop/Context/MatchCompletedData.cs:16-27`
  3.3. `GameLoadData.Result` — `client/Assets/Menu/Common/GameLoadData.cs:7`
  3.4. `GameEndTransition.NewSession` — `client/Assets/GamePlay/Loop/Context/GameEndTransition.cs:17`
  3.5. Перед правкой найти все места записи свойств (grep `.<Name> =`): если значение дописывается после создания, это состояние — метод-намерение, а не конструктор

**4. Спорные случаи**
  4.1. `CellInspect` (9 свойств, DTO для агента) — `client/Assets/GamePlay/Boards/Cells/CellInspect.cs`. Если `board_cell_interface.md` / `agent_bridges.md` выносят инспекцию в инструмент агента, решить вместе с ними; иначе — конструктор
  4.2. `SettingsSave` (`[Serializable]`, `[field: SerializeField]` на свойствах) — `client/Assets/Common/Global/Settings/SettingsSave.cs`; меняется из UI: `save.MasterVolume = value` (`client/Assets/Menu/Settings/MenuSettings.cs:60`, `client/Assets/GamePlay/UI/Pause/GamePauseSettings.cs:66`), `save.WasChanged = true` (`client/Assets/Common/Global/Settings/Settings.cs:68`). Варианты: методы-намерения (`SetMasterVolume`) на `[SerializeField] private` полях или уточнить исключение правила для сохранений, читаемых сериализатором
  4.3. Если решено уточнить правило — правка в `tools/framework/.claude/docs/CODE_STYLE_FULL.md` (фреймворк: коммит в сабмодуле и указатель здесь)

**5. Проверка**
  5.1. Повторный grep `public [^(]* \{ get; set; \}` по `client/Assets` без `Plugins`, `*.g.cs` и Editor — остаются только исключения правила
  5.2. `dotnet build client.sln`, EditMode-тесты `tools/scripts/run-tests.sh --skip-backend`
  5.3. Матч: розыгрыш карт всех групп (поле, соперник, рука), конец матча с экраном результата, профиль с историей матчей, сохранение и загрузка настроек звука

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Cards/Entities/Actions/Common/ICardAction.cs` | `CardActionResult` |
| `client/Assets/GamePlay/Cards/Entities/Components/DropAreas/CardDropArea.cs` | `CardDropResult` |
| `client/Assets/GamePlay/Cards/Entities/States/Local/Drag/CardLocalDrag.cs` | мутация `Payload.Type` |
| `client/Assets/GamePlay/Cards/Entities/Actions/ZipZap/CardZipZapAction.cs` | `Pattern.LastPointer` |
| `client/Assets/Meta/User/Profile/Profile.cs` | DTO истории матчей |
| `client/Assets/GamePlay/Loop/Context/MatchCompletedData.cs` | данные конца матча |
| `client/Assets/Common/Global/Settings/SettingsSave.cs` | сохранение настроек |
| `client/Assets/GamePlay/Boards/Cells/CellInspect.cs` | DTO инспекции клетки |

### Документация к прочтению
- `tools/framework/.claude/docs/CODE_STYLE_FULL.md` — правило и исключения (`:75-96`)
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P6, P13
- `tools/framework/.claude/docs/API_DESIGN_FULL.md` — readonly struct, конструкторы с именованными аргументами
- `.claude/docs/GAMEPLAY.md` — действия карт и payload

### Риски
- `SettingsSave` читается системой сохранений фреймворка (`_saves.Get<SettingsSave>()`): смена свойств на приватные поля может сломать формат сохранения у игроков — проверить сериализатор и совместимость со старыми сохранениями.
- 52 места создания `CardActionResult` — механическая правка; не поменять по пути семантику `IsSuccess` у карт с отменой.
- Пересечение с `board_cell_interface.md` / `agent_bridges.md` по `CellInspect`.
