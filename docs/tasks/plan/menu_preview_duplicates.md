## Задача: Дубли превью карт в меню (P13)

### Цель
- Убрать копии игровых классов в превью карт меню: `MenuBoardCellsAnimator` (почти копия `BoardCellsAnimator`) и повтор `CardVfxFactory` в `MenuPreviewVfxFactory`.
- Оставить в меню только адаптеры, которые действительно отличаются (контекст игры, камера, якорь VFX).

### Контекст
- Из обсуждения оценки (2026-11-25): логика, повторённая в двух местах, — прямое нарушение P13, ревьюер это находит сравнением файлов.
- `MenuBoardCellsAnimator` отличается от `BoardCellsAnimator` источником доски (`IMenuBoard.Board` вместо `IGameContext.GetPlayer(target).Board`) и отсутствием звука. Но меню уже регистрирует `MenuPreviewGameContext` как `IGameContext` (`client/Assets/Menu/Common/MenuScopeExtensions.cs:100-102`), а он отдаёт игрока с доской меню на любой `GetPlayer` (`client/Assets/Menu/Decks/Preview/Sync/MenuPreviewGameContext.cs:10-18`) — игровой аниматор может работать в меню как есть.
- `MenuPreviewVfxFactory` повторяет создание и инжект VFX `CardVfxFactory`, отличаясь родителем инстансов (якорь под доской меню).
- Пересечения: `vfx_pools.md` (обе фабрики переходят на пул), `board_cell_interface.md` (убирает касты в обоих аниматорах), `error_handling_consistency.md` (шаг 1.4 по `MenuBoardCellsAnimator`).

### Шаги реализации

**1. Аниматор клеток**
  1.1. Решить про звук: превью беззвучно намеренно или нет. Если беззвучно — звук аниматора через отдельную зависимость (`IBoardCellsSounds` или аналог) с беззвучной реализацией в меню; если звук нужен — просто переиспользовать
  1.2. Зарегистрировать `BoardCellsAnimator` в скоупе меню вместо `MenuBoardCellsAnimator` — `client/Assets/Menu/Common/MenuScopeExtensions.cs:113-114`
  1.3. Удалить `client/Assets/Menu/Decks/Preview/Sync/MenuBoardCellsAnimator.cs` (grep вызовов до удаления)

**2. Фабрика VFX**
  2.1. Общая фабрика с родителем, переданным при регистрации (игра — свой transform, меню — якорь под доской), вместо двух классов — `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardVfxFactory.cs`, `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewVfxFactory.cs`
  2.2. Якорь меню — из префаба доски, а не `new GameObject` (P3) — `MenuPreviewVfxFactory.cs:41-50`
  2.3. Делать вместе с `vfx_pools.md` или после неё, чтобы не переписывать фабрики дважды

**3. Остальные адаптеры превью**
  3.1. Проверить `MenuPreviewGameCamera`, `MenuPreviewGamePlayer`, `MenuPreviewGameContext` на повтор игровой логики: оставить, если это адаптеры интерфейсов — `client/Assets/Menu/Decks/Preview/Sync/`

**4. Проверка**
  4.1. Превью всех групп карт в меню колод, включая ZipZap и карты с эффектами клеток
  4.2. `dotnet build client.sln` — DI меню собирается

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `client/Assets/Menu/Decks/Preview/Sync/MenuBoardCellsAnimator.cs` | копия аниматора, удаляется |
| `client/Assets/GamePlay/Boards/Cells/BoardCellsAnimator.cs` | игровой аниматор, переиспользуется |
| `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewGameContext.cs` | контекст превью, отдаёт доску меню |
| `client/Assets/Menu/Decks/Preview/Sync/MenuPreviewVfxFactory.cs` | вторая фабрика VFX |
| `client/Assets/Menu/Common/MenuScopeExtensions.cs` | регистрации превью (`:100-114`) |

### Документация к прочтению
- `tools/framework/.claude/docs/COMMON_CONTAINER.md` — регистрация с параметром, скоупы
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P3, P13, P14
- `.claude/docs/GAMEPLAY.md` — синк карт

### Риски
- Порядок с `board_cell_interface.md`, `vfx_pools.md`, `error_handling_consistency.md`: все четыре трогают аниматоры и фабрики. Разумный порядок: `board_cell_interface` → эта задача → `vfx_pools` → `error_handling_consistency`.
