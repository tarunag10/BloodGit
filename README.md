# BloodGit

Status: **complete v1.0.0**. Native Blood JSON CLI and desktop app that validate supplied Git object inventory metadata: object id syntax, object kind, declared payload length and total bounded size. BloodGit is an **admission contract** only — it performs **no repository reads or writes**, does **not** verify cryptographic hashes and does **not** parse Git packfiles.

Built on [BloodWorks](https://github.com/tarunag10/BloodWorks) 0.1.1 (`1530f09bf38057655e7bdf5b6d4a698cc35c6191`) and the upstream Blood `git` package, pinned to Blood toolchain `0.0.28`.

## Capabilities

- Validate a JSON object inventory on stdin, return a structured JSON admission result on stdout.
- Check `oid_length` (20, 32, 40 or 64 hex characters), lowercase hex object ids of exactly that length, and the `commit` / `tree` / `blob` / `tag` allowlist.
- Check `declared <= available` per object and that the total accepted bytes fit inside `limit` without unsigned overflow.
- Admit up to 4096 objects, accept inputs up to 1 MiB, and report per-request counters: `accepted`, `rejected`, `rejected_oids`, per-kind `kinds`, `remaining_limit`, `limit_used_pct` and `duplicate_oid_count`.
- Native desktop app that edits, validates, loads a sample, clears and summarizes an inventory.
- Deterministic, dependency-light tests, held-out evals and benchmarks.

## JSON contract

Request:

```json
{
  "oid_length": 40,
  "limit": 10,
  "objects": [
    {"oid": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "kind": "blob", "declared": 5, "available": 5},
    {"oid": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", "kind": "tree", "declared": 2, "available": 2}
  ]
}
```

Response (`ok`, `error`, `bytes`, `objects` keep their original meaning; the rest is additive):

```json
{"ok":true,"error":"","bytes":7,"objects":2,"accepted":2,"rejected":0,"rejected_oids":[],"kinds":{"commit":0,"tree":1,"blob":1,"tag":0},"remaining_limit":3,"limit_used_pct":70,"duplicate_oid_count":0}
```

- `bytes` — sum of the accepted `declared` lengths (overflow-safe via `bloodworks.fits`).
- `objects` — count of accepted objects (equals `accepted`).
- `rejected` / `rejected_oids` — rejected object count and the rejected ids in input order.
- `kinds` — accepted object counts per kind (`commit`, `tree`, `blob`, `tag`).
- `remaining_limit` — `limit - bytes` (saturating at 0).
- `limit_used_pct` — `floor(bytes * 100 / limit)`, 0 when `limit` is 0.
- `duplicate_oid_count` — number of objects whose id was already accepted earlier in the input.

Partial admission example (one valid object, one unknown kind):

```json
{"ok":false,"error":"invalid object type","bytes":1,"objects":1,"accepted":1,"rejected":1,"rejected_oids":["bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"],"kinds":{"commit":0,"tree":0,"blob":1,"tag":0},"remaining_limit":9,"limit_used_pct":10,"duplicate_oid_count":0}
```

### Validation rules and limits

Request-level rejections return a response with every counter at 0 and one of these errors:

- `inventory limit or format` — more than 4096 objects, or `oid_length` not in {20, 32, 40, 64}.
- `input too large` — input text over 1 MiB (1048576 bytes).

Per-object rejections are collected; `ok` is `true` only when `rejected == 0`. The first problem encountered is reported in `error`:

- `invalid object type` — `kind` not in {commit, tree, blob, tag}.
- `invalid or duplicate object id` — id is not exactly `oid_length` characters of lowercase hex (`0-9a-f`), or the id was already accepted.
- `length or budget` — `declared > available`, or `declared` does not fit the remaining `limit`.

Example fixtures live in `examples/valid.json` and `examples/invalid.json`; expected outputs are in `tests/cases.json`.

## Commands

Requires Blood `0.0.28`, Clang 16+ and Git.

```sh
blood pkg lock
blood pkg fetch
blood check
blood lint
blood test
blood test --engine native
blood build blood_git.main -o app
./app < examples/valid.json
python3 tests/integration.py
python3 tests/host_integration.py
python3 evals/run.py
blood bench
```

- `./app` reads JSON from stdin and writes JSON to stdout: exit 0 on a structured result (including `ok: false`), exit 2 on malformed input or unparsable numbers, exit 1 on I/O errors.
- `./app tracked /path/to/repo` reads the real local Git index through the upstream `git` package (read-only, paths only) and never shells out to Git.
- The legacy four-field form `printf '1 2 2 3\n' | ./app` prints `accept` or `reject`; it is kept for the original contract tests.

## Desktop

`desktop/` is a separate Blood package (`git_desktop`) with a UI host that mirrors the domain kernel in `desktop/kernel.blood`. It shows a header, a description, an editable inventory input, **Analyze** / **Load sample** / **Clear** buttons and a summary panel (accepted, rejected, total bytes, objects, remaining limit, kinds, rejected ids, status line).

```sh
cd desktop
blood pkg lock && blood check && blood lint && blood test && blood test --engine native
blood build git_desktop.main -o desktop-app
blood bench
./desktop-app
```

Native UI host dependencies: https://github.com/anomalyco/blood/tree/v0.0.28/pkg/ui. No GPU/session testing, installer or rendering-latency claim is made; `bench_desktop_action` measures only the in-memory analysis path.

## Architecture

See `docs/ARCHITECTURE.md`. In short: `workflow.blood` holds the pure domain records and `plan`/`process_json`; `engine.blood` holds the `object_admission` budget kernel; `main.blood` is the stdio CLI; `tracked.blood` is the read-only Git index adapter; `desktop/` mirrors the same domain for the UI host; `evals/` scores `process_json` against held-out cases.

## Limits and honest limitations

- No cryptographic verification of supplied object ids, no object decoding, no packfile or fsck logic.
- No repository writes, no commit/status/diff/worktree operations beyond the read-only tracked-path listing.
- Duplicate ids are rejected, not deduplicated; rejection is recorded per object without repairing the input.
- The Blood compiler is pre-alpha. Use reviewed mature external components for security-sensitive networking, credentials and native sandboxing.
- `limit` is a caller-supplied admission budget, not a measured allocation.

## Blood fleet

Part of the [BloodWorks](https://github.com/tarunag10/BloodWorks) Blood fleet — hub README, [catalog](https://github.com/tarunag10/BloodWorks/blob/main/catalog.json) and the generated [verification ledger](https://github.com/tarunag10/BloodWorks/blob/main/docs/FLEET_VERIFICATION.md).

<details>
<summary>All 30 Blood repositories</summary>

- [BloodWorks](https://github.com/tarunag10/BloodWorks) — hub: catalog, ledger, shared packages
- [Blood-AI-Switchboard](https://github.com/tarunag10/Blood-AI-Switchboard)
- [BloodAPI](https://github.com/tarunag10/BloodAPI)
- [BloodAgentOS](https://github.com/tarunag10/BloodAgentOS)
- [BloodBenchmark](https://github.com/tarunag10/BloodBenchmark)
- [BloodBrowser](https://github.com/tarunag10/BloodBrowser)
- [BloodBuild](https://github.com/tarunag10/BloodBuild)
- [BloodCache](https://github.com/tarunag10/BloodCache)
- [BloodCode](https://github.com/tarunag10/BloodCode)
- [BloodContextForge](https://github.com/tarunag10/BloodContextForge)
- [BloodContract](https://github.com/tarunag10/BloodContract)
- [BloodDB](https://github.com/tarunag10/BloodDB)
- [BloodDeploy](https://github.com/tarunag10/BloodDeploy)
- [BloodDocument](https://github.com/tarunag10/BloodDocument)
- [BloodDrive](https://github.com/tarunag10/BloodDrive)
- [BloodEvidence](https://github.com/tarunag10/BloodEvidence)
- [BloodFlow](https://github.com/tarunag10/BloodFlow)
- [BloodGit](https://github.com/tarunag10/BloodGit)
- [BloodInference](https://github.com/tarunag10/BloodInference)
- [BloodLegalLint](https://github.com/tarunag10/BloodLegalLint)
- [BloodObserve](https://github.com/tarunag10/BloodObserve)
- [BloodQueue](https://github.com/tarunag10/BloodQueue)
- [BloodReason](https://github.com/tarunag10/BloodReason)
- [BloodRegulatory](https://github.com/tarunag10/BloodRegulatory)
- [BloodResearch](https://github.com/tarunag10/BloodResearch)
- [BloodStudio](https://github.com/tarunag10/BloodStudio)
- [BloodTerminal](https://github.com/tarunag10/BloodTerminal)
- [BloodTest](https://github.com/tarunag10/BloodTest)
- [BloodTransaction](https://github.com/tarunag10/BloodTransaction)
- [BloodVector](https://github.com/tarunag10/BloodVector)

</details>
