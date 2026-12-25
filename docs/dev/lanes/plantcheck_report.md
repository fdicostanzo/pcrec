# Lane plantcheck: every planted fault still compiles

## Summary

`scripts/m6read_check_sab_anchors.py --compile` applies every mech row's plant to a private copy of the C sources and compiles each translation unit that holds it (`-fsyntax-only`, the Makefile's flags). `make test-codegen` runs it as `[SABCOMPILE]`, beside `[SABANCHOR]`.

Rows: 2244, each in exactly one class. 2154 compile (after the repair below), 78 are not a C source, 9 are meant not to build (`BUILD-REFUSED`), 3 have no compile recipe.

One row was red: **S4793** called `anf_heads_init(cx, ..)` in a function that has no `cx`. Repaired (`r->cx`). No row is left that needs thought.

The 3 with no recipe (the clean file does not compile with the repo's include directories alone): S-U11 (`tests/registry/pc4_check.c`), S407 (`tests/harness/driver.c`), S4004 (`tests/core/product_sim.h`). Their arms compile them.

## Decisions

- Extended the anchor check, no new script: it already reads the rows through bash.
- A separate mode, not part of the no-argument run: the pre-commit hook runs that one and stays fast.
- `-fsyntax-only`: on S4984's old row it is red with the error `gcc -c -g` gives (`anf_cls_of`, `altnf.c:604`). It does NOT see a link error (a plant that removes a definition another unit calls) or a middle-end error; those stay mech's BUILD-FAILED.
- A header, `.def` or `.inc` plant compiles every unit that includes it (`gcc -MM`).
- Pool: `--jobs`, default min(16, cores). `--shard I/N` splits a run.
- Floor in codegen: 2000 compiling rows.

## Checks run

- Whole table, 1 job, 12 shards: about 140 s of compile-pass wall in all; 1 red (S4793), and its shard is green after the repair. A 16-job wall time was not measured (the box was the owner's).
- `--selftest --serial`: 75 cases, 20 unit rows, 0 failed, 34 s. The new unit rows include a wrong argument count (red), a header plant (red in its includer), a missing target (red) and a row with no verdict (red).
- The no-argument anchor check: green, 2244 rows, 2331 sites.
- `check_claudemd_size.sh --staged`: passed. `bash -n` on the codegen script: ok. `doc_census.py --check`: 0 problems. `summary_lint.py --drift`: 4 summaries drifted, none on a file this lane touched. `make test-doc-lint` was not run (box rule).

## State at handoff

`make test-codegen` was NOT run here (box rule); the cloud `test` run is what exercises `[SABCOMPILE]`. A cloud `mechrows` run of S4793 says whether the repaired row is DETECTED (it has not been measured). Both are OWED to main: keys and `git ls-remote` lines are in the handback. Rulings file: empty at the last read.
