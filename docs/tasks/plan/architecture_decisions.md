## Задача: Записи архитектурных решений с цифрами

### Цель
- Короткие записи решений (ADR) по схеме «проблема → решение → цифры → цена», ссылки на них из раздела «Technical decisions» README.
- Решения, которые без объяснения выглядят как over-engineering или упущение, объяснены там, где их увидит ревьюер.

### Контекст
- Из обсуждения оценки (2026-11-25): ревьюер засчитывает объяснённый компромисс как плюс, необъяснённый — как минус. На ревью без объяснений были ошибочно засчитаны минусами: отсутствие LFS, Unity-тесты вне CI, статические бриджи; а свой DI / SRP / фреймворк выглядели как over-engineering.
- README на английском — записи тоже на английском (`docs/decisions/`), в отличие от `docs/obsidian` (русский). Пересечение с `docs_update.md`: она обновляет стек README, эта задача — раздел решений.
- Цифры, которые уже есть (проверить перед публикацией):
  - WebGL первая загрузка около 4.07 MB br (снимок 2026-11-17, деплой `71bc9726`), путь 8.02 → 6.32 MB (2026-09-11) и дальше;
  - свой SRP против URP на 7000: 4.08 + 1.22 MB против 4.31 + 1.47 MB (wasm + data, br), около −483 KB;
  - старт 1834 → 907 → 634 ms (2026-09-11);
  - урезанный MemoryPack.Core: −337 KB wasm.br.
- Цифры, которых нет и которые нужно снять: бенчмарк сгенерированного контейнера против VContainer (VContainer оставлен как эталон именно для этого: `tools/framework/client/core/Tests/Editor/Container/Benchmarks/`).
- Unity-тесты в CI не запускаются по причинам пользователя: долгий запуск на раннерах GitHub, слабые VM, лицензия, вероятно нет образов GameCI под `7000.0.0a10`; тесты гоняет `tools/scripts/run-tests.sh`, `/deploy-client` запускает его перед каждой выкладкой.
- LFS не используется: лимиты трафика LFS на GitHub, а объём `.git` (275 MB pack) — это история (бинарники Addressables около 105 MB, закоммиченные сборки `.wasm.br` около 56 MB), которую LFS бы не уменьшил.

### Шаги реализации

**1. Снять недостающие цифры**
  1.1. Бенчмарк контейнера: сгенерированный против VContainer (разрешение, создание скоупа, аллокации) — `tools/framework/client/core/Tests/Editor/Container/Benchmarks/ContainerBenchmarkRunner.cs`, `GeneratedContainerBenchmarkHost.cs`; замер аллокаций через ProfilerRecorder (память: Unity Mono allocation meter)
  1.2. Свежий размер WebGL и время старта с текущего деплоя (телеметрия старта, skill `client-telemetry`)

**2. Записи решений** — `docs/decisions/` [новые файлы]
  2.1. Generated DI container instead of VContainer/Zenject — без рефлексии в рантайме (IL2CPP, stripping), проверка графа при сборке (`CINGR`), цифры бенчмарка, цена: свой код и онбординг
  2.2. Own 2D SRP instead of URP — размер WebGL, цифры выше, цена: апгрейды Unity (embedded packages)
  2.3. Shared framework across games — какие игры на нём, что общее, как выпускаются релизы
  2.4. Unity 7000 alpha — почему перешли, какие проблемы встретили, как откатываться
  2.5. Unity tests: local gate instead of CI — причины выше, где и когда запускаются
  2.6. No Git LFS — причины выше
  2.7. Static bridges for editor and MCP tools — по итогам исследования `agent_bridges.md`
  2.8. Server-authoritative sessions and shared protocol — уже описано в README, перенести или сослаться

**3. README**
  3.1. Раздел «Technical decisions» — одна строка на решение со ссылкой в `docs/decisions/` — `README.md`
  3.2. Комментарий в `.github/workflows/ci.yml` — где запускаются Unity-тесты (сейчас написано только где не запускаются)

### Ключевые файлы

| Файл | Роль в задаче |
|------|---------------|
| `README.md` | раздел «Technical decisions» |
| `.github/workflows/ci.yml` | комментарий о тестах Unity |
| `tools/framework/client/core/Tests/Editor/Container/Benchmarks/` | бенчмарк контейнера |
| `docs/obsidian/architecture/client-webgl-build-size.md` | история размера сборки |
| `tools/scripts/run-tests.sh` | локальный гейт тестов |

### Документация к прочтению
- `.claude/docs/TELEMETRY.md` — телеметрия старта
- `.claude/docs/TESTING.md` — гейт тестов
- `client/deploy/README.md` — деплой и размер сборки
- `tools/framework/.claude/docs/COMMON_CONTAINER.md` — генератор контейнера

### Риски
- Цифры из памяти и старых заметок могли устареть (фреймворк и Unity обновлялись после 2026-11-17): публиковать только перепроверенные.
- Решение 2.7 зависит от исследования `agent_bridges.md`.
