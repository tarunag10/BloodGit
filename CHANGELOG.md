# Changelog

## v1.0.0 (2026-12-31)

- Package version `1.0.0` with a committed `package.lock` (root and desktop).
- Toolchain pinned to Blood `0.0.28` (root + desktop packages and CI workflows).
- Domain completion in `workflow.blood` (and the desktop mirror `desktop/kernel.blood`): additive response fields `accepted`, `rejected`, `rejected_oids`, `kinds` (`commit`/`tree`/`blob`/`tag`), `remaining_limit`, `limit_used_pct`, `duplicate_oid_count`.
- Per-object admission: rejected objects are counted and their ids listed in input order; `ok` is true only when nothing was rejected. Original fields keep their meaning (`bytes` = sum of accepted declared lengths, `objects` = accepted count) and original error strings are preserved.
- `object_admission` now accepts `declared <= available` (was strict equality) and keeps the overflow-safe `bloodworks.fits` budget check.
- Added `bench_workflow_rejected`; kept `bench_workflow`, `bench_kernel` and `bench_desktop_action`.
- Tests: `workflow_tests.blood` expanded to 15 cases (20-char and 32-char ids, bad hex, unknown kind, declared 0, overflow/length budget, 4096/4097 boundary, duplicates, determinism, remaining-limit math, rejected-id ordering); `evals/eval_tests.blood` adds 5 scorer tests; `tests/cases.json` now has 12 cases with the new response shape.
- Desktop app expanded: header, description, editable input, **Analyze** / **Load sample** / **Clear** buttons, summary panel and status line; `Msg::LoadSample` added; 9 desktop tests.
- Added held-out evaluation harness `evals/` (`cases.json` with 19 cases, `eval.blood`, `run.py`, `eval_tests.blood`, `README.md`), scoring `process_json` and gating on `pass_rate_bps >= 9000`.
- Docs: rewritten README, added `docs/ARCHITECTURE.md`, `CONTRIBUTING.md`, `LICENSE` (MIT), `examples/valid.json`, `examples/invalid.json`; CI runs `python3 evals/run.py`.

## v0.3.0

- Read-only tracked file listing via the upstream Blood `git` package (`./app tracked /path/to/repo`) with explicit grants.

## v0.2.0

- JSON stdin/stdout workflow returning a structured response; malformed input exits 2.

## v0.1.0

- Initial `object_admission` kernel and four-field legacy CLI.
