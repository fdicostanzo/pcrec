# loopwhy: the reading rule for the one-loop form (FROZEN before the fresh patterns were run)

Written 2026-12-29 22:41. Seen before it: the 109 patterns of the function's timing (u2time) in eight spellings, by day-quality cycles
and exact counters. NOT seen: any count or time of the patterns or texts below.

**The rule under test.** At every byte loop of written compares (one to five), gcc: write one loop instead of a loop in a loop.
Form Q: a pointer runs from the start to the last place a match can begin; the test for "not a stop" carries `__builtin_expect(.., 1)` and
`continue`s; else the window is tested. `Q` in `loopwhy_evidence/arms.py`. No other condition.

**Population.** `loopwhy_evidence/fresh.tsv`: 143 patterns, `--no-captures`, today's pcrec. None is in findwhy's, loopmend's, u2time's or
the bench's lists, and none has a loop text seen there. Texts: other stretches of prose, log, C source and Unicode records than before;
`none`, `late`, `dense`, `near`, `freq` made by the timing bundle's own maker.
**Arms.** O today, N today built again (the null), Q, F (the always-inline function, D240). Four code placements each (16-byte steps).

**Part 1, exact counters (jumps taken and instructions a byte; may be read now).** Holds when all are true:
1. every arm gives the same matches;
2. on `none`, Q takes at most 1.05 jumps a byte in at least 95 % of the patterns;
3. on `near`, Q's mean of jumps is at most O's and at most F's;
4. on each natural text, Q's mean of jumps and of instructions is at most O's.

**Part 2, cycles (only from a quiet box, after 01:15).** A cell's figure: for each placement the lowest of its rounds, then the mean of the four.
Null: the 95th percentile of N against O; over 3 % the run is void. Holds when all are true:
1. mean over patterns, Q against O: no text above 1.00;
2. natural texts together at most 0.92, `none` at most 0.90;
3. natural cells above 1.10 of O: at most 2 %; made cells above 1.10: at most 5 %.
F is read by the same three marks beside it. Cells over 1.10 are listed with their cause.

**If one mark fails the rule fails.** No exception is picked from this run.

## First rule, part 1: FAILS (read 2026-12-29, before 22:46)
Marks 1, 3 and 4 hold; mark 2 does not: 133 of 143 (93 %) at one jump a byte, 95 % asked. All ten are one class, `[jkxzq]`, five separate letters.
gcc folds five separate compares into one bit test, and the hint does not survive that (with gcc's folding pass switched off, one jump again).
Part 2 was not read.

## Second rule (FROZEN 2026-12-29 22:46, commit 70d92ca80, before `fresh2.tsv` was run)
Chosen after seeing the first list, so it is judged only on a second one.
**The rule under test.** As the first, but only where the test has ONE TO FOUR compares; at five, today's text stays.
**Population.** `loopwhy_evidence/fresh2.tsv`: 120 patterns with new classes and new shapes, one to four compares, no loop text seen before.
**Arms, texts, marks:** those of the first rule, part 1 and part 2 word for word, over this list.
**Reported beside it, never judged:** the first list; `\b(\d{4})\b`.
