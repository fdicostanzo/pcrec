# r69why: the cause of R-67's 13 natural losers at one and two compares (kit request R-69, NEED 1; reading and hand timing)

Lane r69why (opus), branch `lane/memfn-r69why`. Rulings: `r69why_rulings.md` (last applied R-0). Evidence:
`r69why_evidence/` (cause.md is the full reading with its predictions; c/ the texts; mkvar.py the one-change programs; drvd.c the
direct-call driver; linux_cmd.sh and timing_cmd.sh the commands main ran). x86 asm: main's branch `lane/r69why-linux` a2eb0423d,
`docs/dev/lanes/r69why_evidence/linux/r69why_asm.tgz` (same.txt: our 18 texts equal the night's byte for byte).

## The losers (MEASURED by the night run, `r67time_result/cells.tsv`)
g0018 `[\x00-&]{2}[a-z]\b`, g0023 `([\x00-"]{5})(?=\W)`, g0034 `[P-R]{2}[a-z]\b`, g0038 `[K-N][0-9]{2}\b`, g0059 `[\[-`]{2}[a-z]\b`,
on prose, log and source. Instructions and taken jumps a byte are equal for O and N (g0034 log: 7.05 / 7.04, 1.0000 / 1.0000);
only the mispredicts differ (0.0063 to 0.0209 a byte). Per stop byte (COUNTED from the texts) O pays about 0.6-0.96 misses, N 0.9-3.1:
N adds 0.2 to 2.1 mispredicts a stop. At ~20 cycles a miss that is the whole loss (g0034 log: 0.29 of 0.30 cycles a byte).
The winners at the same compare counts (g0033, g0043, g0044, g0053) are the patterns where O was a two-level loop; N saves 1-2
instructions a byte there. On the losers O was already one loop, so N saved nothing and paid the misses.

## The cause, read from the x86 machine code (READ; gcc 15.2 -O2, the night's timed objects)
- The byte loop is the same seven instructions in O and N on all five (load, subtract, compare, `ja` to the head; one taken jump).
- The stop path differs by ONE compare and branch: O runs `lea K(c); cmp n; jae out` (its text's `if (!(c + K < n)) break;`, never
  taken inside a text) before the TEST; N has none, because R-67's loop bounds the pointer at `s + n - K`, which moves that test
  into the loop limit. A stop runs three conditional branches in O (exit, bound, TEST) and two in N (exit, TEST); the TEST's failure
  jumps to the loop head in both.
- Not the cause, as read: `__builtin_expect` (N.noexp's stop path is N's instruction for instruction on x86; the arm64 alignment
  effect does not carry over); alignment (the four placements put both heads at every 16-byte offset of a line); the `\b` block's
  place (it runs on 0.3-10 % of stops).
- Why one fewer branch costs a mispredict on Zen 4 is NOT readable from the code (a predictor fact: HYPOTHESIS). The one-change
  timing below decides whether this branch carries the extra misses.

## The one-change check (predictions in cause.md, written before any timing; timing_cmd.sh at b88245a52, main's box)
| prediction | one change | expected | outcome |
|---|---|---|---|
| P0 | direct calls (driver) | N/O within 0.05 of the night's | |
| P1 | N without `__builtin_expect` | misses back to O's (EXPECTED REFUTED after the asm) | |
| P2 | O with `__builtin_expect` | O gains N's misses | |
| P3 | controls g0049, g0033 | no move; g0033 keeps its saving | |
| P4 | placements | the loss at all four | |
| P5 | N.bnd: N walks to n and tests `c + K < n` on the stop path | misses a stop within 0.15 of O's on 9+ of 13 cells | |
| P6 | O.n2: O's walk bounded at `c + K < n` (gcc drops the stop-path bound) | O gains half of N's extra on 7+ of 13 | |
| P7 | g0033.N.bnd, g0042.N.bnd | instructions within 0.3 a byte of N's | |

VERDICT LINES: (left empty until main's run; the results sha comes from the manager)

## Can it be mended in the kit's text? (by outcome; no kit change built here)
- If P5 and P6 HOLD (the bound branch is the cause): the mend is in the loop's text, gcc arm only: keep the one loop but bound the
  pointer at `s + n` and test `c + K < n` first on the stop path (N.bnd's form). Its price is read from P7 and dis/: on arm64 gcc keeps
  a second induction variable (one more instruction a byte); if x86 does the same the form must be rewritten to keep one
  (for example test `p + K < s + n` from the pointer). Clang is unaffected (it compiles O's text).
- If P5 holds and P6 does not: the bound branch is sufficient to mend N but not the whole story; mend as above and name P6's figures.
- If P5 is refuted: the cause is not this branch; the figures go to main for the off-by-default form (a bare `--memfn=NAME`).
- The bit test (R-69's second NEED: where it earns its place) is NOT measured here: it needs patterns neither run has seen and a
  rule frozen before the run, which is the build lane's. What this lane adds: at 1 and 2 compares the loss is the stop path, not the
  test form, so the bit test question is separate (24 of the 38 losses are the bit test at three compares, README).

## Patterns for the suite
None: every arm and variant gives the same matches and hash on prose, log, source, records and short (Mac answer check, 6 programs
for each of 9 patterns). No pattern had a questionable answer.

## STATE AT HANDOFF
STATE: draft, awaiting main's timing (queued for the 15:00-15:40 window).
OWED: main's timing_cmd.sh run at b88245a52 (`run-linux/r69why_timing.tgz`); then the verdict lines and the mend line.
Last ruling applied: R-0.
