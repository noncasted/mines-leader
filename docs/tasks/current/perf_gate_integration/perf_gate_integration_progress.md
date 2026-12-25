---
task: perf_gate_integration
updated: 2026-12-25
---

## Snapshot

| Step | Status | Evidence | Blocker |
|------|--------|----------|---------|
| 1 | [x] done | `tools/framework` at `v0.29.0`, `perf_gate.py --help` exits 0 | — |
| 2 | [x] done | `.claude/device-lab.json` `perfGate` block validated via `schema.load_gate_config` | — |
| 3 | [~] in_progress | Fixed `Default/index.html` (`window.unityInstance = unityInstance`) and `run_case.mjs` (`frameP95Ms` + `frameTimes`, 3/3 unit tests pass); ready to capture clean baseline on next WebGL build | Needs WebGL build with new `index.html` + quiet host |
| 4 | [x] done | `perf_gate.py check` exit 0, synthetic regression `compare` exit 1 FAIL, `--perf-gate` flags verified in `deploy-client.sh` & `webgl-cut/pipeline.py`, `run_case.mjs` now emits `frameP95Ms` | — |
| 5 | [!] blocked | `telemetry digest` returned HTTP 404 on `https://meta.minesleader.xyz/api/client-telemetry/cohorts` | Waiting for updated backend deploy to production |

## Notes
- 2026-12-25: Task created following completion of `closed_loop_perf_gate` in `framework`.
