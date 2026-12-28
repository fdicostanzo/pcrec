# hunt4: wrong answers in the DFA's backward pass and accepts that carry a distance

Lanes hunt4 and hunt4b, 2026-12-28, branch `lane/hunt4`, base 515b7fa05 (K277's fix in). Nothing under `src/`, `cli/`, `lib/`, `memfn/` or
`tests/` is changed. Raw numbers: `hunt4_evidence/results.txt`. The 27 assumptions: `hunt4_assumptions.md`.

## Result

**No wrong answer.** 184,647 pattern runs, 22,539,981,071 answers compared with libpcre2 (1,517,880,779 on a text that matches), 0 wrong,
0 crashes, 0 give-ups. 1,787 compiled matchers were over the size limit and not run; libpcre2 refused no pattern.
**All 18 planted mistakes were seen**, each by at least six of the ten pattern lists.

## What was run

- `hunt_back.c` compiles each pattern under 20 switch sets and asks `_search` from every start, `_next` from 0 and 1, and `_match` at every place
  against `PCRE2_ANCHORED`, on every short text over the pattern's letters. `-O0`; the second utf8 list and the second branch list at `-O2`.
- Lists (`gen_back.py`, `capture.py`): seq3, seq4, nl3, same3, two1, two2, alt1, alt2, rnd1, rnd2, utf1, utf2, long1, cap1, edge1.
- Of the runs: `dist=44778` default matchers carry a distance, `twin=56036` a reverse twin, `edge=47694` a counted run, `dist+edge=15328` both.
- Also 8 pieces of 200 patterns (`gen_kit.py`, group 3's `hunt_skip`) for the two kit switches: 0 wrong.

## Switch sets

`dfa`, `vm`, `no-scan-edge`, `no-long-look`, `no-rev-end`, `no-rev-end-onewalk`, `no-rev-floor`, `no-anchored-dfa`, `no-view-edge`,
`no-ctx-node`, `no-premul-table`, `nocap`, `nocap,no-rev-end,no-scan-edge`, `prefilter`, `tune=-2`, `tune=2`,
`no-start-pinned,no-start-width,no-start-landing`, `m:no-span-loop`, `m:no-pres-ctx`, beside the default.

No set went untried. `m:no-span-loop` changed no C in the main lists (own-C 0) and changed 112 patterns' C in the kit run.
`m:no-pres-ctx` is the reverse: 1,527 in the main lists, 0 in the kit run.

## Planted mistakes

One at a time, in a scratch copy (`mkplants.py`). "Seen by" is from plant x list, with five switch sets (default, `no-scan-edge`, `no-long-look`,
`no-rev-end`, `vm`), texts to length 8 (long: 7). Plants 1, 2, 6, 9, 18 asked for 12,000 patterns a list, the others 1,500 (a shorter list gives
all it has). Only patterns whose C the plant changes are run. The full table of wrong/changed counts is at the end of `results.txt`.
"Mixed 200" used all 20 sets. "Not" means no wrong answer from that list; (none) means the list had no pattern whose C changed.

| plant | what it breaks (assumption row) | mixed 200 | seen by |
|---|---|---|---|
| 1 | K277 put back (2) | not seen | 7 lists; not alt, rnd, utf (none) |
| 2 | K277's bound one wider (2) | not seen | 6; not alt, rnd, utf (none), seq3 (none) |
| 3 | walking back keeps the last start (1) | seen | all 10 |
| 4 | position 0 leaves a pending accept (8) | seen | all 10 |
| 5 | walk stops at the search start (6) | seen | all 10 |
| 6 | forward record drops the distance (4) | not seen | 7; not seq4, utf, long |
| 7 | the empty match at the end forgotten (25) | seen | all 10 |
| 8 | a run's states may differ in twin (13) | seen | 9; not utf (none) |
| 9 | a run's states may differ in distance (3, 13) | not seen | 7; not seq3, same3, utf (none) |
| 10 | a twin may head a run (14) | seen | 7; not nl3, seq4, utf (none) |
| 11 | minimizer ignores distances (12) | seen | all 10 |
| 12 | minimizer ignores twins (12) | seen | 8; not seq3, seq4 |
| 13 | first distance, not least (22) | seen | 7; not seq3, nl3 (none), seq4 (none) |
| 14 | edge value from the first survivor (8) | seen | all 10 |
| 15 | checker dropped one byte early (19) | seen | all 10 |
| 16 | pre-start walk one byte short (20) | seen | all 10 |
| 17 | distance 1 missed in the census (5) | seen | all 10 |
| 18 | stop inside a run records one place off (3) | not seen | 8; not seq4, utf (none) |

Plant 2 on seq3 changed no C (`-` in the table). Under the plants some matchers returned -1 and plant 11 also tripped pcrec's own `edge_guard`
internal error: 77 such lines in the 180 cells, all in planted builds. Wrong answers came only from the DFA sets, none from `vm` or `no-long-look`.

## What is only weakly tested

- **Rows 2, 3, 13, 14 (counted runs).** Plants 1, 2, 9, 10, 18 change few patterns on most lists (`same3` and `long` also see plant 10 well).
  `edge` sees them best (63, 21, 84, 121, 66 wrong), and it was written knowing K277. A sibling defect of a shape as narrow and unknown could pass.
- **Row 12, the twin half** (plant 12): at most 13 wrong patterns on any list.
- **No plant aimed at rows 7, 9, 10, 11, 15, 16, 17, 18, 21, 23, 24, 26, 27.** They held on the patterns run; how well a mistake there would show is
  not measured.
- **utf8** reaches little of the counted-run code (`dist+edge` 0 and 1 in the two utf lists) and sees none of plants 1, 2, 6, 8, 9, 10, 18.

## Not covered

- What pcrec refuses, matchers over the size limit, long texts (the plant round stops at 8 bytes plus the run shapes), streaming, caller-owned
  buffers, other compilers and CPUs, `-O3`.
- The plant round tests for a changed C under the first four sets only: a mistake that shows only under another set was not asked.

## The reboot

The box came back at 17:49 and the first agent was gone. The search was complete and committed (805328123). The plant round was not: its last output
is stamped 15:26, five lists for plants 1, 2, 9, 18, part of them half-written, and the round for plants 3 to 17 had not started. hunt4b ran only the
open cells (`chain6.sh`, 10 processes, 17:59 to 18:39). No hunting was repeated or added.

## A fifth group: my view

**No; stop here and decide, as D244 says for a group that finds nothing.** Group 4 was aimed at the one place a wrong answer had been found, ran
184,647 pattern runs there and found no second one, with every plant seen. The weak places above are narrow and named: a test row for each
counted-run shape `edge` catches would buy more than another wide hunt. If one is wanted anyway, plant the 13 unplanted rows first.

## STATE AT HANDOFF

Last ruling applied: R-1. OWED: none. All runs ended 18:39; nothing was queued or sent to the cloud.
