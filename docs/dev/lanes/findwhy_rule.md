# findwhy: the rule for the night timing, written before it

Committed before job `290-findwhy-timing` runs. `findwhy_evidence/ana.py` carries it out; if the two differ, this file holds.

**Seen before it was written.** Instruction counts of every arm on every search, and cycles taken on a busy box
(load 9 to 16), for all patterns, both halves. So the arms and the list of candidates below were chosen knowing those.
No figure from a quiet box was seen. The halves guard only against picking the threshold on the noise of the night.

**Population.** 293 distinct searches (`night_ids.txt`) of the 843 in `pop.tsv` (the corpus, the bench and the reviewer's
patterns whose `--no-captures` build is the window search): all 143 whose stop is found by a byte loop ("walk"), all 65
found by two `memchr` streams, all 30 with the skip table, the 15 `memchr` and other ones that count over 1.05 on a natural
text or on the text without a match, and the 40 lowest by sha256 of the rest. The last 150 are reported, never judged.

**Arms** (`arms.py`; each the emitted C, gcc -O2): `K` today's window search; `K2` the same program again, the null;
`D` the DFA walk (`--memfn=no-window-search`); `S` K with the finding loop on its own cursor; `T` K with the stop's test
read from a 256-byte table; `M` both. S, T and M exist for the walk patterns only.

**Texts.** `none` 4 KB with no candidate; `late` the same and one match at the end; `dense` matches packed; `near` matches with a
wrong last byte, packed; and 256 KB each of prose, a web log, C source, CSV. A pass finds every match. A text a pattern cannot have is missing.
The same text is passed over many times, so the branch predictor may learn some of it: gains and losses from guesses are understated.

**One figure.** Cycles a byte: the median of 7 rounds, each a new process and the median of 5 samples of at least 1 ms. The arm that goes first rotates.
A regime is `none`, `late`, `dense`, `near`, or `natural` (the geometric mean of a pattern's four natural texts).

**Red, no verdict at all:** an answer that differs between arms, a counter that was shared, a missing round.

**Null.** Per regime, band = the 95th percentile of K2 against K over all cells, at least 3 %. Over 10 %: that regime has no verdict.

**Verdict 1, the cause.** Among walk patterns where K is over 1.10 of D on `none` (at least 10, else no verdict): if M is within the band of D for
80 % of them, the two text changes account for the loss. T alone and S alone are printed beside it.

**Verdict 2, the mend.** Candidates, one line on one fact (the number of compares in the stop's test, known when the text is written): S always;
S up to 6, 4, 3, 2 or 1 compares and M above; M always. Score: the geometric mean over regimes of the geometric mean over patterns, against K.
The pick is the first in that order (fewest tables) within 1 % of the best on the choosing half (sha256 of the pattern, even). On the other half it HOLDS when
(a) no regime's mean is over 1.01 of K; (b) at most 2 % of natural cells are over 1.10 of K, and each such cell is named;
(c) of its patterns that lose on `none`, 80 % come to within 1.05 plus the band of D. Otherwise "does not hold". There is no second try.

**Verdict 3, which search.** With the pick in place: if at most 5 % of the walk patterns are over 1.10 of D on natural text, the window search
keeps them and no price between the two searches is needed; else a choice is still needed. `near` is printed apart with the width, and is not judged here.

**Not said by this run.** One box (Zen 4), one gcc (15.2); byte loops only for S, T, M; the short-call cost of a table's cold cache lines is not measured.
