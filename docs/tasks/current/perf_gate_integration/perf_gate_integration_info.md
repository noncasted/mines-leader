---
task: perf_gate_integration
status: pending
phase: brief
created: 2026-12-25
updated: 2026-12-25
total_steps: 5
completed_steps: []
blocked_steps: []
---

## Task: Integrate Closed-Loop Perf Gate into Mines Leader

### What I want

Adopt the framework's **Closed-Loop Performance Gate** (`tools/framework/tools/scripts/web-bench/gate/perf_gate.py`, `ClientTelemetry` `GET /cohorts`, `telemetry digest`, and optional `--perf-gate` hooks in `webgl-cut` / `deploy-client.sh`) in **Mines Leader** so every WebGL cut/deploy is automatically checked against a versioned baseline across:
- **Download KiB** (Brotli/gzip transfer size)
- **Boot ms** (with span breakdown)
- **Frame P95 ms**
- **Peak WASM Heap MiB**

with automatic attribution to exact WASM symbols, `.data.br` entries, and `.cpuprofile` hot functions on regression, plus a production telemetry bridge from `minesleader.xyz` / `meta.minesleader.xyz` into local `web-bench/stand` emulation presets.

### Goal

- Update `tools/framework` to the release containing `closed_loop_perf_gate`.
- Configure `.claude/device-lab.json` (`perfGate`) and commit the initial baseline snapshot in `docs/perf/baselines/`.
- Verify `webgl-cut --perf-gate` and `deploy-client.sh --perf-gate` against the `web` target (`builds/web`).
- Verify `telemetry digest` -> `perf_gate.py bridge` against Mines Leader production telemetry once the backend deploy includes `GET /cohorts`.

### Context

- Existing Mines Leader configs:
  - `.claude/device-lab.json` (`host: "minesleader.xyz"`, `metaHost: "meta.minesleader.xyz"`)
  - `.claude/deploy-client.json` (target `web` -> `builds/web`, `beforeUpload: "tools/scripts/deploy-client-backend-gate.sh"`)
  - `.claude/webgl-cut.json` (`adapter: "tools/scripts/webgl_size/game_suite.mjs"`, `budget: 5200000`)
- No C# gameplay or backend code edits are required in Mines Leader; `GET /cohorts` is automatically exposed via `MapClientTelemetryReadEndpoints` in `tools/framework/backend/ClientTelemetry`.

## Implementation plan

#### 1. Update `tools/framework` submodule and verify backend & tests
- **Status:** [ ] pending
- **Goal:** Pull the framework release containing `perf_gate.py`, `stand/metrics.mjs`, `ClientTelemetry` `GET /cohorts`, and `telemetry digest`, and confirm Mines Leader builds and passes its tests.
- **How:** Run `/update-framework` to advance `tools/framework` to the release with `closed_loop_perf_gate`. Verify `dotnet build` and `tools/scripts/run-tests.sh` pass, and confirm `tools/framework/tools/scripts/web-bench/gate/perf_gate.py --help` exits 0.
- **Check:** `tools/framework` pointer updated; `dotnet build` and `tools/scripts/run-tests.sh` exit 0; `perf_gate.py --help` exits 0.
- **Files:** `tools/framework`
- **Depends on:** —
- **Blocks:** 2, 3, 4, 5

#### 2. Configure `perfGate` in `.claude/device-lab.json`
- **Status:** [ ] pending
- **Goal:** Explicitly configure Mines Leader's `perfGate` settings (baseline directory `docs/perf/baselines`, thresholds, strict mode policy) in `.claude/device-lab.json`.
- **How:** Read `tools/framework/tools/scripts/web-bench/gate/README.md` and add a `perfGate` block to `.claude/device-lab.json` keeping existing `host` and `metaHost` fields intact. Start with the framework defaults (`download_kib`: +1%/25 KiB WARN, +3%/50 KiB FAIL; `boot_ms`, `frame_p95_ms`, `peak_wasm_heap_mib`: +5% WARN, +10% FAIL) or adjust for Mines Leader's current `5.2 MB` budget if needed.
- **Check:** `python3 -c "import sys; sys.path.insert(0, 'tools/framework/tools/scripts/web-bench/gate'); import schema; print(schema.load_config('.claude/device-lab.json'))"` succeeds with exit 0.
- **Files:** `.claude/device-lab.json`
- **Depends on:** 1
- **Blocks:** 3, 4

