# capu4b2: the small repairs of review r361

## Summary
F1: `cli.md` [1.1.2¶2], [1.1.2¶3] and `findings.md` [7¶2] say `--emit-facts FILE` is one target's compile and takes
`--analysis` / `--measures`. N3: `cli.md` [2.11¶1] says five sections, `cover` included. F2 and F3: two byte
compares in `[facts-cli]` (an `=ENC` list over a file target; a target's `callout` lines against `--callout`).
No source change, no abi.

## Decisions
No behaviour change (ruling on F1). [1.1.2¶2] was edited too: it says the same thing about `--analysis`.

## Checks run
`run_facts_checks.sh` on one core: 25 passed, 0 failed. Plants in `cli/main.c`, each rebuilt, run and reverted:
`fencs, nfencs` -> `NULL, 0` is red on the `=ENC` row only; `cin` -> `NULL` is red on the callout row only
(each 24 passed, 1 failed). `run_doc_lint.sh` rc 0. `summary_lint.py --drift` rc 0; its 4 drifted summaries
cite none of the files changed here. No `make test-*` section run (box rule).

## State at handoff
Committed on lane/capu4b; `build/` rebuilt from the unplanted source. Last ruling applied: r361's rulings
(the lane rulings file has no R-n entry). Cloud test and S5431 are not this lane's.
