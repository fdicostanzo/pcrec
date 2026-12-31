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

## Which form of the new loop loses (main, read after the verdict: a lead, not a result)
From three compares up the loop writes a BIT TEST instead of the compares where the bytes lie within 64 values (`wl_bits`).

| form | patterns | natural | natural cells over 1.10 |
|---|---|---|---|
| 1 compare | 30 | 0.878 | 4 of 120 |
| 2 compares | 30 | 0.781 | 9 of 120 |
| 3 compares, written as compares | 17 | 0.897 | 0 of 68 |
| 3 compares, bit test | 13 | 1.041 | 24 of 52 |
| 4 compares, written as compares | 17 | 0.915 | 0 of 68 |
| 4 compares, bit test | 13 | 0.870 | 1 of 52 |

The bit test at three compares has 24 of the 38 losses. Without the two bit-test groups 13 of 376 cells are over (3.5 %), still past the
2 % of the rule, so the near-miss loss at one and two compares needs its own cause first.
Owner, 2026-12-31: "Could it sit on a flag default off ?" It can: one row of the kit's table (about 250 lines, no pcrec source); its deny
gives the build before's bytes; the kit has a row kind that a bare `--memfn=NAME` turns on (`span-loop`).
