# BloodGit

**Experimental v0.2 JSON CLI; not a finished desktop application.** Git ingestion admission contract, checks declared payload length and total bounded size. Does not validate object hashes or Git packfiles.

Consumes BloodWorks 0.1.1 at immutable revision `1530f09bf38057655e7bdf5b6d4a698cc35c6191`. [BloodWorks](https://github.com/tarunag10/BloodWorks).

## Run native CLI

Requires Blood 0.0.26, Clang 16+ and Git. Run `blood pkg lock`, `blood pkg fetch`, `blood check`, `blood lint`, `blood test --engine native`, `blood build blood_git.main -o app`, then `printf '1 2 2 3\n' | ./app`. The legacy command accepts four unsigned decimal fields separated by spaces. The v0.2 command accepts a JSON object on stdin, returning a structured JSON result. Malformed input exits 2. Domain rejection returns an object with ok=false. This command is a small deterministic kernel interface, not a GUI.

## Structured workflow

Validates a supplied Git object inventory with strict SHA-1/SHA-256 identifier syntax, type allowlist, duplicate detection and payload length and budget checks. No repository reads or writes; no cryptographic verification of supplied OIDs.

```sh
./app < tests/example.json
```

Input and expected response examples are in `tests/cases.json`. The CLI is read-only and does not execute external applications. The maximum input size is 1 MiB. Verify the full JSON output and malformed input handling with `python3 tests/integration.py` after building.

## Contract

`object_admission(stored: u64, declared: u64, available: u64, limit: u64) -> bool`

## Benchmarks

Run `blood bench` on the same pinned toolchain and hardware for repeated results. No measured results have been claimed before CI verification.

## Remaining work

Read-only local Git adapter, object decoding, graph and diff UI, worktrees and commit review.

The compiler is pre-alpha. Use reviewed mature external components for security-sensitive networking, credentials and native sandboxing.

## Native tracked file list (v0.3)

`./app tracked /path/to/repo` uses the upstream Blood Git package to read the actual local Git index without shelling out to Git. Output includes tracked paths only. This command is read-only; status, history, and worktree mutations remain separate projects.

The upstream Git package includes diff and walk FFI dependencies. The manifest explicitly grants the required upstream callback names; this CLI does not expose an arbitrary callback or command execution interface.
