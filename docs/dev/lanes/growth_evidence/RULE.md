# growth: the rule, written before the first measured run (2026-12-31)

Known before it, and not measured again: `docs/dev/lanes/gccwork_report.md` (why gcc is slow; the entry switch; the 449 real patterns) and main's trial (`trial_notes.md`).

**Units.** Compiler work: user instructions of the whole compile (`gcc -O2 -w -c`), in millions, M. The GROUP STEP's work: that, less the work on the same file with the
walk's body replaced by a constant answer. Run time: cycles a match where a text holds many matches, cycles a byte where one match fills the text.
pcrec's counts of a walk, from its text: S states, E jumps to a state, R registers, O register writes, B bytes of C, L states of the largest knot (strongly connected component).

**Populations.** REAL: gccwork's (`real.py`, every distinct pattern of our tests and pcrec-bench whose `--engine=dfa` artifact holds a walk), all. BIG: `finish_big.py`'s 28.
SCALE: families that grow one thing, each at five sizes or up to a refusal (`pops.py`). Nothing is left out after the data; a compile over 120 s or 4 GB is a row that says so.

**Premise.** N = 7, 8, 9, 10 of `(a|b)*a(?:a|b){N}`: 6,336 / 20,225 / 72,779 / 271,296 M, each within 10 %. Else stop.

**"X predicts the work"** (question 1). For each count alone, and S x R, S x L: the group step's work = a X + b X^2, a and b not negative, fitted on logarithms over all but one family, asked of
the family left out (each family of SCALE is one; REAL and BIG together are one). Judged on rows whose group step costs 1,000 M or more. PREDICTS: nine in ten within a factor 2 and all within 4.
BOUNDS: no row over 4 times the prediction, whatever lies under it. If none predicts, that is the answer, and the best bound is named.
"Leaves the straight line" at X* = a / b: there the work is twice the line's.

**A cut works for the compiler** if in every family of SCALE its group-step work at the largest size is at most a third of one function's, or under 2,000 M; and doubling the size there costs at most 2.5 times.

**Answers.** Every group of every match of every form equals one function's and libpcre2's; counts printed. One difference: that cut is out until explained.

**Run time.** One process at a time on core 6, forms in an order shuffled anew each round, at least 9 rounds. Each form is linked in three placements (padding before it). For a cell (pattern, text):
- a form's figure: the median over placements of the median over rounds; its spread: the largest distance of a placement's median from that figure, in the cell's own unit;
- the bar of a cell: the sum of the two spreads of the two forms compared, never one number for all cells. SLOWER or FASTER: a difference over the bar. Anything else: no difference seen;
- STEADY: over the rounds of one placement the 90th percentile is at most 1.05 times the 10th, and the three placements' medians lie within 1.05. An unsteady cell is reported with its range, never as a cost.
- Misses of the jump predictor are counted in the same runs; a loss is explained by them and by the emitted code (D233), and the cause is checked by changing one thing.

**A cut is recommended** only if it works for the compiler, is right everywhere, is safe (no stack that grows with the text at any setting tried), and in no class of texts (short, medium, long) costs more than 5 % at the middle over the patterns it touches.
Otherwise the report says what it costs, and the limit is given without it.

## Amendment, still before the first measured run (ruling R-1 of main, 2026-12-31 12:28)
The part "X predicts the work" is dropped with question 1: `gccwork_report.md` answers it. Forms compared, four: `one` (today), `door` (gccwork's entry switch, `variant.py doorsw`), `tail` (one function a state, tail jumps),
`parts` (functions cut where the machine never comes back, neighbours packed up to 64 states; a knot is never cut). Run time and safety: `tail` and `parts` only, `door` beside them where it costs nothing.
Safety is asked first; if `tail` and `parts` both fall there is no timing job. SAFE: at no setting tried does the stack grow with the text, no crash, no other answer.
"Works for the compiler" is judged on the families where one function's group step costs over 2,000 M at the largest size.
