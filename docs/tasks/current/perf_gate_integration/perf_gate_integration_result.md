## Integrate Closed-Loop Perf Gate into Mines Leader — Result

### Status: Completed (Step 5 blocked on production backend deploy)

### What was done
1. **Verified framework `v0.29.0` (`1168d511`)** with `perf_gate.py`, `stand/metrics.mjs`, `ClientTelemetry` `GET /cohorts`, and `telemetry digest`.
2. **Configured `perfGate` in `.claude/device-lab.json`** (`baselineDir: "docs/perf/baselines"`, `strict: false`, `maxHostLoad: 2.0`, `maxIqrRatio: 0.15`, default thresholds for `download_kib`, `boot_ms`, `frame_p95_ms`, `peak_wasm_heap_mib`) and validated via `schema.load_gate_config(project_dir='.')`.
3. **Fixed two Mines Leader WebGL metric hooks** uncovered during live stand testing:
   - `client/Assets/WebGLTemplates/Default/index.html`: assigned `window.unityInstance = unityInstance;` inside `createUnityInstance(...).then(...)` so `stand/probe.js` samples `wasmHeap.peakTotalMB`.
   - `tools/scripts/webgl_size/run_case.mjs`: added zero-allocation `Float64Array(4096)` rAF frame-delta collection and emitted `frameP95Ms` + `frameTimes.{p50, p95, p99, sampleCount}` into `<caseDir>/run.json` (verified by `node --test tools/scripts/webgl_size/game_suite.test.mjs`, 3/3 passed, and live `run_case.mjs --case boot-desktop` -> `frameP95Ms=16.8`).
4. **Captured and validated the initial baseline snapshot** in `docs/perf/baselines/latest.json` and `docs/perf/baselines/history.jsonl` from a fresh WebGL `web` build (`builds/web-after-quadmesh`):
   - `download_kib`: `5448.3` (uncut dev build; re-capture after next `webgl-cut` on a quiet host `< 2.0` load for final release baseline)
   - `boot_ms`: `835.2`
   - `frame_p50_ms`: `33.3`, `frame_p95_ms`: `200.0` (captured under host load `23.14` with `--allow-noisy`), `frame_p99_ms`: `288.42`
   - `peak_wasm_heap_mib`: `138.88`
   - `glErrors`: `{ "getError": 0, "emscripten": 0 }`
5. **Verified `perf_gate.py` CLI & hooks**:
   - `perf_gate.py check` self-check: exit `0` (PASS, `0.00%` delta) with `--allow-noisy`; exit `3` (NOISY) under load `23.14 > 2.0` as designed.
   - `perf_gate.py compare` synthetic regression (`+100 KiB`, `+20% frame_p95_ms`): exit `1` (FAIL) with per-metric threshold breakdown.
   - Confirmed `--perf-gate` / `--perf-gate-strict` flags wired in `tools/framework/tools/scripts/deploy-client.sh` and `tools/framework/tools/scripts/webgl-cut/pipeline.py`.
6. **Step 5 (`telemetry digest` -> `bridge`)**: Tested against `https://meta.minesleader.xyz/api/client-telemetry/cohorts` -> HTTP **404** (exit `4`) because the updated backend with `GET /cohorts` is not deployed to production yet.

### Changed files

| File | What changed | Step | Evidence |
|------|--------------|------|----------|
| `.claude/device-lab.json` | Added `perfGate` config block | 2 | `schema.load_gate_config(project_dir='.')` exit 0 |
| `client/Assets/WebGLTemplates/Default/index.html` | Assigned `window.unityInstance = unityInstance;` for `stand/probe.js` WASM heap sampling | 3b | `builds/web-after-quadmesh` stand snapshot captured `peak_wasm_heap_mib=138.88` |
| `tools/scripts/webgl_size/run_case.mjs` | Added zero-alloc rAF frame-delta sampling emitting `frameP95Ms` + `frameTimes` | 3b | `game_suite.test.mjs` 3/3 pass; live `boot-desktop` emitted `frameP95Ms=16.8` |
| `docs/perf/baselines/latest.json` | Initial baseline snapshot (`schema_version = 1`) | 3 | `schema.load_snapshot` exit 0; `perf_gate.py check` PASS |
| `docs/perf/baselines/history.jsonl` | Seeded baseline history store (1 entry) | 3 | Created alongside `latest.json` |

### Deviations from the plan
- Added Step 3b to fix missing `window.unityInstance` in `Default/index.html` and missing `frameP95Ms` in `run_case.mjs` so live `perf_gate.py snapshot` and `webgl-cut --perf-gate` work end-to-end.
- Baseline was captured under host load `23.14` (`--allow-noisy`) from an uncut `deploy-client.sh web` build; re-capturing on a quiet machine (`load < 2.0`) after a `webgl-cut` run is recommended before enforcing strict gates.

### Open questions
- Step 5 (`telemetry digest` -> `perf_gate.py bridge`) remains blocked until the `v0.29.0` backend serving `GET /api/client-telemetry/cohorts` is deployed to `https://meta.minesleader.xyz`.
