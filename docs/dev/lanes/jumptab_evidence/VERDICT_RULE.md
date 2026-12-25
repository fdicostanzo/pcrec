# The verdict rule, written before the timing run

Committed before job `295-jumptab-time`. `ana.py` carries it out; if the two differ, this file holds.
Seen before it was written: a smoke run of the script on four patterns (`lower`, `mail`, `kw5`, `quad`) with the box at load 5.
Those four are therefore in the half used to choose.

**Cells.** One pattern, one text, one entry (search, or match-here). Its value for a form is the median of 3 rounds of the round's median cycles
(9 samples; a form whose single pass takes over 40 ms has 1 sample a round). A cell counts only if it is REACHED: for the search, the counting form took at least
0.05 machine steps a byte on that text (`answers.tsv`), or else the first search did all the work and no form can differ. Every match-here cell counts.
Of the growth texts only the longest (`g4`) is a cell; the three together give the growth. A cell whose answers moved or differ from today is a red run:
stop, no verdict. `vm` giving up at its own work limit is not red; it is a loss for `vm`.

**Faster.** Form A is faster than B in a cell when B/A is over 1 + band. band = the largest of 5 %, this cell's own null (`again` and `today2` against `today`),
and the 95th percentile of those nulls over all counted cells of that entry. If that percentile is over 15 %, that entry has no verdict. Otherwise the cell is a tie.
A form wins a PATTERN when the median of its ratios over the pattern's counted cells is outside the entry's percentile band (at least 5 %).

**What is compared.** `code` against `rows`: one thing changes, so this is the answer about jumps and tables. `code` against `today`: what a user would get.
`rows` against `today`: the control. If its median over patterns is outside 0.90 to 1.10, `code` against `today` is reported as mixed with the generator's own difference.
`codenj` (no jump tables from gcc) and `flat` (no inner loop) are reported beside them and never chosen.

**Facts tried**, all known when the pattern is compiled (`facts.tsv`): states (all machines), forward states, byte classes, share of transitions that stay,
distinct next states per state, predicted changes per byte, predicted surprise in bits per byte.
**Conditions tried**: always code; never code; one fact at or under, or at or over, one line. Nothing with two facts.

**How a condition is judged**, for each entry, for `code` against `today` and again against `rows`:
1. Choose on the choosing half: the most ties-excluded cells right; on equal counts `always`, then `never`, then the order above.
2. Judge on the other half: (a) right in at least 80 % of its decided cells, with at least 10 decided cells; (b) no pattern it gives to `code` is over 10 % slower
   on any natural text (prose, log, C source) in a counted cell; (c) if it is not `always` or `never`, it is right in more cells than either of them.
3. All three hold: the condition is proposed. If not: "no condition does it", which is a full result. No second try on the judged half.

**The halves** (forward states in order, every other one; the four seen are put in the first):
choose: lower sp2 eqline hex0x mail mail5 pairs catsat aws kw4 kw5 union quad isots uuid hexgz sleep
judge: nondig eqword abcd quoted xy wdig colour abatc dig8 quad3 kw2 runs5 foobar kw8 ipv6 alt8 dot864

**The VM (R-1, R-2).** Over the patterns where `code` wins against `today`: `vm` is NEAR when its median over the same cells is at most 1.10 of `code`,
and SAFE when it does not give up on any text and its cycles a byte on `g4` are under 1.5 times those on `g1`. If more than half are near and safe, the finding is an
engine CHOICE, not a new form. If more than half are near but not half are also safe, the choice needs a proof that a retry is short. Match-here is judged apart, near only.
