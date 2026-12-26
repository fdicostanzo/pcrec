# tagcensus: the pass mark, written before any time or instruction figure

Committed before the first run of any matcher in this lane. Seen before it: the count of patterns by structure, and one emitted C file, read.
`tagcensus_evidence/ana.py` carries it out; if the two differ, this file holds. The verdict is taken from CYCLES (tonight). Instruction counts are
reported beside them and decide nothing.

## Words
- TODAY: main's artifact of a captures-only pattern: the DFA finds the match (forward, then backward), then the VM runs over it again and writes the groups.
- STUB: the same C with that second run cut out; it reports the whole match only. TODAY minus STUB is all that ANY better way to find groups could save.
- TAGGED: the same C with the second run replaced by a DFA walk from the known start to the known end that writes every group. Two forms: `table` (rows,
  as pcrec's DFAs are today) and `code` (a label per state). ONE thing changes between the arms: the second pass. The first two walks are the same text.
- Class A0: no register write. A1: register writes, none in a loop. B: a register write in a loop. (By tdfa_eval.md's construction.)

## Population and texts
All captures-only patterns with a group at no fixed place (375 today) whose artifact has the DFA in front and whose tagged machine the study builds. One
pattern, one vote. Patterns with no DFA in front (75) are counted, not timed: they would change their search too, which is a second variable.
The list of about 24 printed one by one is: `(\w+)=(\d+)`, `(a+)(b+)`, `(\d+)-(\d+)`; every pcrec-bench pattern that builds; then the lowest sha256 of the
pattern text until there are 9 of A0, 9 of A1 and 6 of B. It is for reading; the verdict uses the whole population.

| kind | text | group |
|---|---|---|
| `dense` | the pattern's own matches (up to 8, short to long), one filler byte between, repeated to 16 KB, find-all | matching |
| `record` | the same matches, each its own subject, one search each | matching |
| `long` | one match of 200 bytes or more where the pattern has one, repeated to 16 KB, find-all | matching |
| `sparse` | prose with one match put in per KB, find-all | mixed |
| `none` | 16 KB on which the pattern finds nothing (prose, else log, CSV, C source, a filler byte) | control |
| `prose`, `log`, `csv` | 32 KB of ordinary text, find-all | natural |

A cell counts when it holds a match (`none`: when it holds none). A cell where TODAY, STUB or TAGGED differ in an answer from libpcre2 is a red run: no verdict.

## The band (tag-loss-bar, 12-12: "A" = D186 with D206 addendum 4)
band of a kind = the larger of 4.4 % and the 95th percentile of that kind's own nulls (the same function under two names; the same C compiled twice).
A kind whose percentile is over 10 % has no say. If `dense` or `record` has no say, or fewer than 20 patterns have a counted natural cell, the verdict
is UNDECIDED for the condition that reads it, and the report says so.

## Test 1: is there time to win? (STUB against TODAY)
share = 1 - STUB/TODAY. A pattern's value in a group is the median of its cells' shares. Both must hold:
1. matching texts: the median pattern's share is at least 20 %;
2. natural texts: the median pattern's share is at least 10 % (the figure [CAPTURES-DFA-MB] already asks for).

## Test 2: does a tagged DFA give it back? (TAGGED against TODAY, each form by itself)
1. matching texts: the median pattern is at 0.85 of today or less;
2. natural texts: the median pattern is at 0.95 or less;
3. LARGEST LOSS ALLOWED: none beyond the band, in any counted cell of any admitted pattern. A loss counts when all 3 rounds show it;
4. the patterns admitted are at least half of those timed.

"Admitted" may be all, or all on one side of one line on ONE fact known when the pattern is compiled: class (A0, A1, B), states of the tagged machine,
registers, number of groups, shortest match. The line is chosen on half of the patterns (even places in sha256 order) as the one that admits the most
patterns with no loss there, and judged on the other half. No second try. A losing pattern left in the judged half fails point 3, whatever the median says.

## Verdicts
- **DESIGN, both blocks** (tag edges and registers): test 1 holds, test 2 holds for one form over A0 + A1 + B, and point 1 holds on A1 + B alone.
- **DESIGN, the smaller half** (a finish with no register): test 1 holds, and test 2 holds only when A0 alone is admitted, or point 1 fails on A1 + B.
- **NO, for speed**: test 1 fails, or test 2 fails for both forms. Tag edges then rest on the predicate language alone.
- **EXCEPTION to the owner**: everything holds but point 3, and the losing patterns are 3 or fewer. Named one by one; not a yes.
- `STUB` far under TODAY while both tagged forms fail is also a result: the time is in the VM's own second run, and mending the VM would win it with no tag.
