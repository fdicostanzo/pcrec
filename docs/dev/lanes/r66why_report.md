# r66why report: why R-66's own-byte look costs what it costs

STATE: done

## Findings
All figures: Ryzen 7 7700X, gcc -O2, user cycles a look (ns), difference to `before`, +- noise. Three timing jobs of one-change variants, their rule committed before each (`r66why_rule.md`).

1. **o003 `(a)(b)?(c)?`: the look is not the cause.** +4.7 +- 0.3 cycles (+0.87 ns) on 64.6 (12.6 ns).
   - With the look taken out of `after` and gcc's other changes left in, +2.9 of the 4.7 stay. Equivalent rewrites of that code move the match by 0 to +6 cycles, in no order of their instruction count.
   - The cause is a wait in the other half of the match. gcc writes the captures with 16-byte stores; the next search starts from `c[0][1]`, the upper half of one. How long that takes depends on what runs just before it.
   - Check, one change in every arm: 8-byte stores (`-fno-tree-slp-vectorize`; the search function's text is the same). The loss falls from +4.7 to **+1.2 +- 0.3** (+0.25 ns). The two worst variants fall from +5.6 and +6.2 to +1.3 and +0.7.
   - The flag changes every such store in the match function, so "the store of `c[0]`" is the likely one, not a proven one.
   - o017 has the same search function and pays 2.0 +- 0.2 here (1.0 last night). It is not held up by that wait: 8-byte stores leave its `before` where it was (54.8 against 54.4).
2. **The same loss is in the shipped code today, without R-66.** With 8-byte stores `before` itself goes from 64.7 to **54.4 cycles a match** (12.6 to 10.7 ns, 16 %) on o003. Seen on this one pattern; o017 gains nothing. Worth its own row; a flag is not something an artifact can count on, so the emitted C would have to change.
3. **o016, o021: the 1.4 cycles are not the compare either.** `before`'s own assembly with only the compare and its jump added costs **+0.05 +- 0.01** and 0.00 +- 0.10. gcc rewrites the code around the look (copies of the position, the jump into the middle of the code after the call); with it the same test costs +1.4. Which of those pieces it is was not separated.
4. **A cheaper writing exists, but it did not pass my rule.** As a statement, `if (s[p] != b) { q = memchr(..); .. }`, the look costs the twelve patterns +0.52 % +- 0.84 instead of +2.48 % +- 1.22, and is lower on 27 of 33 cells. The rule also asked for "nowhere over 1 cycle worse than as built": o025 `a?b?c` is 1.2 to 1.3 worse. On the slow `^` texts it gives back 1 of 11 to 12.5 cycles. Moving the compare down to the call is no help (worse by 0.8 on o016).
5. **Break-even** (share of looks that find the byte):

| row | hits in a pattern the CPU can guess | hits at random | a miss | a hit, all looks hitting |
|---|---|---|---|---|
| forward, DFA scan | 11 % | 68 % | +1.8 | -8.3 |
| forward, landmark walk | 4 % | 67 % | +0.6 | -12.1 |
| back (`(?m)^`) | 6 % | 64 % | +1.0 | -14.0 |

   At random the worst is near 40 to 50 %: +4 to +6 cycles a look, from 0.4 to 0.5 wrong guesses. Ordinary text hits 0 to 7 %: below break-even on every row but the landmark walk's. As a statement the forward rows break even at 3 % and 0 % (guessable), 63 and 64 % (random).
6. **Scope: I would choose (b), only in the artifacts of the one-pass `^` search.**

| scope | ordinary patterns | slow `^` texts (h1, h2, h3) | what it gives up |
|---|---|---|---|
| (a) everywhere, as built | +2.48 % +- 1.22; up to +4.7 cycles a match | -12.1, -9.0, -12.5 of 20 to 22 cycles a look | nothing |
| (b) one-pass `^` only | 0, the text does not change | the same | patterns without `^`: c1 `(?:a+\|\b)+x` -9.9 of 20.9; s8 mixed -7.2 a look; s11 `(?m)^` given -3.9 |
| (c) by a test, `p != search_from &&` | +0.85 % +- 1.64; o003 still +5.6 % | -12.3, -9.9, -12.5 | nothing |
| (c) first search peeled off the loop | +0.36 % +- 1.99 (o017 -4.3 %, o018 +3.1 %) | not built for these sites | more text |

   (c) does not do what it promises: where a match has one look, the test costs what the look costs, and where it has many (o016: 62) nearly all are on the way back. (b) costs nothing on the patterns that lost and keeps all of what D243 approved. Not measured: what (b) costs a `^` pattern on ordinary text. If the owner wants c1's gain too, the statement writing everywhere is the candidate; it needs last night's whole population again.

## How the emitter can know each case (facts, D157)
- (b): `pcrec_scan_moved(cx)` (src/opt/scan_choice.c:226): the pattern holds a start anchor and the table gave it the one-pass search. `run_is_one_pass` (src/core/compile.c:682) is the wrong one to ask: a test lever sets it too. All three `^` cells reach the look through `find_site` (src/gen/emit_dfa.c:8328), the one constructor of the PF and landmark sites. The fact to state there: "candidates of this search may be neighbours: a start anchor is in the machine". The kit decides what to do with it.
- (c): the kit holds both texts already, `lo` and the activation's origin `start` (`find_hooks`, src/gen/emit_dfa.c:8370; `PCREC_MF_ORIGIN`, src/gen/memfn_sites.h). The peeled form is pcrec's loop, not the kit's statement.

## Limits
- o003 by the letter of round 2's rule names "the copy of the returned position" (that arm took the loss to +0.2). I do not report that as the cause: two arms that also drop that copy, or another one, cost +4.0 and +6.2. Round 3 was added to settle it.
- Rounds 2 and 3 have rules written after the round before was read; the report's file says so. Round 1's variants keep last night's texts, so nothing here is a new population.
- o019 and o025 are noisy in round 1 (up to +- 6.8 and +- 1.5 cycles); no conclusion rests on them alone.
- Where last night and tonight differ: o017 1.0 and 2.0, o024 0.8 and 1.4, o025 +0.8 and -0.6 cycles a look. Same objects, other neighbours in the program. A difference of 1 cycle a match on these patterns is not stable between builds.

## Evidence
`docs/dev/lanes/r66why_evidence/`: `build.py`, `build2.py`, `build3.py` (the variants), `drv.c`, `time.py`, `ana.py` (`OUT2=1` round 2, `OUT2=3` round 3), `result.txt`, `result2.txt`, `result3.txt`, three job scripts. Jobs r66why-timing (first try requeued itself: box not quiet), -timing2, -timing3: green, load 0.8 to 1.3, no moved answer, no shared counter. Programs in scratch/r66time/why, why2, why3.

Nothing under `src/` or `memfn/src/` was changed. No pattern gave a wrong answer; none to add to the suite.

## STATE AT HANDOFF
Rulings file: none named in the brief. There is no `r66why_deliver.txt` from the manager; `scripts/lanecheck`, run without one, says DONE rc=0.
OWED: none
