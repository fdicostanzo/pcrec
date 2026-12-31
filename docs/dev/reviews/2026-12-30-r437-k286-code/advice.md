# advice

## Findings

Compiler builds of my own: noprobe (src/compile.c: `probe_owed` always false), seenfix (src3/, advice1_fix.diff), stopfix (src2/). Costs are instructions:u from
`perf stat` around the compiler (the box was at load 10; user CPU agrees where I took both). M = million.

**ADVICE-1. CONFIRMED (repro). advice. The factor the first run saw fit is still lost when the second run is refused by a DFA limit.** K288's class, one refusal kind left out.
Input: advice/w_dfa.txt = `(?:^|x)`, `(a){5,}(?:ab|c(d)){7}((a)|ab){0,12}` 12 times, `\Z`, 91-byte head shown; found on subject-lowsize, re-run on the SHIPPED `subject`:
`subject --features all -fprefilter --max-emit-bytes=1288234 --max-emit-code-bytes=90000000`: refused, "pattern too complex for the DFA engine (>10000 states; drop -fprefilter)".
With `--unroll=1` added, everything else kept: compiles, 1,287,970 bytes, a hybrid with the exact prefilter the caller demanded. `--unroll=2` does not.
Trace: `one-pass ended unroll-rescue` (so the first run's ladder had a fitting factor), then `refuse` at an overflow.
Cause: compile.c `size_refusal_final` (about 3055) returns at once for `SIZE_REF_NONE`, so `unroll_seen` passed at the FIT_REFUSE call (3989) is dropped.
limits.md 8.4 paragraph 4 now says a compile that started again without its one-pass search "names such a factor too where only the first run saw it fit"; here it does not.
Base names no factor either (its text was "try --engine=vm"), so no regression. The window is as narrow as K288's.
Fix, tried: append "; --unroll=K fits" to a non-size refusal when a factor was seen (5 lines, advice1_fix.diff). The input then names `--unroll=1`; two forced DFA refusals with no factor seen keep their text. No suite run.
Effort small; blast radius: refusal texts of `-fprefilter` one-pass inputs. Or say in paragraph 4 that only a size refusal names it.

**ADVICE-2. CONFIRMED. advice (D26's lowest tier). `drop -fprefilter` often leads to the next refusal.**
K286's own unit 144 times then `$`, `-fprefilter`: ">32000 states; drop -fprefilter"; without the option: "1067303 bytes of emitted code (limit 500000)". In my 170 random
large inputs, 14 had this refusal, and dropping the option left 13 of the 14 refused, for size (these inputs are chosen large, so this is no rate for ordinary ones).
On inputs whose VM program fits, dropping it compiled every time (see held). Base's "try --engine=vm" failed on them too, so the change is no worse.
The option IS the first obstacle, so the text is incomplete rather than wrong. Fix: one clause in tuning.md 2.11 paragraph 3, as paragraph 4 of limits.md 8.4 has for a raised limit
("can lead to a further refusal by a limit no attempt reached"). dfa.c 314, 502.

**ADVICE-3. CONFIRMED. speed, refusals only. The second probe costs up to 2.1 times the whole compile, for nothing where K = 1 is far over.**
Worst: `(?:^|x)`, `(?:a(b)c){2,9}(?:ab){3}((a)|ab){0,12}` 200 times, `$`, `-fno-size-term --size-cap=refuse`: base 1420M, subject 2977M, noprobe 1420M: 2.10, all of it the
one-pass probe. User CPU 0.23-0.28 s against 0.37-0.42 s. K = 1 is 971,022 bytes of code there against a limit of 500,000, with and without the one-pass search.
Same unit at 50/100/200/400/800: 1.39, 1.82, 2.10, 1.35, 1.28; at 150 and 250: 1.80 and 2.09. Second unit (`(?:^|[ab]x)`, `(a){5,}(?:[a-f]+(z)){8}(a|bb)`) at 60/120/240/480: 1.27, 1.47, 1.61, 1.23.
With default options, same worst input: 44921M to 48033M, 1.07. Growth is that of one more attempt, no new power of n. 10 of 111 refused random inputs were over 1.2.
Fix shape: skip the second probe when the plain K = 1 probe was over by far more than the one-pass search can save. I tried "not when that attempt was stopped early": it saves nothing
(K = 1 completes, stopfix 2.10), so it needs the figure and a margin; on one lowered-limit input the two texts differ by about 9.5 KB (87,189 against 96,647 bytes), not only the 1.2 to 1.5 KB
K288 quotes. A refusal of half a second does not need it; accepting the cost is reasonable. compile.c 3122, 3809, 3977.

**ADVICE-4. CONFIRMED. doc. limits.md 8.4 paragraph 4 gives the wrong condition for the second probe.** It says probes are made "where the ladder was not allowed to run"
and that such a compile "makes a second one". The code also makes the one-pass probe after a ladder that DID run and found no factor (compile.c 3977): default options, `(?:^|x)`,
`(?:[a-f]+(z)){8}(a|bb)` 300 times, `(x)$`: subject 33509M, noprobe 32607M = base. Fix: say that a refused compile whose one-pass search ended makes one more attempt with that search
at K = 1 where no factor is known, whether or not the ladder ran.

**ADVICE-5. CONFIRMED by ADVICE-3's runs. doc. A neighbouring paragraph is now untrue: limits.md 3.3.3 paragraph 2a** ("Such a pattern costs up to two compiles"; the second compile's
"artifact, messages or refusal is the answer"). A refused one now costs a third, one-pass, attempt, and its refusal can name a factor only the first run saw. Fix: one clause pointing at 8.4 paragraph 4.

**ADVICE-6. Reading only. doc, low, mostly older.** (a) limits.md 8.4 paragraph 1d counts further runs "(paragraphs 5 and 5a, at most seven)" and leaves out the second run after a one-pass search (1f); by
`compile_fitted`'s loop that is an eighth. Older than the change, in a sentence the change edits. (b) compile.c 1099, 1105, 1109 and 1117 say of four rows "it restarts nothing", while every row now
starts the size term over (4009); the meaning left is "no ladder run follows it". (c) compile.c 5183 still says "up to TWO full runs of the five ladder rungs" (older).


## PROBED-AND-HELD

About 3,800 compiles in all; largest pattern 29,608 bytes. Every advised command was run with the caller's other options kept.
- `try --unroll=K`: 70 of 70 true on random inputs (750 inputs drawn, 682 compiled in the end, 180 refused; limits 60000/31920 raised to near the K = 1 size; one-pass and other heads; options:
  -fprefilter, -fno-prefilter-collapse, -fno-size-term, --unroll=2/3/4, --engine=vm, --size-cap=refuse, --tune=-2/-1/1/2, -e utf8). `raise --max-emit-*`: 179 of 179 true, raised to 60,000,000.
- Byte by byte around the least limit where `--unroll=1` compiles (bisected; 3 patterns, 2 of them one-pass, source and code limit, six option sets on the first two): the factor is named from
  1 byte above that limit and never below it: no false advice at the edge.
- A factor seen with the match-here machine lost: the ladder path cannot meet it by reading (`lost_match_here_matters` needs a DFA artifact, ladders run on VM ones); the probe tests it.
- No factor named although `--unroll=1` compiles: 13 of the 180 random refusals. 12 need a fallback row after `--unroll=1` and were asked with `-fno-size-term` or `--unroll=N`: r435's GENERAL-5,
  NOTED there; not new. On two patterns bisected, none was named anywhere in the 60 bytes above the least limit. The 13th is ADVICE-1. Paragraph 4 promises only what an attempt saw, so it holds for the 12.
- `drop -fprefilter`, true on: states and goto states, context sets, with captures and without (--engine=vm), under auto, one-pass heads, -e utf8, --size-cap=refuse, -fno-prefilter-collapse.
  NFA row: own text, `--max-nfa-states`; raised, it goes on to the state limit. k7, auto-budget, context-atoms, lookaround-cells and one-pass-work: I did not reach them by a pattern; read only.
- Two routes at once: not reachable in my inputs. `&` (with bool-ops) refuses `-fprefilter` before any machine; a Unicode word set (-e utf8 --ucp) with it is refused earlier, by "-fprefilter requires
  the VM engine" or "(?aW)". By reading, span wins, then island, then forced. `--engine=dfa -fprefilter` is refused earlier too. A backreference keeps its own true text.
- Cost, accepted inputs: 59 random ones, worst ratio 1.0005. No one-pass head: 52, worst 1.0004. The extra ladder after `drop-end-mark`: w_550's unit 550 times 1.20, with -fprefilter 1.29
  (29917M to 38734M; attributed by elimination, not by a plant); `((a)|ab){4}[^a]{4,20}` 150/300/600 times 1.11/1.00/1.00, with -fprefilter 1.18/1.00/1.00; K286's unit 72/144/288 times
  0.97/1.00/1.00, with -fprefilter 0.39 (now accepted)/1.00/1.00. NOT run: w_550 at 2n and 4n, w_b and w_c (a time limit ended that script).
- 170 random cost inputs: none newly refused, none newly accepted.
- Spec text read against the change: limits.md 8.4 paragraphs 1c, 1d, 1f, 5, 5a and the rung table, 3.3.4, 3.9 paragraph 4, 8.1 paragraph 5; tuning.md 2.11, 2.16, 2.50; cli.md 1.13: nothing else untrue found.
  A grep for the old figure 79 as an attempt count found no reader left. I did not count the 93 by a run.


## End

CRITIC COMPLETE
