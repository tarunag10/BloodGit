# BloodGit architecture

## Layers

1. **Domain (`workflow.blood`)** — pure, capability-free functions and records.
   - `ObjectRecord { oid, kind, declared, available }`
   - `Request { oid_length, limit, objects }`
   - `KindCounts { commit, tree, blob, tag }` (`@derive(std.Json, Copy)`)
   - `Response { ok, error, bytes, objects, accepted, rejected, rejected_oids, kinds, remaining_limit, limit_used_pct, duplicate_oid_count }`
   - `plan(Request) -> Response` applies request-level gates (object count, `oid_length` allowlist) and per-object rules (kind allowlist, lowercase hex id of `oid_length` chars, duplicate id, `declared <= available`, remaining budget).
   - `process_json(str) -> str fails { std.json.Bad }` decodes, plans and re-encodes; inputs over 1 MiB return a `input too large` rejection.
   - `empty_kinds()` and the private `bad(message)` builder construct zeroed responses so error paths never carry partial counters.
2. **Budget kernel (`engine.blood`)** — `object_admission(stored, declared, available, limit) -> bool` = `declared <= available && bloodworks.fits(stored, declared, limit)`. `bloodworks.fits` performs the overflow-safe `stored + declared <= limit` check. Also hosts `bench_kernel`.
3. **CLI (`main.blood`)** — reads at most 1 MiB from stdin. Input starting with `{` goes through `process_json` and echoes the encoded response; otherwise the legacy four-field `stored declared available limit` form prints `accept`/`reject`. Exit codes: 0 structured result, 1 I/O, 2 malformed JSON/number/overflow.
4. **Git index adapter (`tracked.blood`)** — `tracked(path)` reads the local index through the upstream `git` package (grants declared in `package.blood`, `.Env`/`.Fs` only) and returns `Tracked { ok, error, paths }`, capped at 4096 paths. Read-only.
5. **Desktop (`desktop/`)** — separate package `git_desktop`. `kernel.blood` mirrors layers 1–2 verbatim (namespace `git_desktop`) so the UI host never depends on CLI wiring. `main.blood` holds `Msg { Edit(str), Analyze, LoadSample, Clear }`, `State` (input, status, one line per summary field), `analyze_summary(input) -> Summary`, `analyze(input) -> str`, `draw`, `on`, `main` and `bench_desktop_action`.
6. **Evals (`evals/`)** — `eval.blood` (namespace `blood_git`) defines `EvalCase { id, input, expected }`, `EvalReport`, `score_bps` (nearest basis point), `threshold_ok` (>= 9000 bps), `responses_equal` (all 11 response fields, rejected ids in order) and `eval_main`, which reads `evals/cases.json`, scores `process_json` per case and prints the JSON report. `blood_git.eval_app.main` is the build entry used by `evals/run.py`.

## Data flow

```
stdin JSON ─▶ main.blood ─▶ process_json ─▶ std.json.decode<Request> ─▶ plan ─┐
                                                                             ├─▶ std.json.encode ─▶ stdout
desktop input ─▶ analyze_summary ─▶ process_json ─▶ decode<Response> ─▶ Summary lines ─▶ UI
evals/cases.json ─▶ eval_main ─▶ process_json ─▶ responses_equal ─▶ EvalReport ─▶ stdout
```

## Rejection model

- Request-level gates fail fast and return all-zero counters with `inventory limit or format` or `input too large`.
- Per-object checks accumulate: each rejected object increments `rejected`, appends its id to `rejected_oids` in input order, and contributes the first error string. Accepted objects update `bytes`, `objects`, `accepted`, `seen` and `kinds`.
- `ok` is `rejected == 0`. `remaining_limit = limit - bytes` when `bytes <= limit` (always true for accepted objects) and `limit_used_pct = floor(bytes * 100 / limit)`, computed without overflow by comparing `ceil(p * limit / 100)` against `bytes` for `p` in `0..=100`.

## Invariants

- `bytes == objects` mapping is not assumed; `objects == accepted`, `accepted + rejected == request.objects.len()` at plan level.
- `bytes <= limit` always holds for the accepted set; `limit_used_pct` is in `0..=100`.
- `plan` is pure and deterministic; `process_json` output is byte-identical for identical input.
- No layer performs repository writes, network access or cryptographic verification.
