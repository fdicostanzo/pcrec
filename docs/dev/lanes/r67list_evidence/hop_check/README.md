# `\b(\w\w)\b` without the jump (main, 2026-12-30 11:23, gcc 15.2 -O2, five placements, box shared)

`python3 hop_check.py FRESHDIR` (losswhy's `lw.py`, two arms added). 4 KB without a match (N) and dense matches (F), cycles:

| arm | N | F |
|---|---|---|
| today | 5,506 (5,505..5,506) | 61,500 |
| groups on the DFA, the jump | 20,517 (20,516..20,518) | 36,397 |
| the same, `--memfn=no-window-skip`: today's table loop | 4,130 (4,129..4,130) | 30,930 |
| the same as ONE loop with the table, by hand | 4,134 (4,130..4,136) | 32,298 |

So the jump's limit (R-68) mends this pattern by itself; R-67's loop adds nothing where a table is read.
