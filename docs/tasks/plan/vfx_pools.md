## Задача: Пулы для VFX и часто создаваемых объектов

### Цель
- Заменить `Instantiate` / `Destroy` на пул для объектов, которые создаются много раз за матч: линии ZipZap, всплывающий текст, VFX превью карт в меню.
- Выход из пула завязан на lifetime (P2), возврат гарантирован при отмене.

### Контекст
- Найдено на код-ревью (2026-11-25): линии ZipZap создаются и уничтожаются на каждый сегмент цепочки (`CardZipZapAction.cs:117`, `:130`).
- Принципы (P3) называют `PrefabPool<T>` стандартным способом; в этой игре его нет, аналог есть в pixel-swarm: `/projects/pixel-swarm/client/Assets/GamePlay/Services/Pools/PrefabPool.cs` с тестами `PrefabPoolTests.cs`.
- Одноразовые UI-списки меню (колоды, профиль, анлоки) пересобираются редко — в эту задачу не входят, если замеры не покажут обратного.

### Шаги реализации

**1. Утилита пула**
  1.1. Решить место: перенести `PrefabPool<T>` из pixel-swarm во фреймворк (`tools/framework/client/core`, общий для игр — релиз фреймворка) или скопировать в игру — `/projects/pixel-swarm/client/Assets/GamePlay/Services/Pools/PrefabPool.cs`
  1.2. Пул отдаёт инстанс с lifetime выдачи; инжект (`IViewInjector.Inject`) один раз при создании инстанса

**2. Фабрика VFX карт**
  2.1. `ICardVfxFactory.Create` → выдача из пула по префабу с lifetime — `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardVfxFactory.cs`
  2.2. Тот же контракт в меню-превью — `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewVfxFactory.cs`
  2.3. ZipZap: вместо списка линий и `Object.Destroy` в `finally` — возврат в пул по lifetime — `client/Assets/GamePlay/Cards/Entities/Actions/ZipZap/CardZipZapAction.cs:102-132`
  2.4. Проверить остальных потребителей `ICardVfxFactory` (сейчас только ZipZap) — `client/Assets/GamePlay/Loop/GamePlayScopeExtensions.cs:68` (`Injectable<ZipZapLine>`)

**3. Всплывающий текст**
  3.1. `Instantiate` / `Destroy` → пул — `client/Assets/GamePlay/Services/FloatingText/GameFloatingText.cs:92`, `:111`

**4. Проверка**
  4.1. До изменений: замер «GC Allocated In Frame» через ProfilerRecorder на цепочке ZipZap и каскаде с всплывающим текстом (Editor), после — сравнить
  4.2. Тест пула (выдача, возврат по lifetime, повторная выдача без `Instantiate`) — рядом с пулом [новый файл]
  4.3. Сыграть ZipZap в матче и в превью меню, проверить, что линии не остаются на доске после отмены (выход из матча во время цепочки)

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardVfxFactory.cs` | фабрика VFX матча |
| `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewVfxFactory.cs` | фабрика VFX превью |
| `client/Assets/GamePlay/Cards/Entities/Actions/ZipZap/CardZipZapAction.cs` | главный потребитель |
| `client/Assets/GamePlay/Services/FloatingText/GameFloatingText.cs` | всплывающий текст |
| `/projects/pixel-swarm/client/Assets/GamePlay/Services/Pools/PrefabPool.cs` | аналог для образца |

### Документация к прочтению
- `tools/framework/.claude/docs/ARCHITECTURE_PATTERNS.md` — где живут общие утилиты (P14)
- `tools/framework/.claude/docs/COMMON_LIFETIMES.md` — возврат в пул по lifetime
- `tools/framework/.claude/docs/COMMON_CONTAINER.md` — `IViewInjector`, `Injectable<T>`
- `.claude/docs/GAMEPLAY.md` — синк карт
- память: Unity Mono allocation meter — `GC.GetAllocatedBytesForCurrentThread` в Editor = 0, мерить ProfilerRecorder

### Риски
- Инстанс из пула сохраняет состояние прошлой выдачи (анимация, позиция, цвет): `Show` обязан сбрасывать всё.
- Перенос пула во фреймворк — это релиз фреймворка и коммит указателя в игре.
