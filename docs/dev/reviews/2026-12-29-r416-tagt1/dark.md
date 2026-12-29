# dark: findings, round tagt1 r416

## Read and run
- Read whole: R/docs/src_old_files.diff (1,482 lines), COMMON, brief, tail of jobs/sweep.log.

## Findings

### DARK-1 every ordinary DFA compile steps its threads through a larger `NState`: up to +3.5% instructions
CONFIRMED | speed (compile time) | effort: three lines | blast: every DFA build of every ordinary compile | src/core/internal.h, `NState`: `int opens; int capmark;` (new, two plain ints)
- `sizeof(NState)` goes 72 -> 80. The subset construction's hot loops index `nfa->st[ns]` once a thread (`step_plain`, src/ir/dfa.c:3968; the closure): 72 is `lea x,x,8` + a scaled `lea`; 80 needs an extra `shl`.
- `R/kit/slot perf stat -x, -e instructions:u R/<tree>/build/pcrec --features all -p rx -o o.c --pattern 'P' </dev/null` (artifacts byte-equal in all three columns):

| pattern | BASE | SUBJECT | SUBJECT, the two ints sharing `chk`'s cell |
|---|---|---|---|
| `a{8000}` | 2,590,013,697 | 2,680,199,080 (+3.48%) | 2,590,166,493 (+0.01%) |
| `a{16000}` | 2,631,800,052 | 2,722,127,387 (+3.43%) | 2,632,019,314 (+0.01%) |
| `(?:a?){800}` | 246,501,464 | 251,204,070 (+1.91%) | 245,011,688 (-0.60%) |
| `(a\|b(c)){800}` | 305,134,019 | 311,251,690 (+2.00%) | 304,410,671 (-0.24%) |
| `(\d{4})-(\d{2})-(\d{2})` | 31,533,065 | 31,544,368 (+0.04%) | 31,556,815 (+0.08%) |

- Cause checked by changing one thing (third column, own copy at own/exp, gcc -O2 -g): `union { int chk; int opens; int capmark; };`. Each is read only on its own kind: `chk` on `N_CHK`, `opens` on `N_EPS`, `capmark` on `N_MARK` (dfa.c:2450-2455, 2997, 3095, 4493-4501; nfa.c:280, 963, `nfa_marked`). NState is 72 again. A union of the two new ints alone does NOT help (still 80: no padding to use). The finish listing is byte-equal with it on the 3 patterns tried.
- Other families, +0.3% to +2.6%, are in own/cost1.log. The everyday patterns are flat.
- `DState` also grows, 88 -> 112 (`op`, `org`, `read`, NULL on every ordinary machine). It costs no instructions worth naming (third column), only memory: peak RSS at most +948 KB on 33 MB, usually under 550 KB.
- Not a wrong answer and not a refusal. The design's promise is byte identity, which holds; this is the one ordinary thing I found that moves.

### DARK-2 two texts still say an NFA is never built under a decline frame
CONFIRMED (read) | doc | effort: two sentences | blast: none in code | src/ir/dfa.c:276 and src/ir/CLAUDE.md:16
- `decline_arrival` now lets an `unframed` row decline when a DECLINE frame is on top (dfa.c:498). The table's comment still reads "`unframed` marks a cap crossed outside every decline frame (an NFA build): an optional machine's crossing there stays a plain refusal, no record", and CLAUDE.md "An OPTIONAL NFA's cap crossing (`Nfa.optional`, no decline frame armed around an NFA build) is a plain refusal with no record". Both are false for a finish. The column's name is too: the bit now says "is an NFA's cap".

## PROBED-AND-HELD
- BASE against SUBJECT outside the corpus, comparing o.c, o.h, exit code, stdout, stderr WITH `PCREC_DFA_BUILD_TRACE=1` (states, charges, acells, walked, links, work, declines): edges of the NFA, goto, table, k7 and auto limits, 220 cases, 0 differ (dark/own/t1.log); optional machines, checkers at the cells limit, islands, context atoms, `&`, compounds, retries, 694 cases, 0 differ (t2.log). Overflows met: search 179, reverse 21, match-here 30, retry 3, attempt 3.

- Random patterns (assertions, lookarounds, `&`, lazy and counted repeats; 14 option sets: both engines, utf8, ucp, -i, tune, --emit-ir, --emit-facts, --no-captures): 900 cases, 0 differ (t3.log). Every build site met: search, reverse, match-here, retry, attempt, landmark, revend x3, checker x2, priming x2.
- Every limit made SMALL in own copies of both trees (limits.def edited alike): goto 12, table 40, entries 600, subset 900, auto 500, cells 60, match-here 40: 330 cases, 0 differ (lim1.log; overflows search 42, reverse 10, attempt 9, checker-reverse 2). NFA 45, table 200, match-here 34: 330 + 58 cases, 0 differ (lim2.log, lim3.log; 6 NFA refusals, 18 match-here declines).
- `decline_arrival`'s new condition: no ordinary compile has such a frame. By call graph: the only armers are the machine build, the priming walk and the finish (dfa.c:2309, 4933; mark_finish.c:139), and neither ordinary body builds an NFA (`pcrec_nfa_cap_decline` is called from nfa.c alone). A probe print in the small-limit subject never fired in 718 compiles, but no OPTIONAL NFA met its cap there either, so the probe adds little: the call graph is the evidence.
- The memo, minimizer and scan-edge changes: `op`, `org`, `read` are NULL on every ordinary machine (`intern` zeroes the state, the minimizer callocs, `arena_dup` passes NULL), `Dfa.org` is set NULL at each build's start; `pcrec_dfa_ncell` then equals the old expression, and islands never reach the minimizer. Trace lines equal in all cases above.
- The lever leaves the artifact alone: `pcrec-harness` with and without `finish-listing`, 344 patterns, exit code, C and refusal text, 0 differ (lever.log; 236 of them declined, so 108 or fewer built a finish whole).
- One process, through libpcrec: 45 reference artifacts, then 120 compiles in random order, half under the lever, 60 of them in two threads: 0 differ; the same under ASan + UBSan + LeakSanitizer, rc 0 (own/multi.c).
- Allocation failures, own injector (own/inj.c; each trial a child: the Nth allocation fails, the compile must refuse with a message, leave no byte live, and the next compile must give the same artifact). `inj` = the tree as is, `injt` = the arena's block size cut to 32 bytes so that nearly every arena allocation is a trial. Under the lever: 7 patterns, single and sustained failure, `inj` every allocation, `injt` every third. Ordinary: 7 patterns x auto, --no-captures, --engine=dfa, every fifth. All: 0 crashes, 0 wrong artifacts, 0 empty messages, 0 leaks, 0 bad next compiles (injall.log; largest compile 29,454 allocations).
- Cost at n, 2n, 4n over 12 families (cost1.log): the extra share of instructions grows slowly and is the one cause of DARK-1; no family changes its growth.
- No subject was matched by this lens (it compares artifacts); longest pattern compiled about 18 KB, largest repeat 65,535.

## Not reached
- An OPTIONAL NFA crossing the NFA cap in an ordinary compile (58 cases aimed at it, none hit).
- Peak memory was read as RSS, not with the tree's memgate (it needs make).
- `tests/core/alloc_check.c` itself was not run on the subject; the own injector stands in for it.
- pcrec compiles used: about 6,000 by process, plus the injector's own in-process trials.

## End
CRITIC COMPLETE

