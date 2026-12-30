# BloodGit

**Experimental first milestone, not a full application.** Git ingestion admission contract, checks declared payload length and total bounded size. Does not validate object hashes or Git packfiles.

Consumes BloodWorks 0.1.0 at immutable revision `c54e35dff4fce5a82612c8de5bee765a5ba695be`. [BloodWorks](https://github.com/tarunag10/BloodWorks).

## Run native CLI

Requires Blood 0.0.26, Clang 16+ and Git. Run `blood pkg lock`, `blood pkg fetch`, `blood check`, `blood lint`, `blood test --engine native`, `blood build blood_git.main -o app`, then `printf '1 2 2 3\n' | ./app`. Input is exactly four unsigned decimal fields separated by spaces; output is accept or reject, invalid input exits 2. This command is a small deterministic kernel interface, not a GUI.

## Contract

`object_admission(stored: u64, declared: u64, available: u64, limit: u64) -> bool`

## Benchmarks

Run `blood bench` on the same pinned toolchain and hardware for repeated results. No measured results have been claimed before CI verification.

## Remaining work

Read-only local Git adapter, object decoding, graph and diff UI, worktrees and commit review.

The compiler is pre-alpha. Use reviewed mature external components for security-sensitive networking, credentials and native sandboxing.
