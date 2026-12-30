# cure: why the fixed-place patterns lost, one change at a time (manager, 2026-12-30)

`cure3.py`, `cure4.py`, `cure4_clang.py`: the night's own programs (`../night.py`), with ONLY the search's byte loop changed. They import
`arms.py` of lane loopwhy (`../../loopwhy_evidence/`; the paths in the scripts name its worktree). Run: `python3 cure4.py OUTDIR g58 g59 ...`.
Five code layouts, two lanes running on the box: read factors, not percents.

gcc -O2, cycles for 4 KB without a match (one cycle a byte = about 4,100):

| pattern | today | groups on | one loop | one loop, table test |
|---|---|---|---|---|
| `([aeiou])[bcdfg][hjklm]...` | 4,162 | 8,225 | 8,215 | 4,127 |
| `([aeiou])[bcdfg]...` (10 sets) | 4,175 | 8,241 | 4,121 | 4,124 |
| `([^a-z ])` | 4,055 | 8,029 | 8,031 | 4,038 |
| `\b(\d{4})\b` | 4,054 | 12,033 | 4,032 | 4,034 |
| `([.!?])\s` | 4,165 | 6,298 | 4,129 | 4,133 |
| `([aeiou])[bcdfg]...` (watch row) | 4,153 | 7,383 | 4,120 | 4,122 |

- Cause: the window search's byte loop, which the same pattern WITHOUT groups runs today as well. Today's VM search has a plain table loop
  (one cycle a byte). Two parts: the loop's jumps (loopwhy), and a set of several ranges tested by compares (the table cures it).
- Dense text is unchanged by it (groups on stays 1.6 to 4 times faster than today there).
- `\b(\w\w)\b` runs another loop, a hop by a table: 20,480 cycles; one step in its place 12,326; today 5,521. The hop is part of the
  loss, not all of it.
- clang (noisier run): today's table loop is about 4,150 there too; groups on 4,038 to 12,289; one loop with the table 6,500 to 7,960.
  No spelling tried wins everywhere on clang.
- NOT examined: `(b|c)` and `([+-])\d` on dense text (two memchr), `(\p{Lowercase}+)\p{Uppercase}` (landmark walk),
  `((?:a(?!b)|ab)(?:cd){0,3}b)` (5 %).
