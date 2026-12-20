## Задача: Бриджи агента и читов — только в dev-сборке, исследование статики

### Цель
- Сервисы и бриджи агентского SDK (`GameAgentService` / `GameAgentBridge`, `AgentObservationHandler`) и читов (`GameCheatsService` / `GameCheatsBridge`) регистрируются только под условием компиляции (`#if UNITY_EDITOR || DEVELOPMENT_BUILD` или отдельный define агента) и не попадают в релизный WebGL.
- Исследовать, можно ли обойтись без статики в бриджах. Если нельзя — записать почему, и оставить статику осознанной границей с минимальной поверхностью.

### Контекст
- Найдено на код-ревью (2026-11-25). Сейчас оба сервиса регистрируются в скоупе матча без условий (`client/Assets/GamePlay/Loop/GamePlayScopeExtensions.cs:107-111`), обработчик наблюдений агента — тоже (`client/Assets/GamePlay/Services/GamePlayServicesExtensions.cs:21`).
- Слова пользователя: статика, скорее всего, оправдана — так сделали, чтобы MCP мог нормально вызывать методы; с MCP была какая-то проблема, поэтому и статика. Но задачу нужно поресерчить.
- Что видно по коду: MCP-инструменты — статические классы с `[McpForUnityTool]` (`client/Assets/GamePlay/Editor/Agent/GameAgentMcpTools.cs:119+`, около 10 классов-инструментов), MCP for Unity находит их рефлексией и вызывает статически, вне контейнера и вне скоупа матча. Комментарий в `GameAgentMcpTools.cs:14-17`: Coplay HTTP не публикует параметризованные кастомные инструменты в `tools/list`, их зовут через `execute_custom_tool` или `tools/scripts/game-agent.py`. Окно читов `GameCheatsEditorWindow` — тоже вне контейнера.
- История: бридж появился в `699d281f` (2026-08-17, «Add turn-based agent play»), правки в `86f52ef5`, `b24323ad`. Причину статики искать там и в `.claude/skills/agent-play/SKILL.md`, `docs/tasks/current/foundation_port/N4/handoff.md`.
- Unity MCP у нас только stdio (решение пользователя, память `unity-mcp-stdio-only`), HTTP не предлагать.
- Безопасность серверных читов — отдельная задача `server_commands_security.md`; здесь только клиент.

### Шаги реализации

**1. Регистрация под условием**
  1.1. Выбрать символ: `UNITY_EDITOR || DEVELOPMENT_BUILD` или свой define (`GAME_AGENT`) в Player Settings dev-профиля — `client/Assets/Settings/Build Profiles`
  1.2. `GameAgentService`, `GameCheatsService` под условием — `client/Assets/GamePlay/Loop/GamePlayScopeExtensions.cs:107-111`
  1.3. `AgentObservationHandler` под условием — `client/Assets/GamePlay/Services/GamePlayServicesExtensions.cs:21`; проверить, что будет, если сервер пришлёт `SharedAgentObservation` клиенту без обработчика (в PvP сервер их не шлёт: `AgentObservationPublisher.cs:43`, только `LastManStandingTurnBased` и не бот)
  1.4. Сами классы бриджей — в dev-сборку или под тем же условием, чтобы релиз их не компилировал — `client/Assets/GamePlay/Services/GameAgentBridge.cs`, `GameCheatsWindow.cs`, `AgentObservationHandler.cs`
  1.5. Headless-сборка с релизными define (`dotnet build client.sln` и WebGL через `/deploy-client` без выкладки) — ContainerGenerator не должен ругаться на отсутствующие регистрации

**2. Исследование статики**
  2.1. Восстановить, какая была проблема с MCP: история коммитов выше, skill `agent-play`, handoff `foundation_port/N4`
  2.2. Проверить варианты без статики и записать вывод с плюсами и минусами:
    - MCP-инструменты получают сервисы матча из живого контейнера через `ContainerRegistryDebug.Roots` (редакторский реестр контейнеров, `tools/framework/client/core/Runtime/Tools/Container/Abstract/ContainerRegistryDebug.cs`) — есть ли там разрешение сервисов, а не только диагностика;
    - один статический «якорь» на всё (`IGameAgentAccess` за одним статическим полем) вместо двух классов со статическими полями и методами;
    - оставить как есть с обоснованием.
  2.3. Итог исследования — в этот файл (раздел «Результат») и строкой в `.claude/docs/GAMEPLAY.md` или skill `agent-play`, чтобы следующий ревьюер видел, почему статика

