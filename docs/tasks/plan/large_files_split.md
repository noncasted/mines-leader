## Задача: Разбить файлы больше 300 строк (P11)

### Цель
- Ни один файл рантайм-кода или editor-инструмента в клиенте, бэкенде и `shared` не превышает 300 строк; один тип верхнего уровня на файл (разрешены пары `IX` + `X`, `X` + `XExtensions`).
- Каждый файл режется по ответственности (P1), а не механически по строкам.

### Контекст
- Из обсуждения оценки (2026-11-25): ревьюер видит правило «300 строк» в `CLAUDE.md` / `ARCHITECTURE_PRINCIPLES.md` и десяток файлов больше — и снимает дважды: за размер и за расхождение с собственными правилами.
- Без лимита по правилу: сгенерированный код (каталоги в `client/Assets/Common/Internal/Runtime/Catalogues`, `*.g.cs`) и тесты. Бенчмарки — тоже не трогаем.
- `GameAgentBridge.cs` (507) режется в `agent_bridges.md`, здесь не трогать.
- Фреймворк (`tools/framework`) — отдельный репозиторий, вне задачи.

### Шаги реализации

**1. Эталон (P10)**
  1.1. Перед каждой разрезкой — зелёные тесты зоны (бэкенд: exe тестов с `--filter-class`, клиент: `run-tests.sh --skip-backend`); для разрезки без изменения поведения достаточно сборки и тестов

**2. Клиент**
  2.1. `client/Assets/GamePlay/Editor/GameCheatsEditorWindow.cs` (400, 2 типа, 17 методов) — секции окна в отдельные классы-панели
  2.2. `client/Assets/Meta/MetaLoop.cs` (344, 3 типа) — `IMetaConnection` и переподключение отдельно от первого подключения и загрузки реестров
  2.3. `client/Assets/GamePlay/Editor/Agent/GameAgentMcpTools.cs` (337, 24 типа) — по файлу на MCP-инструмент в папке `Editor/Agent/Tools` (согласовать с `agent_bridges.md`, если инструменты меняются там)
  2.4. `client/Assets/Menu/Decks/MenuDecks.cs` (330, 2 типа) — список колод, пул карт, редактор колоды

**3. Shared (протокол — осторожно)**
  3.1. `shared/Configs/CardConfigOptions.cs` (994, 78 типов) — по файлу на опции карты или на группу карт, рядом с картами
  3.2. `shared/Game/Snapshots/CardActionSnapshotRecord.cs` (498) и `shared/Game/Cards/ICardUsePayload.cs` (408) — `MemoryPackUnion` атрибуты и теги остаются на месте, в отдельные файлы уходят типы-наследники (`partial`)

**4. Бэкенд**
  4.1. `backend/Game/GamePlay/Bot/Actions/BotCellAction.cs` (454) — план открытия, выбор клетки, логирование решения
  4.2. `backend/Game/GamePlay/Context/MoveSnapshot.cs` (375, 32 метода) — запись по группам (доска, карты, ресурсы) через `partial` или отдельные писатели
  4.3. `backend/Game/GamePlay/Context/Rounds/TimeLimitedRound.cs` (373), `LastManStandingTurnBasedRound.cs` (356), `LastManStandingRound.cs` (336) — общий код раундов выделить один раз (P13), режимы оставить отдельными классами (P9)
  4.4. `backend/Orchestration/MetaGateway/Matchmaking/Matchmaking.cs` (363, 5 типов) — по типу на файл, очередь и подбор отдельно
  4.5. `backend/Game/GamePlay/Agent/AgentObservationBuilder.cs` (357) — представление игрока, доски, карт
  4.6. `backend/Game/GamePlay/CardPreviews/CardPreviewGenerator.cs` (348), `CardPreviewScenarios.cs` (342, данные сценариев) — сценарии по группам карт
  4.7. `backend/Game/Global/SessionFactory.cs` (323) — PvP и бот-сессия отдельными фабриками (P9)
  4.8. `backend/Orchestration/Extensions/ProjectsSetupExtensions.cs` (321) — по проекту/роли
  4.9. Новые `.cs` в бэкенде — проверить, подхватывает ли csproj файлы по маске; если нет, добавить вручную (CLAUDE.md, правило 6)

**5. Проверка**
  5.1. Повторный подсчёт: `find client/Assets backend shared -name '*.cs'` без `Plugins`, `bin`, `obj`, тестов, бенчмарков, `*.g.cs` и каталогов — ничего больше 300
  5.2. `ProtocolHash` не изменился после разрезки `shared` (типы и теги те же)
  5.3. Полный `tools/scripts/run-tests.sh`

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `shared/Configs/CardConfigOptions.cs` | самый большой: 994 строки, 78 типов |
| `backend/Game/GamePlay/Context/Rounds/*.cs` | три раунда с общим кодом |
| `client/Assets/Meta/MetaLoop.cs` | смешение подключения и загрузки |
| `shared/Protocol/ProtocolHash.cs` | проверка, что протокол не изменился |

### Документация к прочтению
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P1, P9, P11, P13
- `tools/framework/.claude/docs/CODE_STYLE_FULL.md` — размер и файлы
- `tools/framework/.claude/docs/COMMON_ORLEANS.md` — сериализация состояний при переносе типов
- `.claude/docs/TESTING.md` — запуск тестов бэкенда

### Риски
- Перенос типа с `[GenerateSerializer]` / `[Id]` или `MemoryPackable` в другой файл безопасен, перенос в другой namespace — нет (имена типов в сериализации): namespace не менять.
- Разрезка раундов пересекается с логикой боя и бота: только перенос кода, без изменения поведения, поведение — отдельными коммитами.
- Пересечение с `comments_language.md`: делать перевод комментариев до или после, но не одновременно в одних файлах.
