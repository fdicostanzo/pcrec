# The marks of step 1, written before any timing (2026-12-30)

**Population.** Every distinct corpus pattern whose DEFAULT artifact holds the walker (`rx_targets_`), DFA artifacts and VM artifacts alike: all of them, no sample.
**Arms** (one compiler, `trial.diff`, chosen by OW_FORM): `t` today; `u` today again (the noise); `l` today plus a loop at each state that stays; `s` the group step's
form (the loops; two ways on are one test, more a `switch` over the class); `c` the loops, up to five ways on are tests, more a `switch`.
**Texts**, made from the pattern's own machine by walks weighted by how often a byte stands in this tree's prose and C (`texts.py`): `M1` one matching record again and
again; `M` up to 64 matching ones; `L` 64 that fail after three bytes or more; `E` 64 that fail within two; `T` all of them as one text, find-all, only where the
scan may start past 0. The unit is one call (`T`: one text). Every arm must give today's answer from every start of every text, else no verdict.

**A cell** is a pattern and a kind of text. Its value for an arm is the median over 5 placements of the lowest of the rounds, in cycles a unit.
Its band is the largest of 3 cycles, |u - t| in this cell, and t times the 95th percentile of |u - t| / t over all cells. Better or worse means outside the band.

**STOP** if, for each of `l`, `s`, `c`, one of these holds:
1. it is worse in more cells than better, or its cycles summed over all cells (each cell capped at 200, so no single pattern decides) are above today's;
2. it is worse in more than 5 % of the cells and no fact below tells those patterns apart.

**The facts**, all known when the pattern is compiled, one at a time, one line each: states; the widest stay in bytes; the most ways on of a state (dead counts as one);
byte classes; the machine may start past 0; the expected surprise of the next state in bits (bytes weighted as above). A fact is chosen on the patterns of even
rank (by number of states) and judged on the odd ones: worse in at most 5 % of the judged cells it gives to the form, better in at least twice as many as worse.
Fail that and the fact does not tell. No second try on the judged half.

**Both ways of reading it are reported**: `l` against `t` (loops alone), and `s`, `c` against `l` (what the jumps cost once there are loops). A form that wins only through
the loops is said to win only through the loops. Every class that loses gets its cause read from the emitted C (D233).
