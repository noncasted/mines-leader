## Задача: Переделка SnapshotReceiver

### Цель
- Убрать опрос очереди каждый кадр (`UniTask.Yield` в цикле на всё время матча): цикл ждёт сигнала о новой записи (P2).
- Неожиданная ошибка обработчика не глотается с продолжением цикла: fail fast (P8), рассинхрон должен быть виден.
- Контракт немедленного пути явный: `handler.Invoke(record)` там не ожидается. Сейчас это безопасно, потому что `Resolver.Handle` и `BoardSnapshotHandler.Handle` синхронные (`ISnapshotHandler.cs:39`), но асинхронный обработчик потеряет исключение.
- Запись без обработчика — ошибка во всех путях, а не только в цикле.

### Контекст
- Найдено на код-ревью (2026-11-25), выделено пользователем в отдельную задачу (не входит в `error_handling_consistency`).
- Поведение очереди, которое нужно сохранить:
  - флаги доски применяются сразу, остальные записи доски — в очередь (`:92-116`);
  - запись раунда того же игрока применяется сразу, смена игрока ждёт очереди, чтобы стопка не сбросилась посреди хода (`:66-76`);
  - ресурсы игрока идут через очередь после анимации действия (`:59-62`);
  - отмена lifetime матча во время показа записи (карта летит) завершает цикл без ошибки (`:152-156`).
- Обработчики регистрируются через `AddSnapshotHandler<THandler, TRecord>` — `client/Assets/GamePlay/Services/Sync/ISnapshotHandler.cs:16`, список в `GamePlaySyncExtensions.cs:10-23` и `GamePlayScopeExtensions.cs:104-105`.

### Шаги реализации

**1. Эталон (P10)**
  1.1. Тесты очереди из `client_tests.md` (шаг 4) на текущем коде — зелёные

**2. Цикл без опроса**
  2.1. Сигнал при `Enqueue` (`UniTaskCompletionSource`, пересоздаваемый после опустошения очереди, или канал UniTask) вместо `if (_queue.Count == 0) await UniTask.Yield()` — `client/Assets/GamePlay/Services/Sync/SnapshotReceiver.cs:132-162`
  2.2. Ожидание сигнала отменяется lifetime скоупа

**3. Ошибки**
  3.1. `catch (Exception)` с `Debug.LogError` и продолжением → решить политику: пробросить (матч падает явно) или завершить матч с ошибкой и отчётом в телеметрию; не продолжать молча — `SnapshotReceiver.cs:157-160`
  3.2. Сохранить `catch (OperationCanceledException) when (lifetime.IsTerminated)` — `:152-156`

**4. Немедленные пути**
  4.1. `HandleRecordImmediately` и `HandleBoardRecordImmediately`: явный `Forget` с логированием исключения (или проверка, что вернувшийся UniTask уже завершён) вместо брошенного результата `handler.Invoke` — `SnapshotReceiver.cs:88`, `:129`
  4.2. Нет обработчика → исключение, как в цикле — `:85-86`, `:120-121`

**5. Проверка**
  5.1. Тесты очереди зелёные; матчи TimeLimited и LastManStandingTurnBased против бота: флаги, каскады, смена хода, выход из матча во время анимации карты

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Services/Sync/SnapshotReceiver.cs` | очередь и цикл |
| `client/Assets/GamePlay/Services/Sync/ISnapshotHandler.cs` | регистрация обработчиков, `Resolver` |
| `client/Assets/GamePlay/Services/Sync/GamePlaySyncExtensions.cs` | список обработчиков |
| `client/Assets/GamePlay/Services/Sync/IReceivedSnapshots.cs` | событие получения снапшота |
| `client/Assets/GamePlay/Services/GamePlayServicesExtensions.cs` | регистрация `SnapshotReceiver` (`:17-18`) |

### Документация к прочтению
- `tools/framework/.claude/docs/API_DESIGN_FULL.md` — UniTask, `Forget` / `NoAwait`
- `tools/framework/.claude/docs/COMMON_LIFETIMES.md` — отмена по lifetime
- `tools/framework/.claude/docs/CODE_STYLE_FULL.md` — где допустим catch
- `.claude/docs/GAMEPLAY.md` — снапшоты и синхронизация

### Риски
- Порядок «флаг сразу, остальное в очереди» на доске соперника показывает флаг раньше каскада от предыдущего действия. Состояние сходится (сервер не даст флаг на открытую клетку), но порядок не менять без теста.
- Проброс исключения из цикла завершит обработку снапшотов до конца матча — согласовать политику (шаг 3.1) с пользователем.
