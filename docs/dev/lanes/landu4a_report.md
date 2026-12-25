# Lane landu4a: land captures step U4a (lane/capu4a 9aacaa7c4)

## Summary
Merged into lane/landu4a (ad1dc3472) with plan row, ledger line (class major) and captures_tdfa summary.
Main tree and main not written; main fast-forwards to this branch once the queued `make test` reads green.

## Decisions
- fixcap_design.md conflict: main's text kept. Branch-side text main lacks is one table row, worded "seed (the landmark
  walk's point request, made by the search body) | the same | the search's: DFA route if the SEARCH's engine is the DFA,
  else VM". Main's `CAND_ASK_SEED` row states the same rule; no fact is missing.
- Lanes history index: both sides kept. Register row 54 already marked done by the branch; no other row edited.
- Shard table: not reweighted (cloud_population.sh: all kinds hold).

## Checks run
`make CC=gcc`, `make strict`, cloud_population.sh, m6read_check_sab_anchors.py, test-doc-lint, test-plan-lint: green.
`summary_lint.py --drift`: captures_tdfa cleared; 3 remain, not this landing's (checkers_lookaround, pred_mapping,
search_kit: [CLASS-RUN-SKIP], D208, D221, from_main.md).

## State at handoff
STATE: merged and committed; `make test` on the branch tip is OWED (box queue, key `main-landu4a-test`, owner main).
Full suite: the ledger's trigger state already reads FIRED; this major line adds to it.
