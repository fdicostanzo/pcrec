# rangefix: the three repairs of review r369 on lane/rangemem

## Summary
F1, F2, F3 are fixed, main is merged in (K260 kept as narrowed, plus K261, K262; the two PLAN items are in K260). No `src/` change but one comment.

## Decisions
- F1: row S5467 (`rb_wide_val` sets `edge |= 1`, harness on wide_share.rxt). With the check: DETECTED, 30 fail / 48 pass. Same plant with the check's call removed by hand: the compile is rc 0 and 78 pass / 0 fail, so only the check sees it.
- F2: the heap cell runs under its own `HEAP_MEM=2g`. Under S5450's plant, the cell run alone says: `FAIL: [K260] '[\p{L}] N times': 515414976 -> 1030353624 bytes of heap from 500 to 1000 copies, 1029877 a copy (over 120000): each copy builds or keeps its own` (and `\w`: 1376242 a copy).
- F3: the comment in src/opt/lower_enc.c states the rule for facts of a place; the three tables are in rangemem_report.md.
- The earlier lane's queued job `rangemem-test` (make test on this tree) was cancelled before it ran, per BOILERPLATE (moving tree). Main queues make test on the tip.

## Checks run
- S5467 through the matrix (at the tip before the shard-table commit): DETECTED, 0 anomalies.
- Anchor check, reach-arm lint, after-ident lint, cloud population: green. Mech shard table re-derived for S5467.
- OWED, box queue batch b202612251438552960254 (owner main, prio 100), one job each: build, strict, mech (S5450 S5451 S5452), resource, core, lints (doc, plan, claudemd, spec history). Each waits for the one before it to go green.

## State at handoff
Last ruling applied: none (rulings file empty). Branch lane/rangemem, not merged. OWED: the six queue jobs above, then make test (main). Verdicts: `scripts/boxqueue state main-b202612251438552960254.<stage>`; logs under worktrees/.boxqueue/done or failed.
