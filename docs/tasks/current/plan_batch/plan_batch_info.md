---
task: plan_batch
status: done
phase: complete
created: 2026-11-25
updated: 2026-11-25
total_steps: 18
completed_steps: [3, 1, 16a, 2, P, 14, 5, 4, 6, 7, 8, 9, 10, 11, 15, 17a, 12, 13, 17b, 16b-1, 16b-2, 16b-3]
blocked_steps: []
---

## Задача: пакет из 15 задач код-ревью (2026-11-25)

### Что я хочу

Пользователь запустил `/orchestrate` над 15 планами из `docs/tasks/plan/`, составленными по итогам код-ревью и
обсуждения оценки проекта 2026-11-25. Каждый план — самостоятельная задача со своими целями, шагами, ключевыми файлами,
документацией и рисками; требования каждой задачи — это её файл плана целиком, он не копируется сюда, а читается агентом
шага. Планы `framework_review_migration.md` и `menu_preview_duplicates.md` в пакет не входят.

Планы: `agent_bridges`, `architecture_decisions`, `board_cell_effects_state`, `board_cell_interface`,
`board_cells_performance`, `client_tests`, `comments_language`, `docs_update`, `error_handling_consistency`,
`large_files_split`, `public_setters`, `rules_enforcement`, `server_commands_security`, `snapshot_receiver`, `vfx_pools`.

### Решения пользователя (2026-11-25)
- **Коммиты:** после проверки каждой задачи (шага графа) — локальный коммит в `main`, без push репозитория игры.
  Коммитить только свои файлы (`git add <пути>`), чужие незакоммиченные `client/Assets/Art/Game/Cells/Game_Cells_Flag_Show.aseprite*` не трогать.
- **SnapshotReceiver, неожиданное исключение обработчика:** завершить матч с ошибкой (выход из матча, понятный игроку)
  и отчёт в телеметрию; цикл не продолжается молча. Отмена по lifetime — без ошибки, как сейчас.
- **Чит-команды сервера:** разрешены только когда выполнены оба условия — игровой флаг `Cheats` в `IGameFlags`
  (по образцу `SnapshotDiffGuard`, переключатель в консоли) **и** окружение Development. Отказ — ошибка ответа + лог сессии.
- **Фреймворк:** `PrefabPool<T>` и Roslyn-анализаторы правил — во фреймворк; коммит и push в сабмодуле, релиз по
  правилам `tools/framework/CLAUDE.md`, затем коммит указателя в игре. Анализаторы включаются как `warning`.

### Решения оркестратора по умолчанию
- `agent_bridges` 1.1: символ `UNITY_EDITOR || DEVELOPMENT_BUILD`, если исследование не покажет причину для своего define.
- `public_setters` 4.2 (`SettingsSave`): методы-намерения, если формат сохранения совместим со старыми сохранениями;
  иначе — уточнить исключение в `CODE_STYLE_FULL.md` (фреймворк).
- `rules_enforcement` разбит на две части: 16a — проект анализаторов и их тесты во фреймворке (рано, параллельно);
  16b — подключение в Unity и бэкенде, форматирование, гейт (в конце, после переводов и чисток). Уровень `error` —
  только если после всех задач нарушений ноль; иначе warning и счёт в отчёте.
- `large_files_split` разбит на три шага: клиент, shared, бэкенд.

## План реализации

Шаги графа (подробности — в файле плана задачи; зависимости — в `plan_batch_orchestration.md`):

| Шаг | Задача (план) | Полоса | Статус |
|-----|---------------|--------|--------|
| 1 | board_cell_interface | клиент (редактор) | done (живая проверка отложена) |
| 2 | server_commands_security (без проверки окна читов в редакторе — она в шаге 4) | бэкенд | done |
| 3 | docs_update | доки | done |
| 4 | agent_bridges (+ проверка окна читов и agent play с флагом из шага 2) | клиент | done |
| 5 | client_tests | клиент | done |
| 6 | error_handling_consistency | клиент | done |
| 7 | snapshot_receiver | клиент | done |
| 8 | board_cells_performance | клиент | done (WebGL A/B не снят) |
| 9 | vfx_pools (пул во фреймворк) | клиент + фреймворк | done |
| 10 | public_setters | клиент | done |
| 11 | board_cell_effects_state | клиент | done |
| 12 | large_files_split — клиент | клиент | done |
| 13 | large_files_split — shared | клиент (shared компилируется клиентом) | done |
| 14 | large_files_split — бэкенд | бэкенд | done |
| 15 | architecture_decisions | доки + редактор (бенчмарк контейнера) | done |
| 16a | rules_enforcement — проект анализаторов и тесты | фреймворк | done |
| 17a | comments_language — бэкенд (worktree) | бэкенд | done |
| 17b | comments_language — клиент, shared, гард | клиент | done |
| 16b-1 | rules_enforcement — фреймворк: dll, заголовки генераторов, форки, LocalizationTable | фреймворк | done |
| 16b-2 | rules_enforcement — релиз, update-framework, бэкенд, счёт | все | done |
| 16b-3 | rules_enforcement — форматирование и гейт | все | done |

## Критерий готовности пакета
- Каждый шаг закрыт коммитом с evidence из его плана (тесты, сборка, сценарий) или помечен `blocked` с причиной.
- В конце: `tools/scripts/run-tests.sh` полностью зелёный, `dotnet build client.sln` без ошибок, сборка бэкенда без ошибок.
