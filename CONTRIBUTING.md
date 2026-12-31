# Contributing to BloodGit

Thanks for helping. Please keep changes small, reviewable and verifiable.

## Ground rules

- Never weaken the admission contract silently: `bytes` stays the sum of accepted `declared` lengths, `objects` stays the accepted count, and the four original error strings (`inventory limit or format`, `invalid object type`, `invalid or duplicate object id`, `length or budget`) keep their meaning.
- New response fields are additive; update `workflow_tests.blood`, `desktop/kernel.blood`, `tests/cases.json` and `evals/cases.json` in the same change.
- Keep the domain capability-free: `workflow.blood` and `desktop/kernel.blood` must not use `std.sys.*`, `Fs`, `Env` or network capabilities.
- Do not add AGENTS.md or CLAUDE.md files.
- Do not edit `package.lock` by hand; run `blood pkg lock`.

## Setup

Requires Blood `0.0.28`, Clang 16+ and Git.

```sh
blood pkg lock && blood pkg fetch
```

## Before opening a pull request

Root package:

```sh
blood check
blood lint
blood test
blood test --engine native
blood build blood_git.main -o app
python3 tests/integration.py
python3 tests/host_integration.py
python3 evals/run.py
blood bench
```

Desktop package:

```sh
cd desktop
blood check && blood lint && blood test && blood test --engine native && blood bench
```

All of these must pass, and `blood lint` must report 0 findings.

## Style

- `//` comments only; one statement per line; no trailing semicolons.
- `pub` exports, `priv` helpers; `@derive(std.Json)` on every record that crosses JSON.
- Tests live in `*_tests.blood` next to the code they cover, with names that state the rule being enforced.
- Benchmarks are `pub fn bench_name(mut b: std.perf.Bencher) -> u64` and must use `black_box` so results are not optimized away.
- Documentation must describe what the code actually does, including limitations — no unsupported claims.

## Reporting issues

Include the input JSON, the observed stdout/exit code, and the expected response. Redact any real repository paths.
