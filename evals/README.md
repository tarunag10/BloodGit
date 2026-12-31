# Evals

Held-out evaluation harness for BloodGit.

## Methodology

- **Golden cases**: `evals/cases.json` contains 19 held-out cases, each with an `id`, a raw JSON `input` string (fed to `process_json`) and the exact `expected` response object. The cases cover empty inventories, sha-1 and sha-256 ids (20/32/40/64 characters), all four object kinds, `declared < available`, zero-length payloads, unknown kinds, uppercase hex, wrong id length, `declared > available`, budget overruns, invalid `oid_length`, duplicate ids, partial rejections and percentage rounding.
- **Scoring**: `evals/eval.blood` (namespace `blood_git`) decodes each `process_json` result into `Response` and compares every field — `ok`, `error`, `bytes`, `objects`, `accepted`, `rejected`, `rejected_oids` (in order), `kinds`, `remaining_limit`, `limit_used_pct`, `duplicate_oid_count` — via `responses_equal`. A decode failure scores as a miss.
- **Pass rate**: `score_bps(total, passed)` returns the pass rate in basis points (nearest), `0` when there are no cases. `threshold_ok` gates on `pass_rate_bps >= 9000` (90%).
- **Report**: `blood_git.eval_main` prints `{"total":N,"passed":N,"failed":N,"pass_rate_bps":N,"failed_ids":[...]}` and exits 0 only when the threshold is met.

## Running

```sh
python3 evals/run.py [path/to/cases.json]
```

`run.py` builds `blood_git.eval_app.main` into `evals/eval_app` with `blood build`, runs it against `evals/cases.json`, asserts `pass_rate_bps >= 9000` and that `passed + failed == total`.

Latest verified run: `19/19 cases passed, pass_rate_bps=10000, failed_ids=[]`.

## Scorer tests

`evals/eval_tests.blood` unit-tests `score_bps`, `threshold_ok` and `responses_equal` (including rejected-id ordering). They run with the normal `blood test` / `blood test --engine native` invocations at the repository root.
