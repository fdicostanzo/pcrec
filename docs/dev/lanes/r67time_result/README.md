# R-67, the gcc one-loop byte walk: the night timing of 2026-12-31 (VERDICT c=FAILS)

Run 00:18, 332 s, box quiet (the owner had freed it). N = 40810e1a3, O = a8c7020f0; rule: `../r67time_rule.md` on the kit's branch
(frozen at c36d60faf). `verdict.txt` is the reader's output; `cells.tsv` the lowest round at each placement (from 9,120 programs).

| compares in the window test (30 patterns each) | natural texts, new / today | no match | natural cells over 1.10 (limit 2 %) |
|---|---|---|---|
| 1 | 0.878 | 0.824 | 3.3 % |
| 2 | 0.781 | 0.736 | 7.5 % |
| 3 | 0.957 | 0.938 | 20.0 % |
| 4 | 0.895 | 0.956 | 0.8 % |
| all | 0.875 | 0.859 | 7.9 % |

- Three compares: in five of the losers the new loop runs 12 instructions a byte without a match where today's runs 9 or 10: 2.0 to
  2.1 cycles against 1.51 (today's reads 2.01 at one of four placements).
- Two compares: g0034, g0038, g0059 are equal without a match (7 instructions, 1.01 cycles) and lose where near misses are common.
  Cause not found.
- No row, by the rule; the loop is kept on lane/memfn-r67 (owner, 2026-12-29: save it). A narrower row needs its own rule and fresh patterns.
