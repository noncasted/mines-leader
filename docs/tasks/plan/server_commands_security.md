## Задача: Безопасность серверных команд

### Цель
- Чит-команды (`CardAddCheat`, `ChangeManaCheat`, `EndMatchCheat` и ещё 12) не должны выполняться в матчах реальных игроков: сейчас любой клиент PvP-сессии может добавить себе карты, ману, здоровье или завершить матч.
- Режим «oracle» наблюдения агента (выдача `HasMine` по закрытым клеткам) не должен включаться для обычного PvP одним флагом режима.
- Отказ выполнить запрещённую команду явный (ошибка в ответ и запись в лог сессии), а не молчаливый.

### Контекст
- Найдено на код-ревью проекта (2026-11-25), отмечено как критичное: игра соревновательная, сервер решает всё, клиенту доверять нельзя.
- Читы нужны в разработке: окно читов в редакторе (`GameCheatsEditorWindow`), `GameCheatsBridge`, agent play против бота. Их нельзя просто удалить.
- В кластере уже есть игровые флаги `IGameFlags` поверх `IClusterFeatures`, по тому же образцу сделан `SnapshotDiffGuardEnabled`; флаги и карточки консоли регистрируются в `ConsoleGateway/Program.cs`.
- Клиентская часть (статические бриджи в релизной сборке) — отдельная тема в задаче `error_handling_consistency`, здесь только сервер.

### Шаги реализации

**1. Ограничить чит-команды**
  1.1. Вынести регистрацию 15 читов из `AddGameCommands` в отдельный `AddCheatCommands` — `backend/Game/GamePlay/Commands/GameCommandsExtensions.cs`
  1.2. Решить источник разрешения: игровой флаг `Cheats` в `IGameFlags` (по образцу `SnapshotDiffGuard`) и/или окружение Development; регистрировать `AddCheatCommands` только при разрешении, или регистрировать всегда, а проверять в общем базовом классе чит-команды — `backend/Cluster.Game/State/IGameFlags.cs`, `backend/Game/Global/SessionFactory.cs:127`, `:227`
  1.3. Если проверка в рантайме: общий базовый класс `CheatCommand<T>` над `GameCommand<T>`, отказ — ошибка ответа + `ISessionLogger` — `backend/Game/GamePlay/Commands/CheatCommands.cs`, `backend/Game/GamePlay/Commands/Common/GameCommand.cs`
  1.4. Показать флаг в консоли — `backend/Orchestration/ConsoleGateway/Program.cs`

**2. Ограничить oracle наблюдения агента**
  2.1. Привязать oracle к матчу против бота / сессии агента или к флагу кластера, а не к `GameModeOptions.LastManStandingTurnBased.IncludeOracle` — `shared/Configs/GameModeOptions.cs:50`, `backend/Game/GamePlay/Agent/AgentObservationPublisher.cs:43-61`
  2.2. Проверить, что `RequestAgentObservationCommand` / `RequestAgentLegalPlaysCommand` в PvP не отдают скрытого состояния соперника — `backend/Game/GamePlay/Commands/RequestAgentObservationCommand.cs`, `backend/Game/GamePlay/Agent/AgentObservationBuilder.cs:332`

**3. Тесты**
  3.1. Тест: чит-команда в PvP-сессии без флага отклоняется и не меняет состояние; с флагом выполняется — `backend/Tools/Tests/Game/` [новый файл — добавить в csproj тестов, если он не подхватывает по маске]
  3.2. Тест: наблюдение в PvP не содержит `HasMine` закрытых клеток — там же

**4. Проверить потребителей**
  4.1. Окно читов редактора и agent play работают при включённом флаге локально — `client/Assets/GamePlay/Services/GameCheatsWindow.cs`, `client/Assets/GamePlay/Editor/GameCheatsEditorWindow.cs`, `tools/scripts/game-agent.py`

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `backend/Game/GamePlay/Commands/GameCommandsExtensions.cs` | регистрирует читы вместе с обычными командами (`:25-39`) |
| `backend/Game/GamePlay/Commands/CheatCommands.cs` | сами чит-команды, без проверок |
| `backend/Game/Global/SessionFactory.cs` | создание PvP (`:127`) и бот-сессий (`:227`) |
| `backend/Cluster.Game/State/IGameFlags.cs` | игровые флаги кластера, образец `SnapshotDiffGuard` |
| `backend/Game/GamePlay/Agent/AgentObservationPublisher.cs` | гейт oracle по конфигу режима |
| `shared/Configs/GameModeOptions.cs` | `IncludeOracle` |
| `shared/Game/Cheats/GameCheatContexts.cs` | протокол читов (теги 1025+) |

### Документация к прочтению
- `tools/framework/.claude/docs/COMMON_ORLEANS.md` — сервисы и флаги кластера
- `.claude/docs/GAMEPLAY.md` — сессия матча, команды, бот
- `.claude/docs/TESTING.md` — запуск тестов бэкенда (exe с `--filter-class`)
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P8 (fail fast), P13 (без мёртвого кода)

### Риски
- Если команда не зарегистрирована, проверить, как сессия реагирует на неизвестный контекст (ошибка ответа или разрыв соединения): клиент окна читов не должен падать.
- Протокол (`MemoryPackUnion` теги читов) не трогать без нужды: изменение меняет `ProtocolHash`.
- Тестовый кластер может полагаться на читы в сценариях: найти вызовы до изменения.
