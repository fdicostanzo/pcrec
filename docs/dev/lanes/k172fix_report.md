# k172fix report (lane k172fix, sonnet, branch lane/k172fix at main b8bc11baf)

Rulings file read at start and before this report: none (empty).

## Premise test
`bash tests/ci/cloud_kinds.sh suite-kinds; echo rc=$?` printed the six kinds then rc=1 on main. K172's repro reproduced (the `.rxt` compile with `--harness=product` wrote the lever-off text; `--harness=arm-reach`, `mfind`, `no-min-width`, `run-tie-left` likewise produced a byte-identical artifact to lever-off). Premise true.

## K172
Class: a gate that names one member of a record by hand where the fact is "the record is non-empty". Fix: `harness_any` (cli/main.c, beside `CliState`) compares the whole `PcrecHarnessOptions` with a zero record (CliState is memset at start); the `.rxt` compile passes `&tin` when it is true. No lever remodel needed; no emitted default byte moved. Sibling count: `grep -n 'cli->harness\.' cli/main.c` = 1 hand gate (the `walk_arms` one, replaced); the `--pattern` path already hands the whole record on. Single lever list: `PcrecHarnessOptions` itself.
Witness: tests/compound/run_shell_checks.sh section (5), 8 rows (arm-reach, no-min-width, mfind, product, run-tie-left, restore=empty/zero/rep), each with a control that the lever moves the `--pattern` artifact. Red on the old shape: with the old gate planted, 5 of 8 rows FAIL (the 3 `restore=` rows still pass: `walk_arms` was the one named lever). Plants S3974 (gate reads walk_arms only), S3975 (two-lever hand list), both `compound` suite, REACH_POP 8 (REACHED by REACH_ONLY=1). NOT proven by a byte move (no known pattern): no-compound, kit-proof (changes no byte), span-head=N, measures=; they pass through the same one gate, but a lever dropped for those four alone would not be caught. Candidate witnesses for the manager: a compound-admitting pattern for no-compound (my 12 guesses did not stamp one), a span-form pattern for span-head.
K172 marked FIXED in docs/dev/known_issues.md.

## K173
Filed and fixed. Class: a loop whose last statement is a bare `[ ] && echo`. Siblings: 2 loops in cloud_kinds.sh, 1 defective (suite-kinds, now `if..fi; done; exit 0`); every other subcommand ends in an explicit status. Witness: tests/ci/cloud_kinds.test (rc 0 on the real table and on a planted table whose last row is suite=0); 2 rows FAIL on the old script, 20 pass now.

## Gates
make strict clean; `bash tests/compound/run_shell_checks.sh` 25 pass 0 fail (section (5) 8 rows); `bash tests/ci/cloud_kinds.test` 20/0; `python3 -I scripts/m6read_check_sab_anchors.py` rc 0; REACH_ONLY=1 S3974 S3975 rc 0 (reached 2). Full `make test` and mech: OWED (below).

## STATE AT HANDOFF
Last ruling applied: none. Commit on lane/k172fix. OWED queue keys: `250-k172fix-test` (make test via perfrun) and `251-k172fix-mech` (S3974 S3975 S3797 S3798 S71), both under nice -n 19, queued with add (which dry-runs). Not pushed; no cloudrun. A fresh agent reads their verdicts (`scripts/verdict`, monread).
