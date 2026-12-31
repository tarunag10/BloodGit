# BloodGit native desktop app

Native Blood desktop app for the BloodGit admission contract: validate supplied Git object metadata (id syntax, object kind, declared payload length and total budget). No repository reads or writes.

The app mirrors the domain kernel in `kernel.blood` (namespace `git_desktop`) instead of reaching into CLI wiring, so it grants only the UI host dependency (`ui`, `.Blood`, callbacks limited to `blood_ui_live_relayout_cb`) and `bloodworks`.

## Layout

- `kernel.blood` — domain records (`ObjectRecord`, `Request`, `KindCounts`, `Response`), `object_admission`, `empty_kinds`, `plan`, `process_json`, `bench_kernel`.
- `main.blood` — `Msg { Edit(str), Analyze, LoadSample, Clear }`, `State` (editable input, status line and one line per summary field), `analyze_summary`, `analyze`, `reset_state`, `apply_summary`, `draw`, `on`, `main`, `bench_desktop_action`.
- `desktop_tests.blood` — 9 UI-driven tests: initial state, Edit, Analyze happy path, empty inventory, malformed input, domain/cap errors, analyze-with-error keeps the panel empty, Clear, Load sample.

## UI

Header (`BloodGit`), one-line description, editable "Object inventory JSON" field, **Analyze**, **Load sample** and **Clear** buttons, and a summary panel showing accepted, rejected, total bytes, objects, remaining limit with percentage, per-kind counts, rejected ids and the status line.

Widget ids used by tests: `root` -> `input`, `actions` -> `analyze`, `sample`, `clear`, `result`.

## Commands

```sh
cd desktop
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build git_desktop.main -o desktop-app
blood bench
./desktop-app
```

Native UI host dependencies: https://github.com/anomalyco/blood/tree/v0.0.28/pkg/ui.

## Honest limitations

- No live GPU/session testing, installer or rendering-latency measurement is claimed.
- `bench_desktop_action` measures only the in-memory analysis and summary path.
- The desktop domain mirror must be kept in sync with the root `workflow.blood` by hand; the tests in both packages guard the contract.
