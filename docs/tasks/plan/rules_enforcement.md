## Задача: Правила кода проверяет инструмент, а не дисциплина

### Цель
- Форматирование по `.editorconfig` (скобки Allman, отступы) проверяется автоматически.
- Свои правила проверяются анализаторами Roslyn:
  - публичный сеттер вне исключений `CODE_STYLE_FULL.md:85-93`;
  - файл рантайма или editor-инструмента длиннее 300 строк;
  - больше одного типа верхнего уровня в файле (кроме `IX` + `X`, `X` + `XExtensions`);
  - кириллица в комментарии;
  - `lock` на экземпляре `ILifetime` вне самого `Lifetime`.
- Проверки стоят в гейте: skill `validate`, `tools/scripts/run-tests.sh` (его запускает `/deploy-client`) и CI бэкенда.

### Контекст
- Из обсуждения оценки (2026-11-25): для 9+ нужна инженерная зрелость — «нарушение собственных правил» перестаёт быть находкой, когда правила проверяет сборка.
- `.editorconfig` уже требует Allman (`csharp_new_line_before_open_brace`, `.editorconfig:13`, `client/.editorconfig:13`), но `GameAgentBridge.cs` и `GameCheatsWindow.cs` написаны в K&R — проверка не запускается.
- Во фреймворке уже есть механизм Roslyn-сборок для Unity: `tools/framework/client/core/Analyzers/ContainerGenerator.dll` из `Source~/ContainerGenerator`. Анализаторы правил — рядом (`Source~/Analyzers` → `Analyzers/*.dll`). Правила общие для всех игр (`CODE_STYLE_FULL.md` во фреймворке), поэтому анализаторы — во фреймворке: релиз фреймворка и указатель здесь.
- Headless `dotnet build client.sln` уже запускает ContainerGenerator — анализаторы пойдут той же дорогой.

### Шаги реализации

**1. Форматирование**
  1.1. `dotnet format whitespace` / `style` с `--verify-no-changes` по `client.sln` и `backend/backend.slnx` — скрипт `tools/scripts/check-format.sh` [новый файл]
  1.2. Один раз отформатировать текущий код отдельным коммитом (без изменений логики)
  1.3. Вызов в `tools/scripts/run-tests.sh` и в `.github/workflows/ci.yml` (бэкенд)

**2. Анализаторы правил (фреймворк)**
  2.1. Проект анализаторов — `tools/framework/client/core/Source~/Analyzers` [новый проект], сборка в `tools/framework/client/core/Analyzers/` с меткой `RoslynAnalyzer` в `.meta`, как у `ContainerGenerator.dll`
  2.2. Правила с кодами (`FWR001`…): публичный сеттер (с исключениями `[MemoryPackable]`, `[Serializable]` для `JsonUtility`, Blazor `[Parameter]`, атрибут, `override`), размер файла (без сгенерированного кода, тестов, бенчмарков), один тип на файл, кириллица в комментарии, `lock` на `ILifetime`
  2.3. Тесты анализаторов — по образцу `Source~/ContainerGenerator.Verify`
  2.4. Подключение в бэкенде — `backend/Directory.Build.props` (ссылка на тот же проект анализаторов)
  2.5. Уровень: сначала `warning` и подсчёт находок, после задач `public_setters`, `large_files_split`, `comments_language` — `error`

**3. Гейт**
  3.1. Skill `validate` вызывает форматирование и анализаторы — `.claude/skills/validate/SKILL.md`
  3.2. `run-tests.sh` падает на нарушениях — `tools/scripts/run-tests.sh`
  3.3. Описать в `.claude/docs/TESTING.md`

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `.editorconfig`, `client/.editorconfig` | правила форматирования |
| `tools/framework/client/core/Source~/ContainerGenerator` | образец Roslyn-проекта для Unity |
| `tools/framework/client/core/Analyzers/ContainerGenerator.dll.meta` | образец подключения dll в Unity |
| `tools/framework/.claude/docs/CODE_STYLE_FULL.md` | правила и исключения |
| `tools/scripts/run-tests.sh` | локальный гейт |
| `.github/workflows/ci.yml` | CI бэкенда |
| `backend/Directory.Build.props` | общие настройки сборки бэкенда |

### Документация к прочтению
- `tools/framework/.claude/docs/CODE_STYLE_FULL.md` — все проверяемые правила
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P6, P11
- `tools/framework/CLAUDE.md` — правила изменений во фреймворке и релиза
- skill `update-framework` — как игра получает релиз фреймворка
- `.claude/docs/TESTING.md` — гейт тестов

### Риски
- Анализатор во фреймворке включается во всех играх сразу: начинать с `warning`, иначе другие игры перестанут собираться.
- Unity компилирует анализаторы только под свою версию Roslyn: целевой `Microsoft.CodeAnalysis` — как у `ContainerGenerator`.
- `dotnet format` по Unity-сгенерированным csproj может видеть не те файлы: проверить список и исключить `Plugins`, `Packages`, `*.g.cs`.
- Порядок: эта задача ставит `error` только после задач, которые убирают текущие нарушения.