**3. По результату исследования**
  3.1. Если статика остаётся: свести поверхность к минимуму (`GameCheatsBridge.IsActive` — приватный сеттер, P6, `GameCheatsWindow.cs:19`), убрать защитные `IsActive == false || _connection == null` там, где их заменяет fail fast (`GameAgentBridge.cs:129`, `:198`, `:237`, `:259`, `:326`, `:370`, `:415`, `:441`)
  3.2. Если статика уходит: перевести `GameAgentMcpTools` и `GameCheatsEditorWindow` на выбранный доступ
  3.3. По одному типу на файл (P11): `GameAgentBridge.cs` (бридж + `GameAgentService`), `GameCheatsWindow.cs` (бридж + `GameCheatsService`); стиль скобок привести к Allman, как в остальном коде

**4. Проверка**
  4.1. `/agent-play`: партия против бота через MCP-инструменты (`game_start_vs_bot`, `game_open`, `game_use_card`, `game_end_turn`) работает как раньше
  4.2. Окно читов в редакторе работает
  4.3. В релизной WebGL-сборке нет типов `GameAgentBridge` / `GameCheatsBridge` (проверить по `il2cpp` метаданным или по отсутствию символов)

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Services/GameAgentBridge.cs` | статический бридж агента + `GameAgentService` |
| `client/Assets/GamePlay/Services/GameCheatsWindow.cs` | статический бридж читов + `GameCheatsService` |
| `client/Assets/GamePlay/Services/AgentObservationHandler.cs` | приём наблюдений от сервера |
| `client/Assets/GamePlay/Editor/Agent/GameAgentMcpTools.cs` | MCP-инструменты агента (статические) |
| `client/Assets/GamePlay/Editor/Agent/McpForUnityToolAttribute.cs` | заглушка атрибута без `MCP_FOR_UNITY` |
| `client/Assets/GamePlay/Editor/GameCheatsEditorWindow.cs` | окно читов |
| `client/Assets/GamePlay/Loop/GamePlayScopeExtensions.cs` | регистрация сервисов (`:107-111`) |
| `client/Assets/GamePlay/Services/GamePlayServicesExtensions.cs` | регистрация обработчика наблюдений (`:21`) |
| `tools/framework/client/core/Runtime/Tools/Container/Abstract/ContainerRegistryDebug.cs` | живые контейнеры в редакторе |
| `tools/scripts/game-agent.py` | CLI агента поверх MCP |

### Документация к прочтению
- `.claude/skills/agent-play/SKILL.md` — как агент играет и какие инструменты зовёт
- `tools/framework/.claude/docs/COMMON_CONTAINER.md` — регистрация, условные регистрации, ContainerGenerator
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P6, P8, P11, P12 (editor-only код в Editor/Tools)
- `tools/framework/.claude/docs/CODE_STYLE_FULL.md` — исключения для статики и сеттеров
- память: Headless client build validates DI; Unity MCP is stdio only

### Риски
- ContainerGenerator генерирует контейнер по регистрациям: условная регистрация должна давать валидный граф в обоих вариантах define; проверить обе сборки.
- `[AutoStaticsCleanup]` на бриджах завязан на очистку статики при выключенном domain reload: при переносе в другую сборку атрибут не потерять.
- Сервер в бот-матче `LastManStandingTurnBased` шлёт наблюдения человеку: без обработчика в релизе клиент не должен падать на неизвестной команде.

### Результат

**Откуда статика (2.1).** В спеке `agent_play` (`699d281f`, `docs/tasks/current/agent_play/spec.md`, решение 9) записано: «The runtime API is `GameAgentBridge` (same pattern as `GameCheatsBridge`). Editor `[McpForUnityTool]` methods are thin wrappers». То есть статику скопировали с читов, отдельной проблемы MCP со статикой в истории нет. «Проблема с MCP», которую помнит пользователь, — другая: Coplay не публикует инструменты с параметрами в `tools/list` (в stdio то же: видны только `game_start_vs_bot`, `game_status`, `game_legal_plays`), поэтому их зовут по имени через `execute_custom_tool` / `game-agent.py`. На статику это не влияет.

**Что требует статики.** MCP for Unity 10.3.0 (`CommandRegistry.RegisterCommandType`) ищет у класса с `[McpForUnityTool]` только `public static HandleCommand(JObject)` и вызывает `method.Invoke(null, ...)`: экземпляра, фабрики или контейнера нет. Окно читов — `EditorWindow`, тоже вне контейнера. Значит, точка входа статическая всегда; вопрос только в том, где лежит состояние матча.

**Варианты (2.2).**
- Живой контейнер через `ContainerRegistryDebug.Roots`: отвергнут. Там `IContainerDiagnostics` — только диагностика (имя, дети, `RegistrationInfo` с типами и слотами, ассеты, аллокации); ссылок на экземпляры и `Resolve` нет, и в релизе без `UNITY_EDITOR`/`DEBUG` реестр пуст. Чтобы так работало, нужен новый API во фреймворке (диагностика -> `IContainer`), поиск скоупа матча по дереву по имени типа и опора инструментов на внутренности контейнера. Плюс: ноль статики в игре. Минус: правка фреймворка ради редакторского инструмента, хрупкий поиск, обработчику наблюдений всё равно нужен адресат в скоупе.
- Один статический якорь: выбран. Состояние и логика — обычные сервисы скоупа матча (`GameAgent`, `AgentObservations`, `AgentHandCards`, `AgentBoardView`; `GameCheats`), обработчик `AgentObservationHandler` получает `AgentObservations` из конструктора. Статика — одно поле на фичу: `GameAgentAccess.Current` (`IGameAgent`) и `GameCheatsAccess.Current` (`IGameCheats`), ставится в `OnSetup` и снимается на lifetime скоупа; `Require()` бросает, если матча нет (вместо прежних `IsActive == false || _connection == null`). Плюсы: ожидания и последнее наблюдение умирают со скоупом, нет проверок на null, сервисы тестируемы, поверхность статики — одно свойство. Минус: всё ещё глобальное поле (два матча одновременно — исключение в `Attach`).
- Оставить как есть: отвергнут — два статических класса по 100-500 строк с состоянием матча, публичный сеттер `IsActive`, защитные проверки в каждом методе.

**Сборка.** Символ — `UNITY_EDITOR || DEVELOPMENT_BUILD`, своего define не нужно: и редактор, и dev-сборка на устройстве пользуются одним и тем же. Классы агента и читов под `#if`, `AddGameAgent` / `AddGameCheats` компилируются всегда, их тело под `#if`. Релизная сборка `GamePlay` (define без `UNITY_EDITOR`) собирается, ContainerGenerator не ругается, в dll нет `GameAgent`, `GameAgentAccess`, `AgentObservations`, `GameCheats`, `GameCheatsAccess`, `CellInspect` — только пустые `AddGameAgent` / `AddGameCheats`. Если релизный клиент всё же получит `SharedAgentObservation`, `NetworkCommandsDispatcher` залогирует `No command for ...` (исключение подписчика, клиент не падает); сервер шлёт наблюдения только в `LastManStandingTurnBased`, который запускает только `GameMock`.

