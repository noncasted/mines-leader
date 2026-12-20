## Задача: Обновление документации

### Цель
- README описывает текущий стек и решения, а не прежние (Unity 6, URP, Addressables).
- Документы архитектуры в `docs/obsidian/architecture` не противоречат коду после перехода на Unity 7000, свой 2D SRP и ContentBundle.

### Контекст
- Найдено на код-ревью (2026-11-25): README первым попадается новичку и вводит в заблуждение.
- Факты на сегодня (проверить в коде, не по памяти): Unity `7000.0.0a10` (`client/ProjectSettings/ProjectVersion.txt`); URP удалён, свой 2D SRP (2026-10-21); Addressables удалены, контент на ContentBundle (фреймворк 0.9, 2026-11-17); фреймворк — сабмодуль `tools/framework`, текущая версия 0.13.x.
- Git LFS пока не решён — в документацию не вносить.
- `docs/obsidian/architecture/client-common.md` сейчас изменён в рабочей копии (незакоммиченная работа): не перезаписывать, вносить правки поверх.

### Шаги реализации

**1. README**
  1.1. Таблица стека: версия Unity, SRP, контент, фреймворк — `README.md:29`
  1.2. Абзац «Small WebGL build» (embedded URP, 8.0 → 6.0 MB) — актуальный размер и способ — `README.md:54`; цифры взять из `docs/obsidian/architecture/client-webgl-build-size.md` и последнего деплоя
  1.3. «Generated DI container», «Layout» — сверить с текущими скоупами и папками, добавить `tools/framework` — `README.md:52`, `:56-63`

**2. Архитектурные документы**
  2.1. Найти упоминания Addressables / URP / Unity 6 и сверить с кодом — `docs/obsidian/architecture/client-webgl-build-size.md`, `client-dev-tools.md`, `client-common.md`

**3. Документы агента**
  3.1. Проверить упоминания Addressables / URP в `.claude/docs/CLAUDE_MISTAKES.md` — пометить как устаревшие или удалить (P13)

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `README.md` | главный устаревший документ |
| `client/ProjectSettings/ProjectVersion.txt` | версия Unity |
| `docs/obsidian/architecture/client-webgl-build-size.md` | размер сборки, URP/Addressables |
| `docs/obsidian/architecture/client-common.md` | изменён в рабочей копии |
| `docs/obsidian/architecture/client-dev-tools.md` | упоминания удалённого стека |
| `.claude/docs/CLAUDE_MISTAKES.md` | упоминания удалённого стека |

### Документация к прочтению
- `tools/framework/.claude/docs/CONTENT.md` — ContentBundle, что заменило Addressables
- `client/deploy/README.md` — деплой WebGL, актуальные шаги

### Риски
- Прозу в `docs/obsidian` пишут на русском (Obsidian, Russian) — не переводить.
- Не затереть незакоммиченные правки в `client-common.md`.
