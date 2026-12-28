# u2s5667 report: make S5667's plant warning-clean

## Summary
Cloud run 52392577601 read S5667 ANOMALY: the plant did not compile in the g2win arm
(`'g2w3854_mf1_st' defined but not used [-Werror=unused-const-variable]`). Row-only fix; no change to memfn/src.

## The fix
The plant rendered `__body` from `wf_b_walk`, so B-walk-table's `<H>st[256]` lost its only reader. Class: a plant that
drops the sole reader of an emitted static (siblings S676, S4093). SAB_AFTER now also emits `(void)<H>st; ` AHEAD of the
walked body when `rc->w->srch->find == wf_b_walk_table`. (A first try appended it after the walk and tripped
-Werror=misleading-indentation on the `while` line; ahead of the walk is clean.) The fault is unchanged: the body walks
the compares while the table and cursor are the chosen row's. Header comment updated.

## Checks
- (a) planted compiler built clean from `git archive` export (gcc-16).
- (b) `\w` artifact compiles with `gcc-16 -O2 -Wall -Wextra -Werror`: OK. The matrix's g2win arm compiled its sites (no compile error; 3 fail vs clean 2).
- (c) SAB_REACH prints WALK-TABLE-WRAPPED on the plant.
- (d) wrap_shape_check.py: plant 194 failed (red), unplanted 0 failed / 18 passed.
- (e) run_sabotage_matrix.sh S5667 on the Mac: `simdfloor:195fail/14pass(clean-tree-red:1),g2win:3fail/22756pass(clean-tree-red:2)`, ANOMALY only because both arms are red at base on the Mac; the cloud gives the verdict.
- make strict: green. [SABCOMPILE] cannot run on the Mac (tests/fuzz needs pcre2.h).

## Cloud runs
See STATE AT HANDOFF.

## STATE AT HANDOFF
OWED: none
Rulings file empty at every checkpoint. Cloud runs (mechrows S5667, test) pushed at the tip; branches recorded in the reply to the manager.