#### 3. Capture and commit the initial baseline snapshot
- **Status:** [ ] pending
- **Goal:** Produce a verified initial `docs/perf/baselines/latest.json` (and seed `docs/perf/baselines/history.jsonl`) from a clean Mines Leader `web` build.
- **How:** Build/cut the current clean `web` target (via `webgl-cut` or `web-bench/stand/run.mjs --project . --build builds/web --end 15`) and run:
  `python3 tools/framework/tools/scripts/web-bench/gate/perf_gate.py snapshot --build builds/web --from-suite-report <suite-report.json> --out docs/perf/baselines/latest.json --history docs/perf/baselines/history.jsonl` (or `--from-summary <summary.json>`). Inspect the captured metrics (`download_kib`, `boot_ms` + spans, `frame_p95_ms`, `peak_wasm_heap_mib`).
- **Check:** `docs/perf/baselines/latest.json` validates via `schema.load_snapshot` and `perf_gate.py check --build builds/web --from-snapshots` (against itself) exits `0` (PASS).
- **Files:** `docs/perf/baselines/latest.json`, `docs/perf/baselines/history.jsonl`
- **Depends on:** 1, 2
- **Blocks:** 4

#### 4. Verify `--perf-gate` in `webgl-cut` and `deploy-client.sh`
- **Status:** [ ] pending
- **Goal:** Confirm that `--perf-gate` works end-to-end in Mines Leader's WebGL cut and deploy flows, including clear attribution output on a synthetic regression.
- **How:**
  1. Run `webgl-cut` with `--perf-gate` on the `web` target and confirm PASS (`exit 0`).
  2. Run a synthetic regression check (`perf_gate.py compare` against a copy of `latest.json` with inflated size/frame time + optional `.cpuprofile`) to confirm exit `1` and readable WASM symbol / `.data.br` / CPU attribution tables.
  3. Verify `tools/framework/tools/scripts/deploy-client.sh --perf-gate` (or dry-run check) invokes `perf_gate.py check` before upload and aborts on non-zero exit.
  4. Document the Mines Leader `--perf-gate` command and baseline update workflow (`--update-baseline` after release) in project docs if needed.
- **Check:** `webgl-cut --perf-gate` exits `0` on clean build; synthetic regression returns exit `1` with attribution; default `deploy-client.sh` without `--perf-gate` remains unaffected.
- **Files:** `.claude/deploy-client.json` (only if default args change), project docs (optional)
- **Depends on:** 2, 3
- **Blocks:** 5

#### 5. Validate production telemetry `digest` -> `bridge` closed loop
- **Status:** [ ] pending
- **Goal:** Verify that production `ClientTelemetry` on `minesleader.xyz` serves `GET /cohorts` and feeds `perf_gate.py bridge` to generate a ready-to-run `web-bench/stand` preset.
- **How:** After the updated Mines Leader backend is deployed to production, run:
  1. `.claude/skills/client-telemetry/telemetry digest --project mines-leader --json-out /tmp/ml-perf-digest.json`
  2. `python3 tools/framework/tools/scripts/web-bench/gate/perf_gate.py bridge --digest /tmp/ml-perf-digest.json --out /tmp/ml-stand-preset.json`
  3. Verify the generated `stand/run.mjs` command runs cleanly against `builds/web`.
- **Check:** Both commands exit `0`, produce a valid cohort digest and stand preset for Mines Leader's worst-offender device tier, and the generated stand command runs without errors.
- **Files:** — (runtime verification only)
- **Depends on:** 1, 4
- **Blocks:** —

### Key files

| File | Role in the task |
|------|------------------|
| `tools/framework` | Framework submodule providing `perf-gate`, `stand/metrics.mjs`, `ClientTelemetry` `/cohorts`, `telemetry digest` |
| `.claude/device-lab.json` | Mines Leader device-lab + `perfGate` config (`minesleader.xyz`) |
| `.claude/deploy-client.json` | WebGL `web` target build & Coolify deploy config |
| `.claude/webgl-cut.json` | WebGL WASM cutting & suite verification config |
| `docs/perf/baselines/` | Versioned baseline snapshots (`latest.json`) and `history.jsonl` |

### Docs to read
- `tools/framework/tools/scripts/web-bench/gate/README.md` — Schema, thresholds, exit codes, CLI usage
- `tools/framework/.claude/skills/device-lab/SKILL.md` — `perf-gate` workflow and stand options
- `tools/framework/.claude/skills/client-telemetry/SKILL.md` — `telemetry digest` and `bridge` workflow
- `tools/framework/.claude/skills/deploy-client/SKILL.md` — `--perf-gate` / `--perf-gate-strict` flags

### Risks
- Step 5 requires the updated backend (with `GET /cohorts`) to be deployed to production `minesleader.xyz` and to have telemetry from at least 2 build versions; if only 1 build exists yet, test against a staging/local cluster or pass explicit builds once a second deploy lands.
- Running the stand on a loaded dev machine returns exit code `3` (`EXIT_ENV_NOISY`) by design — capture the initial baseline on a quiet machine.