**Инспекция клетки.** Переехала в инструмент агента: `CellView.Inspect()` удалён, `CellInspect` — неизменяемый DTO в `client/Assets/GamePlay/Agent` (только dev-сборка), строит его `AgentBoardView` из `IBoardCell` (`State`, `Effects.Active`) и нового `IBoardCell.PlayingAnimation` (бывший `CellView.AnimatorKind`, `IsAnimating` удалён). Касты к `CellView` ушли. Поле `Active` (`isActiveAndEnabled`) убрано: клетки матча не выключаются. Для `public_setters` 4.1: `CellInspect` уже без сеттеров; для `board_cell_effects_state` 4.3: эффекты читает `AgentBoardView.Inspect`.

**Ещё.** `GameAgentMcpTools.cs` разрезан по файлу на инструмент (`Editor/Agent/Tools`, пункт 2.3 `large_files_split` сделан здесь). `CheatCardInfo` — `readonly struct`. `GameAgentBridge.GetState(true)` с блокирующим `GetResult()` и неиспользуемая перегрузка `UseCard(Guid, ...)` удалены.

### Живая проверка (2026-11-25, поколение 2)
- 4.1: GameMock mode 31, `game_start_vs_bot` -> active; `game_wait_turn`, `game_legal_plays`, `game_open 8 8` (Safe, каскад), `game_use_card CoinToss` (+2 moves), `game_end_turn` (бот сыграл ход) - через `batch_execute` в stdio. Три входа в Play подряд - `GameAgentAccess.Attach` / `GameCheatsAccess.Attach` не бросали (GameMock строит один матч на Play).
- Оракул: `game_get_state oracle=true` против бота - `HasMine` закрытых клеток и типы руки бота видны; без оракула рука бота `?`.
- 4.2: кнопки окна `Tools/Game Cheats` (Mana = 20, Turns = 20, Health +1, карты Frost / Smoke / Fog of War / Blackout) - сервер выполнил: Mana 20/20, MovesMax 20, 4 карты в руке; `Refused` в логе сессии 0. Вне матча кнопка бросает `Not in a match: start a game first`. Успешный чит сервер не логирует (только `[Cheat] Refused`).
- Шаг 1 (7.2): Frost / Smoke / Fog / Blackout на доске бота - `game_inspect_cell` даёт `Effects` (`Frost`, `Smoke`, `Fog`, `Blackout`), совпадает с сервером; клетки, сменившие taken -> free за ход бота, без эффектов; клетки без смены сохраняют эффект. Inspect в одном batch с `game_use_card` видит `[]` (вид обновляется кадром позже).
- 7.3 не проверяемо вживую: `MenuDecks.RegisterPreviewHover` начинается с `return;` (34402b67, 2026-08-27), hover превью выключен. Меню (Startup -> Menu) стартует без ошибок.
- Editor.log за все сценарии: ни одной ошибки/исключения игры.
