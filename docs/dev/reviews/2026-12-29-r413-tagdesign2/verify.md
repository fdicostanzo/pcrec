# r413 verification (coordinator, inline; box free from 03:34, no timing)

| finding | verdict | the run |
|---|---|---|
| evidence re-run | HOLDS | drill, miss, today, visits, cost, plants, instr findall / none / long / here: byte-identical; instr record: one cell 0.535 for 0.534; lab named and big: 0 wrong, the committed counts; lab anchored 61, first 1,000: 0 wrong of 8,663,813; verify big: 0 wrong |
| evidence re-run, `ratio.txt` and lab pop | STALE (review D2) | ratio: 354 patterns against the committed 357, 21 left out against 18; the anchored sample 3,000 against 2,999. lab pop: 20 left out against 17, 3 of them "TooBig nested empty loops", 3,663,140 matches, 0 wrong. The 100 s limit in ratio.py also makes one anchored pattern come and go with the box's speed |
| FIX-1 | HOLDS | `PCREC_DFA_BUILD_TRACE=1 --engine=dfa --no-captures`: `(?:(?<=ab{0})(b)\|(b))` builds checker-forward, priming-forward and checker-reverse; Python on the equivalent `(?:(?<=a)(b)\|(b))`: `ab` g1 = 1..2, `cb` g2 = 1..2 |
| FIX-1, FIX-9, one test for all | found here | checker machines are built for `(?<=fo)`, `(?=bc)`, `(?<=ab{0})`, `^(?!foo)`, `(?=ab)`; none for `(?<=a)`, `(?=[,;])`, `\b`, `(?<!\d)..(?!\d)`. So `nfa.nchk != 0` or an `N_GSTART` is section 4's test, and it is in the tree (internal.h:3417-3422; dfamemo.c:518 reads it) |
| FIX-2 | HOLDS by quote | gen.py `final` / `assign`: the model stores the groups itself, a list for each end state and view |
| FIX-3 | sites not re-counted; the contradiction holds by quote | |
| FIX-4 | HOLDS | internal.h `PcrecBuildSite.cap` is one `PcrecLimitId` a row |
| FIX-5 | HOLDS | dfamemo.c:564-580: `pcrec_build_dfa`, then `if (!d->island) pcrec_minimize_dfa(cx, d);` |
| FIX-6 | HOLDS | dfa.c:2355 `eps_edge`, read by `eps_cyclic` (:2485, :4297). Its switch has no default, so a new node kind is a compiler warning there, not a silent miss |
| FIX-7, FIX-8 | HOLD | `s0`, `s1u[u]`, `s1g[u]` for each atom, at most `PCREC_MAX_CTX_ATOMS` (dfa.c:4396-4427) |
| FIX-10 | HOLDS, one correction | both patterns refused with and without `--no-captures`; but the group of `^(?=.*\d)(\w+)$` is the whole match, not a moving one: the row's example should be `^(?=.*\d)(\w+) (\w+)$` |
| FIX-11 | HOLDS | emit_comb.c:432-440: `_match` calls `_search` with its own `capture_spans` and returns only the length |
| FIX-12 | HOLDS, wider table | next section |
| FIX-14 | HOLDS, cause found | the rev 1 model re-run: 1,159 states, 2,909 steps, 1,849 writes, 431,532 bytes; rev 2: 1,158, 1,752, 562, 185,245. Rev 1 let a waiting `$` cross a newline, so every state had a newline step with writes and two copies of the end reading; rev 2 decides `$` in its view and those are gone |
| PAGE-1 | HOLDS | `\w+&~(a+)b --engine=dfa`: "captures need the VM engine, which cannot run '&'"; line 273 "no `&` in the program". Plan [CHECKERS]: "next U5, tag edges" |
| PAGE-2 | HOLDS | decisions.md, D212 addendum 1, his words; `&` public 2026-12-23 (plan [CHECKERS]); fixcap_design.md:56 for the 52 |
| PAGE-3 | HOLDS | dfa_captures_research.md:488 "a second large lane; the correctness risk lives here"; no size of the work in the document |
| PAGE-4, 5, 6, 7 | HOLD | medians recomputed from the instr files: 0.38 for the 28 and for the 21; the give-backs 29, 26, 47, 16 %; 5,153 / 140 = 37 |
| PAGE-8, PAGE-10 | HOLD | mydrill.py re-run; drill.py `len(T)>=MIN` and `st.median(x*1.06 for x in nul)<=1.044` |
| PAGE-9 | HOLDS on a second text | APPROACH.md 0.824 (17 patterns with one match); docs/testing.md 0.826; the committed rule says STAYS in all four variants |

## Lines of separators (files/commas.py; instructions a byte today, then code / today; `(?m)^..$`)

| fields | `,,,,` | `a,a,` | `ab12,ab12,` |
|---|---|---|---|
| 2 / 4 `(.*)` | 0.78 / 0.87 | 0.74 / 0.78 | 0.71 / 0.72 |
| 8 / 12 `(.*)` | 1.04 / 1.21 | 0.81 / 0.58 | 0.56 / 0.13 |
| 2 / 4 `(.+)` | 0.78 / 0.96 | 0.74 / 0.89 | 0.71 / 0.76 |
| 8 / 12 `(.+)` | 1.31 / 2.02 | 1.14 / 1.67 | 0.59 / 0.21 |

So the loss needs eight or more fields AND fields of about one letter; with four-letter fields nothing is lost.

## The pattern left out of ratio.txt (files/g.py; the model, raw / merged with groups / merged without)

`((?:([ab]){3}){1,K}(bb(?:\b)?(\w|(?i:a))|([^a].)))+\z`: K=1 112 / 112 / 42; K=2 2,598 / 2,392 / 85; K=3 34,132 / 25,418 / 154. The same unanchored at the end and without `\b`: 8 / 8 / 8, 18 / 16 / 16, 39 / 33 / 33.
`build/pcrec --features all --no-captures --engine=dfa` refuses K=3: "pattern too complex for the DFA engine (>32000 states)".
