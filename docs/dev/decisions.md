# Decisions (ADR-lite)

One entry per significant decision. Format: id, date, decision, why, revisit-when.

## D1 — 2026-08-09 — Two-engine design (DFA + backtracking VM)

See APPROACH.md §2. PCRE leftmost-first semantics + irregular features force a VM;
long-text speed forces a DFA. Hybrid: DFA prefilter/islands, VM for captures and
irregular constructs. Revisit: never expected; this is load-bearing.

## D2 — 2026-08-09 — Build system: plain GNU make

Pure C, gcc-centric, no external deps; embedded consumers vendor generated .c/.h
files, not our build. Non-recursive Makefile, build/ output dir. `gmake` == `make`
on Linux. Revisit-when: packaging for distros/IDE consumers demands CMake configs.

## D3 — 2026-08-09 — Leftmost-first spans via priority subset construction

DFA states are priority-ordered NFA state lists; when a closure reaches ACCEPT,
lower-priority states are pruned and the DFA state is marked accepting; the runtime
records the last accept position seen. Surviving threads are always higher priority
than any recorded accept, so later accepts correctly override — this yields PCRE
leftmost-first (greedy/lazy-respecting) spans from a pure DFA, no VM needed for the
base tier. `$` (end-or-before-final-newline) handled as a per-state "accept at EOL
position" flag computed by a second closure pass. Revisit-when: captures (M4) need
tagged automata or VM anyway.

## D4 — 2026-08-09 — Test format .rxt + python-re cross-verification

Line-based .rxt files (pattern / m "subject" start end / n "subject" / perr);
harness compiles the generated C per pattern block and diffs driver output. Corpus
expectations are machine-verified against python3 `re`, whose semantics match PCRE
for the base tier. Revisit-when: M7 imports PCRE2's own testdata format; differential
fuzzing vs libpcre2 supersedes python-re as the oracle.

## D5 — 2026-08-09 — Subagent usage policy

Mechanical, spec-driven, self-verifiable work (test harness, test corpora, per-dir
CLAUDE.md upkeep) goes to cheaper-model subagents (sonnet/haiku) with an explicit
self-verification step in the task. Core compiler code (parser, IR, codegen) stays
in the main session for design coherence. Requested by Frank 2026-08-09.

**AFFIRMED AND WIDENED 2026-08-11 (Frank), in response to a session that asked
permission before convening a panel.** Subagents may be used AS NEEDED on this
project; no per-occasion approval is required, and asking for it is a
misreading. **Consider a LOWER model where the work fits one** — that is the
standing preference, not an exception to be justified. The split that decides
the model is the one D5 already draws, plus the FACTS-vs-JUDGEMENT split
measured 2026-08-09: fact-gathering (what a binary does, what a document says,
what a sweep measures) delegates well and delegates cheaply; architectural
judgement stays in the main session, where the design context is. The critic
panels of D6 are subagent work by definition and are covered by this.

This does not relax the SCOPE MANDATE: every subagent brief still restates that
work touches only this repository, and critics work read-only.

## D6 — 2026-08-09 — Adversarial critic review gate at every major checkpoint

At the close of each milestone (and any comparably large checkpoint), spawn a
panel of adversarial critic subagents over the work since the previous
checkpoint — separate lenses (correctness/semantics, robustness, architecture,
tests/process), explicitly instructed to be unfriendly and to surface problems,
with evidence/reproduction required per finding (CONFIRMED vs SUSPECTED) and a
list of what was probed-and-held so clean areas are distinguishable from
unprobed ones. Findings are compiled + triaged into docs/dev/reviews/<date>-<milestone>.md;
confirmed criticals are fixed before the next milestone starts, the rest become
plan.md steps. Requested by Frank 2026-08-09.

## D7 — 2026-08-09 — M2 engine shape: unanchored forward + reverse DFA, table-driven

For assertion-free patterns: forward search runs ONE pass over the subject using
the D3 priority construction over an NFA wrapped in a lowest-priority self-loop
(threads from earlier starts outrank later starts; accept-pruning kills the loop
on first match) — this yields the leftmost-first match END in O(n). A second,
NON-pruning reverse DFA (reversed concatenation order) scans backward from that
end; the earliest accepting position is the match START (no earlier start can
accept, else it would have owned the forward match). Emission for this engine is
table-driven (int16 transition tables + generic loop) — data initializers keep
gcc compile time flat where per-state computed goto was superlinear (R1 A-3) —
with a memchr (single escape byte) or bitmap skip loop while parked in the start
state. Patterns containing ^/$ remain on the M1 computed-goto attempt engine
until the fast path learns assertions. Computed-goto vs table for SMALL
assertion-free DFAs is deliberately unresolved: M2.3 benchmarks arbitrate.

## D8 — 2026-08-09 — `$` patterns run on the O(n) engine; `^` still does not

M2.7, forced by checkpoint review R2 finding A-2 (R1's "A-2 fixed" was only
true for assertion-free patterns; `$`-without-`^` still restarted the DFA at
every start position and measured textbook O(n^2)).

Engine selection is now `nfa_has_bot()` rather than `nfa_has_asserts()`:
`$` (N_EOL) needs only the per-state EOL variant the subset construction
already computes, applied in BOTH the forward and reverse machines at
end-of-subject / before-final-newline positions. `^` (N_BOT) needs a
position-dependent BOT variant in the REVERSE machine (checked at pp == 0),
which the DFA does not build — so `^` patterns stay on ENG_ATTEMPT. Fully
`^`-anchored patterns already get the start_max=0 fast path, so the remaining
slow shape is `^` on only SOME branches.

Measured: `a*b$` over all-'a' went from 0.199/0.738/2.886 s at 20/40/80 KB
(4x per doubling) to flat ~0.011 s through 160 KB; a realistic log pattern
with and without a trailing `$` is now at parity (69 vs 66 MB/s, same method)
where it was 14.3x apart. Revisit-when: the reverse BOT variant is built
(would let `^` join too, closing DD-7's engine-unification item).

The EOL path deliberately omitted the memchr prefilter and skip loops — both
advance past positions without consulting accept flags, unsound when a state
can accept at EOL. SUPERSEDED by M2.12/D11, which restored them.

## D9 — 2026-08-09 — alternation prefix trie: the two soundness rules

M2.8, closing checkpoint review R2 finding A-4. `src/ir/nfa.c` now factors
shared prefixes of flat alternations instead of emitting one class chain per
branch.

Naive trie factoring is WRONG, and wrong in a way that changes the reported
SPAN, not merely which branch "won". Two independent hazards, each confirmed
against python3 `re` and against pcrec's own unfactored construction, each
guarded separately, and each validated by sabotage (disable the guard and
named cases in tests/base/alternation_trie.rxt fail):

1. A branch that ENDS at a trie node competes with longer branches continuing
   through it, and no single accept-vs-descend order serves every subject:
   `abc|a|abd` on "abd" is [0,1), but `a(?:bc|bd)|a` is [0,3). Guard: at such
   a node, partition the branch list by INDEX around the ending branch —
   everything before it, its accept, everything after — and recurse into each
   part at the same depth. Parts may duplicate shared structure but never
   duplicate a branch, so the total stays bounded by flat + O(branches).
   CORRECTION (R3 critic): the original wording said "bounded by the flat
   construction" and was used as a proof. It is false — the trie can use MORE
   NFA states than flat, by one extra N_EPS per branch ending exactly at a
   node (`bb|a|ba` is 10 vs 8). The excess is additive, not multiplicative
   (aggregate ratio 0.999 over 1212 sampled patterns), so D10's cap arithmetic
   is unaffected, but the bound is flat + O(branches), not flat.

2. Branches merge only on bit-IDENTICAL class bitmaps, but two DISTINCT groups
   can still OVERLAP, and overlapping groups are not mutually exclusive:
   `[ab]p|[bc]x|[ab]xy` on "bxy" is [0,2), but `[ab](?:p|xy)|[bc]x` is [0,3).
   Guard: reorder groups only within a maximal RUN of contiguous branches
   whose distinct bitmaps are pairwise disjoint; where a run ends, chain the
   runs in index order (sound for the same reason the eligible/ineligible run
   rule is).

   CORRECTION (R3 critic): the first version bailed the WHOLE node to the
   unfactored construction on any overlap, and D9 called that "conservative
   rather than wrong". It is not wrong, but it is a CLIFF — one branch of a
   3600-word keyword list beginning `[ab]` instead of a literal took compile
   time from 0.80 s to 44.9 s, losing the entire M2.8 win to one character,
   and KEYWORD-SCALE could not see it because its word list has no classes.
   Run-splitting recovers it (0.82 s; the 2%-classes variant 35.6 s -> 2.9 s),
   and the disjointness test is now an exact O(n) running-union check rather
   than an O(ng^2) one that additionally gave up outright above 64 groups.

Mixed lists are handled by trie-ing only maximal runs of CONSECUTIVE eligible
branches. CORRECTION (R3 critic): the invariant this rests on is not the loose
"first matching branch in index order wins" — D3 keeps lower-priority threads
alive past an accept precisely so a later higher-priority one can override.
The property a run fragment must have is stronger: its DFS leaf order,
restricted to any set of branches that can match at one start, must equal
index order. The composition step is sound given that, but it is CONDITIONAL
on rule 2 being right rather than an independent argument.
A branch is eligible iff it is a left-leaning A_CAT chain of A_CLASS leaves;
notably a nested group inside a branch (`x(?:yz)|xy`) makes it ineligible,
which is conservative rather than wrong.

The argument above proves the strong property (same winning BRANCH), not just
the weak one (same span). Today only spans are observable, so the weak
property would suffice — do not let anyone "simplify" this to a span-only
argument, because M4 capture groups make branch identity observable and the
weak argument would then silently be a landmine. Revisit-when: captures land.

## D10 — 2026-08-09 — the NFA state cap is a memory backstop, not the ceiling

`PCREC_MAX_NFA_STATES` went 20000 -> 131072 in M2.8. The old value was simply
the wrong limiter: it fired before the DFA caps, which are the ones grounded
in measured emitter cost (R1 A-3). Measured at the new value: a 6000-word
keyword list compiles (1.46 s, 56 MB RSS); a 10000-word list fails on the DFA
cap with its actionable "VM engine arrives in M4"; a 20000-word list fails
fast (0.05 s) on the NFA cap. That is the intended ordering.

The arithmetic: sizeof(NState) is 48 B, two machines are built (forward and
reverse), so 131072 states is ~12.6 MB of NFA plus ~2 MB of closure scratch.

Stack depth deliberately does NOT appear in that derivation any more. It used
to: `clo_visit` recursed on a split's t2 edge, so an alternation chain nested
one frame per branch. gcc turned that into a jump at -O2 but NOT at -O0, where
a 200000-branch alternation segfaulted and 100000 survived — i.e. the safe cap
depended on the optimisation level. All tail-position edges are now explicit
loop iterations, leaving only a split's preferred branch recursive.

CORRECTION (R3 critics, twice): "verified at -O0 on a 1,000,000-branch
alternation" is true but VACUOUS as evidence about `clo_visit` — at 1M branches
the build fails on the NFA cap during CONSTRUCTION and never computes a
closure. The largest alternation that actually reaches the DFA is ~65k
branches. The conclusion still holds (nothing segfaults at -O0), but the
experiment quoted did not demonstrate it. And the entry's own "revisit-when"
is already answered: deep PREFERRED-branch nesting is bounded by the parser's
250-deep group-nesting cap (src/parse/parse.c), which is the guard to cite.

Still open, and now tracked as DD-10: `compile_ast` and `clo_visit`'s t1 edge
have no stated frame budget. A 400-nested-branch-point alternation needs
~192 KB — fine on an 8 MB main thread, not on a musl 128 KB one.

## D11 — 2026-08-09 — scan avoidance under EOL: bound the skip AND order it first

M2.12, restoring what D8/M2.7 traded away. Two rules, and the second is the
one that is easy to miss:

1. **Bound every skip at n-1, not n.** A prefilter or self-loop skip advances
   `pos` without consulting accept flags, which is unsound exactly when a
   state can accept at an EOL position. Stopping at n-1 leaves the last two
   positions — the only ones where an EOL view can apply — to the stepped
   loop. The forward memchr additionally loses its `return 0` early-out, since
   the start state's EOL view may still accept at n-1 or n.

2. **Run scan avoidance BEFORE the accept/EOL evaluation, not after.** The
   first attempt at M2.12 got rule 1 right and still produced 53 divergences
   over a sweep of 27 `$` patterns x 69 subjects, including whole matches
   lost (`.*=.*$` on "xyz=abc\n" -> nomatch). Bounding a skip at n-1 means it
   can LAND on n-1, and the loop then consumed that byte without ever taking
   its EOL view. Evaluating after the skip fixes it, and is equally correct
   without EOL: every position a skip passes has the same state and therefore
   the same accept bit, and `last` (forward) / `sfound` (reverse) want the
   extreme position, which is exactly where the skip stops. That also makes
   the per-skip-state `last = pos` line redundant, so it is gone.

Rule 2 applies to the EOL path ONLY, and that asymmetry is load-bearing.
CORRECTION (same day): the first version of this entry claimed non-EOL output
was byte-identical across 8 probe patterns. That was true of an EARLIER draft
of M2.12 and false of what shipped — the reorder was applied unconditionally,
which changed the non-EOL loop and cost **43%** on `[01]*1[01]{8}`
(158.4 -> 90.8 MB/s, tight spreads). The prefilter got hoisted above the
accept check, and while both orders are equally CORRECT without EOL, only one
is fast. The emitter now reorders only when `eol` is set, the in-skip
`last`/`sfound` recording is retained on the non-EOL path where the accept
check precedes the skip, and non-EOL output is now genuinely byte-identical to
pre-M2.12 across those 8 patterns.

Rule 2 is also why the two emitters M2.7 forked are merged back into one
EOL-aware `emit_unanchored`: the fork is how the `$` path lost scan avoidance
for a whole milestone without any test noticing.

Measured (7 trials each, load avg ~0.95): `ERROR: .*$` over 8 MB of log text
went 291 -> 22248 MB/s median, with non-overlapping ranges, and is now at
parity with `ERROR: .*` (22797 median). The non-EOL path is a statistical TIE
before vs after (13840-24282 vs 15242-24439) — an early single-sample reading
suggested a 1.4x gain there and was noise. Revisit-when: `^` joins this engine
(D8/DD-7), since a reverse BOT variant would add a second position-dependent
view with the same ordering hazard.

### D11 addendum — 2026-08-09 (R3.2 critic): probed to 25.8M comparisons, held, and three claims corrected

R3.2's remaining unprobed item was the EOL vs non-EOL ordering asymmetry. It has
now been swept hard: **25,834,470 oracle-checked comparisons against PCRE2
10.46 across 6432 patterns, 0 divergences** on the shipped compiler, including
under ASan+UBSan with exact-size subject buffers. Boundaries covered: empty
subject, single `\n`, all-`\n` subjects, every subject of length <= 5 over
{a,b,=,\n}, every startpos including `startpos == n`, and subjects ending in
`\n`. The emitted C was also checked against the prose on all four halves
(forward/reverse x EOL/non-EOL) and matches it.

**Both directions of the asymmetry were sabotage-tested**, via a switch that
moves ONLY the order and is byte-identical to the shipped compiler when neutral:

- Forcing the NON-EOL order onto the EOL path: **238,144 divergences**. The rule
  is confirmed by a far wider margin than the 53 divergences cited above, e.g.
  `ab[a-z]*b$|[^\n]*$` on "ba\n" gives [3,3) where PCRE2 gives [0,2).
- Forcing the EOL order onto the NON-EOL path: **0 divergences** over 7.85M
  comparisons. So the EOL-safe order is semantically fine everywhere and the
  asymmetry buys nothing but speed.

**CORRECTION 1 — the speed claim rests on ONE pattern family, not on the
non-EOL path in general.** Only `[01]*1[01]{8}` shows the loss, and it
reproduces solidly: 156-159 -> 87-91 MB/s, non-overlapping ranges over 9+7
interleaved trials at two different times and at three -O levels. On the other
five throughput cases the EOL order measured a tie or slightly faster (needle
1.018, `a*b` 1.041, `a(b|c)+d` 1.015, bitmap 0.996, `=[^\n]*!` 1.040,
consistently signed across 7 interleaved trials each).

Be careful with those five numbers, and this entry originally was not: they were
taken at 1-min load 4.5-9.7 against tests/bench's own LOAD_LIMIT of 6.0, and the
critic could not re-run them on a quiet box (it reached load 26.7 by session
end). 1.5-4.1% is inside the band where this box's load matters, so the positive
claim "the EOL order is FASTER there" is SUGGESTIVE, not established. What IS
established is the negative, and it is all the correction needs: the EOL order
is not materially SLOWER on (a)-(e). So "both orders are correct, only one is
fast" is true of case (f) and is not a general property. Keep the asymmetry; do
not defend it as a broad win. Re-measuring the five on an idle box would settle
it.

**CORRECTION 2 — the 43% is a gcc optimisation-level artifact, not an
algorithmic cost.** Same two matchers, same subject, gcc 15.2.0: `-O0` 54.3 vs
53.9 (no gap), `-O1`/`-O2`/`-O3` ~156 vs ~90 (gap), **`-Os` 90.7 vs 91.7 (no
gap — the "fast" order is not fast at -Os)**. The decision still stands, since
the harness builds at -O1 and the bench at -O2, but D11 presents the gap as a
property of the loop and it is a property of THIS gcc at THESE levels. A
different compiler, or an embedder building at -Os, gets the slow number from
both orders.

**The load-bearing premise was never written down: ACCEPT MONOTONICITY.** Over
6432 patterns analysed, no DFA state anywhere has plain accept 1 with a
NON-accepting EOL variant. That is what makes "evaluate the accept once, at the
position the skip lands on" safe, and it is the premise the whole ordering rule
depends on. It follows from `clo_visit`: the EOL closure explores a superset of
the plain closure's edges in the same DFS order, so it reaches `N_ACCEPT`
whenever the plain closure does. D11 argued only "same state, therefore same
accept bit" — true for the positions a skip PASSES, and silent about the
position it LANDS on, which is the one position that can take a different view.
That is the same shape of gap as the M2.12 ordering bug (a proof about the
position before a skip, saying nothing about where the skip lands).

**Guard coverage, measured.** Deleting the reverse `pp + 1 < n` entry guard is
caught by 3 cases in the pre-existing corpus and by 14 in the mid-pattern-`$`
block added for it (17 across tests/base/). The critic reported that NO .rxt
case could catch it; that was overstated, and the corrected numbers are above.
Its underlying point holds: on a family where `$` always ends a branch, guard
removal gives 0 divergences over 7.7M comparisons, because no REVERSE skip
state carries an EOL variant in that shape. Both order sabotages are also
caught by tests/codegen/run_codegen_tests.sh, so the asymmetry has a structural
test as well as a behavioural one — rare for a performance decision here.

## D12 — 2026-08-09 — benchmark budgets are set from measured medians, not vibes

M2.9, closing R2-B3/B4. The old budgets were 9x-300,000x looser than the
numbers they guarded, so none of them could fail. Concretely: a sabotage build
with the memchr prefilter and skip states disabled measures 354/319/318 MB/s
on throughput cases (a)/(b)/(c) — a 5.4x/68x/5.6x regression — and the OLD
budgets of 200/50/50 MB/s would have passed all three.

Every budget is now the measured median on the reference box divided by ~1.75,
so a ~1.75x regression fails. Under the new budgets that same sabotage fails
all three, which is how the numbers were chosen and is the check to repeat
whenever they are retuned.

Supporting rules, because a tight budget on a noisy measurement is just a
flaky test:
- Every timed run is pinned (`taskset -c $BENCH_CPU`; `chrt -f 50` is probed
  and used only if permitted, which it is not on this box).
- Every measurement is BENCH_TRIALS repeats (default 5), judged on the MEDIAN,
  with the max/min spread printed on the row so noise is visible rather than
  averaged away. Observed per-trial spread here is 1.03x-1.49x.
- Governor, turbo, core count, pinning status and load average are printed
  with every run.
- No measurement may be sub-millisecond. Case (b) and the linearity subjects
  were being timed at 0.75 ms and 1.4 ms, i.e. mostly timer and startup cost;
  raising their iteration counts to 20 moved (b) from an apparent 10534 MB/s
  to a real 21910 MB/s and the linearity ratio from 2.70 to 3.63 against a
  theoretical 4.0.
- Case (c) measured EARLY EXIT, not throughput: its subject planted a match
  4 KB into 8 MB. Its subject is now match-free so the scan is real, which
  moved it from a meaningless 5,547,850 MB/s to 1794 MB/s.

Revisit-when: the reference box changes (every value is env-overridable, which
is the intended way to retune), or a budget starts failing on noise rather
than on a regression — in which case raise BENCH_TRIALS before loosening the
budget.

## D13 — 2026-08-09 — skip eligibility is a fraction of LIVE bytes; and the D7 arbitration is resolved: table always

M2.10, from R2-A5. Two separate things, both settled by measurement.

**Skip eligibility.** `pick_skip_states` required a state to self-loop on >=192
of 256 bytes. That rule silently assumed subjects are wide-alphabet text. It
admits the `.*` state of `.*=.*` (255 live, 255 stay) and rejects the `[01]`
state of `[01]*1[01]{8}` (2 live, 2 stay) — even though the latter stays on
100% of the bytes that pattern can ever see. That rejection is most of what
R2-A5 described as case (f) having "no skip-eligible states".

The criterion is now stay/live >= 75%, where live counts bytes whose
transition is not dead. A skip loop pays off exactly when the machine, once in
a state, tends to remain there, and that is a property of the live alphabet,
not of the byte space; dead bytes end the run either way, so counting them
against the state measures the wrong thing.

**REVERTED, same day, by its own measurement.** The reasoning above is sound
and the result was a regression. Admitting the `[01]` state gives case (f) one
REVERSE skip table and measures ~27% SLOWER on the case it was meant to fix:
158.6/159.1 -> 118.7 MB/s on the compare harness, 159.1/157.5 ->
115.9/115.8 MB/s on bdriver, spreads 1.01-1.02x.

The +40% originally recorded here was a bad measurement: the "before" sample
read 83.7 MB/s where the true value is ~158, taken un-interleaved at load 1.69
and never repeated. Interleaved repeats on two independent harnesses agree it
was noise. The lesson is not subtle and had already been written down twice in
this journal — a single sample is not a measurement — and it still cost a
shipped regression.

Mechanism unknown and deliberately left so rather than guessed at: the
suspicion is that a backward byte-at-a-time skip loop loses to the reverse
table walk, which would mean skip loops are worth less in the REVERSE machine
than the forward one. Untested. `tests/codegen/run_codegen_tests.sh` now
asserts the state stays skip-INELIGIBLE, so the idea cannot be re-landed on
plausibility alone.

**The D7 arbitration.** D7 promised, and M2.3 claimed to have delivered, an
arbitration between computed-goto and table dispatch for small DFAs;
`emit_unanchored` has always been unconditionally table-driven. R2-A5 caught
the false claim. Resolved now by direct micro-benchmark
(scratchpad `dispatch.c`, both dispatch styles over the same 6-state DFA, same
subject, same flags): **computed goto is 2.59x SLOWER** (144 vs 374 MB/s),
stable to within 0.5% over 5 runs.

Six states is about as small as a useful DFA gets, so there is no crossover to
arbitrate — the table wins across the whole range, and the unconditional table
emitter was right all along. M2.3's error was claiming an arbitration had
happened, not the choice it landed on. The mechanism is that a data-dependent
indirect jump mispredicts on essentially every byte, while a small transition
table is an L1 hit with no misprediction at all.

CORRECTION (same day, from my own follow-up measurement — no critic needed to
catch this, only a second experiment): "there is no crossover" is WRONG as a
blanket statement. The crossover is not in DFA SIZE, it is in transition
PREDICTABILITY, and it is large:

| input to the same 6-state DFA | table | computed goto | goto/table |
|---|---|---|---|
| random bytes (data-dependent) | 350-374 MB/s | 140-144 MB/s | 2.48-2.65 |
| alternating bytes (predictable) | 372-373 MB/s | 1318-1342 MB/s | **0.28** |

So computed goto is ~3.5x FASTER when the transition sequence is predictable,
because the indirect-branch predictor runs ahead; and ~2.5x slower when it is
not, because it mispredicts on nearly every byte. The table is flat across
both, which is its real virtue.

The decision stands — unconditional table — because general regex scanning
over real subjects is the data-dependent case, and the predictable case is
largely what the skip loops already cover. But the reason is "unpredictable
transitions dominate", not "goto is simply slower", and anyone reading the
original wording would have been misled.

Second caveat on the same benchmark: at -O1 the table version measures 7234
MB/s against 350 MB/s at -O2, a 20x swing that no property of the DFA
explains. Something in the micro-benchmark's accumulator loop is being
optimised in a way that does not reflect real scanning, so treat the ABSOLUTE
numbers here as untrustworthy and only the within-level ratios as meaningful.
The direction is robust across -O1/-O2/-O3 (58.5x / 2.48x / 2.65x, all
favouring the table on random input).

Revisit-when: a workload appears with long, highly predictable state runs that
skip loops cannot cover — that is now a MEASURED opportunity rather than a
hypothetical one.

### D13 addendum — 2026-08-09 (R3.2 critic): probed against the REAL emitter, and HELD

R3.2 carried "whether D13's dispatch micro-benchmark represents the real
emitter shape" as unprobed. It has now been probed, and the answer is: **the
benchmark does NOT represent the emitter, and the decision it supports is right
anyway — for a reason D13 does not give.**

**The benchmark is gone and never existed here.** D13 cites "scratchpad
`dispatch.c`". CONFIRMED (`git log --all -S "dispatch.c"`): the only occurrence
of that filename anywhere in this repository's history is the D13 prose above
that introduced it. The measurement was never checked in, so it can never be
re-run — only re-derived, which is what this addendum is. A decision-critical
measurement that lives in a scratchpad is a measurement with a half-life.

**Structural gaps between a 6-state single loop and what emit_dfa.c emits:**
every real match runs TWO scans (forward for the end, non-pruning reverse for
the start), each with its own dispatch loop; each iteration also does
`if (facc[st]) last = pos;`, a `st == fs` prefilter branch and up to four
skip-state branches BEFORE the transition step; and the transition is
`ftr[st*ncls + fcls[s[pos]]]`, an extra dependent load through the byte
equivalence-class table that a 6-state toy has no reason to model. Most
importantly, for prefilter-eligible patterns most bytes never reach the
dispatch loop at all — the prefilter and skip loops exist precisely to avoid
it — so a synthetic loop that dispatches on every byte measures the path the
emitter works hardest to skip.

**Re-derived on real emitter output.** A critic transformed emit_dfa.c's OWN
generated C into a computed-goto equivalent (emitter untouched, `cls[]` lookup
preserved on both sides, results verified identical before timing) for three
patterns at real bench flags, median of 9 interleaved runs:

| pattern | states | random input | predictable input |
|---|---|---|---|
| `[01]*1[01]{8}` | 768, ncls 3, memchr | 0.91 | 2.75 |
| 50-word alternation | 225, ncls 27, bitmap | 0.42 | 2.87 |
| 300-word alternation | 2915, ncls 27, bitmap | 0.35 | 3.07 |

(goto/table; >1 means goto faster.) This reproduces the R3 self-correction —
predictability, not size, is the crossover variable — at realistic scale rather
than on a 6-state toy, across a 4x range of both ncls and state count, with the
direction never flipping. Treat the exact ratios as approximate: the critic
disclosed that box load ran from 0.44 to 14.49 during its runs, which under
D14's own rule would be INCONCLUSIVE. The effect sizes are far larger than the
per-arm spreads (<=1.43x), so direction is credible; precision is not claimed.

**The decisive argument is compile time, and D13 does not make it.** D13
arbitrates purely on runtime. But emit_dfa.c's own header and D7 chose tables
for ENG_UNANCH because of R1 A-3's superlinear gcc time, leaving runtime open
only for SMALL DFAs. Verified independently on a quiet box (load 0.95, gcc -c
only, so no link-time dilution):

| pattern | table | computed goto | ratio |
|---|---|---|---|
| 50-word alternation (6075 entries) | 0.07 s | 0.77 s | 10.9x |
| `[01]*1[01]{8}` (2304 entries) | 0.06 s | 2.22 s | 35.6x |
| 300-word alternation (78705 entries) | 0.29 s | **91.08 s** | **319x** |

The critic measured 5.7x / 16x / 210x on full builds; measuring compile only
removes constant link overhead and the ratios grow. Either way: for large
keyword/dictionary alternations — a common real use of this compiler, not an
edge case — computed goto is disqualified on compile time alone, before the
runtime question is reached.

**Corrections to the text above:** "Six states is about as small as a useful
DFA gets, so there is no crossover to arbitrate" overstates what was shown. The
DIRECTION never flips, but the magnitude on random input moves with ncls (0.91
at ncls 3 vs 0.35-0.42 at ncls 27), so 6 states is not representative along
that axis. And D13 reads as though runtime settles the question; it does not,
and for the large-alternation case compile time is both dominant and more
decisive.

**Revisit-when (widened):** was "long predictable state runs that skip loops
cannot cover". Add: this is now confirmed safe for LARGE KEYWORD/DICTIONARY
ALTERNATIONS WITH A WIDE FIRST-BYTE ESCAPE SET, which get bitmap prefilters
that skip almost nothing (nearly every byte is an escape byte) and therefore
run the disputed dispatch loop on every byte — the case where the question
actually bites, measured here, and where table wins on both axes.

### D13 note — small machines as jumps, timed again (main, 2026-12-25, session 164)

- **MEASUREMENT, not a ruling; D13 stands.** 34 patterns of 2 to 65 forward states, each state a label and a `switch`, against today's code: search faster in 120 of 153 decided cells (28 patterns won, 5 lost), match-here 94 of 126 (14, 5).
- **The rule frozen before the run says "no condition does it"** against today's code: word lists lose up to x1.92 on prose and x3.88 on text of rare bytes. Against the same steps written as a table, "surprise <= 0.7732" bits a byte passes.
- **Agrees with D13** that how hard the next state is to guess decides, and size does not. **Differs:** on these small machines jumps win most natural text. D13's large machines were not timed again.
- **The VM is no stand-in:** within 1.10 of the jumps on 10 of the 28 search winners.
- **Evidence.** docs/dev/lanes/jumptab_report.md. Asked by Frank 2026-12-24 ("So any dfa small enough could then be jumps rather than table"); no build is proposed.

## D14 — 2026-08-09 — `make bench` distinguishes "clean" from "not measured"

R3 critic finding against my own M2.9/D12 work. The LOAD_LIMIT downgrade added
earlier that day reported a budget miss as INCONCLUSIVE on a busy box — which
was right — and then exited 0, which was not. A build with a 3.4x/68x/5.5x
regression exited GREEN whenever the box was loaded, and with the default limit
at cores/2 against observed loads of 5-24, loaded was the normal case rather
than a corner. The guard against flakiness had become a guard against detection.

Exit codes are now three-valued: 0 = gated and clean, 1 = gated and failed,
2 = NOT GATED (one or more budgets inconclusive). Automation cannot read "I
could not measure" as "nothing regressed", and a human sees it in the summary.

Known limitation, stated rather than fixed: the load average is sampled ONCE
before a multi-minute run, so it describes the load before measurement, not
during it. Revisit-when: budgets start flapping between 0 and 2 on a box whose
load changes mid-run.

## D15 — 2026-08-09 — every optimization needs a bench case that EXERCISES it

R3 critic finding, and the sharpest one of the checkpoint. Deleting the bitmap
half of the start prefilter — keeping only the memchr fast path, a plausible
"simplify the special case away" edit — costs ~1.5x on multi-first-byte
patterns (452 -> 303 MB/s here, ~20% on the critic's own subject), and passed
`make test`, `make bench`, the python oracle, the differential fuzzer AND
`gate.sh`. Five nets, all green, on a real regression.

Root cause: all four THROUGHPUT patterns had exactly ONE escape byte, so every
one of them took the memchr branch. The feature was half-covered and D12's
"sabotage-validated" claim covered only that half. `gate.sh` missed it too
because emitted code is byte-identical for 7 of 9 compare cases, and one of the
two that changed measured FASTER (it is an early-exit case — see below).

Case (d), `(alpha|beta|gamma|delta|epsilon)` over an 8 MB alphabet with no
'a', now covers the bitmap branch. Its budget is deliberately tighter than the
others' /1.75: the regression it guards is only ~1.5x, so a 1.75x margin would
let exactly this through again. Measured spread on it is 1.03-1.08x, among the
tightest in the suite.

The general rule this establishes: a sabotage validation must disable the
SPECIFIC branch under test, not the feature that contains it, and a feature
with two code paths needs a case that reaches each. Revisit-when: any new
scan-avoidance path is added.

## D16 — 2026-08-09 — behaviour-preserving optimizations get an EQUIVALENCE check, not just a signature check

`tests/codegen/` was built on the premise that a behaviour-preserving
optimization can only be guarded by asserting its SIGNATURE appears in the
emitted C — a skip table exists, `start_max = 0` is present, a table is under N
entries. That premise is what led the M2 journal to conclude M2.8 (the
alternation prefix trie) was not structurally testable at all, since the trie
changes the NFA and the NFA is not an output.

That was wrong, and an R3 critic showed why. The trie is required to be
OUTPUT-PRESERVING: subset construction plus minimization must erase the
difference completely. So building a second compiler with the optimization off
and diffing the emitted C is a direct test of the optimization's SOUNDNESS,
across as many patterns as you care to generate, with no subjects and no gcc.

Decision: when an optimization is supposed to be output-preserving, guard it
with an equivalence diff against a reference build, and prefer that to
signature greps. `-DPCREC_NO_TRIE` is the switch for M2.8;
`tests/codegen/run_trie_identity.sh` is the check. 500 patterns in ~4 s.

Why this is worth a decision entry rather than just a test: the detection power
is not comparable to what we had. Measured, with the recipe recorded in
tests/codegen/CLAUDE.md so every number here can be replayed:

| sabotage | .rxt corpus | identity @200 | identity @500 |
|---|---|---|---|
| disjointness guard off (`return n` first in `disjoint_run_len`) | 2 cases | 21 | 64 |
| rule 1's accept split hoisted instead of index-partitioned | 16 cases | 38 | 94 |

CORRECTION (R3 guards critic F6/F7). The first version of this entry said "~14
patterns in 500" and "rule 1 off -> 132 of 200". Both were wrong, in different
ways, and both are the failure mode this project keeps repeating:

- "14 in 500" was never measured. It was the original R3 critic's figure for a
  DIFFERENT corpus, copied across without re-running. The real number is 64 —
  the check is 4.5x stronger than it was advertised as.
- "132 of 200" came from a contaminated tree. The sabotage loop that produced it
  used `git checkout` to revert between runs inside a tarball copy that was not
  a git repo, so the failure was swallowed by `|| true` and rule 1's sabotage
  was applied ON TOP of rule 2's. 132 is the two-guards-off number. Worse, the
  natural rule-1 sabotage (skip the accept split, leave everything else) makes
  rule 2 read `seq[depth]` for an item with `len == depth` — a 32-byte arena
  over-read — so its count is not stable between builds (171 here, 176 for the
  critic). The citable form is the memory-safe one in the table, which removes
  the accepts from the list but hoists them instead of partitioning around each.

The lesson is the recipe, not the number: a sabotage figure without the exact
edit that produced it cannot be checked, and this one was wrong for two
independent reasons before anyone tried.

The trap, and the non-optional part: an equivalence check is vacuous if BOTH
builds have the optimization off. Then everything agrees and the script
certifies a deleted optimization — the exact "guard that cannot fail" shape R3
found twice in guards written the same day. So every equivalence check MUST
carry a positive control proving the shipped build still does the thing.

AND THE CONTROL MUST FIRE INSIDE THE CORPUS'S OWN RANGE. This is the part the
first version got wrong, and it is the more useful half of the rule. That
version had ONE control, at 256 branches, while every generated pattern had
3..8. A critic broke it in one clause —
`elig[j] = TRIE_ENABLED && nbr >= 100 && trie_key(...)`, the shape of a
plausible "only factor when it is worth it" heuristic — and left the identity
check, the control, `make bench`'s KEYWORD-SCALE budget and the entire
`make test` suite green with M2.8 effectively deleted for every hand-written
pattern. The control proved the trie fired for one 256-branch pattern; nothing
proved it fired for anything a user would write.

There are now three controls, at 4, 8 and 256 branches. Each is deterministic
rather than timing-based: sized so the two builds fail at DIFFERENT STAGES, with
the stage visible in the error text. The two small ones are `^`-anchored on
purpose — without `^` the engine also builds a reverse machine, a shared PREFIX
barely factors in reverse, and the control degenerates to unfactored/unfactored.
Validated against both sabotages: with the trie disabled outright, identity
passes 200/200 and only the controls fire; with the critic's `nbr >= 100`
threshold, the 4- and 8-branch controls fail and the 256 one still passes.

Cost: the check builds a second compiler at -O0 on every `make test` (~0.4 s).
Accepted. Revisit-when: another output-preserving optimization lands (the
reverse machine's unconditional factoring, F5, is the obvious next one), or the
NFA/DFA caps move and the positive control needs re-sizing.

## D17 — 2026-08-09 — the compare gate's margin is per case, derived from that case's own spread

`gate.sh` used one global margin of 0.70 for all nine cases, which fires only
below 1.43x. R3's claims critic pointed out the consequence: M2.10's 27%
regression could NOT have been caught by this gate, and the review had credited
it with catching that case anyway. Only the 43% one was in range.

A single margin has to be sized for the noisiest case in the matrix, so every
quiet case is gated far more loosely than its own measurement supports —
spreads across the matrix run 1.03x to 1.49x, a 15x difference in how much
headroom each case actually needs.

Decision: `floors.tsv` carries a fourth column, a per-case margin, and
`UPDATE=1` derives it from that case's observed trial spread as

    margin = clamp(1 / (spread * 1.05), 0.70, 0.90)

The floor keeps a noisy case no looser than the old global default, so this is
never a regression in strictness. The CEILING is NOT derived from the spread: a
single run's within-run trial spread is a sample, not a distribution, so the
1.05 safety factor pays for that gap and the ceiling caps how far one lucky run
can tighten the gate.

CORRECTION (R3 guards critic F12): the ceiling was justified here, in gate.sh
and in floors.tsv by "this box's noise floor is ~10% even at median-of-7", and
THAT NUMBER IS NOT BACKED BY ANY MEASUREMENT IN THIS REPOSITORY. The three runs
the repo does contain (floors.tsv, results-…-20260809, results-…-20260809-2)
move run-to-run by <= 3.3% on eight of the nine cases — a third of the claimed
floor — and the one case that moves 26% is the latency case, which sits at the
0.700 FLOOR and gets no benefit from the ceiling argument at all. Writing an
unmeasured constant into the decision entry whose subject is not gating on
unmeasured constants is the joke telling itself.

The ceiling STAYS at 0.90 for now, and deliberately: three runs is a thin basis
for tightening a gate, and tightening on it would repeat the error rather than
fix it. What changed is that the justification is now the recorded data plus an
admission of over-conservatism, instead of a number nobody measured. Cases a-h
would tolerate 0.95 with 1.5-3x headroom over their observed movement, and
[R3.7] carries collecting enough runs to earn it.

POSTSCRIPT (2026-08-11, R3.6/R3.7 landed): the earning machinery exists —
`compare/run_history.tsv` accumulates independent runs with load provenance,
and `EARN=1 gate.sh` REPORTS (never applies) the margin each case's history
would justify, gated on 8 distinct dates. Its first real run says every case
is still too thin, so the ceiling stands. And case (i)'s "26%" movement above
under-stated it: ten independent quiet runs span 1.94x run-to-run (43.07-83.36
ns/call — a sub-100ns latency case), so its old floor value 69.72 (which
matched NO recorded run) was re-baselined to the ten-run median 50.56, margin
still clamped at 0.700. Single samples do not baseline the latency case;
`rebaseline.sh` is the mechanics.

Validated: a uniform 27% regression fails 8 of 9 cases where it previously
failed 0 (independently reproduced by a critic). CAVEAT, and it belongs next to
the headline: case (e) fails that test by only 3.4%, and its margin came from
one run's spread of 1.26x — the noisiest throughput case in the matrix. Had that
run measured 1.31x, the derived margin would catch 1.375x rather than 1.32x and
the headline would read "7 of 9". The figure is a property of one sampled spread
of the two noisiest cases, not of the design. At 20% the result is already 6 of 9.

Each run now also prints, per case, the smallest regression its margin can
actually fail on, and a summary line naming the weakest case in the matrix.
That number was always computable and for two checkpoints nobody computed it —
which is precisely how the gate came to be credited with a catch it could not
make. A guard should state its own blind spot in its own output.

Revisit-when: BENCH_TRIALS rises (a tighter median justifies a higher ceiling),
the matrix moves to different hardware, or a case's recorded spread stops
matching what it measures in practice.

## D18 — 2026-08-09 — hyperspecialization: options are compiled away, and every option dimension must EARN its engine

> **Partly superseded by D20 (same day):** this entry's closing speculation
> that `pcrec_options`' scalar fields would need a SET-VALUED redesign is
> reversed there — the core API never becomes set-valued; D20 deletes that
> half. Recorded here because a reader who stops at this entry draws the
> wrong conclusion about lib/pcrec.h's stability (DOC-1, 2026-08-11).

Stated by Frank 2026-08-09 as perspective that should have been set at the
start, and recorded here because it resolves trade-offs the earlier entries
left open.

**Priority order, explicit.** pcrec's reason to exist is SPEED OF EXECUTION
first, speed of COMPILATION second. Other regex libraries offer other benefits;
this one offers those. Where a decision trades generality, binary size, or
elegance against execution speed, execution speed wins unless something else
is stated. D12/D15's insistence on measured budgets is downstream of this.

**Hyperspecialization is the mechanism.** Anything fixed at compile time is
compiled AWAY, never tested at run time. If case-insensitivity is given as a
pattern option, the whole compilation assumes it — no runtime flag, no branch
in the hot loop. Same for encoding. The generated matcher is a bespoke tool for
exactly one configuration, which is the same principle that already makes the
whole project an AOT compiler rather than an interpreter.

**THE INTERFACE TAKES A SET PER DIMENSION, and the product is over those
sets.** This is the load-bearing shape and it is easy to get subtly wrong
(Frank corrected two drafts of this paragraph). It is NOT a boolean
"open/closed" per option. The caller names, for each dimension, the set of
values it wants that compilation to serve:

    case:     {insensitive}                -> |set| = 1
    encoding: {ascii, utf8}                -> |set| = 2
                                              => product = 2 backends

A dimension whose set has ONE element is fully specialized and compiled away —
including when that element is not the default. Asking for case-insensitive
ONLY is not "opening" case-sensitivity; it is hyperspecializing to the
insensitive point, with no runtime flag and no dispatch, exactly as if the
caller had asked for sensitive only. Both are singletons; only the specialized
value differs.

A dimension is an AXIS only when its set has two or more elements, and the
cartesian product is over those sets alone — never over the option space pcrec
happens to support. So the product is small because it is requested small, not
because we prune it afterwards. A caller naming a singleton everywhere gets
exactly one engine.

**At EXECUTION time the caller supplies the specific value for each PLURAL
dimension, and the dispatcher selects the matching engine.** Singleton
dimensions do not appear in the runtime signature at all — they were compiled
away, so there is nothing to pass. The generated entry point therefore carries
exactly one selector per plural dimension and nothing else:

    case {insensitive}, encoding {ascii, utf8}
      -> rx_search(s, n, startpos, m, RX_ENC_UTF8)      /* one selector */

    case {sensitive, insensitive}, encoding {ascii, utf8}
      -> rx_search(s, n, startpos, m, RX_CASE_CI, RX_ENC_ASCII)

    everything singleton
      -> rx_search(s, n, startpos, m)                   /* today's signature */

Two properties this has to preserve, and they are the whole point:

1. **Dispatch is once per SEARCH CALL, never per byte.** Selecting the engine
   is a table index or a switch on a small tuple, resolved before the scan
   starts. A selector that reached the hot loop would reintroduce exactly the
   runtime branch hyperspecialization exists to remove, and would make the
   plural case slower than compiling twice.
2. **The all-singleton case pays NOTHING for the mechanism.** No dispatcher, no
   indirection, no extra parameter — the entry point IS the specialized
   function, byte for byte what pcrec emits today. The general mechanism must
   not tax the common case; that would invert D18's own priority.

Worth building both surfaces, because they cost the same: a NAMED entry point
per combination (`rx_search_ci_utf8`) alongside the selector-taking dispatcher.
A caller who knows its configuration statically calls the named one and pays no
dispatch at all — even an indirect call — while a caller choosing at run time
uses the dispatcher, which is then a thin switch over the same named functions.

Consequence for the API, and it is not the shape `pcrec_options` has today:
the option fields are currently scalars (`int encoding`), which can express
"utf8" but not "{ascii, utf8}". A set-valued request surface is a real design
change, and the generated searcher contract in lib/pcrec.h — currently a fixed
`<prefix>_search(s, n, startpos, m)` — becomes a signature that DEPENDS on
which dimensions are plural. That is squarely DD-3's territory (generated-API
versioning/compat policy, already marked "before M3").

**And the test that keeps that from exploding: every dimension must EARN its
place.** Before a dimension becomes a product axis, measure whether
specializing to it actually buys anything. A dimension can fail that test three
ways, and all three are wins:

1. **It folds into the front end.** The option changes what the automaton is
   built FROM, not how it runs, so there is one engine and no axis.
2. **It is free at run time.** Handling it with a runtime check costs nothing
   measurable, so a shared engine is strictly better than two.
3. **It is a wrapper.** The option is a shell around an unchanged backend.

Only a dimension that survives all three becomes a real axis. The product is
then over the SURVIVORS, which is what keeps 4 options from meaning 16 engines.

**Predictions, to be tested rather than assumed** — recorded now so the results
can be checked against them:

- **ASCII case-insensitivity: predicted to FOLD (case 1), completely.** The DFA
  already runs on class bitmaps over byte equivalence classes; folding is
  `bitmap |= swapcase(bitmap)` at class-construction time. Zero runtime cost,
  no second engine, and byte-class merging may even SHRINK the tables. If this
  holds, DD-1 is not an engine question at all for the ASCII tier.
- **Encoding ascii/utf8: predicted to FOLD (case 1).** APPROACH §4 and §10
  already commit to byte-wise UTF-8 automata with "no runtime decode step in
  the hot path", explicitly so that "ASCII and UTF-8 share one DFA emitter".
  Unicode classes become byte-range trees at construction time. If that holds
  as built, encoding is a front-end axis, not an engine axis.
- **Streaming: predicted NOT to be a wrapper (fails case 3).** This is the one
  where evidence already contradicts the optimistic answer, and M3.0 exists
  because of it: the D7 engine finds the match END forward and then rescans
  BACKWARD for the start, over bytes a stream may no longer hold. That is not
  a shell around an unchanged backend; it is a constraint on the backend.
- **Anchoring: an EXISTING axis that has never passed this test.** ENG_UNANCH
  vs ENG_ATTEMPT is already a cartesian split in the shipped compiler, and it
  exists for an IMPLEMENTATION reason — the reverse machine cannot check `^`
  at pp == 0 — not because anyone measured a per-start attempt loop to be
  faster. By this criterion it is an unjustified dimension, which is exactly
  what DD-7 was opened to close. Note the cost is not hypothetical: `^` on only
  SOME branches is the known slow shape (D8).

**SELECTION AND EXECUTION ARE TWO STEPS, and selection is itself generated.**
The caller resolves the engine once and then executes it one or more times, so
selection cost is amortised over every subsequent search rather than paid per
call. And because the dimensions are known at COMPILE time, the selector is not
a general-purpose routine — it is emitted specialized to the product that was
actually requested. If the only plural dimension is case sensitivity, selection
is literally `if (ci) return engine1; else return engine2;`. No table, no
registry, no lookup by name. A caller that already knows its engine skips the
step entirely and calls the named entry point directly.

**Multi-engine output: the naming constraint, measured rather than assumed.**
More than one engine in one source file means symbols must not clash. Checking
what the emitter actually produces (`.*=.*$`, 15 distinct emitted identifiers):

- **12 of them are FUNCTION-LOCAL statics** — `fcls ftr facc fev fs<N> rcls rtr
  racc rev rs<N> first` — declared inside `<prefix>_search`'s body. Two engines
  in two functions do not collide on any of these, and they need no change.
- **Only three are file-scope**: the `<prefix>_span` typedef, and the
  declaration and definition of `<prefix>_search`.

So the work is much smaller than "namespace everything": emit `<prefix>_span`
ONCE and share it, and give each engine a distinct function name. The
named-entry-point scheme (`rx_search_ci_utf8`) supplies exactly that, so the
naming answer and the API answer are the same answer.

*Confirmed when OS-0b landed (2026-08-09):* the parenthetical above — emitting
the typedef twice declares two distinct anonymous struct types rather than
benignly redefining one — was written from the standard and is correct. gcc
says `error: conflicting types for 'rx_span'; have 'struct <anonymous>'`, under
-std=gnu11 and -std=c99 alike. It is now asserted by a test that compiles a
duplicated-typedef file and requires the build to FAIL, so the rule has a
demonstration rather than a citation.

**One consequence for the tests, worth knowing before it bites.**
`tests/codegen/run_codegen_tests.sh` hardcodes symbol patterns (`rx_ftr[`,
`rx_fs[0-9]+\[256\]`, ...). With one engine per file those are unambiguous.
With several, a grep for `rx_fs[0-9]+\[256\]` can be satisfied by ANY engine in
the file, so a check that means "this pattern emits a skip table" silently
degrades into "some engine here does" — it gets WEAKER without ever failing,
which is this project's signature failure mode.

*Done in OS-0b (2026-08-09), ahead of anything emitting two engines.* The count
in the sentence above was originally "9 symbol patterns" and was wrong: it is
19 grep sites across 11 generated files, all now scoped to one engine's body,
extracted by entry name. The scoping is controlled by a two-engine fixture the
suite builds and compiles, which requires a scoped grep to attribute a skip
table to the engine that has one and not to the engine that does not — so a
broken extractor fails rather than certifies. See tests/codegen/CLAUDE.md for
the five validated sabotages.

**Where the dispatch cost would show up, if it shows up at all.** The compare
matrix already has case (i), a short-subject per-call-overhead regime at ~70
ns/call. That is the case where an indirect call and lost inlining would be
measurable; the throughput cases would not see it. So it is already
instrumented, and it is the case to watch when the selector lands.

**SUPERSEDED IN PART BY D20:** the product machinery is a separate, OPTIONAL
MODULE layered on the compiler — an engine FINDER driving an engine GENERATOR
that knows nothing about dimensions. Read D20 before implementing any of this;
in particular the set-valued request surface belongs to the finder and never
enters `pcrec_options`, which correctly stays scalar.

**Revisit-when:** a new option is proposed (multiline, dotall, ungreedy,
`\G`), or any of the four predictions above is measured. Each measurement
belongs in the plan step for its dimension, with the number attached.

## D19 — 2026-08-09 — thread-safety: usable FROM threads, never threaded

Requested by Frank 2026-08-09, with the scope stated sharply and worth keeping
that way: **neither the compiler nor the generated matchers are internally
parallel, and there is no plan for them to be.** No worker pools, no parallel
subset construction, no threads in generated code. The requirement is only that
a caller may USE them from a multi-threaded program:

- concurrent `pcrec_compile()` calls on different patterns in different threads;
- concurrent `<prefix>_search()` calls against the SAME generated matcher.

**Audited state (measured 2026-08-09, not assumed). Both properties already
hold.**

*Generated code* — for a representative pattern the emitter produces 12
statics and every one is `static const` with a constant initialiser, so they
land in .rodata and are initialised at load time: no lazy initialisation, no
guard variable, nothing to race on. There is no `malloc`/`free`, no `errno`, no
locale dependency, and no non-reentrant libc call. All working state (`pos`,
`st`, `last`, `est`, ...) is stack-local, and the only write through a caller
pointer is `*m`. Reentrant by construction.

*Compiler library* — there is NO file-scope mutable state anywhere in `src/`.
Every file-scope static is either a function or `static const EscMod
esc_modules[]`. `Ctx` — including its `jmp_buf` — is a LOCAL of
`pcrec_compile`, so the setjmp/longjmp error path is per-call and per-thread.
All per-build state is arena memory owned by the Job.

**Correction to R3 while auditing this.** The R3 review recorded that "the
generation counter is file-scope while the marks are per-build arena memory".
It is not file-scope: `gen` is a member of `Marks`, and `Marks marks` is a local
of `pcrec_build_dfa`. The hazard the review described (the wrap path must clear
the CURRENT build's array) is real and the code handles it correctly — but the
scope claim was wrong, and had it been TRUE it would have been exactly the
thread-safety defect this entry is about. A wrong description of correct code
is still worth fixing, because the next reader reasons from the description.

**Why this gets mechanized rather than documented.** Thread-safety here is the
same shape of invariant this project has repeatedly lost: true by construction,
invisible to every existing test, and destroyable by a plausible one-line
change that passes everything. Concretely, each of these would break it and
none would fail a current test:

- a memoisation cache or lazily-built table in emitted output — one `static`
  that is not `const`;
- a scratch buffer hoisted to file scope to avoid a stack allocation;
- an `errno`-setting or locale-dependent libc call reaching generated code;
- a statistics or diagnostics counter added at file scope in the compiler;
- and, under D18, a selector that CACHES its choice in a global. The two-step
  "resolve the engine, then execute it many times" shape must keep the resolve
  step pure — the caller holds the result, the library does not.

**Stack is part of this, and it is already open.** Running under threads is not
only about data races: a thread stack is typically far smaller than the main
thread's 8 MB, and musl's default is 128 KB. DD-10 (unbounded C-stack recursion
in `compile_ast` and `clo_visit`'s t1 edge — a 400-nested-branch-point
alternation needs ~192 KB) is therefore a THREAD-SAFETY item and not merely a
robustness one, and this requirement raises its priority. The existing
`tests/cli` case-8 budget (9000 branches under `ulimit -s 512`) is the right
shape; what it lacks is a sibling that binds `compile_ast`.

**Revisit-when:** generated code ever needs mutable state (a captures buffer in
M4 is the first candidate — it must be caller-provided or stack-local, never
static), or the library gains anything at file scope.

## D20 — 2026-08-09 — the engine GENERATOR and the engine FINDER are separate modules; the finder is optional

Refines D18 (Frank, 2026-08-09). The cartesian-product machinery is a MODULE
layered on top of the compiler, not a change to it.

- **Engine generator** — what pcrec is today. Given a fully-CLOSED option set
  (every dimension a singleton) it emits one engine. It knows nothing about
  dimensions, products, selection or dispatch. Its only obligation to the layer
  above is to respect constraints on how the engine is emitted — above all
  NAMING, so several engines can coexist in one file (OS-0b).
- **Engine finder** — optional. Given the SETS, it drives the generator once
  per point of the product and emits the selector over the results.

Three consequences, and the third is the one that changes the plan:

1. **You pay for the product only if you use it.** No dispatcher, no selector,
   no extra symbol when nobody asked for one — which is D18's "the
   all-singleton case pays nothing", now true by construction rather than by
   care.
2. **The core API never becomes set-valued.** OS-0 was written as "`pcrec_options`
   holds scalars and cannot express {ascii, utf8}". Under this split it never
   needs to: scalars are exactly right for a generator that only ever compiles
   one point. The set-valued surface belongs to the finder module and lives
   entirely there. That deletes the API-change half of OS-0 and shrinks what
   has to be settled before the OS dimensions can be worked.
3. **The finder can be built MUCH later, or never.** Because the coupling is
   one naming constraint, nothing about it has to be decided now. Frank's
   point: use build notes and experience to determine (a) which dimensions
   would actually benefit and (b) whether the feature is needed at all. A
   dimension that folds (D18 case 1) never reaches the finder, so if the
   predictions hold the finder may have no customer for a long time — which is
   a good outcome, not a stalled one.

**Revisit-when:** a dimension survives D18's earn-its-axis test with a
measurement behind it, i.e. the finder acquires its first real customer.

## D21 — 2026-08-09 — optimization happens in WAVES, in this order: algorithmic, then profiled code, then compile time

Frank, 2026-08-09. Not a milestone but a shape to apply at the appropriate
points, and the ORDER is the decision:

**A. Algorithmic search optimization first, and RESEARCH IS PART OF IT.**
pcrec is open source and pulling from other open-source work is the point, not
a compromise. Before hand-tuning anything, survey what the good engines do that
we do not. Candidates worth investigating, recorded as leads rather than
commitments:

- *rare-byte prefilter selection* — pcrec picks memchr only when there is
  exactly ONE escape byte and otherwise falls to a bitmap; ripgrep/Hyperscan
  choose the RAREST byte by frequency table, which is a different and usually
  better decision. Our case (d) bitmap path is the one this would attack.
- *memchr2/memchr3* for 2-3 escape bytes, the gap between our memchr and
  bitmap paths.
- *multi-byte literal search* — Two-Way/Boyer-Moore or memmem for literal
  prefixes, instead of scanning to a single byte then stepping.
- *Teddy / SIMD multi-pattern prefilter* (Hyperscan, used by rust-regex) for
  the keyword-alternation shape M2.8 already targets.
- *reverse-inner and suffix literal* optimizations (rust-regex) — pick a
  literal from the middle or end when the prefix is weak.
- *shift-or / bitap* bit-parallel simulation for short patterns.
- *transition-table compression* (row displacement) — we already do alphabet
  compression via byte equivalence classes, but not table packing.

**B. Then profiling for code-level optimization.** Only after the algorithm is
right, because profiling a bad algorithm optimizes the wrong loop. This is
where D13's finding lives: throughput here is dominated by transition
PREDICTABILITY, so profile-driven work should target branch behaviour and
memory layout rather than instruction count.

**C. Compile-time optimization last.** It is the second priority (D18) and
optimizing it before execution speed is settled risks trading the primary goal
for the secondary one. Note also that M2.9's compile budgets measure only
pcrec's half; after M2.8 gcc is the LARGER half (0.79 s vs 1.36 s at 3600
words), so a compile-time wave has to include what gcc does with our output,
not just what we do.

**Revisit-when:** each wave is scheduled; record the survey results even for
techniques rejected, because "we looked at Teddy and it does not fit because X"
is worth as much as adopting it.

## D22 — 2026-08-09 — adversarial patterns are OUT OF SCOPE; correctness is not

Frank, 2026-08-09, and it resolves a question the earlier entries left drifting.

**pcrec does not have to be hardened against deliberately hostile patterns.**
It is a compiler that a developer runs over patterns they control, ahead of
time. It is not a service accepting untrusted regex from the internet. We check
what we can cheaply, but contorting the design to survive an attacker is not a
goal and should not be traded against execution speed (D18).

What this DOES and does NOT change:

- **DD-2 (ReDoS stance, VM match/step limits) is downgraded.** With the M4 VM
  it stays worth having a bound so a pathological pattern fails honestly rather
  than hanging, but it is a robustness feature, not a security boundary, and it
  should not be designed as one.
- **The NFA and DFA caps stay exactly as they are.** They already do the right
  thing — a clean, attributable error instead of an OOM or a hang. That is good
  engineering for a legitimate too-big pattern, and it is enough.
- **The stack budgets STAY, and their justification changes.** trie_build's
  256-frame budget and DD-10/TS-4's unbounded `compile_ast` are NOT about
  attackers. They are about a legitimate deeply-nested pattern from a trusted
  source on a 128 KB musl thread stack (D19). That is an ordinary correctness
  bug for a threaded caller and it keeps its priority.
- **Differential fuzzing stays, and its purpose is sharpened.** `tests/fuzz`
  exists to find places where pcrec and PCRE2 DISAGREE — a correctness tool. It
  is not a security fuzzer and should not be justified as one.
- **Correctness on weird-but-legitimate input is untouched.** Empty subjects,
  embedded NULs, 0xFF bytes, subjects that are all newlines, `startpos == n` —
  all still have to be right, and the R3.2 sweeps covering them were the right
  work.

**Revisit-when:** someone proposes running pcrec on patterns from an untrusted
source, at which point this entry is the thing to reopen rather than quietly
work around.

## D23 — 2026-08-09 — ASCII case-insensitivity FOLDS: the first dimension put through D18's earn-its-axis test, and it fails to earn one

D18 recorded four predictions so results could be checked against them rather
than remembered favourably. This is the first one settled (OS-1), and it is
also the first use of the earn-its-axis rule on a real dimension.

**Prediction: case 1, folds into the front end, completely. HELD.** Every
literal and class is already a 256-bit bitmap, so caselessness is
`bitmap |= swapcase(bitmap)` at parse time (`cls_casefold` in src/parse). NFA
construction, subset construction, byte equivalence classes, minimization and
emission are unchanged and unaware. Structurally: `-i 'aBc'` emits C
BYTE-IDENTICAL to `'[aA][bB][cC]'`, `-i '[^a]'` byte-identical to `'[^aA]'`,
and a letter-free pattern is byte-identical with and without `-i`. There is no
second engine to dispatch between, so **case is not an axis** and the ASCII
half of DD-1 becomes a parser change rather than an engine question.

**Measured against the design being rejected** — a runtime-checked engine that
compiles the lowercased pattern and maps every subject byte through `lc[]` in
the hot loop, built by transforming pcrec's own output so the two differ only
in where case is handled (7 interleaved trials, 8 MB no-match subject, load
0.59 before / 1.01 after, reproduced in a second run):

| pattern | folded | runtime-checked | table entries |
|---|---|---|---|
| `(error\|warning\|fatal)` | **511.7 MB/s** (505-520) | 458.9 (453-463) | 192 both |
| `[a-z]+@[a-z]+` | **226.5** (221-229) | 219.9 (218-222) | 12 both |
| `[0-9]+-[0-9]+` (no letters) | **2650** (2476-2703) | 1964 (1576-2008) | 12 both |

Folding wins everywhere. The keyword and letter-free gaps are outside their
spreads; the `[a-z]+@` gap is ~3% with ranges just touching, so treat its
DIRECTION as established and its size as not. The letter-free row is the
useful control: the runtime variant pays 26% for the `lc[]` indirection on a
pattern with no letters at all, i.e. that tax is the mechanism's, not
case's.

**One prediction was too optimistic, and it is worth correcting.** D18 said
byte-class merging "may even SHRINK the tables". Almost never: folding adds
each letter's other case to an existing class, so `ncls` is normally unchanged
and the tables come out the SAME size (192/192 and 12/12 above). Shrinking
needs the pattern to already mention both cases — `aA` goes 9 entries to 6 —
which is rare in real patterns. "Same size" is the honest expectation.

**And one cost nobody predicted, which is the largest number here.** Folding a
pattern that STARTS with a letter destroys the single-byte memchr prefilter:
`hello` has one escape byte from the start state, `-i hello` has two (`h` and
`H`), so the emitter falls to the bitmap loop — 2606 MB/s to 1245, a 52% loss.
That is a cost of CASELESSNESS, not of folding: a runtime-checked engine cannot
use memchr either (a single-byte search cannot see both cases), which is why
that row has no runtime-checked variant at all. It lands squarely on D21's
OPT-A lead — memchr2/memchr3 covers exactly this two-escape-byte gap, and this
is now a second measured customer for it alongside case (d).

**Scope, and the two boundaries where "it folds" stops being true.** The claim
above is unconditional about the CLASS-BASED tier and must not be read wider
than that. Two constructs can defeat it, and neither is shipped, so this is a
note for whoever implements them rather than a correction:

1. **Backreferences (M6/backrefs, and the M4 VM before them).** `(?i)(a)\1`
   compares captured SUBJECT text against subject text. That is not a
   class-membership test, so there is no bitmap to fold it into: a caseless
   backreference needs a case-insensitive comparison at MATCH time. It is the
   one place where caselessness could still cost something at run time, and it
   is where this dimension would have to be re-examined against D18's rule.
2. **Unicode folding (DD-1/M5).** ASCII folding is a bijection on 52 bytes, so
   it is a bitmap OR. Unicode folding is not: it has one-to-many foldings
   (`ß` -> `ss`), multi-byte fold pairs that cross byte-class boundaries, and
   pairs whose members have different UTF-8 lengths. None of that is a
   256-bit-bitmap operation, so the "it is just `bitmap |= swapcase(bitmap)`"
   argument does NOT carry over and DD-1 must settle it on its own evidence.

Everything else in the base tier folds: literals, classes, ranges, negated
classes, `.`, quantifiers, alternation and anchors are all built from class
bitmaps or carry no case at all.

**Scoped modifiers cost nothing extra, which is worth knowing before M6.**
`(?i)`, `(?i:...)` and `(?-i)` currently fail cleanly with "requires module
'modifiers'". When that module lands, the fold does not need redesigning: it is
applied per-class at CONSTRUCTION time, so a scoped flag means "whichever
setting is in effect where this class is parsed" — a parser state variable
saved and restored at group boundaries, with `options.caseless` as its initial
value. The option and the inline syntax become two spellings of the same
front-end change, and scoped case-insensitivity is still one engine with no
runtime cost. Scoping strengthens this decision rather than complicating it.

ASCII only: in the C locale bytes >= 0x80 have no case, and Unicode folding
stays with DD-1/M5 per boundary 2 above. The fold is applied at each site that builds a
positive class set — `char_node` and `p_class` — and NOT as a post-parse AST
walk, because AST depth is unbounded in pattern length and such a walk would
add exactly the recursion DD-10/TS-4 is trying to remove.

**The subtle half, recorded because nothing downstream can catch it.** A
negated class must be folded on the POSITIVE set and then complemented.
`[^a]` caseless is "neither a nor A"; folding after negating gives
{all but a} | swapcase{all but a} = every byte, so `[^a]` would match
everything. Both orders produce a case-CLOSED set, so no invariant, no
structural property and no equivalence check distinguishes them — only
behaviour does. tests/base/caseless.rxt pins it with `n "A"` lines, and
run_codegen_tests.sh pins the shape by requiring `-i '[^a]'` to equal
`'[^aA]'` and to DIFFER from `'[^A]'`.

## D24 — 2026-08-09 — the syntax construct REGISTRY: one declarative table, four dispatch doorways, static data with dynamic selection

Raised by Frank after reviewing the PCRE2 compliance report: is a single
parse.c the right long-term shape, given that PCRE2 has flavours, options, and
"exists but only on certain engines" caveats? The stated fear is the failure
mode where a codebase fills with `if python-compat do X else if pcre2-dfa do Y
else Z`, and every change cascades.

**The file size is not the problem, and splitting by size would be a refactor
masquerading as a fix.** parse.c is 467 lines and neither bug found on
2026-08-09 (`\v`, POSIX collating elements) was caused by that, nor would have
been caught by making it five files.

**The problem is that one construct's identity lives in up to five places.**
Measured: `esc_modules[]` (10 rows), `esc_char_value()`'s switch (8 cases), the
`(?X` dispatch chain (11 branches), the reject table (60 call sites), the
compliance report (90 rows). `\v` was places 1 and 2 disagreeing — the
declarative table said "class escape, module classes", the imperative switch
said "control character 0x0B", ten lines apart, with nothing enforcing that
they agree. Writing the reject table and the report then MANUFACTURED two more
copies of the same knowledge, so the drift clock is already running on work
done the same day.

**Frank's structural insight, which the data supports and which the design now
rests on: syntax is the driver, and the weird stuff arrives through a tiny
number of doorways.** Every non-base construct in PCRE2's entire surface enters
through exactly four:

    after `\`             one byte decides    \d \v \p \K \g \Q \R \1
    after `(?`            one byte decides    (?= (?< (?> (?# (?C (?| (?( (?R (?& (?i
    after `(*`            a NAME decides      (*SKIP) (*CR) (*script_run:
    after `[[` in a class one byte decides    [[:alpha:]] [[.a.]] [[=a=]]

The base tier reaches these doorways rarely and cheaply. Frank's principle —
"make the normal stuff compile fast, the weird stuff can cost a few lookups" —
holds, but by SIZE rather than BY CONSTRUCTION, which is not what this paragraph
said until R6 measured it (see the R6 CORRECTION at the end of this entry). A
95% pattern does not perform zero lookups; it performs one per non-negated
character class. That property is worth a guard, not just a claim (SR-5) — and
SR-5 must guard the measured property, not the one asserted here.

**THE LIMIT OF THE TABLE, measured at R6 and not known when D24 was written.**
The registry identifies a DOORWAY and names a MODULE. It cannot always identify
the CONSTRUCT. Two constructs decide on information that is not at the doorway:
`(?(R)` depends on whether a group named `R` is declared anywhere in the pattern
INCLUDING AFTER IT, and `\ddd` depends on the running capture count (`(a)\12`
is octal; with twelve groups it is a backreference). Both are cleanly rejected
today with the right module named, so this bounds the FUTURE rather than
describing a bug: modules 'conditionals' and 'backrefs' need parser state — a
capture count and a group-name table — that no lookup keyed on doorway text can
provide. It is also why R6 rejected a lookup signature taking only the doorway
text.

**FOUR AXES, KEPT APART ON PURPOSE.** The `if flavour else if flavour` bloat
comes from answering four different questions with one mechanism:

| axis | question | mechanism | resolved |
|---|---|---|---|
| flavour | which construct does this byte MEAN? (`\v` = vertical whitespace or VT) | which table row the dispatch byte binds to | once per compile |
| option | what does the construct DENOTE? (`(?i)`, UCP) | scalar parameter to the handler (D18/D20) | once per compile |
| enablement | is it available at all? | one bit test at dispatch -> clean rejection | at dispatch |
| engine | can it LOWER to the selected engine? | a lowering-time check, NOT parse-time | after parse |

The load-bearing property: a flavour change REBINDS A ROW. It cannot reach
inside another construct's handler, because PCRE2's `\v` handler and python's
`\v` handler are different functions rather than one function with a branch.
That is D18's hyperspecialization applied to the front end, and it is why the
cascade Frank is worried about cannot form.

The fourth axis also fixes a conflation shipped today: pcrec's parser rejects
`\1` with "requires module 'backrefs'", but backreferences are not a PARSING
problem — they parse fine and cannot LOWER to a DFA. When M4's VM lands, `\1`
becomes parseable, lowerable-to-VM and not-lowerable-to-DFA simultaneously, and
"requires module X" and "requires engine Y" become different sentences with
different owners. The registry carries an `engines` column from the start so
this is a column gaining teeth rather than a retrofit.

**STATIC TABLE, DYNAMIC SELECTION.** Frank's concern was that a registry would
have to be dynamic, or "we would be compiling the compiler to compile regex".
Resolved by splitting those:

- The table is `static const` C data, authored once. Handlers are C functions,
  so a genuinely new construct means rebuilding pcrec regardless — that is
  unavoidable for a compiler written in C and is not what the concern is about.
- SELECTION is to be fully dynamic: flavour and feature mask resolved at
  pattern-compile time, per call, from `pcrec_options`. **Stated as intent, not
  as description (R4 correction):** as of SR-1 `pcrec_options` has no flavour or
  enablement field, and nothing outside tests/registry/ reads the
  feature/flavour/engine columns at all. The separation of the four axes is real
  in the DATA and still nominal in the CODE; it becomes load-bearing at SR-7.
- A runtime-MUTABLE registry is rejected. It buys nothing over the above and
  costs the thread-safety property D19 established: a mutable global registry is
  exactly the file-scope mutable state D19's compiler-side property forbids.
  **Correction (R4 critic pass, same day).** This bullet originally read "D19
  established and TS-1 now guards". TS-1 does not guard it. TS-1 scans EMITTED
  OUTPUT only — the .c/.h pcrec generates for a pattern — and would not notice a
  mutable global added to src/. D19's compiler-side property is AUDITED BY HAND
  and mechanized by nothing. The conclusion stands; the guarantee cited for it
  did not exist, and the miscitation had already been copied into
  src/parse/registry.c and src/core/internal.h before a critic caught it. This
  is the same failure mode as D19's own correction to R3 — a wrong description
  of correct code, which the next reader reasons from.

**The registry generates DOCUMENTATION AND TESTS, never the compiler** — and
better than generating them, it is DUMPED and they consume the dump:
`pcrec --list-syntax` emits the table, `tests/reject/` iterates that dump
instead of its hand-written 93 entries, and docs/pcre2_compliance.md is
rendered from it. Add a row and both the test and the report cover it with no
edit. That permanently kills the five-way duplication that produced `\v`.

**FAMILIES ARE NAMED MASKS**, which is where the "only on certain engines"
problem dissolves:

    { "pcre2-10.46", FLAV_PCRE2,  FEAT_STABLE }
    { "pcre2-dfa",   FLAV_PCRE2,  FEAT_STABLE & ~(BACKREFS|RECURSION|COND_CAPTURE) }
    { "python-re",   FLAV_PYTHON, ... }

`pcre2-dfa` is the engine-capability axis expressed as a family. PCRE2's own
DFA exclusion list stops being prose in a report and becomes a definition.

**DEFERRED BY DESIGN: build the registry now, the FLAVOURS later.** Ship with
the flavour column present and exactly ONE flavour. D18's earn-its-axis rule
applies verbatim to the front end: we have precisely one known flavour-varying
row (`\v`), and building selection machinery for a set of one is the mistake
OS-0 is deliberately not making. The registry pays for itself immediately by
collapsing the duplication; flavours turn on when a second one earns it.

**Scope discipline, stated because the report tempts otherwise.** Frank's
priority is the 95% people actually use. The registry is not licence to
implement exotic constructs — it is the mechanism that lets them be NAMED,
REJECTED CLEANLY and QUERIED at near-zero cost while effort goes to the common
path. A row with a NULL handler is a complete, correct, tested outcome.

**SR-1 AS BUILT (2026-08-09), two departures from the plan text.** Both are
small, both would surprise a reader who took the step description literally.

1. **No [256] index per kind — a linear scan over the rows.** The plan said
   indexed. The index has no customer WORTH BUYING: the scan runs once per
   non-negated character class over 3 rows (R6 measurement; the original text
   here said a base-tier pattern performs ZERO lookups, which is false), and
   otherwise only for a construct about to stop the compile with a diagnostic. Building an
   index for that is the unmeasured axis D18 forbids, and in C it would need
   either a hand-maintained parallel array — a SECOND HOME FOR THE SELECTOR
   BYTES, which is the exact failure this table exists to end — or an X-macro
   the codebase uses nowhere else. Revisit if a doorway ever lands on a hot
   path, which today nothing suggests.
2. **No handler field yet.** Its four signatures are determined by SR-2's
   dispatch functions, not by the table; a field that is NULL in all 67 rows
   and whose type is a guess is worse than one added when its type is known.
   `RS_MODULE` carries the "known but unimplemented" meaning meanwhile, and the
   third status `RS_REJECTED` had to be added for constructs PCRE2 rejects TOO
   (POSIX collating elements), where there is no module to name and agreement
   is compliance — a state the handler pointer alone could not express.

Also as built: the table describes NON-BASE constructs only, so `\n` `\t` `\xHH`
and friends never reach it, and two "requires module" diagnostics stay in
parse.c because they are sub-cases of base constructs rather than doorways —
`\x{...}` (reached only from the base `\x` handler) and the possessive `+`
suffix. Giving either one a doorway would cost the base tier a lookup for
nothing. They are the two known outstanding second homes.

**SR-2 AS BUILT (2026-08-10), and the handler field is deferred AGAIN.** The
four doorways are real function calls now, in src/parse/ext.c, and parse.c is
the base grammar and nothing else. Three things a reader of the step text would
not expect:

1. **Still no handler field**, and the reason has inverted. SR-1 deferred it
   because its type was a guess; ext.c now fixes all four signatures, so that
   objection is gone — and a better one replaced it. Every row today is
   `RS_MODULE` or `RS_REJECTED`, so every handler would be NULL and the branch
   that calls one would be DEAD CODE no test can reach. This project has lost
   more to unexercised structure than to missing structure: R4's F13 and F14
   were both "correct by construction" claims with nothing testing them, and
   both were holes. SR-6 adds the field alongside its first real handler, at
   which point the branch has a customer on its first day. The cost of waiting
   is now zero, because the signatures are written down in ext.c.
2. **`RF_CLASS_DELIM` joined the row schema.** The POSIX collating elements are
   recognised conditionally — the delimiter opens the construct only when the
   matching `X]` appears later, and the character class's own bracket can serve
   as its `[`. That is the CONSTRUCT's recognition rule, not base grammar, so
   leaving it in parse.c would have left the doorway half-moved. One flag
   carries both halves because they coincide on exactly the two collating rows;
   the flag's comment says so and says to split it if a third row disagrees.
3. **The dispatch functions are `noreturn`, deliberately as a tripwire.** Every
   row ends the compile with a diagnostic today, so the attribute is TRUE. When
   SR-6's first handler returns a value, gcc rejects the attribute at that exact
   moment. A claim that fails the build when it stops being true is worth more
   than a comment restating the plan.

**And the step earned its keep in a way the plan did not predict.** The
byte-identity proof (4173 hashed cases, zero differences) certified the
restructure; the SABOTAGE battery run against that proof found something better.
Deleting the new `at_class_open` guard changes nothing — 0 of 4173 cases, and no
test in the suite fails. Behind that invisible branch was a real over-acceptance:
pcrec compiles `[:alpha:]`, PCRE2 rejects it (K3). The generalisable habit is
not "write sabotage tests" but **ask which of the branches you just added no
test can see, and look at what is hiding behind each one.**

**Revisit when:** a second flavour earns its axis; or M4's VM makes the
`engines` column load-bearing; or the base grammar itself needs to vary
(BRE/ERE under V-D), which is the one case that genuinely needs a second
grammar file rather than a second table.

## D25 — 2026-08-10 — the `(*` doorway gets NAME tables, and a "not a known name" outcome distinct from "requires a module" (Q1)

**Decision.** Doorway 3 (`(*`) reads the verb NAME and answers with one of four
things instead of one: the quantifier error for an empty name, the name table's
"not recognized" message, a name's own message (`MARK` alone has one), or the
row's "requires module 'verbs'". The names live in `src/parse/registry.c` as two
`VerbName` tables — not as `RegRow`s — selected by the CASE of the first name
byte, exactly as libpcre2 selects between its own two tables.

**Why the old answer was wrong, not merely coarse.** One catch-all row answered
"requires module 'verbs'" for every name. `(*NOTAVERB)` was therefore promised
that a module would one day implement it, and no module ever will, because PCRE2
has no such verb. `(*)` was called a verb when PCRE2 reads `(` followed by a `*`
that quantifies nothing. `a(*CR)` was called a verb when a start-of-pattern
option away from the start is an error. Three wrong answers, all shipped.

**The reason it is worth building NOW rather than with module 'verbs' (SR-6),
which is where SR-1 put it.** SR-1's argument was sound at the time: naming
forty verbs that nothing distinguishes and no test exercises is fiction in a
file whose purpose is to stop syntax knowledge from being fiction. What changed
is the second half of that sentence. `docs/design/design_registry_selectors.md` §9
(T-12) is the strongest argument any review in this project has produced: every
finding in R4, R5 and R6 ran into "a check that iterates what EXISTS cannot see
what is MISSING", and for a NAME-keyed doorway that wall comes down the moment
an outside authority can be asked about a name pcrec has never heard of. That
check is worthless while pcrec's answer does not depend on the name. So Q1 is
not per-verb rows arriving early — it is the precondition for PC-3's only
mechanism that scales coverage without scaling human transcription.

**Why VerbName and not RegRow.** A `RegRow` carries a module, a feature bit, an
engine mask, a diagnostic template and a hand-written note. Fifty of them would
repeat one module fifty times and carry fifty notes nobody had measured — SR-1's
objection, still correct. A `VerbName` answers exactly one question ("does PCRE2
have this name, and in which forms") and **every bit of it is verified against
libpcre2 on every run** by `tests/registry/pcre2_check.c`. Nothing in those
tables is asserted; it is recorded measurement, and a measurement that has a
test is not fiction. The two are different KINDS of claim and they get different
schemas rather than one schema stretched over both.

**The form bits are the measurement, not a theory.** `VF_BARE`, `VF_ARG`,
`VF_EMPTYARG`, `VF_EQNUM`, `VF_GROUPARG`, `VF_ATSTART` were chosen because they
are what varies across libpcre2's actual behaviour, measured over the whole verb
surface: `(*ACCEPT:)` compiles and `(*MARK:)` does not; `(*pla:x` is "missing
closing parenthesis" (the name WAS recognised) while `(*ACCEPT:x` is "not
recognized"; `a(*CR)` is an error and `a(*ACCEPT)` is not. An earlier draft
tried to name five verb CATEGORIES instead; the categories were a theory about
PCRE2 and the bits are PCRE2's answer.

**Messages are PCRE2's own wording, byte for byte** — "(*VERB) not recognized or
malformed", "(*alpha_assertion) not recognized", "(*MARK) must have an argument"
— for the same reason the POSIX collating rows already were: where AGREEMENT is
the entire claim, saying it in different words makes the claim harder to check
and no clearer to read.

**What this deliberately does NOT do.** It does not implement any verb; every
name here still ends the compile. It does not give the lower table's names their
real modules (`(*pla:...)` is a lookahead and will belong to module
`lookaround`, not `verbs`) — that is SR-6's call, made with the module, and
answering it now would be the fiction all over again. And the at-start rule is
implemented as `offset == 0` rather than as a general "preceded only by at-start
verbs" scan, because any earlier verb ends the compile first, so the general
scan's only interesting branch is unreachable today; `pcrec_ext_verb` says so
and says what makes it wrong later.

**Revisit when:** SR-6 lands module 'verbs' and these names need real modules
and real handlers; or SR-9's `tail` selector arrives, at which point the upper
table's shape should be re-examined against it (they are orthogonal — §7 of the
selector design says so — but they touch the same doorway); or a libpcre2
upgrade makes `pcre2_check.c` fail, which is the table doing its job.

## D26 — 2026-08-10 — FUNCTIONAL compatibility with PCRE2, not bit-exact compatibility: effort tiers by distance from the core

**Decision.** pcrec takes PCRE2 as the SOURCE OF TRUTH for regex syntax and
semantics. It does not take one installed build of PCRE2 as a specification to
be reproduced byte for byte. Effort is spent in four tiers, and the tier decides
how much a divergence costs:

| tier | what | standard |
|---|---|---|
| 1. CORE | what a pattern MATCHES, for syntax pcrec implements | **exact.** A divergence is a bug, always |
| 2. RECOGNITION | is this real PCRE2 syntax, and which module owns it | **exact.** Naming a module that will never implement a construct is a defect; so is rejecting syntax PCRE2 accepts |
| 3. DIAGNOSTICS | the WORDING, error number and offset for constructs pcrec does not implement | **functional.** "requires module 'X'" or "not supported" discharges the obligation in full |
| 4. NEVER-IMPLEMENTING | constructs the architecture rules out (backtracking verbs, callouts, substitution) | **clean rejection and a name.** Nothing further |

**Why, in Frank's words (2026-08-10):** *"I think we are getting a bit
overconcerned about exact pcre2 compatibility. My focus on pcre2 was to use it
as the source of regex syntax and semantics but I see a lot of effort making
sure error messages are compliant... we have a limited effort resource and we
should expend it appropriately. We should be fully aligned at the core and
expend less effort the further from the core we get, particularly with regard to
features we have not yet implemented, and especially wrt features we never
will."*

**The argument that makes this correct rather than merely cheaper.**

1. **PCRE2 is a moving target and there is no specification.** Everything
   measured in R8 came from libpcre2 **10.46**; 10.47 is already out. Error
   numbers, message wording, the verb list and the option set all move between
   releases. A test suite that asserts 10.46's wording is asserting a fact with
   a shelf life, and it will go red for reasons that mean nothing.
2. **PCRE2 does not do this either.** It is the *Perl* Compatible Regular
   Expressions library and it ships a document listing where it diverges from
   Perl. The most compatible regex library in wide use does not reach 100% with
   its own namesake. "The closest we can achieve" was never the target; it is
   not even PCRE2's target.
3. **The effort was going to the wrong end.** R8 spent real work making pcrec
   reproduce PCRE2's exact wording for constructs pcrec's own compliance survey
   already marks `OUT-OF-SCOPE`. The clearest case: `(*LIMIT_MATCH=N)` and its
   two siblings, which docs/pcre2_compliance.md has recorded as OUT-OF-SCOPE
   since the 2026-08-09 survey — *"these bound a BACKTRACKING search. pcrec is
   O(n) by construction, so there is nothing to limit. D22 also removes the
   adversarial-input motivation."* pcrec now reproduces PCRE2's 32-bit
   accumulator overflow for those options to the exact digit (boundary
   4294967290, not 4294967296) and pins it in the suite. **Tier 4 work done to a
   tier 1 standard, on a row we had already decided not to build.**

**What does NOT change, and this is most of the value already built.** Tier 2 is
where Q1, PC-3 and the registry live, and it is exact. The `\v` bug, the `(?*`
wrong-module bug, `(*NOTAVERB)` being promised a module, `[a[:b]` being rejected
when PCRE2 compiles it — every one of those is a tier 1 or tier 2 defect and
this decision makes none of them cheaper. **Knowing which constructs are real
is precisely what Frank wanted PCRE2 for.**

**Nothing is removed.** Frank was explicit: *"don't rip anything out — let's
just set our focus going forward."* The exact wording already pinned in
`tests/reject/`, the verb tables' form bits and PC-3's identity assertions all
stay. They pass, they cost nothing per run, and deleting them is its own spend.

**What to do when a PCRE2 upgrade makes a check red** — the case this decision
exists to answer before it happens:

- a **tier 1 or 2** disagreement (a construct appeared, vanished, or changed
  meaning) is a real finding: investigate and follow it.
- a **tier 3 or 4** disagreement — new wording, a renumbered error, a new verb
  name for a construct pcrec will not implement — is DRIFT. Record it in the
  journal, reclassify that assertion as informational, and move on. **Do not
  chase the new wording.** `tests/registry/pcre2_check.c` asserts message
  identity today; the correct response to an upgrade making that red is to
  demote the assertion, not to re-measure PCRE2.

**A TENSION THIS DECISION CREATES, and it nearly cost a real guard within hours
of being written.** "Do not chase PCRE2's wording, error number or offset" reads
easily as "offsets do not matter". They do. What tier 3 releases you from is
matching PCRE2's NUMBER; it does not release you from pcrec's offset being
*right against pcrec's own convention*, which is to blame the construct it
actually recognised.

Measured, FIX-2: `[[.a[.b.].]` has a nested opener, and PCRE2 abandons the outer
one for the inner. With K4's rule 2, pcrec reports offset 4 — the inner opener,
the construct PCRE2 recognises. Without it, offset 1 — the outer bracket PCRE2
walked away from. PCRE2 says offset 9, which is neither, because it points at
the end. **Deleting rule 2 left a 1680-pattern generated differential at ZERO
failures**, because that differential compares verdicts, and it was D26 that had
talked me out of comparing offsets at all.

So the rule is: **pin your own offsets against your own convention; do not pin
them against PCRE2's.** The first is tier 2 — it is what makes a diagnostic
actionable, and it is the difference between blaming byte 1 and byte 4. The
second is tier 3 and a moving target like every other number here.

There is a general form worth carrying, because this is the THIRD branch in this
project that no test could see (R5's `at_class_open`, R7's `try_quant` offsets,
now this): **the failure is not line coverage — every one of those branches
EXECUTED.** It is that the assertions project onto a SUBSET OF THE OUTPUT
FIELDS, and the branch moved a field outside the projection. pcrec's diagnostic
has two fields, message and offset, and twice out of three the invisible one was
the offset. The question that finds these is not "is this line covered" but
**"which suite reads this FIELD of the output?"** — asked per field: verdict,
message, offset, emitted bytes.

**Consequences already taken:** `src/core/limits.h` sorts every policy number
into three sections — ours, PCRE2 syntax (exact), PCRE2 internals (minimums we
honour, not contracts we owe) — so a reader can tell which tier a number is in
before deciding whether a divergence matters. FIX-2 drops its proposed fifth
doorway kind (`RK_CLASSOPEN`), which existed only to reproduce PCRE2's two
different wordings at one doorway; under tier 3 one message serves, and the
cheap `RF_CLASS_DELIM` fix deletes the same dead parameter the expensive option
was justified by.

**Revisit when:** a user reports that a wording difference actually cost them
something; or pcrec grows a PCRE2-compatibility mode as a product feature rather
than as an internal standard; or the module set grows far enough that tier 4 is
nearly empty, at which point the gradient matters less than it does now.

**Addendum (DOC-1, 2026-08-11) — which PCRE2.** "Source of truth" means the
PINNED oracle the differentials actually run against — libpcre2 **10.46**
today, named in docs/pcre2_compliance.md's header — not whatever release is
current. Point 1 above already concedes releases move; this line closes the
loop it left open: a version bump is a deliberate re-measurement event (rerun
the differentials, re-pin what moved, record it), never ambient drift a test
should silently track. Until such an event, a claim measured on 10.46
remains the project's expected verdict even where a newer PCRE2 differs.

- **Addendum (Frank, 2026-10-24): compatible with PCRE2 unless PCRE2 has a bug.** Frank, verbatim: "we are compatible with pcre2 unless it is a bug. This is weaker matching (not 'the same as pcre2' because we're going beyond) as well as acknowledging pcre2 isn't perfect." PCRE2 stays the source of truth for syntax and semantics, but where PCRE2 disagrees with the standard it claims to implement (first case: Bidi_Mirrored, 428 vs Unicode's 554 code points, D178 addendum, U22) pcrec follows the standard, records the difference in docs/dev/upstream_issues.md, and admits exactly those cases in the differential. The claim pcrec makes is "compatible with PCRE2", never "the same as PCRE2": pcrec also goes beyond it (extensions, D178). A difference is a PCRE2 bug only with evidence against the standard's own data or text; a PCRE2 choice the standard leaves open is not a bug and pcrec follows PCRE2.

### D26 addendum (owner, 2026-11-06): the accept set is a FLOOR, not a ceiling

Frank: "We changed pcre2 compatibility to be to accept all patterns pcre2 accepts but we dropped the inverse." pcrec MUST accept every pattern PCRE2 accepts (tier 2 above: rejecting real PCRE2 syntax is a defect). It is NOT required to refuse what PCRE2 refuses: it MAY accept more where it matches correctly (e.g. numeric limits PCRE2 imposes for its own implementation). Each place pcrec exceeds PCRE2 is listed on the compliance page and carries its own oracle plan, since libpcre2 cannot check it. Consequence: a design goal "the accept set stays inside PCRE2's" (vlookbehind §0 G1) is stronger than this rule. Stage 1 ships its 65535 ceiling as validated; lifting it and the other PCRE2-only refusals is [PCRE2-EXCEED].

## D27 — some tests are written from the GOAL, by someone denied the code

**Decision.** At least some of pcrec's tests are written by an author who has
NOT read `src/` or `tests/`, working from the mandate, APPROACH.md, D26,
`docs/pcre2_compliance.md`, the public header, the CLI surface, and libpcre2 as
the source of truth. This sits alongside the D6 critic panel, it does not
replace it: **the panel reviews the implementation; the spec writer tests the
promise.**

**Why, and this is measured rather than argued.** Every checkpoint from R4 to R9
found the same defect in whatever check had just been built — a control sharing
a source with the thing it controls. R9 chased that down to its root, and the
deepest shared source is not a file. It is that the same author writes the code
and then writes the check FROM the code, so the check can only ever ask *does it
do what it does*.

Frank named it on 2026-08-10, mid-review: *"perhaps some of the issues with
testing are because the coder is writing the tests based on the code, not the
goal."* Run as an experiment the same day, with two writers barred from the
source. Result:

- **A tier-1 miscompile in the first hour** (SPEC-FA): `[0-[:digit:]]`, a class
  construct as a range endpoint, compiled to a matcher for a pattern libpcre2
  refuses with error 150. 546 instances in a 1,530-pattern sweep.
- **A tier-2 over-promise at a third doorway** (SPEC-classes-F1): ten escapes
  told a module owns them inside a class, where PCRE2 forbids them permanently.
- **Q2 independently re-derived** from the documents alone — a known finding
  reached without reading the registry, which is the control saying the method
  is not merely lucky.
- **Seven ambiguities in our own documents**, the first time anyone had read the
  spec cold.

What it beat: four adversarial critics WITH source access, 1,239,480 generated
patterns, ~2.4 billion name probes, ASan/UBSan, and the differential fuzzer.

**The mechanism of the miss, which is the generalisable part.** SPEC-FA was
masked by the ALPHABET the tests use. `a` is 0x61 and `[` is 0x5b, so
`[a-[:digit:]]` is rejected as an out-of-order range before the endpoint can
matter — and every range in this repository was `a`-based. A test derived from
the implementation inherits the implementation author's alphabet. Isolation, not
adversarialness, is the active ingredient: the critics were maximally
adversarial and shared the author's vocabulary.

And the sharpest instance: SPEC-classes-F1's fact was ALREADY in the repository,
in the `\N` row's own `note` field — correct, written down, and inert, because
`note` is read by no check. Knowledge the code does not act on is invisible to
tests derived from the code.

**How to apply.** When a checkpoint touches a doorway or a construct's
semantics, brief a writer with the goal documents and libpcre2 and forbid `src/`
and `tests/`. Ask for three things: the OBLIGATIONS derived before any case is
written; the cases; and — most valuable — the list of obligations it expects are
untested, made blind, to be diffed against what exists. Expectations come from
libpcre2 or python `re`, never from pcrec.

**Revisit when:** a spec-first round produces nothing on two consecutive
checkpoints, which would suggest the goal documents have gone stale rather than
that the method has stopped working; or the documents become detailed enough
that "reading the spec" and "reading the code" stop being different acts.

## D28 — a module has PORTS: semantics and syntax are answered separately

**Decided** 2026-08-10 (Frank), arising from Q2. **Status:** adopted in
principle; the interface itself is [MOD-0] and is not built. Q2's option-run
parser is in `registry.c` PROVISIONALLY and is the first thing MOD-0 moves.

**The problem Q2 exposed.** Construct BODY parsing has no home. `ext.c` was
created so that parse.c could hold the core syntax and nothing else, and its
role is to find the right handler for a matched extension — it is a router.
`registry.c` is declarative `static const` data plus a lookup. Neither is a
place to put a parser, and Q2 needed one: the `(?` doorway cannot answer "is
this a construct" without reading the whole option run, exactly as Q1 could not
answer it at `(*` without reading the whole verb name.

It is not a handful of cases. Ten construct families need body parsing, and the
two largest are ahead of us rather than behind: `\p{...}` is a loose format
requiring NORMALISATION (case, spaces, `_`, `-`, `^`, `Script=Latin`, the bare
`\pL` form) and `(?[...])` is a nested set algebra. Either would outweigh
everything in `ext.c` today. Three families already sit in `ext.c` (verb names,
the `LIMIT_*` magnitude rule, the class-bracket delimiter scan) and it was
already the wrong shape for them.

**The decision.** A module exposes several PORTS rather than one entry point:

1. **semantic** — what the construct MEANS. This is what SR-6's handler field
   was always for.
2. **syntax** — how to parse a complicated body. The doorway tables establish
   from key+tail that this IS, say, an options group; the syntax port works out
   the details.
3. optimisation — deferred. Do not design for it yet.

**Why two ports rather than one handler with a mode flag, which is the argument
that actually settles it:** they have different LIFECYCLES. Every module is
unimplemented today, and body parsing is still required right now, for all of
them, because "is this a construct at all" is tier 2 under D26 and therefore
exact. The syntax port is needed for every module before any semantic port
exists.

**A verdict shape Q2 measured rather than invented.** PCRE2 distinguishes two
kinds of bad body and only one of them means "no construct here":

    SYN_OK         the body parses
    SYN_MALFORMED  the construct, written wrongly — STILL promise the module.
                   `(?i-m-s)` is error 194, a malformed option setting;
                   `(?0J)` is error 114, a malformed recursion call.
    SYN_NOT        errors 111 and 141 — no construct; promise nothing.

Q2 got that distinction wrong in BOTH directions before the generated
differential refused it, which is why it is recorded here rather than left for
MOD-0 to rediscover.

**AMENDED BY D29 (2026-08-11).** Those three are a taxonomy of PCRE2'S ERROR
NUMBERS — did PCRE2 dispatch to a construct — and they were measured correctly.
They are NOT a taxonomy of what the DOORWAY does, and MOD-0's design review
found the two had been treated as one thing. `SYN_NOT` covers both `[[:foo:]]`
(an error, promise nothing) and `[a[.b]` (a pattern PCRE2 COMPILES, where the
`[` is an ordinary class member and the parser must carry on) — opposite
answers. D29 replaces the doorway-facing vocabulary with CLAIM / REFUSE /
DECLINE and keeps SYN_OK/SYN_MALFORMED as a sub-distinction inside CLAIM. Read
D29 before implementing a port.

**Revisit when:** MOD-0 designs the signature. Two warnings carried forward. A
`(const char *at, size_t avail, size_t *len)` validate-only signature is
already known to be too weak — `\p` must hand back a normalised name, not a
length. And a port designed against one example inherits that example's
alphabet (D27), so shape it against at least `unicode-props` and the EXISTING
`verbs` scan, not against `modifiers` alone, which is the simplest body there is.

**Also carried forward, and it is why Q2's parser sits where it does:** the
grammar and the measurements that establish it must not be separated. The
`(*LIMIT_*=digits` rule is the counter-example — its measured description is in
`registry.c` and its implementation in `ext.c`, and R8/C2-9 found them drifted,
with `ext.c` accepting `=99999999999` that the description forbids. Wherever
the port lands, the probes and the code go together.

## D29 — 2026-08-11 — a construct is RECOGNISED BY A FUNCTION, not selected by a key; and the doorway's three answers are not PCRE2's three

**Decided** 2026-08-11 (Frank), designing [MOD-0]. **Supersedes** SR-9's `tail`
as a lookup key. **Amends** D28's verdict vocabulary.

> ## ⚠ STATUS: REFUTED IN PART BY THE R10 PANEL — DO NOT BUILD FROM THIS YET
>
> `docs/dev/reviews/2026-08-11-r10-mod0-design.md`. Five critics reviewed this
> decision the day it was written, before any of it was built. **The SPINE
> survives** — a recogniser function per row, two ports with two signatures, the
> semantic port recursing into `p_alt`, no allocation in recognition, row
> options having exactly one customer, and a recogniser not returning the module.
> **The GUARD that justified retiring `check_tail_precedence` does not**, and
> four measured facts in this text were wrong. Corrections are marked inline
> below as `[R10]`. The sections marked **WITHDRAWN** must be redesigned before
> MOD-0.1 starts; R10's "Dispositions" section is the specification for that.
>
> The three headline refutations, each measured rather than argued:
>
> 1. **"Exactly one recogniser may answer" fires on a CORRECT registry** (C1-1,
>    C1-3). Every tailed bucket has a tail-less FALLBACK row whose honest
>    recogniser is "always matches", and in two of four buckets the fallback and
>    a sibling carry OPPOSITE verdicts. Silencing the guard requires
>    hand-encoding longest-tail-wins inside each function — this decision retires
>    the rule and keeps the obligation.
> 2. **A uniqueness guard was traded for a REACHABILITY guard** (C1-2).
>    `check_tail_precedence`'s second half catches "a tailed construct became
>    unreachable"; nothing here fires on ZERO answers. This decision's own
>    `-\d+)` collapse is an instance: `(a)(?-1` is error 114 — malformed body,
>    still the construct — and would go from a correct `recursion` answer today
>    to the `(?` catch-all. A tier-2 regression proposed as a simplification.
> 3. **`registry.c:62-72` already forbade this signature, dated the day before**
>    (C3-1): *"`\ddd` is an octal escape or a backreference depending on how many
>    capture groups the parser has seen SO FAR [...] **Do not design a handler
>    signature that assumes it can.**"* Measured: `(a)x11 \12` is octal,
>    `(a)x12 \12` is a backreference, `(?n)` flips it back. One doorway byte,
>    two constructs, two modules, discriminated by parser progress a pure
>    recogniser cannot see — and module attribution is tier 2 and EXACT under
>    D26. This decision does not cite it and specifies the forbidden signature.
>    It is D27's own mechanism, reproduced one day after D27 was written.

### The decision

A registry row names a RECOGNISER — a function that answers whether the text at
a doorway is that row's construct. The selector byte remains, as a BUCKET key
that cuts the candidate set; the recogniser is the truth. Every recogniser in
the bucket is called, and **exactly one may answer. Two answers is a registry
defect**, reported as an internal error at runtime and asserted over the
generated sweep — not resolved by precedence.

Frank's framing, which is the whole design in one sentence: *"the function is
designed to identify one proper form and reject if it doesn't match... the idea
is that exactly one should actually match but all are called."*

### Why this supersedes `tail`, and the argument is `\N`

SR-9's `tail` is a LITERAL PREFIX resolved by LONGEST-TAIL-WINS. That rule
arrived unguarded, with row ORDER silently standing in for it, and it took
`check_tail_precedence` plus a shortest-first writing discipline to make it
observable at all (see SR-9's own notes in `src/parse/CLAUDE.md`).

~~`\N` and `\N{U+...}` are two rows resolved by that rule today. As recognisers
they are "N not followed by `{`" and "N followed by `{U+`...`}`" — disjoint,
and if anyone writes the naive `\N` recogniser as "always matches", **both fire
and the ambiguity guard says so out loud**. The design converts a silent
precedence into a checkable defect. That case is MOD-0's acceptance test and is
written first.~~

**[R10 — WITHDRAWN; this paragraph is wrong in three ways at once (C1-1, C1-2,
C1-6).]**

1. **The bucket has THREE rows, not two** (`registry.c:223` says so in its own
   heading), and the prefix-related pair longest-tail-wins actually resolves is
   `{` vs `{U+` — the RS_REJECTED row against the module row — not bare `\N` vs
   `\N{U+`. The bare row carries no tail and is resolved by a different clause.
2. **Written honestly, those two recognisers return REFUSE and CLAIM on
   `\N{U+0041}`** — two non-DECLINE answers on a table that is CORRECT, which
   `build/pcrec` answers right today. Generalised by measurement: all four tailed
   buckets have one tail-less FALLBACK row whose honest recogniser IS "always
   matches" (that is the row, not a naive rendering of it), and in the `\N` and
   `(?P` buckets the fallback and a sibling hold OPPOSITE verdicts.
3. **`{U+`...`}` is not the shape.** There is no `}` in the construct: all 253
   probeable bytes after `\N{U+` give error 193, as do `\N{U+`, `\N{U+}` and
   `\N{U+0041`. A recogniser written to the sentence above declines on the
   truncated forms, the REFUSE recogniser then answers ALONE — one answer, guard
   silent — and pcrec reports "PCRE2 does not support `\N{name}`" for a
   construct `unicode-props` owns.

And as an acceptance test it exercises only the guard FIRING on a planted
defect, which nobody doubted. The retirement it licenses depends on two
properties it never touches: no false positives (refuted in 2 of 4 buckets), and
coverage of what the retired check covered (refuted, C1-2). `registry.c:244`
also records that this is the table's ONLY prefix-related pair, so n=1 — wake
§7: *"Fixing the narrowest instance and calling it the class is the most
expensive error available here."*

A literal prefix also cannot express a construct's real shape, which forces one
construct to be written as many rows. Measured 2026-08-11: **[R10: 18 rows, not
17.]** ~~17 rows carry a tail (16 `GROUP_T`, 1 `REJECTED_T`)~~, and **ten of
them are `(?-0)`..`(?-9)`** — one construct, ten rows, because a tail is a
prefix and not a pattern. One recogniser reading `-\d+)` collapses them.
**[R10: the collapse is DEFERRED — `-\d+)` declines on `(a)(?-1`, `(a)(?-1x)`
and `(a)(?-1:x)`, which are error 114, a malformed body of a construct PCRE2
recognises and pcrec answers correctly today.]**

**[R10 — the count, and how it was got wrong.]** 18 rows carry a tail. Two
critics found it independently by ITERATING `pcrec_registry()`; the 17 came from
one grep for two macro NAMES, and `registry.c:257` — the `\N{U+0041}` row —
carries its tail as a raw struct literal through neither macro. That row is the
centrepiece of the `\N` argument above, so the same row was miscounted twice, in
two different ways, in the passage arguing the design is safe because its case
works. It is also the one row a mechanical macro-conversion would skip. The
general lesson, alongside wake §7's "generate the input space, never list it":
**counting a population by the syntax used to WRITE it counts the syntax, not
the population.**

**`--list-syntax` is not affected.** Measured: `syntax_dump.c` never renders
`tail` — the SR-4-frozen 12 columns do not include it, and the `syntax` column
already shows how a row is written. ~~Removing `tail` from the engine's
vocabulary breaks no interface and changes no test.~~

**[R10 — that last sentence is WITHDRAWN, and it inverts this document's own
standard.]** It is true only of the dump. Three checks read `.tail`:
`registry_check.c:170-176` (a row's `syntax` must contain its own tail),
`:177-194` ((sel,tail) uniqueness, a TOTAL static check) and `:427-487`
(precedence plus liveness). All three lose their subject; this decision accounts
for one. Worse, it argues "no check reads this field" as a SAFETY PROOF here and
cites wake §6's seven unread columns as the DISEASE three sections below. `tail`
is not one of those seven — it is a THIRTEENTH field that is not dumped at all,
so by this document's own standard it is the worst-guarded field in the struct,
not the safest.

### The doorway has THREE answers and they are not D28's three

This is the finding that would have been baked in wrong. D28's
SYN_OK/SYN_MALFORMED/SYN_NOT classifies PCRE2's error numbers. What a doorway
needs is a classification of PCREC'S RESPONSE, and `pcrec_ext_class_bracket`
already implements exactly three, one of which D28 has no name for:

| answer | PCRE2's behaviour | the doorway does | example |
|---|---|---|---|
| **CLAIM** | recognises the construct, body valid or not | name the module | `[[:alpha:]]` |
| **REFUSE** | errors, and no module can ever make it valid | this message, no module | `[[:foo:]]` |
| **DECLINE** | COMPILES it, as something else | not mine — carry on | `[a[.b]` |

REFUSE and DECLINE both map onto `SYN_NOT` and they are opposites. Collapsing
them is what K3, K4, FIX-2 and R9/SPEC-FA were each a local instance of, so a
vocabulary that cannot express the difference would have re-created all four.
~~D28's OK/MALFORMED survives INSIDE Claim, as a sub-distinction that starts
mattering when a semantic port exists.~~

**[R10 — the three answers are right and the AXIS is wrong (C2-3, C2-6, C2-1).]**

- **The table's own column does not determine two of its three answers.**
  "Recognises the construct, body valid or not" and "errors" are BOTH true for
  every malformed body — the case this decision spends its longest paragraph on.
  `[[:foo:]]` (error 122) is REFUSE while `(?i-m-s)` (error 194) is CLAIM, and
  nothing in the column separates them. The real discriminator is **did PCRE2
  DISPATCH**, which is D28's axis — demoted above to "a sub-distinction" and it
  is not one. `SYN_NOT` vs `SYN_{OK,MALFORMED}` IS the CLAIM/not-CLAIM line, and
  DECLINE-vs-REFUSE is a SECOND, ORTHOGONAL axis. Two bits, four cells.
- **The fourth cell is occupied.** `[^]` under `PCRE2_ALLOW_EMPTY_CLASS`
  compiles: PCRE2 does not dispatch (not CLAIM), it errors (not DECLINE), an
  option makes it valid (not REFUSE). pcrec agrees with PCRE2's default here by
  accident, since the reasoning that would justify it is absent.
- **REFUSE's second clause is measurably false.** "no module can ever make it
  valid": `\U` and `\u` COMPILE under `PCRE2_ALT_BSUX`, an option that exists for
  that purpose, and `\N{name}` compiles under
  `PCRE2_EXTRA_BAD_ESCAPE_IS_LITERAL` — for a construct pcrec ships an
  `RS_REJECTED` row about. **PCRE2 itself already ships the module.**
- **And DECLINE is unbound.** "PCRE2 COMPILES it, as something else" — under
  which options? Under `PCRE2_LITERAL` every byte string compiles. The verdicts
  are defined against a moving object and D26, D28 and D29 mention compile
  options nowhere; the one outside authority cannot see any of it, because
  `pcre2_check.c:50` states *"ALL COMPILES USE options = 0"*. The repair is to
  bind the mode as PCREC'S OWN decision rather than as a claim about PCRE2.
- **One tier-1 consequence, since a verdict differential cannot see it.**
  `\x{41}` compiles both ways but MEANS `A` by default and NUL-plus-`{41}` under
  `ALT_BSUX`. That is D26's "assertions project onto a SUBSET OF THE OUTPUT
  FIELDS" with the blind field being the emitted matcher.

Measured against this: `PCRE2_UTF` flips NO construct verdict (confirming the
wake §6 claim the critic was briefed to falsify), and neither do `UCP`,
`CASELESS`, `MULTILINE`, `DOTALL`, `UNGREEDY`, `AUTO_CALLOUT` or any
`EXTRA_ASCII_*`. The option-dependence is a small nameable set, which is what
makes binding the mode cheap.

### Two ports, and now for a better reason than lifecycle

D28 argued two ports rather than one handler-with-a-mode-flag from their
different LIFECYCLES. The stronger argument, found designing the signature:
**they cannot share a signature.** One is a predicate, the other is a parser.

    recogniser     pure. No Ctx, no allocation, no failure path.
                   (pat, patlen, at, ctx_flags) -> CLAIM/REFUSE/DECLINE + spans
    semantic port  takes Ctx *. Allocates AST nodes, may longjmp, and CALLS
                   p_alt BACK for a nested body.

**[R10/C3-7 — THE SENTENCE BELOW IS FALSE AS WRITTEN, and this decision
contradicts it two paragraphs earlier. Correct version:] RECOGNITION MUST NOT
DEPEND ON PARSING A NESTED PATTERN — it must never reach back into `p_alt`.**
That narrower form survives every probe. The version written below forbids the
delimiter-pair scan, the option-run scan and the verb-argument scan that pcrec
ALREADY SHIPS: measured, PCRE2's own recognition depends on the body in five
shipped constructs — `[a[.b]` compiles while `[[.a.]]` is error 113 (does `.]`
appear before the class ends?), `[[:foo:]]` vs `[[:alpha:]]` (is the body a known
name?), `(?iZ)` vs `(?i-m-s)` (does the run parse?), `(*LIMIT_MATCH=4294967290)`
(the argument's magnitude), `(*pla:x` vs `(*ACCEPT:x` (is the argument
terminated?) — and in the base tier `a{1}` is a quantifier while `a{x}` is four
literals. Worse, this decision nominates `pcrec_ext_class_bracket` as the shipped
implementation of its three answers, and that function's whole body is K4's
forward scan over the construct's BODY whose `return`s ARE the DECLINE: **the
model implementation of recognition is a body scan, in the section forbidding
body-dependent recognition.** Recognisers scanning OPAQUE bodies is not merely
permitted, it is mandatory. What must never happen is reaching into `p_alt`, and
the reason holds: there is no `(?...)` construct PCRE2 DECLINEs, so no
nested-pattern parse can change a `(?` verdict.

~~**RECOGNITION MUST NOT DEPEND ON THE BODY PARSING**, because PCRE2's does not.~~
`(?i:(` is still an option group: PCRE2 dispatches and then reports error 114,
missing closing parenthesis. A recogniser that recursed into the body would
watch the sub-parse fail and could reasonably DECLINE — which is precisely the
UNDER-promise Q2 made and the generated differential refused. A malformed body
is still the construct. This is why the recursion lives in the semantic port
and nowhere else.

The recogniser must also be pure in the D19 sense — no file-scope state, no
caches. A scanner is exactly where someone would put one.

**[R10 — the argument above is only half the question, and the repository had
already written down the other half (C3-1). THIS IS THE PANEL'S MOST SERIOUS
FINDING.]** "Recognition must not depend on the body parsing" is about
DOWNWARD dependence, and it is correct. It is silent on LEFTWARD dependence:
recognition of a construct depending on what the parser has already done.
`src/parse/registry.c:62-72`, dated 2026-08-10 — the day before this decision:

> `\ddd` is an octal escape or a backreference depending on how many capture
> groups the parser has seen SO FAR. `(a)\12` is octal 012; with twelve groups
> it is a backreference to group 12. [...] whoever implements modules
> 'conditionals' and 'backrefs' needs parser STATE the registry cannot supply — a
> running capture count, and a whole-pattern group-name table. A row can say
> "this doorway belongs to module X"; it cannot say which construct X should
> build. **Do not design a handler signature that assumes it can.**

Measured, rather than taken from the comment: `(a)x11 \12` is octal (it consumes
LF); `(a)x12 \12` is a backreference to group 12; `(?n)(a)x12 \12` is octal
again; `(?n:(a)x12)\12` likewise, so the option is SCOPED; parens inside
`\Q...\E` and inside a class do not count; forward groups do not count. And
`\1..\9` is a DIFFERENT rule — whole-pattern count, so `\8(a)x8` compiles while
`\8(a)x7` and `\8` alone are error 115.

So one doorway byte is **two constructs owned by two different modules**,
discriminated by a running capture count under scoped option state.
`(pat, patlen, at, ctx_flags)` cannot compute it; a `static const` row cannot
declare it; and module attribution is tier 2 and EXACT under D26, so this is not
a rounding error. The moment octal escapes get the row `registry.c:305` already
records as owed, bucket `1` holds two recognisers that must BOTH claim `\12`, and
pcrec reports an internal error for a pattern PCRE2 compiles — this decision's
own "Revisit when" trigger, reached before the first module ships.

**What this does NOT break:** the pure/impure split itself, or the claim that
recognition must not recurse into the body. Both survive. What it breaks is the
assumption that a pure recogniser can answer IDENTITY wherever it can answer
SHAPE. The digit buckets must be named as out of reach in the decision, not
discovered during MOD-0.4. A separate critic measured that `(?x)`, `(?xx)`,
`(?i)`, `(?J)` and `(?n)` move NO doorway recognition boundary and that PCRE2
does not strip extended-mode whitespace inside `(?` or `(*` — so the leftward
dependence is narrow and nameable rather than pervasive, which is what makes the
repair tractable.

**And the meta-lesson, which is D27's own mechanism reproduced one day after D27
was written:** the warning was in the repository, dated, specific, and addressed
to exactly this decision. D27 says knowledge the code does not act on is
invisible to tests derived from the code. R10 adds: it is equally invisible to
DESIGNS derived from reading the code, because reading `registry.c` for its DATA
while designing a signature is precisely the reading that skips a comment about
signatures.

### Recognisers allocate NOTHING, and that dodges K7

D28 carried forward that `(const char *at, size_t avail, size_t *len)` is too
weak because `\p{...}` must hand back a NORMALISED name rather than a length.
The obvious repair — pass an `Arena *` — is wrong. Measured 2026-08-11:
`arena_alloc` calls `abort()` on malloc failure (`src/core/arena.c:15`), which
IS K7's "aborts the caller's process under a memory limit". Handing the arena
to every recogniser would spread K7 across the whole module layer.

Instead a recogniser returns SPANS INTO THE PATTERN, plus — for the one case
that needs it — a CALLER-PROVIDED FIXED BUFFER for normalisation, ~~since
property names are length-bounded~~. The recogniser allocates nothing and cannot
abort.

**[R10 — the conclusion holds; the reason given for it is FALSE, and a builder
following the sentence literally ships a truncating recogniser (C3-2).]** It
reasons from a bound on the OUTPUT to a bound on the WORK. The normalised name
is bounded; the body handed to the recogniser is not, and the two are not close.
Measured: `\p{____[x100000]_L}` — a 100,006-byte body — COMPILES, because PCRE2
normalises WHILE STREAMING and never buffers the raw text. Its limit is on
SIGNIFICANT characters and it is **48**: `\p{a x48}` is error 147 (name read and
looked up), `\p{a x49}` is error 146 (buffer full), and 100,000 leading
underscores change neither. Both obvious implementations of "copy the span into
the buffer, then normalise" are wrong — overrun, or a silent truncation that
turns `\p{____L}` from CLAIM into REFUSE, which is a tier-2 miscompile of
exactly the SPEC-classes-F1 shape. The only correct shape is **normalise into
the buffer as you scan, counting significant characters only, and stop at 49** —
a real algorithm with a real off-by-one, not "a fixed buffer". The 48 is
load-bearing even though the 147/146 wording is tier 3, and it belongs in
`core/limits.h`'s PCRE2-internals section beside `PCREC_VERB_NAME_MAX`.

### Bodies come in three kinds, and only two can be owned end to end

Answering "could the recogniser find the whole structure":

1. **Opaque text** — a verb name, an option run, a POSIX name, `\p{...}`, and
   note `\Q...\E` and `(?#...)`, which extend arbitrarily far. Owned end to end.
2. **A nested PATTERN** — `(?i:...)`, `(?=...)`, `(?>...)`, conditionals. The
   recogniser owns the HEAD ONLY; the semantic port recurses into `p_alt`
   (`src/parse/parse.c:500`). A recogniser that scans for "the matching `)`"
   gets nesting wrong the first time someone writes `(?i:(a))`.
   **[R10/C3-6 — `p_alt` IS NOT A USABLE CALLBACK as the code stands, so MOD-0
   includes a parse.c change this decision does not price.]** Two measured
   reasons. (a) The GROUP NODE IS ERASED: `p_atom`'s group case returns the body
   with no wrapper (`parse.c:275`), so `(a|b)|c` and `a|b|c` build the identical
   AST — verified end to end, the generated C is byte-identical apart from the
   pattern comment. PCRE2 needs exactly that distinction here:
   `(a)(?(1)(a|b)|c)` compiles and `(a)(?(1)a|b|c)` is error 127, "conditional
   subpattern contains more than two branches", so **a `conditionals` port
   calling `p_alt` back cannot recover the top-level branch count** and cannot
   produce that error. Conditionals are not a type-2 body until it survives.
   (b) The depth DECREMENT sits at `parse.c:266`, AFTER the doorway call at
   `:259`, so it is on a path a module never reaches — "one depth counter, not
   two" is right as a rule and unimplementable against today's control flow.
3. **A self-contained sub-language** — `(?[...])` set algebra. Owned end to end,
   because that grammar belongs to module `classes`, not to the base parser.
   **[R10/C3-5 — it NESTS, and PCRE2 caps the nesting at 13.]** So a recogniser
   specified as pure with no failure path must carry its own bounded stack and
   its own depth rejection — a SECOND depth budget, in the layer this decision
   just finished saying must have exactly one. Either that is stated as an
   exception with its cap in `limits.h`, or `(?[...])` is not type-3.

So a recogniser's reported length means THE HEAD I CONSUMED, never "the whole
construct". Two answers to "where does this construct end" is the drift shape
D24 exists to prevent, so the semantic port must begin consuming exactly where
the recogniser's head ended, asserted.

### This inverts the layering, deliberately

Today the flow is one-way: parse.c -> ext.c -> registry, and `src/parse/CLAUDE.md`
and D24 both describe ext.c as a ROUTER with modules as leaves. A semantic port
calling `p_alt` back makes parse.c and the modules MUTUALLY RECURSIVE. That is
how a recursive-descent parser with extensible atoms is supposed to work, and
it is adopted here rather than discovered later — but it is a change to the
stated architecture, and the docs say so now.

**One depth counter, not two.** `cx->depth` against `PCREC_MAX_GROUP_DEPTH` is
maintained by `p_atom`'s group case (`parse.c:242`, `:266`). A module that
recurses counts against THAT counter. Two nesting limits would drift, which is
the two-homes failure D24 exists to prevent. The cap itself does not move — it
is a PCRE2-syntax number, exact under `limits.h`'s tiering — but the STACK COST
PER LEVEL grows by a module frame, which belongs in DD-10's account rather than
being action now.

**The payoff confirms the shape.** `(?i:...)` sets an option for its body only,
and D23/OS-1 already put caseless folding in the parser as parse-time state. So
`modifiers`' semantics are literally *set parse state, parse body, restore* — a
semantic that CANNOT be written without the callback. The simplest module is the
one that proves the callback is needed, which is a pleasant inversion of D28's
warning about shaping the interface on `modifiers` alone.

### `tail_default`, and row options have exactly ONE customer

Frank's proposal: give the function options from the row, and write a
`tail_default` recogniser that checks a literal tail as the lookup does today —
"at a minimum useful as a transition."

**Adopted, and kept permanently rather than as a transition.** Where a literal
prefix genuinely IS the whole shape, `tail_default` is the honest answer;
`(?<=` is exactly "`<` then `=`" and a bespoke function there is noise. What
makes it safe rather than a loophole is that the ambiguity guard polices it for
free: two `tail_default` rows whose tails are prefix-related both match, and
that is now a loud defect. ~~`\N` is the case that cannot use it. So the guard
forces a real recogniser exactly where a prefix is not the truth, and nowhere
else — and this is also what stops removing `tail` from forcing a rewrite of
seventeen rows in one change.~~

**[R10/C3-10 + C1-3 — the hazard is not prefix-related TAILS, and it is FOUR
buckets rather than one.]** It is a TAIL-LESS row sharing a bucket with tailed
rows: `tail_default(NULL)` claims everything in its bucket, so the bare row is
the problem wherever it appears. Enumerated from `registry.c`, every bucket with
more than one row has one — `\N`, `(?-`, `(?<`, `(?P` — so "and nowhere else"
understates the migration fourfold, and in two of those four the bare row's
verdict is the OPPOSITE of a sibling's, which is what makes the guard fire on a
correct table.

**Row options were evaluated for a second customer and there is none.** Frank
asked; the search was run against every family that shares an algorithm across
rows, and in each one the discriminator is data the function already has:

| shared algorithm | rows | what discriminates | needs an option? |
|---|---|---|---|
| class delimiter-pair scan | `:` `.` `=` | the row's `sel` | no |
| property recogniser | `\p` `\P` | polarity, from `sel` | no |
| relative subroutine call | ten digit rows | sign, from `sel` | no |
| verb name tables | one row | case of the first byte; the module's own tables | no |
| POSIX name set | one row | the module's own table | no |
| literal prefix | 17 tailed rows | THE TAIL STRING | **yes** |

So no generic option field is built. `const char *tail` stays exactly as it is,
and only its READER changes: today the lookup engine interprets it and applies
longest-wins; after MOD-0 it is a parameter one recogniser reads and the engine
never looks at it. D18's earn-its-axis rule applied to a struct field.

### A recogniser does NOT return the module

Frank: *"i also couldn't think of a value in having the function return the
semantic module."* Agreed, and the reason is D24's. The ROW names the module. A
function that could return a different one would be a second, contradictable
home for module attribution, which is tier 2 and EXACT under D26 — the `\v`
shape again. The recogniser answers "is this my shape"; the row answers "whose
is it". When one byte's shapes belong to different modules, those are different
ROWS, which is what `(?P<` / `(?P=` / `(?P>` already are.

### Where the line falls between DATA and CODE

Converting flags into functions moves knowledge from the declarative registry
into imperative code, which is a partial reversal of what D24 bought. The line:

- a flag stating a CITABLE FACT ABOUT THE CONSTRUCT stays data.
  `RF_CLASS_INVALID` — "PCRE2 forbids this inside a class, permanently" — is a
  claim about PCRE2, greppable and dumpable, and D27 measured what happens to
  facts that live only in code: they become invisible to tests derived from it.
- a flag meaning "CALL A SPECIAL SCANNER" becomes the recogniser pointer.
  `RF_OPTION_RUN` and `RF_CLASS_DELIM` are only that, and both retire.

`RF_CLASS_NAMED` is the hard case, being both. It stays as the fact, and the
recogniser reads it.

### What this retires, and what replaces it

Removing `tail` from the engine retires `check_tail_precedence` and the
shortest-first row-writing discipline. That is only a fair trade if the
ambiguity guard is worth more than they were, so it is specified rather than
assumed:

1. ~~**Runtime**: all recognisers in a bucket run; two non-DECLINE answers is an
   internal error. A runtime guard cannot narrow silently the way a check can.~~
2. ~~**Generated sweep**: uniqueness asserted over the generated input space, not
   only over the rows' own `syntax` probes.~~

~~Both, because a runtime check only fires on inputs someone actually compiles.~~

**[R10 — BOTH HALVES WITHDRAWN. `check_tail_precedence` is NOT retired until a
replacement demonstrably catches what it catches (C4-4, C4-5, C4-7, C1-4).]**

- **"A runtime guard cannot narrow silently" is backwards.** A check can assert
  it had something to OBSERVE — `check_tail_precedence` does exactly that
  (`registry_check.c:473-479`) and fails loudly when its subject disappears. A
  runtime guard emits nothing when it holds, so its success is indistinguishable
  from its absence. **The trade is a check that FAILS when it has nothing to
  watch, for one that PASSES when it has nothing to watch.**
- **The disarming edit is `break`**, it is silent, it is the natural performance
  edit, and this document supplies the pressure to make it in its own landmine
  section. `src/parse/CLAUDE.md` records the experiment already run: "reducing
  find() to first-matching-tail produced ZERO failures repository-wide".
- **Uniqueness is monotone toward DELETION.** One recogniser in a bucket is never
  ambiguous; zero never is. R5's recorded incident — deleting seven rows left all
  seven suites green while "the parser and the table AGREED IN UNISON" — is
  invisible to it. The project's answer to that was a HAND-WRITTEN manifest
  (`check_required_rows`), for the stated reason that a control must not share a
  source with the thing it controls.
- **Zero answers is not a defect under this rule at all**, so the guard cannot
  see the UNDER-promise — the failure mode this decision spends a whole section
  warning about.
- **The sweep half has no external oracle even in principle**, because libpcre2
  has no opinion about pcrec's buckets. And measured: today's four generated
  sweeps supply 0-2 bytes after the selector and land on ZERO of the 18 tailed
  rows, while the project's deepest generated suffix space is a hand-LISTED
  21-symbol alphabet (`pcre2_check.c:1687`) that excludes `)` and digits 1-9 —
  precisely what `-\d+)` needs. Citing wake §7's "generate, never list" to
  license a sweep that would be seeded from a list is the error, not the cure.

**The strongest replacement candidate, which is not in this decision (C4-6):**
*a row's own `syntax`, fed to its bucket, must be CLAIMed by exactly that row's
recogniser and by no other.* It is genuinely cross-source — `syntax` is data,
the recogniser is code, written at different times for different reasons — and
it delivers REACHABILITY and ATTRIBUTION in one assertion. It is the successor
to `registry_check.c:170-176`.

### Opportunities this opens, taken as part of MOD-0

**[R10 — the first two are WITHDRAWN AS CONTROLS (C4-1, C4-2, C4-3). Both may
exist; neither may be the check.]**

- **`--explain` never enters a doorway.** It is a mutual-prefix match of the
  query against the `syntax` COLUMN, printing other columns of the same row
  (`syntax_dump.c:225-274`; no `ext_` or `registry_find` reference in the file).
  **The worked example below does not run** — `--explain '(?i-m:'` reports "no
  construct matches". So MOD-0.7 is not "point an existing consumer at new
  fields", it is "replace a table self-join with a live invocation of the parser
  front half" — and once rewritten it prints `recogniser(query)`, so asserting on
  it asserts only that the recogniser agrees with itself. Demonstrated: swapping
  the module attribution between two rows of `--explain '(?<'` — a tier-2 error
  — leaves all three of tests/cli case10's assertions green, and the same
  sabotage on the `\N` rows passes four for four. The argument here applies wake
  §6's test (is there a reader) and skips §7's (**can the reader dissent**);
  `--list-syntax` already PRINTS all seven of §6's unread columns, so printing is
  the disease, not the cure. What WOULD be a control: print the ROW's declared
  attribution AND the recogniser's answer and assert they agree per row — the one
  cross-source comparison this design makes available.
- **Probes travelling with the module is co-location applied to a CIRCULARITY
  problem**, and drift and circularity have opposite cures. `pcre2_check.c:40-50`
  states the rule this scheme has no analogue for: the candidate POOL comes from
  libpcre2's own binary and every claim pcrec makes must be independently
  reproduced by it, *"without that last rule the pool can quietly become pcrec's
  own table"*. A corpus in the module's own `.c` is the author's list, so
  whatever libpcre2 says about each probe, **the SET is pcrec's** — D27's alphabet
  finding verbatim. Keep the corpus as DOCUMENTATION of a module's measured
  grammar; it may not be the differential's input set.

The third stands.


- **A module's PROBES travel with its recogniser.** D28 carried forward that a
  grammar and the measurements establishing it must not be separated, with
  R8/C2-9's drifted `LIMIT_*` rule as the counter-example. A module file
  exporting its recogniser AND its measured probe corpus lets the differential
  iterate modules and run each one's own probes — extending SR-1's "a new row
  covers itself" from rows to BODIES, which have no such coverage today.
- **`--explain` becomes the consumer that makes the port's output real.** Wake §6
  records seven RegRow columns that no check reads; a port with fields nobody
  consumes would be the eighth. `--explain '(?i-m:'` reporting what was
  recognised, the answer, the blame offset and the normalised name is a CLI
  surface reading every field, testable from tests/cli, rather than fields
  idling until semantics arrive.
- **`pcrec_ext_class_pair_opens` collapses.** It is a second copy of the
  delimiter scan, written for range endpoints (R9/SPEC-FA). Under recognisers,
  "does a construct open here" is "does any recogniser in this bucket not
  DECLINE" — and the duplicate is a copy of the exact scan K4 got wrong three
  times running.

### Landmines recorded before they are stepped on

- **The exact row count moves.** `registry_check.c` asserts 100 rows exactly,
  and collapsing ten digit rows to one changes it. R8/C4-10 measured that all
  three exact-count tripwires PRINT THEIR OWN REMEDY, and following that
  verbatim is how a real construct with a WRONG MODULE passes everything.
  Re-derive the number by measurement; do not apply the printed fix.
- **A row parse.c answers first would carry a DEAD recogniser** — `(?:` — that
  nothing ever calls. It needs an assertion, and it is the same claim SR-5
  exists to instrument.
- **The class-bracket doorway is on the base-tier path**, once per non-negated
  `[` (measured R6). Three recogniser calls against one lookup plus an inline
  scan is probably a wash, but SR-5 has not run, so MEASURE IT OR SAY NOTHING.

### Considered and rejected

- **Byte-SET rows.** The 12 option-setting rows exist only because a bucket key
  is one byte; a byte set collapses them to one row. Rejected: it discards
  twelve documented `syntax` probes and `note`s and narrows the 255-byte sweep,
  which is the silent-narrowing failure mode wake §7 names. Twelve rows sharing
  one recogniser keeps both.
- **Making the registry TOTAL over base syntax.** Tempting under recognisers —
  one table for every construct, and `\x{...}` and the possessive `+` stop being
  acknowledged exceptions living in parse.c. Rejected here: it touches the hot
  compile path and APPROACH assigns parse.c the base grammar. Recorded as a
  direction, not taken.

**Revisit when:** a construct needs a recogniser that cannot be pure — the first
real candidate would be one whose recognition genuinely requires allocation, and
`\p{...}`'s fixed buffer is the test of whether that case exists; or the
ambiguity rule proves too strict, the likeliest place being a MALFORMED body
that two modules both plausibly claim (`(?P` with a bad tail is the one to
watch), where libpcre2's error number is the arbiter and the recognisers get
tightened rather than the rule relaxed; or the base-tier path measurement (SR-5)
shows the all-recognisers-run cost is not a wash at the class doorway.

## D30 — 2026-08-11 — MOD-0's design, RESOLVED after R10: declared rank, an answer that is not an enum, and a bound compile mode

**Decided** 2026-08-11 (Frank), after the R10 panel refuted D29 in part.
**Supersedes** the sections of D29 marked WITHDRAWN; D29 stands as the record of
what was tried and why it failed, and its surviving spine is not restated here.
**Status:** adopted. MOD-0 builds it. Read D29's `[R10]` marks and
`docs/dev/reviews/2026-08-11-r10-mod0-design.md` first — this decision is only the
resolution of the seven questions R10 left open.

### 1. Resolution is by DECLARED RANK, and it is data

A row declares an integer `rank`. Every recogniser in the bucket runs; the
**highest-ranked ANSWERING row wins**; **two answering rows at EQUAL rank is the
registry defect**. Rank lives in the row, not in the function.

**What this fixes, and it is R10's central objection.** C1-1 showed that under
"exactly one may answer" the only way to keep the guard silent is to hand-encode
longest-tail-wins inside each recogniser — *"D29 retires the rule and keeps the
obligation"*. Under rank, **no recogniser needs to know its siblings**. The
bare fallback row honestly answering "always" at rank 0 is CORRECT rather than
naive, which dissolves C1-3 and C3-10 entirely, and precedence returns to being
DATA, which is the side of D24's line it belongs on.

**MEASURED before adopting, not argued** (scratchpad, against
`build/libpcrec.a`). Ranks were hand-assigned as 0/25/40/70 — deliberately NOT
`strlen(tail)`, so the mechanism cannot be tail length renamed — and rank-wins
was compared against today's engine over a generated depth-0..3 suffix space
across every multi-row bucket:

    multi-row-bucket probes:                   176544
    rank-wins AGREES with longest-tail-wins:   176544
    DISAGREEMENTS: 0    equal-rank collisions: 0    zero answers: 0

Both directions of sabotage were then run, because an unsabotaged green check is
worth nothing here:

    invert {U+ vs { .......... 1 disagreement / 176544
    fallback outranks all .... 21437 disagreements

**AND THE CAVEAT IS LOAD-BEARING.** Inverting the one genuinely prefix-related
pair is observable on **exactly one input in 176,544**. That is the same n=1
fragility `check_tail_precedence` documents in its own liveness clause. **The
liveness assertion is CARRIED OVER, not retired with the check it belonged to:**
if no probe in the space distinguishes a ranked pair, the rule is untested and
the check must say so rather than print a PASS.

> ## ⚠ SUPERSEDED IN PART BY **D32** (2026-08-11). §6 is DROPPED entirely;
> ## §1's rank survives as a LOCAL TIEBREAK; §2's check wording is FALSE.
> ## The refutations below are kept because they are the reasons.
>
> ## ⚠ PARTLY REFUTED BY THE R11 PANEL, 2026-08-11 — see
> ## `docs/dev/reviews/2026-08-11-r11-parse1-mod01.md`. §2's central sentence is
> ## FALSE and §1-2's checks are weaker than claimed. NOT YET RE-RESOLVED.
>
> Three measured refutations, all found before MOD-0.1 was built:
>
> 1. **§2's "pcrec must promise a module wherever libpcre2 DISPATCHES" is
>    false** — 93 counterexamples in 1,672 generated probes, and ALL 93 are
>    pcrec behaving CORRECTLY (REFUSE cases, base-tier constructs pcrec
>    implements, D25's `(*MARK)` answer). "Dispatched" does not imply a module
>    is owed; that needs the other two of §3's three facts. **§3 gets this right
>    and §2 ignores it two sections apart** — the same failure §3 diagnoses in
>    D29.
> 2. **Rank is almost entirely unchecked.** 20 of 22 rows accept ANY value up to
>    250 without any proposed check failing; the one prefix-related pair is a
>    single THRESHOLD, not a checked ordering (68 interior values pass). And the
>    per-row `syntax` check and the rank sweep fire on IDENTICAL boundaries in
>    all 5,632 probes — §2 requires both and one adds nothing.
> 3. **§1's "two answering rows at equal rank is the defect" HOLDS** (0
>    collisions over 3,507 probes on the correct table) — but module-swap and
>    row-deletion are invisible to both new checks, and `check_tail_precedence`'s
>    liveness obligation has no committed successor, so it cannot be retired.
>
> Also: the returning-doorway defect this decision never priced is FOUR call
> sites across three doorways, and `pcrec_ext_escape`'s pair is UNDEFINED
> BEHAVIOUR — making it return makes `build/pcrec` SIGSEGV on `[a\qb]`.

### 2. The per-row `syntax` check is the primary instrument (R10/C4-6)

*A row's own `syntax`, fed to its bucket, must be won by THAT row and by no
other.* Measured: 22 rows, and it is **TOTAL, terminating, needs no generated
space and no oracle** — the properties C4-5 noted the static `(sel,tail)` check
had and that a generated sweep loses. Against the same two sabotages it scored
1 and 18 failures, catching the mis-rank the 176k sweep caught by a single
probe.

It is the successor to `registry_check.c:170-176` and it delivers ATTRIBUTION
(C4-1's hole) and CANONICAL-FORM REACHABILITY in one assertion.

**What neither check covers, stated so it is not mistaken for covered.** C1-2's
reachability gap survives both: the per-row check proves a row wins its own
CANONICAL form, not that its recogniser is wide enough for a malformed body.
`-\d+)` declining on `(a)(?-1` (error 114) is still zero answers and still a
tier-2 regression. Closing it needs a PC-3-style differential with an external
oracle: **pcrec must promise a module wherever libpcre2 DISPATCHES.** That
differential is part of MOD-0.1, not an optional extra, and `-\d+)`'s collapse
does not land until it passes.

### 3. The doorway's answer is NOT an enum

R10/C2-8: the `(*` doorway already ships FOUR answers, adopted deliberately in
D25 and pinned in three independent places. `(*MARK)` is the forcing case —
PCRE2 recognises the name, so under D29's CLAIM row pcrec owed "requires module
'verbs'", and it deliberately does not. **One enum cannot carry "CLAIM the
construct but name NO module."**

So the answer is three independent facts, not one value:

    dispatched?   did PCRE2 recognise a construct here   (D28's axis, restored
                                                          as PRIMARY, not a
                                                          sub-distinction)
    compiles?     does PCRE2 accept the pattern
    message?      whose text: none / the row's / the name's own / the doorway's

The old three answers are just cells: CLAIM = (yes, *, row's), REFUSE = (no, no,
doorway's), DECLINE = (no, yes, none), `(*MARK)` = (yes, no, the name's own),
and C2-6's `[^]` = (no, no, but an option makes it valid) has a cell instead of
being an anomaly. The cost is that a doorway reads three fields instead of
switching on one: more code, less lore.

**Why D29 got this wrong is the methodological point worth keeping.** It derived
three answers from ONE doorway (`pcrec_ext_class_bracket`) — a sample of size
one — while citing D27 three sections later and applying it to the recogniser
SIGNATURE but not to the VERDICT. **The same document stated D27's rule and
broke it, two pages apart.** Apply D27 to every enumeration, not only to
signatures.

### 4. The compile MODE is bound, and it is PCREC's decision

R10/C2-1: REFUSE's "no module can ever make it valid" is measurably false —
`\U` and `\u` compile under `PCRE2_ALT_BSUX`, `\N{name}` under
`PCRE2_EXTRA_BAD_ESCAPE_IS_LITERAL`, and **1,896 of 8,960 generated
`\`-doorway patterns move from error to COMPILES under that one option.** The
`\` doorway holds ~60 of 100 rows, so this is most of a doorway.

pcrec therefore **writes down the mode it compiles for** — an explicit list of
the option semantics pcrec implements — and quantifies its verdicts over that.
`\U` is REFUSE **because pcrec will not offer `ALT_BSUX`**, which is a decision
pcrec can defend, rather than a false claim about PCRE2. This is cheap because
the option-dependence is a small nameable set (measured: `UTF`, `UCP`,
`CASELESS`, `MULTILINE`, `DOTALL`, `UNGREEDY`, `AUTO_CALLOUT` and every
`EXTRA_ASCII_*` flip NO construct verdict at all).

> **CORRECTION, 2026-08-11 (R13/C5-F14, verified independently by the author).**
> **`PCRE2_UTF` DOES flip a construct verdict**, so the parenthesis above is
> wrong about the first option it lists. Measured against libpcre2 10.46, with
> the UTF bit established behaviourally (bit 19, `0x00080000`, the bit that
> makes `\xff` raise "UTF-8 error: illegal byte"):
>
>     \N{U+0041}     opt=0  err 193    opt=UTF  COMPILES
>     [\N{U+0041}]   opt=0  err 193    opt=UTF  COMPILES
>
> And it is **K10's own construct** — the row this project has used as its
> worked example in D32, D33 and the extension design. The registry's own `note`
> on that row already says *"PCRE2 error 193 outside UTF mode, which is
> recognition, not rejection"*, so the table knew what this measurement denied.
> Two homes for one fact, one of them wrong — the shape the single table exists
> to prevent.
>
> **The methodological point is worth more than the correction.** R13's C2
> independently measured `PCRE2_UTF` as changing **0 of 120,099** verdicts and
> was RIGHT — its probe space was strings of length 1..3, which cannot contain
> a ten-character construct. Two correct sweeps, opposite conclusions, and the
> difference is entirely which family the generator could express. *Counting a
> population by a generator that cannot produce it counts the generator.*
>
> The rest of the list (`UCP`, `CASELESS`, `MULTILINE`, `DOTALL`, `UNGREEDY`,
> `AUTO_CALLOUT`, `EXTRA_ASCII_*`) is not disturbed by this, but it was
> established by the same method and should be re-swept over a space that can
> express multi-character constructs before it is relied on again.

**The quantifier ranges over five things, and D29 named none of them:**
construct, POSITION (`(*CR)` compiles and `a(*CR)` is error 160 — `verbs` will
make it valid, just not there), context flags, the bound MODE, and the PCRE2
VERSION. A row author deciding "is my row REFUSE" reads this list.

This also gives D26's upgrade rule something to bite on: a future PCRE2 adding
an option does not retroactively make pcrec's diagnostics lies, because they
were never quantified over every possible PCRE2 mode.

### 5. `p_alt` is fixed FIRST, as its own step

R10/C3-6 measured two defects that make `p_alt` unusable as a module callback:
the group node is ERASED (`(a|b)|c` and `a|b|c` generate byte-identical C), so a
`conditionals` port cannot recover the branch count PCRE2 needs for error 127;
and `cx->depth--` sits at `parse.c:266`, after the doorway call at `:259`, on a
path a module never reaches.

That work is **split out ahead of MOD-0** rather than absorbed into it. It is
base-grammar work on the hot path with its own regression risk, it is
independently testable (the AST-identity property is exactly what
`tests/codegen` pins), MOD-0 already carries four modules, and the callback
should exist BEFORE the first semantic port needs it rather than being
discovered mid-module.

### 6. The digit buckets are OUT OF REACH of a pure recogniser, and this is a stated exception

R10/C3-1, and `src/parse/registry.c:62-72` said so the day before D29 was
written. `\12` is octal or a backreference by running capture count, under
SCOPED `(?n)`, ignoring parens inside classes and inside `\Q...\E`; `\1..\9`
uses a whole-pattern count instead. That decides the MODULE, which is tier 2 and
EXACT.

Widening the signature to carry parse progress is REJECTED: purity is what makes
a recogniser usable as a predicate (`pcrec_ext_class_pair_opens` is the existing
customer), and that is the more valuable property.

So: **the digit buckets' recognisers answer SHAPE only, and their module
attribution is explicitly deferred to the SEMANTIC port**, which holds `Ctx` and
therefore holds the count. This is the one place D29's "the ROW names the
module" rule genuinely fails, and it is recorded as an exception with its reason
rather than left as a gap for MOD-0.4 to rediscover.

### 7. `classes` is built BEFORE `modifiers`

R10/C2-11: at options = 0, `[a- ]` is error 108 while `(?xx)[a- ]` COMPILES,
because `xx` deletes the space — at the class range endpoint `3fca0d8`
(SPEC-FA) fixed one commit before the panel. **pcrec is safe today only because
`(?x)` is rejected outright as unimplemented: the guard IS the
unimplemented-ness**, and building `modifiers` removes it.

The original order built `modifiers` first as the cheap module that would shape
the interface. The interface is being redesigned anyway, so that reason is
spent. The module that OWNS the class doorway is built before the module that
can change its lexing.

### 8. K10 ships known, scheduled with `unicode-props`

`[\N{U+41}]` is answered "not valid inside a character class" where libpcre2
recognises it (error 193, every class position). The fix is removing one flag;
the TEST is the work, because the in-class sweep's template supplies one byte of
tail and `registry_check.c:875-876` exempts `RF_CLASS_INVALID` rows from that
sweep anyway. Fixing the flag alone would leave the same four blind nets for the
next reader.

Accepted cost, Frank's call: `tests/reject/` stops carrying zero known-wrong
pins, which it had reached for the first time at R9. Recorded in
docs/dev/known_issues.md as K10 and scheduled with MOD-0.6.

**Revisit when:** a bucket needs two rows to win at once (rank makes that a
defect by construction, so the first real instance is a genuine falsification);
or the reachability differential in §2 turns out not to cover the malformed-body
class, which is the one gap this decision leaves open by design; or pcrec grows
a compile-option surface, at which point §4's bound mode becomes a set rather
than a point and every REFUSE is requantified.

## D31 — 2026-08-11 — PARSE-1: `p_alt` REPORTS what it already computed; the group node stays erased

**Decided** 2026-08-11, after a design panel (four lenses) against a written
candidate design. **Implements** D30 §5. **Partly corrects** R10/C3-6, which is
the point of the entry.

### The diagnosis in R10/C3-6 and D30 §5 was partly wrong

R10: *"a `conditionals` port calling `p_alt` back cannot recover the top-level
branch count."* True only of recovering it FROM THE AST AFTER THE FACT. **`p_alt`
always computed the number and threw it away** — `p_atom` consumes a whole group
as ONE atom, so the erasure at the group case sits strictly BELOW `p_alt`'s
top-level loop and cannot perturb its count. `(?(1)(a|b)|c)` counts 2;
`(?(1)a|b|c)` counts 3.

**The group node being erased is real, and it is not what blocks error 127.**
Building an `A_GROUP` wrapper on that reasoning would have been building a node
to fix a problem it was mis-diagnosed into. The erasure STAYS.

### The class this had to cover, measured rather than assumed

32 construct families that take a nested pattern body x 29 generated bodies =
928 probes, libpcre2 10.46, options = 0. Exactly two families' verdicts depend
on the body's top-level structure, and they are the same fact at two thresholds:
conditionals (all 13 condition forms) error 127 above TWO branches, and
`(?(DEFINE)` error 154 above ONE. Empty branches count; `|` position never
matters; verified to 50 branches. Branch reset `(?|...)` has no limit at all.

A panel critic then found the sweep had omitted `modifiers` — **this project's
own next-in-line consumer of the interface being designed** — and closed it
(36 probes, no dependency), plus two missing verb spellings (27 probes, held).
Benign outcome, real method gap: D27's alphabet lesson applies to a set the
author generated as much as to one they listed.

### What is built

1. **`p_alt` reports `AltInfo {nbr, last_bar}`.** A STRUCT, not an `int`, and
   the panel is why: `ctx_fail(cx, pos, ...)` takes a POSITION as a REQUIRED
   argument, so a module cannot RAISE "more than two branches" from a count
   alone. D26 puts pcrec's own offsets against pcrec's own convention in TIER 2
   — only chasing PCRE2's specific number is tier 3 — and `Ast` has no position
   field, so leaving the AST alone forecloses recovering one later. One `size_t`
   at the site that already touches `cx->pos` costs what the count costs.
2. **The group case is split** into `p_group` (entry/exit bookkeeping) and
   `p_group_body` (everything between the parens, owning neither end), so a
   module handler that returns cannot skip the exit. The longjmp bypass is
   correct STRUCTURALLY: compile.c holds the only `setjmp`, its failure branch
   cleans up and returns, and `Ctx` is stack-local and zeroed per call.
3. **`caseless` moved into `Ctx`**, seeded once from the const caller-owned
   `opt`, and saved/restored around every group body. Measured 17/17 against
   libpcre2: `(?i)` inside a group holds to the end of THAT group, **leaks
   across its sibling alternation branches** (`(a(?i)b|c)d` matches `Cd`), and
   restores at the immediately-enclosing `)`. So the restore belongs at the
   group boundary in the BASE GRAMMAR — the parser must not need to know a
   module fired. This defect was not in R10's list; it was found by asking what
   `modifiers` needs, which is D27's method applied to a design.

### What is NOT built, recorded so it is not rediscovered

**A doorway that returns a node still has its node silently DISCARDED** —
control falls through into the body parse and nothing distinguishes "handled"
from "carry on". PARSE-1 fixes the depth SYMPTOM; the control shape is MOD-0.1's.
`pcrec_ext_class_bracket` is the shipped precedent for declining (`ext.c:383,471,474`,
and it alone of the four is not `noreturn`), so MOD-0.1's contract derives from
that or justifies differing.

### The checks, and the one that had to be thrown away

`tests/parse/`. The count is compared against an INDEPENDENT reference counter
(a flat byte scan, not a transcription of `p_alt`), which **libpcre2 arbitrates**
through its 127/154 thresholds — for two constructs pcrec does not implement,
which is exactly PC-3's shape of checking before the customer exists. 16,384
bodies, 32,768 arbitrations, zero disagreements. Three sabotages of `p_alt`
itself were verified caught (12,288 failures each) before the commit.

**The check the design ORIGINALLY proposed was refuted and demoted.** Asserting
`(a|b)|c` == `a|b|c` in emitted C is passed by a build containing NONE of
PARSE-1 — the property held before the feature existed, and candidate B's whole
design is that the AST does not change. It is kept as a FORWARD-pointing
regression net (a later naive `A_GROUP` trips it) and may never be cited as
evidence PARSE-1 is present or correct.

**Two properties are SKIP-shaped, not `check_tail_precedence`-shaped**, and the
panel corrected the citation before it was built: `check_tail_precedence` calls
`bad()` (exit 1) when its subject vanishes because the property WAS live and
going dead is a regression. Depth balance and caseless scoping were NEVER live —
they need code that does not exist — so wiring them to `bad()` would have left
`make test` permanently RED from PARSE-1 until MOD-0.2. `pcre2_check.c`'s
loud-SKIP-exit-0 is the right precedent, and both print on every run.

### Costs measured, including a claim of the author's that was false

Candidate A (`A_GROUP` wrapper) was rejected on measurement. It does NOT cost
throughput: the D9 trie is output-preserving, so `(alpha|beta|...)` emits
byte-identical C with and without it, and the author's first inference that bench
case (d) would regress was simply wrong. It costs pcrec's OWN COMPILE TIME —
15x on a 300-branch shared-prefix alternation — and only where a group wraps a
PROPER SUB-RUN of an outer alternation, since a whole-alternation wrap sits above
the spine and a pass-through case recurses. A panel critic then showed `make
bench` DOES time pcrec's own compile in two of three sections, so the author's
reason for saying bench could not catch this was also wrong; bench simply
contains no pattern of the regressing shape, which is a gap closeable by adding
one.

**Revisit when:** a construct needs a nested body's structure BEYOND its
top-level branch count (the 928 probes say none does today); or a module wants
a per-branch position rather than the last separator, which `AltInfo` can carry
without changing shape; or MOD-0.1 settles the returning-doorway contract, at
which point the two SKIP-shaped properties become observable and must be
promoted from SKIP to real assertions.

### D31 ADDENDUM — 2026-08-11, the R11 panel's late material, arriving AFTER the commit

**Process first, because it is the finding about the process.** `0ebbdc7` was
committed with C2's findings file at 53 lines. It finished at **680**. Three of
four critics in this panel delivered their bulk after being read, and one
delivered after the COMMIT — which is R8's recorded failure ("do not close a
checkpoint until the reports are in hand") reproduced despite R10 adding the
re-poll rule and despite that rule being applied twice successfully in the same
session. The re-poll must extend PAST the commit, or the rule only moves the
cliff. Everything below is a follow-up commit, not an amendment.

**1. `p_alt` had NO LINKAGE, and that was PARSE-1's stated purpose (C2-8).**
`p_alt`/`p_alt_info` are `static` to parse.c, so `ext.c` cannot call either, and
`pcrec_parse_info` is the WRONG entry point for a nested body — it requires
end-of-pattern and ctx_fails on `)`. A module handed it fails on every body.
Fixed: `pcrec_parse_body(Ctx *, AltInfo *)`, which parses a body and stops AT
its terminator without consuming it. The step titled "make `p_alt` a usable
module callback" had fixed the count, the depth and the parse state, and left
the callback uncallable.

**2. The contract guidance shipped in `0ebbdc7` was WRONG (C2-5, C2-10).** It
said MOD-0.1 should derive `pcrec_ext_group`'s contract from
`pcrec_ext_class_bracket`'s "or justify differing". The justification exists and
the answer is DIFFER: the two doorways' non-fail outcomes are **disjoint**.
class_bracket's three `return;` sites never write `cx->pos`, so its only
normal-return outcome is DECLINE with the cursor unchanged. The `(?` doorway can
never decline at all — `registry.c:505`'s catch-all is `REJECTED` — so its only
future normal-return outcome is CLAIM, cursor past its own `)`. One signature
over both would make "returns normally" mean opposite things by doorway, which
is D30 §3's "the answer is not an enum" one level up. Corrected in parse.c.

**3. The silent-discard defect is REPRODUCED, and it is an exit-0 miscompile.**
Give `pcrec_ext_group` one selector byte that returns a node instead of failing,
and `(?%x)b)` compiles to byte-identical C to the bare pattern `b` — the
module's node AND the pattern's own unmatched trailing `)` both vanish with no
diagnostic. Still MOD-0.1's to fix; now recorded with its repro rather than as a
hypothetical.

**4. "These two checks cannot fail today" was FALSE (C2-9).** A fixture doorway
gated on a selector byte no registry row uses makes depth balance observable NOW
with no module. So the SKIP-vs-`check_tail_precedence` question was the wrong
question for these two: they are UNOBSERVED, not unobservable. The runner's text
is corrected, and MOD-0.1 should ship real checks rather than either precedent.

**5. The depth cap and balance are now asserted, and the ordering is the
lesson.** Cap: 250 accepted / 251 rejected, both sides, for `(...)` and
`(?:...)` — C2 measured the same boundary over 780 generated probes. Balance:
sequential groups before a deep nest, and long sibling runs. **The cap probes
alone were measured BLIND to a double-decrement** — a purely nested pattern only
tests the cap on the way IN, and a leaked decrement fails OPEN. That blindness
was found by sabotage, not by foresight; the balance probes exist because of it.
All four sabotages (double-decrement, no-decrement, no-increment, off-by-one
cap) verified caught.

**Also recorded, not acted on:** C3 measured that `(?^)` resets past a
compile-time `PCRE2_CASELESS` — it is reset-to-hardwired-constant, not
restore-to-saved-value and not restore-to-`opt` — which is a landmine for
`modifiers`, not for PARSE-1. And 3 of 8 scoped options fit the "bool at a fixed
site" shape; `(?x)`/`(?xx)` need a pervasive lexer change and `(?n)`/`(?J)` need
capture/name infrastructure that does not exist, so `Ctx`'s scoped-state slot
should be expected to grow a struct or bitmask rather than more bools.

## D32 — 2026-08-11 — MOD-0's interface, RESOLVED: a row names a PARSER FUNCTION; rank is a LOCAL tiebreak; purity is PER-DOORWAY

**Decided** 2026-08-11 (Frank), after three panels — R10 (refuted D29), R11
(refuted parts of D30), R12 (a comparative panel on the alternative). **Amends
D30**, whose spine survives; **drops D30 §6 entirely**; **supersedes** D29's
two-port split. Read D30's inline R11 warning block, R11 and R12 first — this
entry is the resolution, not the argument.

> **AMENDED IN PART BY D33 (2026-08-11). Read D33 before building from this
> entry.** D32's spine stands — a row names a parser function, rank is a local
> tiebreak, purity is per-doorway — but three things change. A row names **two**
> functions, one per POSITION, not one. §6's "the terminal outcome is exactly
> what `ext.c` does today" is **false as written**: `ext.c` raises by `ctx_fail`,
> which longjmps, and D33 requires the claim to be RETURNED so a caller can see
> it before the diagnostic fires. And §5's claim that the class doorway needs a
> speculative pure predicate is **withdrawn** — `pcrec_ext_class_pair_opens` is
> deleted, because it was necessary only while the construct's error could
> escape past its caller.

### 1. A row names ONE PARSER FUNCTION, which is a continuation of the parser

Not D29's pure recogniser plus a separate semantic port. **One function per row**,
taking `Ctx *`, which decides whether the text is its construct and — once its
module is implemented — parses it, recursing through `pcrec_parse_body` for a
nested body.

**Why the two-port split is dropped.** It was justified by a type-level boundary
between deciding and building. That boundary bought less than it cost:

- its hand-off contract was **already wrong** before anything was built —
  `head_len` assumes every recogniser's `at` sits after the selector byte, and
  `RF_OPTION_RUN` rows start AT it (R11/M1);
- "the semantic port begins exactly where the head ended, ASSERTED" **named no
  mechanism**: `src/` contains zero `assert()` calls;
- `span_at`/`span_len` had **no consumer at all**, present or named-future —
  D24/SR-2's own recorded hazard, *"lost more to unexercised structure than to
  missing structure"*;
- and it forced D30 §6's exception (below), which the one-function model deletes.

### 2. Functions are POSITIVE and LOCAL — and this is the crux

Each function recognises **its own proper form and knows nothing about its
siblings**:

    \N{U+…}   "does the text start with `{U+`?"
    \N{name}  "does it start with `{`?"
    \N        "am I `\N`?"   — trivially yes

**The elimination is done by RANK, not by each function re-deriving it.** The
bare row answering "always" is **CORRECT**, exactly as D30 §1 said, and the
author's counter-proposal — write disjoint forms so `\N` reads *"N not followed
by `{`"* — is WORSE and was rejected: it puts negative knowledge of every
sibling into every function, so adding a `\N[` form tomorrow means editing a
function that never mentioned `[`. That is precisely what rank exists to
prevent.

**Multiple functions answering is NORMAL, not a defect.** D29's "exactly one may
answer" stays retired (R10/C1-1). **Two ANSWERING rows at EQUAL rank is the
defect**, reported as an internal error — measured not to fire on the correct
table: 0 collisions over 3,507 generated probes across all four buckets.

### 3. Rank is a LOCAL TIEBREAK, not a global order

Rank exists **only where rows clash** — measured: four buckets, 22 rows. The
other 78 rows are alone in their bucket and carry no meaningful rank.

**This dissolves R11/M3's finding rather than repairing it.** M3 measured "20 of
22 rows have completely unconstrained rank values" and the author read it as a
hole. It is not: rank only means something between clashing rows, so the 20 are
rows whose value genuinely does not matter, and nothing should pretend to
constrain it. What IS constrained is what needs to be, and the per-row `syntax`
check does it for free — feed `\N{U+0041}` to its bucket and if bare `\N`
outranked `\N{U+`, bare wins and the check fails.

### 4. RANK, not ORDER — and the difference is measured

Declaration order was proposed as the rule (it is stated exactly, so nothing
stands in for anything). **It is refuted, on the shipped table, with no edit
required** (R12/P2):

- `registry.c:242`'s tail-less `\N` is declared FIRST, so first-match hands it
  `\N{U+0041}` — **16 of 17 boundary probes wrong**;
- pin the fallback last and `"{"` (`:254`) still precedes `"{U+"` (`:257`) —
  **7 of 17**, including the canonical example.

And the irony is exact: `src/parse/CLAUDE.md:166` records those rows are written
SHORTEST-first *deliberately*, so `check_tail_precedence` would have a real
prefix pair to observe. **The hardening that made the old check meaningful is
what breaks the new rule.**

**The decisive property is blast radius.** Rank travels with the row; order is a
property of the file:

    adjacent swaps (the realistic minimal edit)    4 of    96 load-bearing
    arbitrary swaps (any two of 100 rows)        520 of 2,308 (22.5%)

The 520 is real, not a harness artefact: swapping an UNRELATED row with one
inside a bucket's span moves that bucket member out of relative order and drags
the unrelated row in — corrupting the bucket **as a side effect of where the
swap LANDS**. Rank's hazard is confined to the row whose value is wrong; order's
can implicate rows never touched.

### 5. PURITY IS PER-DOORWAY, and D30 §6's digit exception is DROPPED

D30 §6 declared the digit buckets out of reach: `\12` is octal or a
backreference by a running capture count, so *"their module attribution is
explicitly deferred to the SEMANTIC port"* — a wart on a property D26 makes
TIER 2 and EXACT. It shows today: pcrec answers `\12` with a hedged
*"\1 (backreference/octal) requires module 'backrefs'"*, one module named for
two constructs.

**A parser-continuation function has the running count, so it just decides.**
The exception disappears rather than being documented.

**The trade D30 made was bad, and the reason is structural: purity was made
GLOBAL when it is needed at exactly ONE doorway.** The class doorway needs a
pure decide phase for `pcrec_ext_class_pair_opens`, the parser's only
speculative customer. The escape doorway needs the capture count. **Different
doorways — they never conflict.** D30 paid for global purity with an exception
at a doorway that never needed it.

Deciding is pure everywhere it must be, measured rather than assumed: an
instrumented arena over the REAL `pcrec_compile`, forcing an unbounded declining
delimiter scan, allocated **18 calls / 318 bytes identically at N = 1,000 /
100,000 / 2,000,000** — zero growth with scan length (R12/P1).

**Two counters are owed, not one** (R11/C3-2, re-measured here): `\ddd` uses the
count SO FAR — which the function has. `\1..\9` uses the WHOLE-PATTERN count, a
forward reference: `\8` followed by eight groups COMPILES, seven does not. No
already-built state reaches that; it needs a pre-scan. `[MOD-STATE]` owns it,
unchanged. `p_group_body` already carries the hook comment at the one place a
capturing `(` is known.

### 6. The terminal outcome is the ROW'S EXISTING VOCABULARY, not a uniform enum

A three-outcome protocol (NOT_MINE / PARSED / UNIMPLEMENTED→render the module)
was proposed and is REJECTED (R12/P3). It holds at one doorway of four:

- **it would resurrect a bug FIX-2 removed.** The class `:` row has FOUR live
  terminal shapes — `[[:alpha:]]` (module), `[:alpha:]` (`open_msg`, no module),
  `[[:foo:]]` (bad name), `[x[:<:]]` (wrong position). Rendering "requires module
  'classes'" mechanically is the exact over-promise FIX-2 removed, for **three of
  its four shapes**;
- module-shaped outcomes are a **minority even at the escape doorway** — ~18 of
  41 rows;
- `NOT_MINE` is **structurally unreachable at VERB** (one row, one unconditional
  call site, nothing to hand back to), and `(*)` fits none of the three.

So the outcomes are **NOT_MINE / PARSED / TERMINATED**, where TERMINATED's
message is selected by the row's existing `RD_MODULE` / `RD_FIXED` / `open_msg`
vocabulary and D25's four `(*` answers — **i.e. exactly what `ext.c` does
today**. This is what keeps D32 a change to how a row is SELECTED and not to
what happens after.

### 7. `sel` survives, DEMOTED from key to checkable pre-test

`sel` becomes a cheap filter — "don't call me unless the byte matches" — and the
function is the truth. Which makes `sel` **redundant, and redundancy is
checkable in a way a key never was**: for every row with a non-null `sel`,
assert its function **returns exactly `NOT_MINE`** for every input whose first
byte differs.

That wording is deliberate. "Does not return PARSED" would pass vacuously for
all 100 rows today, since every row is a stub — R11/C4-1's failure shape
(a check whose pass condition holds before the feature exists) and it was caught
in review (R12/P4).

### 8. What is NOT adopted, recorded so it is not re-proposed

- **Trial mode** — a `Ctx` copy plus a flag tripping `arena_alloc`/`ctx_fail`.
  REFUTED by building it (R12/P1): the loop commits only after the function
  RETURNS, so any construct with a body must allocate inside the trial-covered
  call, aborting every CORRECT implementation. A real handler must therefore
  clear the flag — one line, on mutable state it owns — and the trip did not
  fire. It also buys **nothing** over design A for its own motivating customer,
  since `pcrec_ext_class_pair_opens` is safe to call speculatively only because
  it is already pure. And the arena leak is not benign: **~76-80 bytes per byte
  scanned, 76.4 MB at N = 1,000,000**, unreachable from the real `Ctx` so
  `arena_free` frees none of it.
- **One function per BUCKET** (the author's synthesis after P2 killed order). Not
  needed: §2's positive-functions-plus-rank removes the arbitration problem it
  was invented to solve, and it would have cost D24's "add a row and nowhere
  else" in four places.
- **Disjoint proper forms with no rank** (the author's, §2) — worse, see §2.
- **Declaration order as the rule** — §4.

### 9. Checks

1. **the per-row `syntax` check** — a row's own `syntax`, fed through the REAL
   dispatch, must be claimed by THAT row. TOTAL over 22 rows, terminating, no
   generated space, no oracle. **Primary**, and it constrains exactly the rank
   orderings that matter (§3).
2. **equal-rank collision detection** at dispatch — an internal error.
3. **`sel`-redundancy**, worded per §7.
4. **the reachability differential** — D30 §2's wording *"pcrec must promise a
   module wherever libpcre2 DISPATCHES"* is FALSE and is NOT adopted: 93
   counterexamples in 1,672 probes, all of them pcrec being correct, confirmed by
   three independent harnesses. The rule is a RESIDUE assertion, and its
   definition needs a FOURTH category beyond base-tier / `RS_REJECTED` / D25's
   answers, because **46 of the 93 (49%) come from neither a row nor D25** —
   there is no registry row at all for `\U`/`\u`/`\F`/`\L`/`\l`. Baseline to
   beat, measured: **2 of 4 buckets have any live external coverage, 0 of 4 have
   complete coverage of the malformed-body class, `\N` has none.**
   Classifier requirements: THREE-way, and it must name **every doorway's**
   no-construct code — including **103** at the escape doorway, which R11
   published a criterion without.
5. **the rank sweep is a MIGRATION SCAFFOLD, not a permanent check.** Its oracle
   is the engine it replaces, and MOD-0.2 deletes that engine. Build it, run it
   through the migration, and **delete it in the same commit that removes `tail`
   from the lookup engine.**

`check_tail_precedence` is NOT retired until its liveness obligation has a
committed successor — R11/M3 located the natural one, a "did any generated probe
have more than one matching row" counter, baseline nonzero per bucket
(111 / 333 / 333 / 2730).

### 10. Known to be unguarded by BOTH designs, stated rather than implied

Module swap between two rows, and row deletion. `tests/reject/`'s hand-written
manifest remains their only guard, unchanged by this decision. Do not let §9's
list imply otherwise.

**Revisit when:** two rows in one bucket genuinely need the same rank (the rule
makes it a defect by construction, so the first real instance is a falsification);
or a doorway other than the class bracket acquires a speculative customer, at
which point per-doorway purity needs restating; or `[MOD-STATE]` lands the
whole-pattern capture count, which is the only part of §5 this decision does not
resolve.

## D33 — 2026-08-11 — ONE table, TWO PORTS per row: a class port returning a set, an AST port returning a node; the claim is RETURNED, not raised

**AMENDED IN PART BY D34 + extension_design.md PART II (2026-08-11, same
day). Two numbered sections below are FALSIFIED — this entry's own
revisit-when fired.** §4's position-independent arbitration: R13 measured
`\12` selecting a different row by position (backreference at atom, octal in
class, same count); replaced by PER-PORT recognition, Part II §14. §6's
static shape-column endpoint rule: R13/R14 measured the DOORWAY deciding, not
the shape; replaced by evaluate-first with one deviating cell, Part II §16.
The rest of this entry stands. Read D34 before building from it.

**Decided** 2026-08-11 (Frank), in conversation, refining D32 rather than
replacing it. D32's spine is untouched: a row still names a parser function, rank
is still a local tiebreak, purity is still per-doorway. What changes is that a
row names **two** functions, one per POSITION, and that a doorway's terminal
answer is a value the caller receives rather than a `ctx_fail` that longjmps past
it. **Supersedes D32 §5's claim that the class doorway needs a speculative
predicate**, and deletes `pcrec_ext_class_pair_opens`.

### 1. The shape

One row per construct. Two function references on it:

    class port   parses the construct INSIDE `[...]`  -> a set (or a scalar)
    AST  port    parses it OUTSIDE a class            -> an Ast *

Two tables — one keyed for class context, one for atom context — was considered
and rejected. The two tables' OVERLAP is exactly the escape doorway's
class-shaped rows, and **that overlap is where K10 lives**: K10 is one construct
whose class-position facet (`RF_CLASS_INVALID`) contradicts its own
atom-position `note`. Split it across two independently-keyed tables and that
contradiction becomes two rows with nothing forcing them to agree — the same
failure one level up, and harder to check, because there is no longer a single
object to compare against itself. Related data stays together.

### 2. The AST port of a class-shaped construct is a GENERIC WRAPPER

Not one function per construct per position. `char_node` (`parse.c:76-82`)
already normalises a literal to a singleton `A_CLASS` node, `internal.h:42`
records that literals ARE singleton classes, and codegen emits membership tests
from `cls[32]`. So "the code to check whether the piece belongs" is not
something an AST-port function writes — it is what the backend already does with
a bitmap.

Therefore the AST port for every class-shaped row is ONE shared wrapper that
calls the class port and wraps the result in an `A_CLASS` node. And for the ten
character-type escapes (`\d \D \w \W \s \S \h \H \v \V`) the class port is
DATA — a bitmap plus a negate flag — read by one shared handler. Not two
functions per class; not even one function per class.

### 3. A NULL class port means exactly one thing, and `\b` is what makes that true

Measured 2026-08-11 against libpcre2 10.46:

    [\A] [\Z] [\K] [\R] [\X]   err 107  escape sequence is invalid in class
    [\N]                       err 171  \N is not supported in a class
    [\b]                       COMPILES — backspace 0x08

Today `ESC_CLASS_BASE` (one row, `\b`, `registry.c:261`) and
`ESC_CLASS_INVALID` (10 rows) BOTH amount to "the class doorway is not taken",
for opposite reasons: `\b` because the base grammar answers first
(`parse.c:152`), the other ten because PCRE2 forbids them permanently. A NULL
port cannot say both.

**Resolution: `\b`'s class port returns `EXT_SCALAR 0x08`.** Then a NULL class
port means exactly one thing — *no module, permanently invalid in a class* — and
this decision deletes `parse.c:152`'s special case, `RF_CLASS_BASE` and
`RF_CLASS_INVALID` together. **K10 becomes structurally unrepresentable**: there
is no flag left to contradict the behaviour, because the presence of the
function IS the answer and the dispatcher uses that same object.

> **HALF-FALSIFIED IN EXECUTION (MOD-0.3d, 2026-08-12 — R16 docs critic
> flagged the missing mark).** RF_CLASS_BASE retired exactly as written;
> RF_CLASS_INVALID did NOT, because this section's precondition — "a NULL
> class port means exactly one thing" — is measurably false before the
> port population is total: the lexical rows' class_expect is "err 106"
> for probe-shape reasons ([\Q] quotes the closing bracket) and
> unicode-props' rows carry honest NULLs that mean "awaiting MOD-0.6",
> not "permanently invalid". Retirement rescheduled to MOD-0.6; K10 is
> accordingly still OPEN and still representable until then. The measured
> record is the 2026-08-12 journal entry and e38ce62's commit message.

`\N`'s wording differing from the other nine (171 vs 107) is TIER 3 under D26
and is deliberately not modelled.

### 4. Arbitration is POSITION-INDEPENDENT; only the port consulted differs

Measured on the `\N` bucket, the only prefix-related tail pair in the table:

    [\N]        err 171   bare row wins, class port NULL      -> refuse
    [\N{name}]  err 137   {name} row wins, class port present -> same answer as outside
    [\N{U+41}]  err 193   {U+}   row wins, class port present -> same answer as outside

So it is NOT "filter to rows that have a class port, then rank". It is
**arbitrate exactly as today, then consult the winner's port**; a NULL port is a
REFUSAL, never a reason to select a different row. This matters because the
other reading silently re-ranks the bucket at class position and would make
`[\N]` answer `\N{name}`'s error.

Consequences: `check_tail_precedence` and D32 §2's equal-rank-is-a-defect rule
are unchanged, one `rank` column still suffices, and a new invariant becomes
checkable — **the same row must be selected at both positions.**

### 5. THE LOAD-BEARING CHANGE: a claim is RETURNED, not raised

D32 §6 said the terminal outcome is "exactly what `ext.c` does today", and what
`ext.c` does today is `ctx_fail`, which longjmps. **Everything in this entry
depends on that stopping.** A handler must return its claim — including a claim
that carries a diagnostic — so the caller sees the claim before the diagnostic
fires and can override it.

    typedef enum { EXT_NOT_MINE, EXT_SCALAR, EXT_MEMBERS, EXT_NODE } ExtWhat;

    typedef struct {
        ExtWhat what;
        int     scalar;   /* EXT_SCALAR:  a code point — the ONLY shape legal
                             as a range endpoint */
        Ast    *node;     /* EXT_MEMBERS: A_CLASS whose cls[] the caller ORs in
                             EXT_NODE:    a subtree the caller splices in */
        /* plus the pending diagnostic for a claim that terminates */
    } ExtResult;

**Blast radius, counted rather than estimated: 23 `ctx_fail` sites, all in
`ext.c`.** `parse.c`'s 20 and `compile.c`'s 4 are base grammar and are not
touched. A diagnostic must become representable instead of raised — `ctx_fail`
is printf-style varargs — so this needs either a formatted buffer on `Ctx` at
claim time or the row plus enough context to format later.

**This is the piece to attack.** If a diagnostic cannot cleanly outlive its
handler, `pcrec_ext_class_pair_opens` comes straight back and §6 collapses.

### 6. The range-endpoint rule falls out, and `pair_opens` is DELETED

D32 §5 justified a speculative pure predicate at the class doorway. That
justification was **wrong, and the reason it looked right is worth keeping**: at
an endpoint PCRE2's "invalid range" beats the construct's own diagnostic, so
parsing the construct first appeared to lose the right answer —

    [0-[:foo:]]  err 150 invalid range    vs  [[:foo:]]  err 130 unknown POSIX class name
    [0-[.ab.]]   err 150 invalid range    vs  [[.ab.]]   err 113 collating not supported
    [0-[=x=]]    err 150 invalid range    vs  [[=x=]]    err 113

— but only because the construct's error ESCAPES by longjmp. Once a claim is
returned (§5), the endpoint caller sees the claim first and overrides.

**The rule is two questions: did anything claim (run the port), and is the ROW'S
SHAPE set-valued (a static column).** Verified against every case measured
2026-08-11:

    [0-[:digit:]]              claims, set        -> 150   PCRE2 150
    [0-[:foo:]]                claims, set, bad name -> 150 PCRE2 150
    [0-[.ab.]] [0-[=x=]] [0-[:<:]]  claims, set   -> 150   PCRE2 150
    [0-[a]  [0-[:]  [0-[:digit]  [0-[.]  declines -> literal, compiles   PCRE2 COMPILES
    [0-\d]  [0-\p{L}]          claims, set        -> 150   PCRE2 150
    [0-\N{U+41}]               claims, SCALAR     -> its own 193         PCRE2 193
    [0-\q]                     no row, not claimed -> escape's own error PCRE2 103

The shape must be a STATIC column, not a parse outcome: `[:foo:]` is
set-shaped-but-invalid and still yields 150, while `\N{U+41}` is scalar-shaped
and its own mode error stands. The shipped code needs `pair_opens` precisely
because it has no way to ask the second question and hard-codes the answer for
one doorway.

**This also closes K12** (`[0-\d]` answered "requires module 'classes'" where
PCRE2 says invalid range): SPEC-FA implemented the endpoint rule for the BRACKET
shape only, and pcrec is correct today only because `\d` is refused before the
range code can look at it — the guard IS the unimplemented-ness, exactly as
`docs/dev/plan_completed.md [MOD-0]` warns for `(?xx)[a- ]`. Under a shape column, one rule covers
both shapes.

### 7. The class structure is 8-BIT NOW, and MOD-0.6 owns widening

`uint8_t cls[32]`, matching the `Ast` node today. `\p{...}` needs more than 256
bits and `\v` under UTF reaches U+2028/2029. Designing the wide form now is the
unexercised structure D24/SR-2 warns about ("lost more to unexercised structure
than to missing structure"); leaving it unsaid is how MOD-0.6 discovers it.
Stated here so it is a decision.

> **AMENDED 2026-08-12 (Frank, thirteenth session).** Widening DEFERS to the
> first milestone that PRODUCES a wide set (M5-era `\p` matching). MOD-0.6 as
> scoped in plan.md is recogniser-only — no producer lands, so a widened
> structure built there would itself be the unexercised structure this section
> warns about. Ownership split: MOD-0.6 owns the `\p`/`\P`/`\N{U+` REFUSAL
> surface; the first wide producer owns the structure.

### 8. What this deletes

    pcrec_ext_class_pair_opens          (ext.c:354)  — §6
    RF_CLASS_BASE, RF_CLASS_INVALID     — §3
    parse.c:152's `\b` special case     — §3
    the `in_class` parameter            — position selects the PORT
    registry_check.c:875's skip_flag    — went with RF_CLASS_INVALID; K10's
                                          fourth blind net
    two missing doorway epilogues       — one epilogue, so they cannot be missing
    esc_class_value's bare `int`        — becomes a tagged field, which is
                                          K11's UB shape

### 9. Migration obligations

1. **SPEC-FA's accept-controls must be shown passing through the new path** —
   `[0-[a]`, `[0-[:]`, `[0-[:digit]`, `[0-[.]`.
   `tests/reject/run_reject_tests.sh:1019` states that without them the fix
   could over-reject every `[` endpoint and nothing would notice.
2. **The in-class sweep must be extended past one byte of tail context.** Its
   template is `"[\\%c]"`, so it can probe `[\N]` and never `[\N{U+41}]` — K10's
   fourth net. Removing `RF_CLASS_INVALID` without this leaves the gap in a new
   place.
3. **Every `EXT_*` outcome needs a probe that is false today.** R11/C4-1's
   failure shape: a check whose pass condition already held before the feature
   existed. Ask of each: *was this already true yesterday?*

### 10. Still unresolved, carried from D32 §10

Module swap between two rows, and row deletion. `tests/reject/`'s hand-written
manifest remains their only guard. This decision does not improve it.

**Revisit when:** a diagnostic is found that cannot outlive its handler (§5 is
falsified and `pair_opens` returns); or a construct is found whose SELECTED ROW
differs by position (§4 is falsified); or MOD-0.6 needs the class structure
wider than 256 bits (§7, expected, not a falsification).

## D34 — 2026-08-11 — Frank's rulings on the extension design's open questions; PART II is the redesign of record

**Decided** 2026-08-11 (Frank, fourth session of the day), after reviewing
`docs/design/extension_design.md` and its R13 refutations. Frank agreed with the
recommendations presented for each §10 open question; this entry records the
rulings, and **Part II of the design document (§11-§17) is the single design
pass they called for** — written the same session, PROPOSED pending the R14
panel. Where a ruling's rationale is long it lives in Part II, not here.

The rulings, by §10 item:

1. **(items 1+13)** A row carries TWO ORTHOGONAL COLUMNS: `status` (fact about
   PCRE2 — RS_BASE / RS_MODULE / RS_REJECTED / RS_NOT_OFFERED(option)) and
   `disposition` (fact about pcrec's roadmap — RD_PLANNED / RD_NEVER).
   "Requires module 'X'" renders only for RD_PLANNED. This is the K14 fix and
   it retires §10.1 as posed (both of its options were category errors).
2. **(item 2)** The bound-mode LIST is deferred to its own document, after an
   option sweep whose generator can produce the constructs (the §7 framing
   broke: `\x` is base grammar whose meaning ALT_BSUX changes, so the bound
   mode is not expressible as row statuses or names).
3. **(item 4)** Feature mask stays 32-bit, with a loud check at the ceiling.
4. **(item 5)** Toggles are CLI-only (`--without=NAME`), test-facing, not
   public API.
5. **(item 6)** RECOGNISERS AND EXTENT SCANS ARE ALWAYS LIVE; only producers
   gate. The whole-pattern pre-scan becomes the lexer in count mode; `backrefs`
   can land alone. (Part II §12.)
6. **(item 7)** Recognition is PER-PORT; the two ports of one row may disagree
   about presence, and that is PCRE2's own behaviour (`\12` at 12 groups:
   backref at atom, octal in class). ONE rank per row until a measured
   counterexample. (Part II §14. This supersedes D33 §4's position-independent
   arbitration — D33's own revisit-when trigger, hit by R13.)
7. **(item 8)** The class-position literal fallback (`\g \k \8 \9`, measured
   as the complete set over all 62 `[\c]` probes) becomes EXPLICIT data-driven
   class ports producing the letter as a scalar. A NULL class port regains its
   single meaning: permanently invalid at class position. This is the K13 fix.
   (Part II §14.3.)
8. **(item 9)** `\Q`, `\E`, `(?#...)` are LEXICAL-MODE constructs owned by the
   tokenizer: rows with NO ports, gated at the token. The sixth outcome is
   REJECTED; the five outcomes stay five and are again total over their
   domain. Lexical locus and gating are different axes: these rows keep their
   names (`quoting`, `comments`) and their refusals until implemented — they
   are NOT base grammar. (Part II §13, and 24 measurements behind it.)
9. **(items 10/10a)** C1's `want`×`may` re-cut of the ASK contract is ADOPTED
   as the basis, pending R14: want ∈ {CLAIM, VERDICT, RESULT}, may =
   {ALLOCATE, RECURSE, DIAGNOSE}, cursor moves only under RESULT; the gate
   demotes want and preserves may. (Part II §15.)
10. **(item 11)** The endpoint rule is MEASURED, not derived: evaluate the
    item at class position, its own error wins, success + SET → error 150 —
    with exactly ONE deviating cell (bracket doorway, HIGH side: the syntactic
    pair-open after `-` short-circuits to 150 unevaluated). The static SHAPE
    column loses its only consumer and is dropped. (Part II §16, 33 cells.)
11. **(item 12)** §8's check list is rebuilt by an author DENIED the design
    document (D27's separation, now measured to work twice); Part II §17.3
    hands that author nine invariants as inputs, not checks.

**Why record rulings separately from the design:** the document is where the
reasoning lives and will keep being revised by panels; this log is where "Frank
decided X on date Y" has to survive that revision.

**Revisit when:** R14 refutes a Part II section (expected route: §16's rule on
a cell outside the 33 measured, or §12.2's extent set proving incomplete); or
a bucket is found where two rows clash at both positions with different
winners (reopens one-rank-per-row); or the bound-mode sweep contradicts
RS_NOT_OFFERED as a status.

**Postscript, same session:** R14 ran against Part II and the expected route
fired — §16's rule was refuted on cells outside the 33 (a second deviating
cell, `[:<:]`, printed in the design's own table; a five-step evaluation
order), §12.2's extent set was proven incomplete ("backrefs can land alone"
is withdrawn), and §14.2's digit rule fell to the bucket it had not probed
(`\81` is err 115, not octal). Corrections are inline in Part II marked R14;
`docs/dev/reviews/2026-08-11-r14-part2.md` is the panel record; §18 holds the
five decisions R14 left for Frank (migration order, whether `may` survives,
where `quantifiable`/`captures` live, K13-fix sequencing, the bound-mode
document's scope). The rulings above stand except where §18 reopens them.

## D35 — 2026-08-12 — probe OUTPUT reports are archived as stable-named, diffable evidence files (docs/measurements/), never as oracles

**Decision (Frank, thirteenth session).** The full output of a
`tests/probes/` measurement run is archived in `docs/measurements/<probe>.txt`
via `scripts/measure.sh <probe>`, with a header recording the run's date,
repo commit, libpcre2 package version, and gcc version. The filename is
STABLE per probe rather than dated, so a re-measurement lands as a `git
diff` against the previous report — "what changed" is one command, which is
the point (Frank: "useful to see changes specifically so we know quickly
what changed. record source information obviously like version").

**Why.** Probe sources were always committed for reproducibility, but raw
outputs were session-scratch: R18 NOTED that MOD-0.4's 602-comparison
byte-identity sweep survives only as prose in the review file, and a future
libpcre2 upgrade makes any past run unreproducible — the pre-bump evidence
would exist nowhere. An archived report closes that at the cost of one file
per probe.

**The boundary that keeps this from becoming the stale-record failure:** a
report is EVIDENCE for reviews and design notes, never an oracle — no check
may read these files (the live re-measured checks in tests/registry/ remain
the strong form). Regeneration is DELIBERATE (probe change, oracle version
bump per D26's addendum, or a review needing current evidence), and the
diff is committed with a note on what moved.

**REFINED same session (Frank): a report is a PURE FUNCTION of its
dependencies, so validity is checkable without re-running.** The header
stamps the probe source's git blob hash, the ABI shim's blob hash, and the
oracle package version; `scripts/measure.sh --stale` compares every
report's stamps against the current tree and installed oracle and answers
VALID or STALE with the reason. A report whose stamps match its
dependencies never needs regeneration — "regenerate deliberately" above
reduces to "regenerate exactly when --stale says so (and commit the diff
with a note on what moved)". Environment residue (gcc version) is stamped
but NOT a staleness input: a well-defined probe's output does not depend
on the compiler that built it, and if one ever does, that is a probe bug.

**Revisit-when:** a report's diff ever becomes load-bearing in a check, or
the directory grows enough that nobody reads diffs — either is the signal
the convention has drifted from evidence into oracle or noise.

## D36 — `(?C` callouts re-scoped: NEVER → PLANNED, M4-hosted, pcrec-native binding (2026-08-12)

**Decision (Frank, fourteenth session):** the callout family `(?C)` /
`(?Cn)` / `(?C"text")` moves from ROADMAP_NEVER (K14's out-of-scope ruling,
"revisit only with a concrete customer") to a PLANNED module `callouts`,
explicitly LOW priority — parked at [M4-CALLOUTS] in the queue, behind the
M4 VM engine that hosts it. The compliance survey's revisit trigger was the
roadmap owner wanting it; that happened.

**The design layering that made the flip acceptable** (from the same
discussion, recorded so the M4 designer inherits it): compatibility splits
three ways. The PATTERN layer (syntax, where callouts may appear, matching
semantics) is D26-exact and fully PCRE2-compatible. The CALLBACK CONTRACT
(block contents, return-code meaning: 0 continue / >0 fail path / <0
abort) mirrors pcre2_callout_block field for field. The REGISTRATION API is
pcrec-native by design, as pcrec's whole API already is: the generated C
declares `extern int rx_callout_n(...)` and the embedding program defines
it — compile-time binding, no indirect call for patterns without callouts,
and V-A's compat layer implements pcre2_set_callout as a trampoline ON TOP
of the extern (dynamic-over-static composes; the reverse pays indirection
everywhere). Callouts are ENGINE-FORCING like backrefs: the compiled DFA
erases pattern positions at construction, so callout patterns compile to
the VM engine only. Fire-point precision is documented engine-relative —
PCRE2 itself requires PCRE2_NO_START_OPTIMIZE for predictable callout
invocation, which is the precedent that fire counts are not the contract.

**Explicitly rejected:** accept-and-discard (semantically sound for the
no-callback case, but it silently swallows the user's stated intent to
hook the match — refuse loudly instead until the module lands).

**Revisit-when:** M4's design begins (the behavior step), or any lane is
free for the flip step ([M4-CALLOUTS] part 1 — do not start it while
another lane owns registry.c/reject/case11).

## D37 — default-on policy: frozen NAMED sets, graduation criterion, stamped artifacts (2026-08-12)

**Decision (Frank, fourteenth session, ruling on the R20/0.8c sheet's item
1):** the middle path — modules ship DEFAULT-ON once they have survived a
checkpoint panel AND carry PC-3 differential coverage — amended by Frank's
consistency constraint: *"the set of standards should be consistent; if it
surprisingly changed at some point it might annoy developers midway through
their project."*

**The mechanism, so the default can grow without ever surprising anyone:**

- The default enabled set is a FROZEN NAMED SET. `std1` = {classes,
  modifiers} — the two modules that qualify today. A frozen set's contents
  NEVER change after it ships; `--features std1` compiles identically
  forever.
- unicode-props is NOT in std1: recogniser-only, no producer — the gate is
  measured byte-identical either way, and a set member with no effect is a
  false promise of one.
- Future graduates form the NEXT named set (`std2` = `std1` + {x}), they do
  not join an existing one. The BARE default (no `--features`) maps to a
  named set, and that mapping advances only at an ANNOUNCED version
  boundary — never within a version line — with every older named set
  remaining available verbatim forever. A developer mid-project either
  passes nothing and is protected by the version line, or pins `--features
  stdN` and is protected unconditionally.
- Emitted C is SELF-DESCRIBING: the header comment and a macro stamp the
  set name AND its expanded module list, so any artifact can be reproduced
  by any future pcrec by passing the stamped expansion — reproducibility
  does not depend on remembering what "default" meant that year.
- `--features none` remains the escape hatch and the honest empty set;
  explicit sets always win over the bare default.

**Why:** friction vs honesty resolved by separating them — `(?i)foo`
working out of the box is friction repair; the frozen-name discipline is
what keeps the honesty (nothing under a developer changes without an
announced, opt-outable boundary).

**Consequences owed at implementation** (recorded so the row inherits
them): reject_gated rows and every default-gate measurement in the suites
assume the default is EMPTY today — flipping the bare default inverts those
assumptions across reject counts, corpus `features` directives, check07's
gate equivalence, and the PC-3 gate state; the implementation row carries a
full re-baseline, and check09 per-name arming + check01 aperture/floors
(whose meanings shift with the default) land WITH it, not before.

**Revisit-when:** the first post-std1 graduation — it defines the
announcement mechanics in practice.

**Addendum (2026-08-13, [STD1b] landing, found by the oracle re-baseline
lane):** there are TWO "defaults" and the flip moves only one. The bare
default D37 names is the CLI-invocation default — cli/main.c resolves a
missing `--features` through `PCREC_DEFAULT_FEATURES`. A LIBRARY caller
that links libpcrec.a and calls `pcrec_compile()` without
`pcrec_enabled_set_spec()` runs at the raw enabled mask, which is EMPTY at
process start and stays empty: `pcrec_enabled_set_spec` is internal.h
surface, not lib/pcrec.h, because D20 rules the enabled set is internal
configuration, not a caller-facing option. So the library's raw default is
deliberately NOT a D37 named set today; tests/registry relies on this
(pcre2_check.c compiles at the empty set by construction and is
flip-immune). The question "what default does a promoted library channel
get" re-opens WITH that promotion, not before.
- **Addendum (owner, 2026-11-06, [FEAT-FAMILIES]; Frank: "do we need a rule like this at all ... we have the families"; rulings "1. yes. 2. sure. 3. document. 4. agree"):** the graduation criterion ("checkpoint panel AND PC-3 differential coverage") is RETIRED as the condition for a module to be in a default. Why (lane gradthink, docs/dev/lanes/gradthink_report.md): PC-3 compares compilability, not matches, so its half never discriminated; and promotion is now per frozen VERSION of a family, so a per-module verdict is the wrong grain. A module is in a family's next frozen member iff it is BUILT at the cut (every registry row the family promises has a producer). The frozen-set mechanics above are unchanged. A later row added to a listed module may turn a "not implemented yet" refusal into an acceptance, and never changes an answer a frozen member already gave. At each move of the bare default or of a moving family name, a RELEASE CHECKLIST (docs/dev/release_checklist.md, created with the first move; draft in the gradthink report) is run once over the whole set, its record gets one light D6 review, and the result is stated in the announcement. Before the first move: one generated libpcre2 differential each for quoting and named-groups, and the fuzz generator widened to the set's constructs (fixed-seed slice in make test) — each a build needing its own go. K74 (utf8 end-of-ill-formed-subject assertions) is DOCUMENTED as a known divergence at the move rather than fixed first. **Revisit-when:** the first default move.

## D38 — M4 pre-freeze rulings: callout/match ABI, substitution contract, PC-5 dispositions (2026-08-14)

**Decision (Frank, eighteenth session, ruled interactively over the three
pre-freeze design inputs — docs/design/backtracking_vm/design_callout_abi.md,
docs/design/variables_and_replace/subst_template_design.md, docs/pcre2_options.md).** This entry
is the authoritative record; the three documents carry the applied text.

**Callout / match ABI:**

1. The aligned primitive is `rx_matchfn = ptrdiff_t (const rx_ctx *)`,
   `rx_ctx = { const unsigned char *subject; size_t len, pos, ncap;
   const ptrdiff_t (*caps)[2]; void *user }`. Returns matched length >= 0
   or -1.
2. The BINDING UNIT is a struct, not a bare function symbol:
   `rx_callout_ref { rx_matchfn *fn; void *user }`, one
   `extern const rx_callout_ref rx_callout_<name>` per callout. The
   engine copies `ref->user` into `ctx->user` before calling `ref->fn`.
   Per-binding static state; per-thread state is the callout's own
   business via `_Thread_local` (an `&tls_var` static initializer does
   not compile — noted so nobody tries). Using a compiled matcher as a
   callout is a one-line const struct wrap. Rejected: a single
   process-global user pointer (one value shared by all callouts), and a
   per-call user parameter (Frank: "ouch" — over-callback-friendly).
3. The match-here entry is exported UNCONDITIONALLY on every generated
   matcher (OS-0 naming; D37's artifacts-carry-their-contract precedent).
4. Native abort: NONE in v1 — match-or-fail only. Return values < -1 are
   RESERVED for a future abort semantic and enforced today by generated
   call sites: `if (ret < -1) __builtin_trap();` (freestanding-safe;
   libc abort() rejected for the no-libc line; longjmp abort rejected —
   setjmp cost on the warm entry path + volatile-locals hazard at -O2,
   and -2 gives the same expressiveness on the cold path).
5. Captures: OPAQUE across the composition boundary in v1. A callout
   sees the outer captures-so-far; a composed matcher's inner captures
   are invisible; the group form captures only the consumed span. The
   designated v2 path (recorded, not scheduled): declared-in-syntax
   export — the outer pattern states the callee's exported group count
   (direction: `(?Cc<n>"fn")`) because group numbering is compile-time
   (subst C1); requires a non-const ctx + capacity field, i.e. a DD-3
   struct revision.
6. `ncap` is a mid-match watermark at callout sites and is pinned to
   `ngroups + 1` with every pair written on a completed match (subst C6).
7. Syntax remains UNDECIDED (R-d): callout binding near-PCRE2 (`(?C...)`
   family favored — no collision, `(?C` is already a rejected doorway);
   embedded code possibly its own spelling (`\{ strlen($1) == 5 }`
   sketch); any spelling that reinterprets a currently-valid pattern is
   module-gated.

**Substitution (subst_template_design.md §9, all fourteen ruled):**

- Q1 `$0` is core. Q2 bare `$name` supported (greedy; the compile-time
  check defuses the footgun). Q3 unset-but-existing group renders EMPTY
  by default, as a GENERATION AXIS with a strict PCRE2-error variant —
  python becomes the clean oracle (§8.2). Q4 length-only, NO NUL
  termination or budget (8-bit clean; embedded NULs are legal output —
  Frank's own concern, answered by this shape). Q5 namespace rule
  ADOPTED as testable (every pcrec-only form must be a spelling PCRE2
  rejects) and `${!...}` reserved as the extension prefix. Q6 subsumed
  by ruling 2 above: renderer bindings use the same ref-struct shape.
  Q7 `--replace` now (repeatable per §5.5); V-E's manifest gains a
  template field when designed. Q8 `pcrec_error` gains a WHICH-INPUT
  tag (enum pattern/template) beside `pos` — lib/pcrec.h change at the
  M4 freeze. Q9 confirmed (byte offsets per DD-12; UTF is M5's). Q10
  duplicate names deferred with module named-groups. Q11 sizing is
  EXACT BY CONTRACT: renderers must honor out==NULL sizing and be
  deterministic across the passes; violations are the embedder's bug.
  Q12 `rx_span` BREAKS AT THE M4 FREEZE — becomes the ptrdiff_t pair
  type in one announced break (Frank: ptrdiff_t "clearer in a utf
  environment"); no permanent conversion seam. Q13 renderer =
  `rx_matchfn` + output buffer (`rx_renderfn(const rx_ctx*, unsigned
  char *out, size_t cap) -> ptrdiff_t`), same return discipline, shared
  out==NULL sizing. Q14 `const unsigned char *subject` (already
  applied).
- Also accepted: §2's C1–C11 as REQUIREMENTS on M4's match API (with
  §2.2's non-requirements); the module tiering `subst` /
  `subst-extended` / `subst-pcrec` (the run-time SUBSTITUTE_EXTENDED
  bit ceases to exist — a template's dialect is a singleton dimension);
  one function both modes with count-as-return.

**PC-5 (docs/pcre2_options.md):** the PROPOSED disposition column is
RATIFIED wholesale, with three rows ruled individually (outcomes match
the proposals): LITERAL = GENERATION-AXIS, later; DFA_SHORTEST = LATER
pending its own design note; COPY_MATCHED_SUBJECT = NEVER (allocation-
free generated matchers; caller owns the buffer — a documented
non-goal). Every row stays individually re-openable; adopting any flag
remains a deliberate re-measurement event (oracle pinned at options=0).

**Why:** these three documents are the declared inputs to M4's match-API
freeze; ruling them before M4.0 expands means the freeze starts from
settled ground. The rulings repeatedly chose: compile-time over
run-time (tiering, bounds checks, bindings), lengths over terminators,
per-binding state over globals, and reserved-and-trapped value space
over speculative mechanism.

**Revisit-when:** the M4 match-API design freeze itself (these are its
inputs, and rx_span's break lands there); D20's promotion for anything
library-default-shaped; V-E's manifest design for capture export and
the template field; the abort reservation if a real customer for
native abort appears.

**D38 addendum (Frank, same session): PARALLEL OPTION NAMING.** Every
PCRE2 option pcrec adopts (in whatever ruled form) gets a parallel
pcrec-native name — e.g. `PCRE2_LITERAL` and `PCREC_LITERAL`. The
PCREC_* spelling is pcrec's own surface (SR-10's namespace discipline);
the PCRE2_* spelling serves callers porting from PCRE2. LAYERING
SUB-QUESTION deliberately left open until V-A's design: whether pcrec
core accepts the PCRE2_* spellings directly (documented aliases) or
they exist only in V-A's compat layer. docs/pcre2_options.md carries
the scheme note; nothing emits either name until its owning row lands.

**D38 addendum, resolved same session (Frank):** the layering question
closes immediately — `PCRE2_*` IS FOR COMPATIBILITY, full stop. The
native surface is uniformly `PCREC_*` for every flag, because pcrec
will need its own non-PCRE2 flags and a mixed surface — some spelled
PCRE2_, some PCREC_ — is confusing. One canonical namespace
(PCREC_*), one compat aliasing surface (PCRE2_*, the V-A direction);
no flag is ever native under the PCRE2_ prefix.

## D39 — group naming: exported name→number index per pattern; appended numbering for rx references (2026-08-14)

**Decision (Frank, eighteenth session, same conversation as D38):**

1. **Per-pattern name→number index, exported.** The mapping is static,
   so it does NOT travel in rx_ctx or any callback parameter; instead
   every generated pattern exports a const structure for name → group
   number lookup (direction: a sorted `{const char *name; int number;}`
   array + count, bsearch-able; .rodata only, zero runtime cost).
   This AMENDS subst C10's non-requirement list ("no name table in the
   artifact"): template `${name}` still resolves at compile time — the
   exported index is a separate, deliberate artifact obligation, whose
   second customer is V-A's `pcre2_substring_number_from_name`. It
   joins the M4 freeze list (the artifact contract grows the index
   alongside the match-here entry).
2. **rx references (future: one regex refers to another, inserted at
   that point — V-E territory) use APPENDED numbering.** Inserted
   groups are NOT renumbered inline into the primary's sequence ("too
   complicated" — and inline renumbering makes the primary's numbers
   change whenever the referenced regex changes, the (?(DEFINE)
   brittleness). Instead: the primary keeps its own 1..N stable;
   inserted regexes' groups append at N+1.. in insertion order; group
   NAMES are kept and the point-1 index is the lookup path into
   results. Consequences inherited by V-E's design: backrefs inside an
   inserted regex renumber to their appended positions at insert time
   (compile-time); the caps array length stays a compile-time constant
   (1 + N_primary + sum of inserted), so subst C1/C7 hold.

**Open sub-question (recorded, ruled at V-E design time):** name
COLLISIONS in the flat index — primary and inserted regex sharing a
name, or the same regex inserted twice. Candidates: qualified names
for inserted groups (`sub.year` style — seemingly forced by the
inserted-twice case), compile error on collision, first-wins.

**Revisit-when:** M4 freeze (the index joins the artifact contract);
V-E's design start (numbering + collision policy applied there).

**D39 addendum (Frank, same session): the collision sub-question
RESOLVES toward LABELED REFERENCES.** An insertion site carries a
caller-supplied reference label — `"a:reg1"`, `"b:reg1"` for the same
regex inserted twice — and that reference is saved as an ADDITIONAL
COLUMN in the static name→number index. Nested insertions compose the
labels into a PATH (Frank's example: `"c:a"`). Consequence adopted with
it: the F8 index struct is BORN with the ref column at the M4 freeze —
`{const char *name; int number; const char *ref}` with NULL/empty ref
for the primary's own groups — so V-E's arrival extends data, not ABI
(no DD-3 break of the exported index). Still open, ruled at V-E design
time: the path spelling (order/separator of "c:a"), whether the label
is mandatory per insertion or optional-with-default for single
insertions, and lookup-key semantics (name-alone when unambiguous vs
ref+name). Frank also notes more group-names-static questions may
surface; they land here as further addenda.

## D40 — versioning stance: pre-v1 breaks are free; at v1, ABI consistency and backwards compatibility become binding (2026-08-14)

**Decision (Frank, nineteenth session, in the rx_ctx user-data
discussion):** *"at some point we will become v1 then abi consistency
and backwards compatibility are important."* Two regimes:

1. **Pre-v1 (now):** backwards compatibility carries NO weight in design
   choices. Breaking changes to the library API and the generated-artifact
   contract are unconstrained in substance and governed only in FORM —
   D37's announced-boundary shape and [DD-3]'s versioning-event
   discipline (one announced break commit, populations conserved and
   accounted), so breaks are deliberate and visible, never silent drift.
2. **At v1 (a future declaration, not scheduled):** the public surface —
   lib/pcrec.h, the emitted per-artifact contract (entry points, rx_ctx/
   rx_matchfn/rx_callout_ref, caps representation, the group index), and
   the PCREC_* constants namespace — becomes compatibility-bound. From
   then on, ABI-affecting changes need a compatibility story, not just an
   announcement.

**Why:** the question arose reviewing the M4 freeze doc's rx_ctx `user`
field — struct-stability arguments were given no weight, and Frank
confirmed that stance is a PRE-V1 property, not a permanent one.
Recording the boundary prevents two future mistakes: gold-plating
compat shims before v1, and casually breaking ABI after it.

**Revisit-when:** declaring v1 (that declaration should enumerate
exactly which symbols/layouts are covered — the M4 freeze doc's
contract is the natural core of that list); any DD-3 event after v1.

**D40 addendum (Frank, same session): the VEHICLE for the
compatibility-bound surface is a docs/spec/ document.** Frank: docs/design
is what we WANT to build; docs/spec is what we DID build "and becomes our
contract. we can change it but its a deliberate deliverable." So the
as-built match-API contract graduates into docs/spec/ once M4's
implementation lands ([M4.7] close carries the deliverable) — actively
maintained, no build history, referencing docs/design/backtracking_vm/match_api_m4.md for
reasoning per the spec charter. That spec document is the natural
enumeration a future v1 declaration points at; post-v1, changing it is a
deliberate compatibility event per D40's regime 2.

## D41 — M4 freeze-surface rulings, round 2: ABI type names fixed; entry-point set; group-index scope; search posture (2026-08-14)

**Decision (Frank, nineteenth session, interactive batch over
match_api_m4.md §13 + the search-interface exploration):**

1. **`rx_ctx`, `rx_matchfn`, `rx_callout_ref` are FIXED literal names**,
   never `--prefix`-scoped — confirming match_api_m4.md §12.7's reading.
   Composability across differently-prefixed generated matchers is the
   point of the ABI; safe under C's per-TU typedef scoping.
2. **The unconditional anchored match-here entry is `<prefix>_match`**
   (§12.6 confirmed).
3. **The group index is NAMED-groups-only**: an entry needs a name to be
   a lookup key; unnamed groups are reachable by number via caps[].
   Count 0 until module `named-groups` lands; the mechanism (array +
   count symbols, ref column) ships at M4.4 regardless (§12.3–4
   confirmed).
4. **An anchored capture-DELIVERING entry IS ADDED to the freeze
   surface** (`<prefix>_match_caps` direction: match exactly at pos,
   fill a caller-provided caps array, return length or −1). Closes the
   gap both design docs converged on (match_api_m4.md §13 ASK 4's
   sharpening / engine_m4.md §11.2): `rx_matchfn` returns only a length
   and its `caps` is an input, so without this entry the tokenizer class
   of caller (anchored + wants groups) has only a search-and-check
   workaround. Exact signature proposed by the amendment round, reviewed
   by the M4.3 panel. All three entries are thin wrappers over one
   internal implementation (engine_m4.md §4.4's layering).
5. **Search posture: one-shot `<prefix>_search` stays the v1 primitive.**
   Frank raised the alternative (find-all / continued search, motivated
   by SIMD block scanning: stopping at the first match in a 32–64-byte
   block discards candidate work for later matches in that block).
   Ruled framing: "find all" is not a different result set under PCRE2's
   sequential-match semantics — only redone work. Remedies ranked:
   (a) EMITTED LOOPS own dense-match iteration (the PC-5 EMITTED-LOOP
   disposition; global subst already, V-C grep later) — the generator
   owns the loop, so block context carries in locals with no API;
   (b) a cursor/iterator entry (`<prefix>_iter` over a caller-declared,
   per-pattern-sized carry struct holding position + current block mask)
   is the DESIGNATED ADDITIVE EXTENSION when an embedder-side customer
   appears — additive OS-0 entry, D40-cheap pre-v1, deliberately not
   designed now; (c) batch find-all REJECTED as a primitive: match count
   is data-dependent, capacity negotiation reinvents the cursor with
   worse ergonomics, and (a)+(b) leave it no customer.
6. **SIMD emission gets its own plan row** ([OPT-SIMD], beside
   [BENCH-1]): AOT composition of SIMD candidate scanning (multi-literal
   substring search, pshufb-class tests, 0x20-fold case-insensitivity)
   is the strong version of the project's own thesis — an extension of
   the existing memchr/skip-loop lever, not a new engine posture. It is
   prefilter/DFA-engine territory, orthogonal to M4.

**Why:** rounds out the freeze surface before the M4.3 panel so critics
attack ruled ground; the search-posture ruling turns "first-match-per-
call" from an unexamined default into a chosen posture with its
extension path named.

**Still open from the same batch (not yet asked/ruled):** pcrec_err_input
spelling (match_api_m4.md §13.5); captures-on-by-default (engine_m4.md
ASK-5); §5.7 confirmation (ASK-12); the −2 reservation question (ASK-2);
caps-lifetime freeze line (ASK-3); DD-2 two-bounds row amendment (ASK-4);
DD-7 absorption re-home (ASK-8); DD-9 re-tag (ASK-11).

**Revisit-when:** the M4.3 panel (it reviews the match_caps signature and
may attack the iterator deferral); the first embedder customer for
continued search; [OPT-SIMD]'s design start.

## D42 — M4 engine-contract rulings: captures default ON; RX_NCAPS artifact rule; budget reservation kept; error-tag spelling; four housekeeping amendments (2026-08-14)

**Decision (Frank, nineteenth session, second interactive batch —
engine_m4.md §12's ruling ASKs plus match_api_m4.md §13.5):**

1. **Captures are ON by default** (ASK-5): after M4.5, `pcrec
   'a(b|c)+d'` emits a capture-tracking matcher; `--no-captures` is the
   generation axis recovering today's pure-DFA artifact. PCRE2's own
   default; the hybrid keeps scanning on the DFA either way. The
   generated-contract change for group-bearing patterns lands on the
   SAME announced D37 boundary as the rx_span break (engine doc
   §9.2(3)).
2. **The §5.7 RX_NCAPS rule is CONFIRMED** (ASK-12): capture-slot count
   is a property of the ARTIFACT; a DFA-compiled artifact emits
   `RX_NCAPS 1`; C6 never bends; `RX_NCAPS > 1` implies the VM,
   enforced by a tests/codegen structural check live from [M4.4].
3. **The −1-only give-up stands; the < −1 reservation is kept intact**
   (ASK-2): budget/frame exhaustion reports honestly on
   `<prefix>_search` (`RX_ERR_STEPS`/`RX_ERR_FRAMES`); a composed
   matcher used as a callout reports exhaustion as plain path failure in
   v1 — the reporting hole is confined to the composition path, which
   has no users. Re-open when a composition customer appears (cheap
   pre-v1 per D40).
4. **`pcrec_err_input` spelling ACCEPTED as proposed** (field `input`,
   `PCREC_ERR_INPUT_PATTERN`/`PCREC_ERR_INPUT_TEMPLATE`) — **with a
   compat obligation recorded**: the PCRE2-compat surface (V-A
   direction) will also alias these names PCRE2-style with approximately
   the same error meaning ("samish" — D26 tiering governs: the meaning
   matches, the wording need not). Now or at V-A's landing; nothing
   native ever uses the PCRE2_ spelling (D38 addendum unchanged).
5. **Caps-lifetime line joins the freeze F-list** (ASK-3): `rx_ctx.caps`
   handed to a callout is valid for the duration of the call only; the
   engine rewrites the storage afterwards; retaining the pointer is the
   embedder's bug.
6. **DD-2's row names TWO bounds** (ASK-4): the step budget AND the
   backtrack-frame/trail capacity — different failures, different
   diagnoses.
7. **DD-7's absorption half is RE-HOMED out of M4** (ASK-8) to a named
   DFA-engine row ([ENG-ABS]), gated on [BENCH-1] first adding a
   `^`-on-some-branches bench case — no measured loss exists today, and
   scheduling unmeasured engine work inverts D12/D15. The
   capture-prefilter half of DD-7 is answered by engine_m4.md §7.1
   (both existing machines, unchanged), pending the panel.
8. **DD-9 is RE-TAGGED** (ASK-11): decided per engine_m4.md §8 (the
   hybrid structurally cannot own capture-free case (f)); the row
   archives, and case (f) becomes the known head of [BENCH-1]'s
   prioritizer worklist carrying the three §8.4 findings (computed goto
   is the wrong lever there; ~2x of the 6.61x gap is the reverse pass;
   bit-parallel shift-and is the algorithmic candidate, detectable from
   the built DFA).

**Why:** completes the pre-panel decision surface — every ruling ASK
from both M4 design docs is now answered, so [M4.3]'s critics attack
ruled ground and the amendment round can integrate rather than hedge.
The measurement ASKs (engine §12: ASK-1 oracle-disagreement probe,
ASK-6 hybrid threshold, ASK-7 VM compile-time scaling, ASK-9 D31 re-run,
ASK-10 case-f pass split) are deliberately NOT ruled — they are lane
work, scheduled with the substeps that consume them.

**Revisit-when:** the M4.3 panel (any of these may be attacked with
measurement); V-A's design (the compat alias obligation in 4);
a composition customer appearing (3); [ENG-ABS]'s gate firing (7).

**D42 addendum to item 2 ([ENG-TDFA] U4c, 2026-12-25; the owner's go is D208
addendum 7).** `RX_NCAPS > 1` no longer implies the VM: a DFA artifact
delivers the groups where every one is at a fixed place from the match's start
or end, or can never be set (`match_api.md` §5¶3). The first sentence stands:
the slot count is a property of the artifact.

## D43 — the rx_info reflection structure and the options funnel (2026-08-14)

**Decision (Frank, nineteenth session — raised by him in the options
discussion, adopted with all three recommendations):**

1. **Every generated artifact exports a static REFLECTION structure**:
   a fixed ABI type `rx_info` (fixed-literal name per D41.1's family),
   one `extern const rx_info <prefix>_info` per artifact, `.rodata`
   only, zero runtime cost. Members (exact layout is the amendment
   round's proposal, panel-reviewed): the compile-time option FLAGS
   (PCREC_* bits, exactly as compiled), the encoding, a pointer to the
   SOURCE PATTERN string, the group count, a pointer to the group index
   (D39/F8 FOLDS IN — the index becomes a member of rx_info rather than
   freestanding symbols; its field set {name, number, ref}, born-with-ref
   rule, and D41.3's named-only content are unchanged), the selected
   engine, and the step budget. This SUPERSEDES the comment/macro-only
   stamping direction of engine_m4.md §5.5 as the canonical
   machine-readable record (comments stay for humans; macros where
   compile-time-useful).
2. **The options funnel is made consistent end-to-end**: CLI flag →
   PCREC_* bit constant → `pcrec_options.flags` → reflected verbatim in
   `rx_info.flags`. Boolean options (caseless, emit_main, the coming
   no-captures) become PCREC_* bits in a single `flags` word;
   non-boolean options (encoding, prefix, header_name, step budget)
   stay named fields and are reflected as typed rx_info members. ONE
   representation of the options fact end-to-end (F3's rule extended to
   options); the alternative — keep boolean fields and translate to
   bits only at emission — was REJECTED as two representations of one
   fact. The `pcrec_options` struct break lands on the M4.4 announced
   boundary (free pre-v1 per D40, one boundary per D37).
3. **The pattern string is embedded UNCONDITIONALLY.** Artifacts carry
   their contract (D37 spirit). An omission axis (size/secrecy) may
   earn itself later if a real objector appears (D18); none exists.

**Why (Frank's motivation, recorded):** the option spaces were funneling
inconsistently — some choices spelled as PCREC_* constants, some placed
directly into pcrec_options fields with no constant-space identity, so
"which options built this artifact" was not representable in the
artifact. A static per-pattern reflection structure makes the build
reviewable, and the group names and pattern string belong in the same
structure. Second customer: V-A's `pcre2_pattern_info` shim reads
exactly this. Further customers queued: V-G (regex testing), V-H
(debug/trace), F7's per-pattern selection reporting.

**Bit naming left to the amendment as PROPOSED:** Frank sketched
`PCREC_CASE_INSENSITIVE` "(or whatever)"; the D38 addendum's
parallel-naming rule suggests `PCREC_CASELESS` (parallel to
PCRE2_CASELESS). Amendment proposes, panel reviews, Frank disposes.

**Revisit-when:** the M4.3 panel (layout + folded-F8 shape); V-A's
design (pattern_info mapping); the first size/secrecy objector to the
embedded pattern string; DD-3 if rx_info ever needs a revision post-v1.

**D43 addendum (Frank, same session): rx_info carries TWO distinct
counts.** Because the group index is NAMED-groups-only (D41.3), the
number of index entries may be LESS than the number of capture groups.
The reflection struct must therefore carry both, distinctly named: the
CAPTURE-GROUP count (the caps[] geometry, = RX_NCAPS − 1) and the
INDEX-ENTRY count (named groups only, ≤ the group count, 0 until module
`named-groups` lands). A reader iterating the index uses the entry
count; a reader sizing capture storage uses the group count; conflating
them under one `ngroups` field would make the empty-index case read as
"zero capture groups", which is wrong for any group-bearing pattern
today.

**D43 addendum 2 (Frank, same session): rx_info carries ALL THREE counts,
and the composition edge-case direction.** Ruled: "the more the merrier,
its essentially free" — rx_info carries (spellings are the amendment's
PROPOSED picks):

- `ncaps` — the ARTIFACT's actual caps[] geometry (= RX_NCAPS − 1), ALL-IN
  by definition: whatever slots this build actually delivers, including,
  once V-E's rx references exist, slots contributed by referenced
  patterns. Because it is defined as the artifact fact, composition never
  makes it wrong.
- `ngroups` — capturing groups in THIS pattern's own TEXT (a lexical fact,
  primary only, independent of --no-captures and of references).
- `nnames` — the index array's length (named entries, including referenced
  patterns' named groups with their ref labels once V-E lands).

**V-E direction ruled with it (refines D39's addendum):** when a pattern
instantiates another regex by reference, the referenced regex's groups
contribute capture slots ONLY IF NAMED — named ones get slots and appear
in the index (the ref-labeled lookup path); unnamed ones do not
contribute. This REVISES D39's "caps array length = 1 + N_primary + sum
of inserted" to "sum of inserted NAMED"; exact semantics still land at
V-E design time. Frank's motivating scenario, recorded: a --no-captures
primary referencing a captures-on pattern with names — under the
three-count design the reader sees ngroups = the primary text's total,
the NO_CAPTURES flag bit (so the primary contributed zero slots), and
ncaps = the referenced names' contribution; no single count is asked to
carry two facts, which was the failure mode of every smaller design.

## D44 — R21 panel dispositions ratified: the frame-ceiling design, the search-signature reshape, index slot column, K17 fix-now, rx_info hardening (2026-08-14)

**Decision (Frank, nineteenth session — "proceed with your
recommendation" over the R21 decision batch; full findings and
per-finding dispositions in docs/dev/reviews/2026-08-14-r21-m4-design.md):**

1. **E-3 (frame ceiling):** [M4.5] extends engine_m4.md §2.5's
   span-loop-plus-cursor to DETERMINISTIC capture-bearing bodies
   (provably-single-path iteration needs no per-iteration frames or
   trail; group spans computed from the cursor at loop exit — kills the
   Θ(n) working set for the (a|b)+c class); patterns residually
   unbounded carry an HONEST STAMPED subject/frame ceiling in rx_info.
   Both halves, not either. Context recorded: capture VALUES were never
   the unbounded thing — the resume stack (24 B/frame: resume address,
   position, trail mark) and undo trail (16 B/entry: slot, old value)
   were, at ~68 B per subject byte aggregate for the worked example;
   packing shrinks constants, the cursor deletes the count.
2. **A-1 (search shape):** `<prefix>_search` becomes
   `int <prefix>_search(const unsigned char *s, size_t n, size_t
   startpos, ptrdiff_t (*caps)[2])` AT [M4.4] — caps[0] IS the span
   (F3's one representation taken literally), RX_NCAPS pairs written on
   match, NULL allowed for existence-only callers, negative returns per
   D42.3. The `<prefix>_span` typedef RETIRES (one break, no second at
   M4.5 — RX_NCAPS just grows). The measured silent-stack-smash hazard
   of the array-typedef spelling is thereby structural-impossible: the
   parameter type is explicitly the caps-pair pointer from day one.
3. **A-4 (index integrity):** `rx_group_entry` is BORN
   `{name, number, slot, ref}` — number = lexical PCRE2 group number,
   slot = caps index or −1 (this artifact delivers no slot for this
   group). The D39-addendum ref-column precedent applied again; C2 is
   restated as O(1) BY SLOT; the pre-V-E OOB case
   (--no-captures '(?<g>a)') reads slot=−1 instead of caps[1].
4. **E-1/K17:** fixed NOW, before [M4.4], by a dedicated code lane —
   it is a shipped miscompile in the default engine independent of M4.
   Net: the K17 family as oracle-verified corpus tests + the three-way
   pcrec/python/pcre2 rule (a 2-1 split with pcrec in the minority is a
   bug, never an exclusion) + full battery.
5. **rx_info hardening (A-3, A-10, A-11, A-12, A-15, A-16 + the open
   frame-capacity item):** `unsigned abi` FIRST member (layout version);
   `ncaps = RX_NCAPS` (element count, all-in; invariant
   rx_info.ncaps == RX_NCAPS structurally checked); `size_t pattern_len`
   beside pattern (K9-proof; escaped-C-literal emission obligation
   stated); flags widens to a fixed-width 64-bit type; engine as
   `unsigned engine` (ENGM_*) + `const char *engine_why` (+ prefilter
   bit reflected); `int64_t step_budget` with −1 = none (0 representable);
   the DD-2 SECOND bound (frame capacity) and, where E-3's residual
   applies, the subject ceiling JOIN rx_info; scalars grouped for layout.
6. **E-7:** `--engine=dfa` on a captures-default pattern REFUSES cleanly
   (never silently implies --no-captures), diagnostic names
   `--no-captures` as the way to get a DFA artifact.
7. **A-9:** `--no-captures` + a `--replace` template referencing `$n`
   (n>=1) is a COMPILE-TIME ERROR — stated in the freeze so [M4.4] and
   [M4-SUBST] both inherit it.
8. **Bit spelling:** `PCREC_CASELESS` (D38-addendum parallel-naming),
   not PCREC_CASE_INSENSITIVE.

All remaining R21 FIX-NOW dispositions (the review file's tables) are
ratified as written — including the D38.6 vocabulary restatement in
ncaps terms (A-5), the prefix-independent `PCREC_RX_ABI_H` guard for the
fixed-literal ABI types (A-2), the M4.5-mechanism/M4.6-calibration
counter correction (C-1), the E-2 guard restriction (rmax == -1 only,
0/225,240 verified), E-6's --engine=vm-disables-the-prefilter rule
(Frank independently requested the do-or-die comparison use), and the
E-ASK-1 re-scope (no exclusion mechanism; three-way rule).

**Why:** the panel produced measured defects, not opinions; every
disposition above either adopts a measured fix or spends pre-v1 freedom
(D40) to make a v1-era DD-3 break impossible.

**Revisit-when:** the K17 fix lane's landing (if the fix proves deeper
than the priority construction); [M4.5] (cursor-extension design is
built there); V-E (slot semantics go live).

**D44 addendum (Frank, same session): the freeze's WEIGHT, calibrated.**
"This is the first build of the nfa engine. we just need a start
somewhere. we can review things after we get it running." The M4
match-API freeze is a WORKING BASELINE, not a v1 contract: its purpose
is one settled surface for M4.4–M4.7 to build against without mid-build
drift — not a promise that survives contact with a running engine.
Post-implementation review (at M4.7's close, with the running engine and
its measurements in hand) is EXPECTED to revise it, under D40 regime 1's
announced-break form. Practical consequences: no further design-polish
rounds before implementation (the R21 fix round closes the gate);
implementation substeps open as soon as it lands; and disagreements
discovered while building are resolved toward getting it running, then
recorded for the post-run review, rather than re-litigated at design
altitude first.

**D44 addendum to item 6 ([ENG-TDFA] U4c, 2026-12-25; the owner's go is D208
addendum 7).** `--engine=dfa` refuses a captures-on pattern only where a group
that a match can set is at no fixed place; `(a)b` compiles and reports group 1.
The refusal and its advice are unchanged for the rest.

## D45 — generated-code compile time is a BOUNDED RESOURCE: every harness compile of emitted C runs under a timeout, and a timeout is a FAILURE (Frank, 2026-08-15, twenty-first session)

Ruled live after tests/vm's `bigbounded` case (`((a)|b){0,4000}c`, whose
emitted C is 113,545 lines / 3.5 MB — the bounded repeat replicates its
body 4000 times) pegged cc1 for 100+ minutes under `-fsanitize=undefined`
during a battery, and the plain `-O2` compile of the same file is itself
minutes-long. The hang was invisible precisely because no compile had a
bound: an unbounded compile reads as "still running", never as "failed".

The decision: every compile of GENERATED code in the test infrastructure
(harness, codegen, vm, mech, fuzz, bench drivers — the SAN-1 GENCFLAGS
compile-site audit enumerates the sites) is wrapped in a timeout;
exceeding it is a loud test FAILURE naming the case, never a hang and
never a silent skip. Frank's calibration: "anything over 60 seconds is a
failure ... and i'm being generous with 60s. maybe 5s" — a normal
generated-artifact compile is sub-second. Defaults: 5s on the plain axes,
60s on sanitizer axes (instrumentation is legitimately slower), both
env-overridable (GENTIMEOUT / GENTIMEOUT_SAN) for slow boxes.

Two consequences deliberately attached:
1. The pathological case class itself (emitted-C SIZE from bounded-repeat
   replication) is a real compiler defect surface: PCREC_MAX_VM_NODES
   refused {0,65535} but let {0,4000} emit 3.5 MB. The cap must ALSO
   bound total replicated output size — assigned with the bigbounded
   follow-up; the compile-time bound is the harness-side guard, the size
   bound is the compiler-side one, and they are different obligations.
2. A timeout FAILURE is evidence, not noise: it pins the compile-time
   regression class the way the ratchet pins behavior — new emitter work
   that makes gcc superlinear now fails fast in make test instead of
   hanging a battery for hours.

Revisit-when: a legitimate generated artifact is measured needing >5s
plain (then raise with the measurement recorded here, not silently).
FIRED 2026-08-16 (twenty-fifth session): plain raised 5s → 10s on the
k18_cost_gates.rxt measurement — a legitimate 6,433-line artifact at
2.53s quiet crossed 5s under `make -j12` contention, failing one battery
run nondeterministically. Superseded the same day by the third addendum
below.

**D45 third addendum (Frank, 2026-08-16, twenty-fifth session): the
budget is CPU-PRIMARY with a wall backstop.** The k18_cost_gates flake
exposed that wall time measures scheduling, not work: the compile needs
2.53s of CPU on any load, and only its wall time moved under -j12.
Ruling: a CPU-time budget (GENCPU 10s plain / GENCPU_SAN 60s; the first
default was Frank's original "maybe 5s" on the CPU clock, raised to 10s
the same day when the CPU-primary battery itself measured >2x CPU
inflation under a real -j12 gcc mix — 2.53s quiet / 3.52s under
spinners / >5s contended — CPU is load-RESILIENT, its inflation topping
out near 2x, not load-independent;
integer seconds, RLIMIT_CPU soft so the death is a clean SIGXCPU
distinguishable from an OOM-kill) is the PRIMARY bound for generated-code
compiles AND matcher executions (watchdog -c, exit 123,
verdict=cpukill); the wall bound remains as a loose BACKSTOP
(GENTIMEOUT 60s / GENTIMEOUT_SAN 180s — sized above CPU budget × worst
contention so the verdict never lies about which failure happened) for
the stuck-without-working class CPU cannot see (blocked, deadlocked).
Two bounds, two failure classes, two diagnoses — the DD-2 step/frames
precedent applied to the harness itself. gen_run's own wall backstop
stays tight at 10s/60s (legitimate runs are three orders of magnitude
below it; a tight backstop bounds waste, and the log line's cpu= field
disambiguates any verdict mislabel). Cheap-shape inner-loop sites stay
wall-only (their legit costs never approach the bound, so the
contention-flake geometry cannot arise). Controls: four fire controls in
run_gen_timeout_tests.sh (CPU + backstop, compile + run) and the
spinner/sleeper discriminator pair in scripts/test_watchdog.sh.

**D45 addendum (2026-08-15, same session):** the endgame for the
pathological class is ruled and queued as plan row [ENG-BREP] — the
bounded-repeat COUNTER RUNG (one body copy + frame counter; partial
unroll K as a bench-measured dial), design-first alongside M4.6, with
replication kept as the forced-strategy semantic ground truth for the
pcrec-vs-pcrec differential. The D45 timeout + size-cap remain the
standing guards; the cap's diagnostic may point at the row.

**D45 second addendum (2026-08-16, twenty-fifth session): EXECUTION of
generated matchers joins the rule.** The original ruling bounded every
compile and nothing bounded a matcher's run, so a merely-slow run read as
a hang (nine battery minutes on the [ENG-BREP] quadratic cell, and the
diagnosis had to be made by hand afterward). Same rule, same one
implementation: `gen_run_secs` (10 s plain / 60 s sanitizer,
GENRUNTIMEOUT/GENRUNTIMEOUT_SAN) in tests/lib/gen_timeout.sh, applied as
`gen_run` (scripts/watchdog-backed: adds a 512m peak-tree-RSS ceiling,
GENRUNMEM, and one section-tagged log line per execution in
build/watchdog.log) at per-pattern run sites, and as bare
`timeout`/`subprocess timeout=` reading the same number inside
hundreds-of-runs inner loops where a wrapper's fixed cost would multiply
the loop (tests/harness per-cell, vm_oracle.py). Exit 124 run-timeout /
122 memory-kill are loud failures checked exactly. tests/bench stays
excluded (its budgets ARE its measurement). Fire/pass-through/coverage
controls in run_gen_timeout_tests.sh; watchdog's own mechanics in
scripts/test_watchdog.sh. Same revisit-when as the parent ruling: a
LEGITIMATE run measured needing more raises the default WITH the
measurement recorded.

**D45 fourth addendum (manager, 2026-08-24, thirty-ninth session):
`GENCPU_SAN` 60s → 200s, by the addendum's own procedure.** The [DD-14]
wave A merged-tree `make san` killed cc1 (SIGXCPU) on
`tests/base/k18_cost_gates.rxt:91`'s artifact while a sibling lane ran a
-j12 build. MEASURED solo on a quiet box: 51.9s user CPU under
`-O1 -fsanitize=address,undefined,leak` for 351 KB of emitted C (2.2s
plain) — 1.15x the 60s budget, where the plain budget is ~4x its worst
quiet compile. The artifact is byte-identical to the pre-[DD-14] one
apart from the `#define` block, so this is not a regression but a budget
that never had the third addendum's margin on the sanitizer axis. 200s
= ~4x quiet, ~2x the worst real-contended inflation, the same rule as
GENCPU's 10s. Recorded in tests/lib/gen_timeout.sh and docs/testing.md.

## D46 — every strategy-selection point is OBSERVABLE and FORCEABLE (Frank, 2026-08-15, twenty-first session)

Ruled during the [ENG-BREP] discussion, generalizing R21 E-6's
`--engine=vm`-disables-the-prefilter pattern into a standing principle.
Motivating scenario (Frank's): a contrived test pattern built to hit the
frames rung or the counter loop would, once the reverse-deterministic
rung exists, be silently captured by it — and the test would silently
stop testing what it was written for. Every optimization added ABOVE a
strategy un-tests the strategy below it unless the harness can pin the
selection.

The principle, two halves plus a posture:

1. KNOWING (observability): every selection the compiler makes — engine
   (exists: rx_info.engine/engine_why, RX_ENGINE/RX_ENGINE_WHY), cursor
   ladder RUNG (gap today: [M4.5b] landed two rungs and selects between
   them silently), bounded-repeat strategy/K when [ENG-BREP] lands,
   prefilter on/off, islands when they exist — is REPORTED in the
   artifact's reflection surface (rx_info and/or the compile-time macro
   family; member details belong to the design notes that implement
   them). A test that depends on a strategy ASSERTS the stamp instead of
   assuming pattern construction implies selection.

2. SELECTING (controllability): every such point is individually
   forceable/deniable at GENERATION time (the `--engine=...` shape).

3. DO-OR-DIE, no silent fallback (the E-6/D44.6 posture): a forced
   strategy that cannot handle the pattern REFUSES with a diagnostic.
   A silent fallback would un-test the target exactly the way the
   unpinned selection did, while claiming otherwise.

Consequences attached now: [M4.5b]'s existing rung-boundary tests (33
nested groups → cursor rung, 70 → frames rung) assume selection by
construction — they gain a rung stamp + assertion when the stamp lands
(scheduled with [M4.5e]'s close or the first follow-on lane, not
mid-task). [ENG-BREP]'s "forceable strategies" requirement is an
instance of this rule, not a special case. The M4.6 selection design and
the DD-8 tracer listing both inherit it as an input.

Revisit-when: a selection point is measured to be genuinely
un-forceable (then record why here, with the measurement).

## D47 — the six [ENG-BREP] §9 rulings (Frank, 2026-08-16, twenty-fourth session continuation)

Ruled in conversation against eng_brep_design.md §9 (post-R24 text) and
docs/dev/reviews/2026-08-15-r24-eng-brep.md.

1. **Possessify-first, CONFIRMED for BOTH orders.** Application order:
   each quantifier walks possessify → rung-select → counter-K, cheapest
   provable machinery first. Build order: the possessification pass is
   built first — with eyes open that the D45 refuse-cap endgame
   (`((a)|b){0,4000}c` compiling) arrives only when a later ladder step
   lands, since that pattern is not possessifiable; the cap + timeouts
   stay the guard until then.
2. **K = 8 as the shipped default unroll factor — as a NAMED CONSTANT in
   the constants file** (src/core/limits.h, e.g. PCREC_DEFAULT_UNROLL_K),
   never inline in the emitter ("this is a magic number. put it in a
   file of constants"). Subject to §4.4's bench sweep moving it once the
   counter loop exists.
3. **Forcing surface: gcc-style ALLOW/DENY flags, adopted; in-pattern
   `(*...)` hints, deferred.** Frank's per-pattern-vs-per-section concern
   is resolved by DENY semantics (each quantifier walks its own ladder
   skipping denied steps — composes per-quantifier with no addressing),
   not by force semantics. One spelling family (`-fno-possessify`,
   `-fno-counter`, ... or a single keyed option), documented as
   testing/tuning axes, NOT sprawling top-level user features. Plus: a
   value parameter for K (deny cannot express it), and the do-or-die
   half moves to OBSERVABILITY — per-quantifier strategy stamps
   (VM_RUNGS-bitmask precedent, D46), a denied strategy appearing in a
   stamp is a hard test failure, and denying both universal fallbacks
   where nothing else applies is a compile ERROR, never a silent
   un-deny. Every differential remains expressible as denials because
   replication and counter sit at the ladder's bottom. The `(*...)`
   hint mechanism is DEFERRED: it breaks pattern-string identity with
   the oracles (every sweep would need a hint-stripping seam), and it
   is a reinterpreting pcrec-only spelling — module-gated per the R-d
   precedent — whose unique benefit (per-section attribution) is served
   by minimal repro patterns. If contextual tuning is ever wanted as a
   USER feature it gets designed then, as a module.
4. **Third-amendment consequence (b): STRUCK-AND-REPLACED** in the plan
   row (applied same conversation). Emitter-side strategies cannot
   shrink nfa.c's A_REP replication; the surviving measured fact is the
   quadratic-in-unrolled-count reverse-DFA compile cost, an IR-level
   lever belonging to a different (unproposed) row.
5. **The `$`-follow exemption SHIPS in v1, gated LIVE** — delegated to
   the manager and so decided: the analysis consults the multiline
   option bit at verdict time (a real branch, not a comment), and the
   module `assertions` plan row inherits a test obligation NOW (a
   `(?m)` pattern whose `$`-follow quantifier must NOT possessify).
   Frank also ruled the general point: ordering/path decisions are
   delegated to the manager within bounds — "more about the goal than
   the path".
6. **The lazy conjunct is ACCEPTED — and its measured cost is now ZERO,
   not 20.** Pulling the "20 false declines" for Frank's inspection
   refuted the claim: all 20 GENUINELY diverge (e.g. `za{1,3}?` on
   "zaa": lazy (0,2), possessified (0,3)) on subjects the archived
   sweep could not generate — probe_possess.py's random-subject
   alphabet "abcd " omits the prefix character `z`, so every
   z-prefixed pattern was swept essentially without its prefix. The
   full 3,726-row possessifiable population (both preferences,
   conjunct live) re-swept with targeted repetition-heavy subjects: 0
   counterexamples both families — the headline soundness HOLDS under
   the fixed instrument. No sharper v2: there is no population to
   recover. Frank additionally ruled the 20 cells join the .rxt corpus
   as oracle-verified guards (the cells a regressed lazy conjunct
   would miscompile).

Why: recorded because five of the six change what the [M4.6]
implementation lane builds (the flags surface most of all), and because
ruling 6's premise was corrected DURING the ruling — the decision log
should show the number Frank actually ruled on.

Revisit-when: the §4.4 bench moves K (expected, ruled anticipatable);
module `assertions` lands multiline (ruling 5's gate becomes live-fire);
a real population appears that the lazy conjunct declines wrongly
(none measured today).

**RULING-5 ADDENDUM (2026-08-18, thirty-third session, from the R30
panel on the assertions design — manager-applied at merge per the
design's Q7).** Ruling 5's LIVE-check requirement is NECESSARY BUT NOT
SUFFICIENT as shipped: the gate reads `cx->mods.multiline` at VERDICT
time (src/opt/possessify.c, called post-parse), which is the parser's
END-OF-PATTERN state — while `(?m)` is SCOPED. Measured on both oracles
(5-cell table, assertions_design.md §8.1.1, archived
out/d475_scope.txt): `(?m:a{0,4}$)` and `(?m)a{0,4}$(?-m)` restore
multiline to off by pattern end, so the verdict-time read EXEMPTS a `$`
that IS multiline — a lost-match miscompile that arms the day the `m`
letter is accepted. Dead code today (the field has no writer — `(?m)`
refuses), so nothing shipped is wrong; the CURE is ruled by the design:
multiline resolves AT PARSE TIME onto the `$` node (flag vs node-kind
spelling is open question Q8, Frank's lean the flag with the mrl.c
exhaustive-switch controls either way), making the gate scope-correct
by construction, landed in the design's wave A while `(?m)` is still
refused (provably behavior-preserving, byte-identity-checked). The
ruling-5 TEST OBLIGATION WIDENS accordingly: the multiline wave's gate
test must include the SCOPED cells above, not only the leading-`(?m)`
shape ruling 5's wording names — that shape is the one the shipped code
happens to get right.

**RULING-5 ADDENDUM, LANDED NOTE (2026-08-19, thirty-fourth session,
merge e609a8c).** The cure above is BUILT, per D62's flag ruling (which
closed the Q8 the paragraph above still calls open): `Ast.multiline` is
resolved at parse time onto the node, possessify's `first_of` reads the
node and lost its pass-wide multiline parameter entirely, and §8.6 is
made STRUCTURAL — `ParseMods` is an incomplete type outside
`src/parse/`, so a post-parse read of scoped modifier state is a
compile error, not a discipline rule. Landed in [M6.2] wave A while
`(?m)` is still refused, provably behavior-preserving (byte-identity
gate `tests/codegen/run_endvar_identity.sh` + the manager's independent
pre-wave-compiler diff, 992/992 compiled patterns identical, 0
status changes). The widened test obligation (scoped cells + the
permanent flag-reader sabotage, D62 controls 1–2) still lands with the
multiline wave (wave C), where the flag can be true and those rows can
go red.

## D48 — scripts are tested ON CHANGE, not per suite run (Frank, 2026-08-16, twenty-sixth session)

Settles the queued ruling from the twenty-fifth session: does
scripts/test_watchdog.sh join `make test`? It does not. Scripts like
watchdog are independent instruments — a suite run exercises them
incidentally at every gen_run site anyway, and re-validating an
unchanged script 16 ways per `make test` buys nothing.

The mechanism (Frank sketched it; the derived form is his second ask):
**scripts/Makefile with ONE pattern rule and wildcard auto-discovery.**
A script's self-test lives at `scripts/tests/<script-full-filename>.test`
and produces `<script-full-filename>.testreport` depending on BOTH the
test file and the script — so the test re-runs exactly when either
changes, and `make testscripts` (top level, opt-in like `make strict`,
NEVER part of `make test`) is a no-op otherwise. The stem carries the
script's full filename, extension included, which is what lets one rule
serve `watchdog` and a future `mk_d27_cell.sh` with zero per-script
Makefile lines.

Two properties are load-bearing and were validated in the failing
direction at build time:
- `.DELETE_ON_ERROR`: a red run must leave NO report — a stale green
  report satisfying the dependency is a control that silently stopped
  controlling (this project's recorded check-design failure mode).
  Verified: a deliberately failing probe test left no report and failed
  the make.
- The self-test bounds its own runtime with coreutils `timeout`
  internally (watchdog.test must never be bounded BY watchdog — a
  control must not share a mechanism with what it controls); the
  recipe's outer `timeout 600` is only the harness backstop.

Why: a future reader will ask why the watchdog's 16-case self-test is
not in the suite that everything else joins, and why scripts/ has its
own Makefile in a plain-GNU-make repo (D2: it IS plain make, delegated
to, not recursed into by default).

Revisit-when: a script's self-test needs an oracle or corpus `make test`
already builds (the delegation would then need ordering); or the .test
population grows enough that `make testscripts` deserves a suite-style
summary line.

### D48 addendum 1 — the remover's tests run in `make test` too (manager, 2026-12-23, review r320)

- **RULING.** `scripts/tests/scratchprune.test`, `tmpdir.sh.test` and `wtprune.test` are a section of `make test` (`test-remover`), and of `make testscripts` as before. D48 stands for every other script.
- **Why.** D48 keeps a script's test out of the suite because an unchanged script needs no second test. These scripts delete files (D226), and no other run would notice a break: an edit to `scripts/saferemove.py` landed unseen as long as only `make testscripts` ran the test, by hand.

## D47 ADDENDUM — F-1 ruled: K does NOT vary per-quantifier in v1; the clamp is DEFERRED to its own row (Frank, 2026-08-16, twenty-seventh session, on the R25 panel)

The counter-K design note proposed a downward-only per-quantifier clamp
on K (K -> 1 where the emitted-copy product would exceed
PCREC_MAX_VM_REPLICATION_PRODUCT) as "what makes counter-K K22's real
fix". The R25 panel found it collides with eng_brep_design.md §4.5's
paneled "K must not become a per-pattern heuristic in v1" (R25 D1,
BLOCKER) and that, as first specified over the ancestors-only running
product, it does not even discharge K22 (R25 E1, BLOCKER) — a
whole-subtree bottom-up product is required, which the lane then
respecified and PROVED by arithmetic probe (clamp_arith.py: towers
d=18/30/35/40 collapse to product 2).

RULED: strict §4.5. K stays ONE per-artifact constant in v1
(PCREC_DEFAULT_UNROLL_K = 8, D47.2), no per-quantifier variation of any
kind. The clamp — algorithm, probe, and residuals — moves whole to the
new plan row [ENG-CLAMP] (boonies-queued). Frank's stated rationale,
recorded because it is the project's queue discipline in one line:
do not overcomplicate current work that can be pushed off to a
different item CLEANLY — and this deferral was shown clean on three
measured facts: (1) plain counter-K already serves every motivating
shape (single-level large counts, and realistic nested shapes whose
counts exceed K engage the loop per level with no clamp); the clamp's
sole rescued population is degenerate small-count towers, which D22
scopes to fail-honestly — already delivered by K22's interim guard in
0.12 s; (2) adding the clamp later only moves patterns refused -> 
compiled, the safe direction, so nothing shipped changes out from under
anyone; (3) the rung is otherwise unaffected (the note's §11 residual 7
states this and the panel verified it).

Consequences applied with the ruling: acceptance cell 2 (towers compile)
is WITHDRAWN from the counter-K landing; tests/vm/run_vm_tests.sh's K22
block keeps asserting refusal (R25 C1's rewrite is no longer needed —
the site stays as-is); the clamp sabotage rows and clamped/unclamped
differential cells drop from the landing's surface; known_issues.md K22
is CLOSED (hang half: the interim guard, landed; compile-these-shapes
half: re-homed as [ENG-CLAMP]'s charter, not an open bug — the record's
"counter-K is the real fix" claim was refuted by the lane regardless of
this ruling, since at K=8 every tower count sits below K and replicates).

Revisit-when: [ENG-CLAMP] opens (a user needs a small-count tower to
compile, or the later row's bench asks for adaptive K with a measurement
behind it). Its charter carries the lane's finding that the PRODUCT rule
is the right mechanism and the shape rule is not (the shape rule
over-clamps `(a(b|c)?){0,4000}` — a nested A_REP that multiplies
nothing), plus the {1,2}-tower residual (mandatory+optional phases must
merge into one loop with a runtime ctr>=m test to collapse those).

## D47 SECOND ADDENDUM — F-2 ruled: the uncharged forward work gets its OWN bound (settlement 4); plus a pre-release ABI rider (Frank, 2026-08-17, twenty-eighth session, on the R25 §7 arc)

The counter-K lane's §7 arc established (R25 findings 24-29, twice
verified) that the step budget is blind to frameless forward work in
four emitted shapes — possessify deleted the METERED half (retreats)
while keeping the unmetered half (re-scans), so the meter counted a
proxy for the work and the optimization deleted the proxy. The verified
redesign (counterk_design.md §7.4, "charge what the fail label does not
see") meters that work; §7.5 laid out four settlements for WHERE the
charge lands, every one leaving the same tolerance number to pick.

RULED: **settlement 4.** The forward work gets its own bound beside
frames and trail — its own `rx_info` field and its own `RX_ERR_*` code
(a third capacity, DD-2's "different failures, different diagnoses"
applied once more; the settlement came from the R25 verification pass,
not the lane, recorded as provenance). Frank's stated rationale: the
meter must see the FULL work ("we need to consider the full budget") —
settlements 2 (engine-dependent charging) and 3 (do nothing/disclose)
are rejected on that ground; between 1 and 4 he took 4 as recommended.
Consequences: the step budget keeps its exact current meaning and unit
(a step = one backtrack resumption); every existing step-budget pin
stays untouched; finding 27's unit/frozen-field question evaporates
(nothing is scaled into an existing counter); the refusal tells callers
WHICH kind of work blew up. The DEFAULT VALUE of the new bound is the
relocated tolerance judgement (R25 29: a default near 10^9 puts the
ordinary-linear-match boundary at ~1 GB; the measured ~16:1 work ratio
implies ~1.6x10^7 and a ~16 MB boundary) — it RETURNS TO FRANK as an
explicit one-liner at implementation, per the F-2 package's standing
term. Nothing about the ruling picks that number today.

RIDER (Frank, same conversation): pcrec is PRE-RELEASE — until the
first release, API/ABI changes are ON THE TABLE, including surfaces
previously labeled final/frozen (the D44.5 rx_info struct; D42.3's
rx_matchfn type), and Frank likes CONSISTENCY. Specifically re-opened:
the bare `<prefix>_match` collapse of give-up to −1 (the sole
deliberate exception to the distinct-codes contract, forced only by
the frozen typedef). The counter-K lane is tasked to work through
whether the bare match carrying the same distinct negative codes as
`<prefix>_match_caps` has any real cost beyond the typedef (the
composition-primitive angle), and return a RECOMMENDATION one-liner to
Frank rather than deciding silently. "Final" labels on pre-release
surfaces are hereafter read as "stable absent a reason", not immovable.

## D49 — the UNIFORM negative-code contract for `rx_matchfn` (supersedes D42.3's −1 collapse), and the work bound's bring-up default (Frank, 2026-08-17, twenty-eighth session)

Two rulings taken together at the counter-K build-phase gate, on the
lane's §10.5 analysis (counterk_design.md, R25 lineage).

**1. UNIFORM CODES.** The bare `<prefix>_match` carries the same
distinct negative codes as `<prefix>_match_caps` instead of collapsing
every give-up to −1: `ret >= 0` match end, `-1` no match, distinct
codes below −1 for typed give-ups (RX_ERR_STEPS, RX_ERR_FRAMES, and
RX_ERR_WORK when settlement 4's bound lands). `rx_matchfn`'s `< -1`
space is PARTITIONED into a give-up block and an abort block with a
NAMED floor; design_callout_abi.md F2's `__builtin_trap()` obligation
is respelled against that floor instead of the literal −1. This
SUPERSEDES D42.3's collapse (its own re-open trigger — a composition
customer — never fired; the pre-release ABI rider, D47 SECOND
ADDENDUM, is the independent ground). Rationale, from the lane's
verified survey: the typedef is BIDIRECTIONAL (embedder-written
callouts today have no legal spelling for "I gave up" — anything below
−1 traps the process); the composition hole let an inner give-up read
as a path failure, so an outer match could report an ANSWER where a
bound blew; and the cost is verified minimal NOW — zero generated
files contain the trap line (module `callouts` has no producer,
emit_vm.c:131/2562), so the codegen that must change does not exist
yet. Cost accepted with eyes open: `< -1` stops being reserved whole
for a future abort semantic; getting the partition wrong pre-release
costs a renumber and nothing else. Conforming edits owed (travel with
the counter-K build): match_api_m4.md §1/§3.1, design_callout_abi.md
F2, and the emitted eleven-line give-up comment block
(emit_vm.c:3137-3147), which settlement 4 forces open regardless.

**2. WORK BOUND DEFAULT ≈ 10⁹ units.** The new bound's bring-up
default sits at the ~10⁹ end (ordinary single-pass linear-match
boundary ~1 GB of subject; catches the possessify quadratic at
n ≈ 45,000, ~1 s of work). Basis: the failure-direction asymmetry —
too high costs diagnostic-path time, too low refuses ordinary
large-subject matches on the shipped path, which is the worse error.
Bring-up value in the same sense as the step budget's 1,000,000:
[M4.6] calibrates it against measurement (D12's posture).

MANAGER-ACCEPTED alongside (conventions, individually re-openable):
the §10.5.3 spellings — `rx_info.work_budget` (−1 = none),
`RX_ERR_WORK` (value unpinned; shares the negative block with ASK 5's
RX_ERR_TRAIL, landing order decides), `RX_INTERNAL_WORK`,
`VM_DEFAULT_WORK_BUDGET` in emit_vm.c (NOT limits.h, per limits.h's
own inclusion rule — the lane's correction of the manager's brief),
`PCREC_WORK_BUDGET_DEFAULT/NONE`, CLI `--work-budget=N`, and ONE
existence gate in v1 (`--fno-step-budget` suppresses both counters;
the tests/vm no-counter pin stays true as written; splitting later is
additive).

## D50 — exact DFA islands deferred out of M4.6, evidence-gated (Frank, 2026-08-17, twenty-eighth session, on the M4.6 scoping sweep)

engine_m4.md §6.3 designed and scheduled strength-1 exact islands for
M4.6 — before the [ENG-BREP] ladder existed. The scoping sweep's
finding: possessify.c/revdet.c now deliver much of the same
frameless-execution win VM-internally for loop shapes, so the island
emitter's marginal value dropped; its remaining distinct value is
running arbitrary capture-free FRAGMENTS (not just loops) as DFA
tables. RULED: defer to new plan row [ENG-ISL], gated on measured
evidence ([BENCH-1] floors or [ENG-PGO] profiles showing hot
VM-fallback fragments) — the [ENG-ABS] pattern, applied again. The
design stands unbuilt and annotated in place; the atomicity analysis
islands need is eng_brep_design.md §2.2's corrected rule (reusable,
per the sweep — not a new analysis). M4.6 is correspondingly leaner:
calibration, K23, the bench sibling, RX_HYBRID_MIN/trie-switch
measurements, D46 prefilter close-out. Revisit when the gate's
evidence exists or if M4.6e's measurements surprise.

## D51 — the three K23-arc rulings: MRL adopted, the prefilter-window ceiling in v1, step default 500M (Frank, 2026-08-17, twenty-eighth session)

Taken together on the R26-verified K23 design note (docs/design/backtracking_vm/
k23_impl/k23_design.md, ACCEPTED) and [M4.6a]'s calibration measurement
(docs/design/backtracking_vm/m46a_impl/). All three build at [M4.6d].

**1. MRL PRUNING ADOPTED as K23's fix of record.** The compile-time
minimum-remaining-length bound, cut-before-push, lattice-rounded per
R26 E1; evidence bar at adoption: 1,059 differential cells / 0
disagreements on a stride+residue corpus whose sabotage arm proves it
sees the failure class; soundness proven preference-blind (the bound
is a language property — it bounds EXISTENCE of an accepting
continuation); ≤2% throughput at full clamp density. Residuals stand
as §9 states them; the revdet rung's backwards-walk lattice argument
must be RE-MADE at build (prediction 6, the expected E1-recurrence
site, in the build charter). Closes K23 and retires the ratchet
resident when built.

**2. RULING 6: the PREFILTER-WINDOW CEILING ships in v1** —
min(n, win[0][1]) as the clamp ceiling (the suffix residual disappears:
1 step at suffixes 0-40, prototyped) — WITH the three obligations as
HARD GATES on the build: (a) no-prefilter entries default to the
subject end; (b) the start++ retry staleness is PROVED impossible
structurally or the window is RECOMPUTED on retry — a stale window is
too SMALL, the UNSOUND direction (deletes real matches; the two-match
demonstration is in the R26 verification section), and 0-firings-in-99
-trials is explicitly not a discharge; (c) the D46 stamps state which
ceiling form is active (--engine=vm falls back to subject-end and
keeps the suffix curve — disclosed, not discovered).

**3. STEP-BUDGET DEFAULT: 500,000,000** (was the 1M bring-up
placeholder), landing WITH [M4.6d] post-MRL so the K23 known_fail
resident does not flip beforehand. Rationale: D49's own
failure-direction asymmetry applied consistently — at the measured
~0.5 steps/byte for ordinary capturing-alternation shapes, 500M means
both budgets tolerate ~1 GB of ordinary subject (parity with the work
bound's ruled ~10⁹); too-low refuses ordinary large-subject matches on
the shipped path, the worse error. Cost accepted with eyes open:
worst-case honest-refusal delay on a pathological input ~10 s at the
measured ~50M steps/s (DD-2 is robustness, not a latency guarantee).
The 20M measured-conservative option is recorded as the road not
taken (m46a's proposal table). [M4.6a]'s calibration posture applies:
a bring-up-calibrated value the project can move again with evidence.

## D52 — pcrec-bench: the comparative benchmark is a SIBLING repo; mandate expanded to cover both (Frank, 2026-08-17, twenty-ninth session)

Frank ruled the competitive-bench direction into a separate repository,
~/pcrec-bench (seeded same day: APPROACH.md charter + CLAUDE.md, no build
work until pcrec's scale work completes). Four founding principles, his
words distilled: (1) a LARGER test set than usual microbenchmarks —
backrefs, the full feature spread, and the difficult classes (the K23
ambiguous-decomposition family among them); (2) standardized per-testee
OUTPUT ARTIFACTS compared STATICALLY offline — pcrec's own artifact is
just one testee file among the others; (3) favor OPEN SOURCE testees so a
win on a case can be answered by reading the winner's source; (4) AGREED,
VERSIONED test sets, and testees as (engine, version, build-config)
triples — pcrec itself appears as several (scalar vs simd, engine modes,
options).

Boundary decisions that travel with it: pcrec-bench is NOT pcrec's
regression gate (compare/ floors stay here, guarding our changes);
dependencies live in pcrec-bench, never here (D2/R5-Q1 posture
preserved); pcrec-bench pins pcrec by tag/commit like every other
testee. The repository-scope MANDATE in CLAUDE.md now names BOTH
directories.

Grounding measurement from the same conversation: libpcre2 is NOT a
terminating oracle in the K23 hazard band (grep -P on (a{1,3}){65} at
L=80: "exceeded PCRE's backtracking limit") — same exponential class as
python re, honest refusal instead of a hang. A linear-time engine
(RE2 / rust regex) is the terminating-oracle candidate, adopted as an
OPTIONAL PC-3-shaped third tier AT NEED (next hazard-band corpus), never
a make-test hard dependency. The derived-law-plus-induction method (the
d27k23 corpus) remains the strongest position when paired with one.

Revisit when: bench build work actually starts (rule APPROACH.md §8's
open questions first); or if the bench's differential sweeps start
producing upstream findings faster than the manual flow absorbs them.

**D51 ADDENDUM (Frank, 2026-08-17, twenty-ninth session, at the [M4.6d]
landing): the +8% shape ACCEPTED AS-IS.** Ruling 1's "<=2% at full clamp
density" was the ADOPTION EVIDENCE BAR, measured on the design note's
three dense shapes — not a per-shape ceiling on the shipped
implementation. The build's wider sweep found the cost distribution's
tail: `([a-z]{2,4}){2,8}b` at n=40 — short subject, high bound-site
density per unit of matching work — costs up to ~+8% total (clamp arm
+4.2–8.3% across three independent pinned runs, three-arm instrument
with a placebo arm; the placebo is why the number is trusted — a naive
two-arm read reported +28% on a control row where the VM never runs,
pure code layout). Accepted with eyes open, D51's own style: the
clamp's worst case is bounded and small on a shape class that completes
in microseconds; the unclamped worst case is exponential (and is what
makes ruling 3's 500M default safe to ship); the DFA path is untouched
(byte-identical emission for rung-free patterns, 896-pattern check);
`-fno-length-prune` and the `<PREFIX>_VM_PRUNE_CEILING` stamp make the
lever visible and reversible per artifact. Emitted-C growth 3.7–10.9%
noted as a known cost. The residual is chartered to shrink at
[ENG-THIN] (analytic per-pattern/per-site step-law gating; exemplar-
statistical tuning linked to [ENG-PGO]) — soundness-free by
construction, so deliberately NOT a gate on this landing. Revisit when:
[ENG-THIN] measures, or a real workload surfaces the site-dense class
at long-subject scale (which would change the microseconds argument).

## D53 — [M4.6e]'s two MEASURED-NO dispositions: no RX_HYBRID_MIN, no trie-factored VM alternation switch (manager, 2026-08-17, twenty-ninth session, on the m46e lane's measurement)

Both of engine_m4.md §12 ASK-6's candidates were measured on real
emitted artifacts (three independent pinned runs each, per-core
occupancy checked first; archived docs/design/backtracking_vm/m46e_impl/) and NEITHER
was built. (1) RX_HYBRID_MIN is refuted on its own VARIABLE: the
hybrid-vs-VM-only crossover is a function of MATCH OFFSET
(single-to-low-double-digit bytes; the VM's start++ retry pays a full
call per candidate position while the hybrid's two DFA passes are a
flat ~80ns tax), not subject LENGTH (§6.2(b) predicted low-hundreds of
bytes) — and a length threshold generous enough to catch the 60-byte
regime would REGRESS bench case (i) itself, whose real buffer sits past
the offset crossover (hybrid 65% faster there). No length branch can be
right; an offset branch cannot exist (the offset is unknown until
searched). (2) The trie-factored first-byte alternation switch is real
but narrow — +3-18% on constructed shapes, eligible for 22/347
capture-bearing corpus patterns, absent from every capture-bearing
bench floor — declined under D18's earn-its-axis against the full cost
of a new selection axis (D46 stamp+force + sabotage row per the
established precedent). Revisit-when, both: [ENG-PGO]/bench-class
evidence surfaces a real customer (the D50 evidence-gate shape); or the
start++ retry loop is ever vectorized, or [ENG-ISL] builds (DFA
islands lower the VM's per-attempt cost) — either moves the offset
crossover and deserves a re-measure.

**D53 ADDENDUM (Frank, 2026-08-17, same session): the refutation's
boundary.** D53 item (1) kills the RUNTIME branch only — no search-time
test can know the match offset before searching. It does NOT refute a
GENERATION-TIME statistical choice: the offset DISTRIBUTION of a
workload is a static fact an exemplar file exposes ([DD-13]'s exemplar
file references are the designed carrier), and [ENG-PGO] may use it to
pick the default entry per pattern — preferably in the pure form
(build both variants, run the exemplars, keep the measured winner,
which also absorbs the per-attempt-cost wrinkle that made one shape
lose at every offset). Mixed/unknown workloads route to OS-0's named
entry points (both emitted, caller chooses statically). Engine
selection thereby becomes [ENG-PGO]'s SECOND named customer, alongside
[ENG-THIN]'s clamp-cost tuning.

## D54 — [OPT-ALTCLS]'s pinned close: stage 3 MEASURED-NO (guard does not merge, not even denied-by-default), Cell A's -15% superseded by -7.61% (manager, 2026-08-17/18, thirtieth session, on the altcls lane's pinned run)

The row's own decision-grade instrument (docs/design/altcls_pinned_impl/,
best-of-9 x 3 interleaved rounds, mpstat-verified quiet box) settles two
open items.

**Stage 3 (FIRST-set entry guards) is MEASURED-NO and does NOT merge —
not the implementation, not denied-by-default.** The prototype
(`src/opt/firstset.c`, `src/gen/emit_vm.c`'s `vm_alt_guard`) was built,
correctness-validated (0 divergences over ~48k pcrec-vs-pcrec
differential cells), and measured under three cells: default engine on
the row's own quantified-keyword shape (no benefit distinguishable from
round-to-round noise), `--engine=vm` on the identical shape (a real
~11x, confirming the dev-grade signal), and a purpose-built shape with
the alternation NOT at the pattern's start — the one structural
candidate for "default routing, weak prefilter coverage," since
`select_engine.c`'s `fit.prefilter` derivation has no
pattern-shape-dependent path to false under auto selection today, only
explicit flags (also no benefit; guard-on/off medians overlapped within
noise across all three rounds). No cell under DEFAULT (real-caller)
routing showed a benefit. The ~11x win is real but confined to
`--engine=vm`, a comparability/debug facility (DD-8/R21 E-6), which
does not on its own justify a new selection axis plus the full D46
stamp+force+sabotage apparatus on the default path — D53's own
precedent (the m46e lane's trie-switch decline) is exact here down to
the shape of the argument. RULING: the guard/firstset implementation
does not merge, not even denied-by-default — a denied-by-default
facility with no default-path customer still buys a permanent
maintenance surface (D46 stamp, force flag, sabotage row, CLAUDE.md
prose) for a facility nothing calls. It survives in git history (branch
lane/altcls, commit `a07a87c`, reverted at `8b5acb4`) and is
re-derivable from the archived measurement record rather than kept live
in the tree. Revisit-when: (1) M6's VM-mandatory constructs (backrefs,
lookaround) land, where the capture-erased prefilter becomes an
OVER-approximation and VM cascade reject-traffic rises for a reason
this measurement could not exercise — SHARPENED (Frank, 2026-08-18,
same session): the observable quantity is INTERIOR choice-point
reject traffic. Today the prefilter is EXACT for the shipped tier
(the erased forward+reverse pair proves a full match exists before
the VM runs), so even interior alternations see mostly-accepting
arrivals — which is WHY all three cells measured no benefit, Cell C
included; and backtrack re-arrivals skip an entry guard regardless
(resumption enters at the next branch, not the top). The guard's
real customer appears exactly when the prefilter turns approximate
and starts admitting candidates that fail INSIDE the VM; (2) `--engine=vm` becomes a
supported deployment path rather than a comparability facility; (3)
[ENG-PGO]/bench evidence surfaces real guard-eligible cascade traffic
under the default engine.

**Cell A: stage 2's -15.0..-15.6% figure is SUPERSEDED by -7.61%
(confirmed direction, corrected magnitude).** The design-evening probe
behind the original figure was session-scratch with its exact pattern
and subject construction never archived. The row's own re-measurement
obligation ("re-run under the row's own D35-archived instrument at
build") surfaced a real instrument bug on its first attempt — the
reproduction pattern was non-capturing and silently routed to the pure
DFA engine, where minimization makes the factored/unfactored artifacts
BYTE-IDENTICAL (verified by diff), so that run's ~0% delta was two
copies of one program, not a finding about stage 2. Corrected to force
VM routing, the pinned re-run measures -7.61% (n=27, stdev 0.226us on a
~47.2us mean, clean non-overlapping distributions against the
unfactored arm) — real, reproducible, and in the claimed direction, at
roughly half the original figure's magnitude. A supplementary
capture-placement variant (whole-match capture outside the loop vs.
inside it) moved the number to -9.6% without closing the gap fully.
RULING: -7.61% is the number of record for the [OPT-ALTCLS] row; the
-15% figure is not further chased — the two untried variables that
could close the remaining gap (a `--engine=vm` reproduction removing
the hybrid prefilter's own dilution of the effect; matching the
original probe's exact, never-archived subject shape) are recorded in
the archive as the next step if this cell reopens, not as open work.

Revisit-when (Cell A): the two untried variables above, if a future
session has reason to chase the remaining gap; otherwise none — the
row's throughput claim is settled at -7.61%.

## D55 — SR-8's consultation deliberately deferred to the first VM_ONLY producer; a tripwire guards the gap (manager + m47a lane, 2026-08-17/18, thirtieth session, [M4.7a])

**Decision.** The lowering-time engine-capability CONSULTATION [SR-8]'s
row describes (a check in src/opt/select_engine.c that reads the
registry's `engines` column and forces/refuses accordingly) is NOT
built ahead of a producer. Every VM_ONLY-masked RS_MODULE row in
registry.c lacks a producer today (confirmed by reading every module
file in src/parse/ at [M4.7a]), so the parser's existing "requires
module 'X'" refusals for `\1`, `(?>...)`, etc. are genuinely
module-ENABLEMENT refusals, not engine-capability ones — there was
never a parser-side engine check to relocate, and SR-8's row's
original premise (written before the VM existed) does not hold in the
shipped code. In place of the consultation,
tests/registry/registry_check.c's `check_engine_capability_tripwire`
asserts the fact that makes deferring it safe: every RS_MODULE row
whose `engines` mask excludes ENGM_DFA has no wired ATOM-position
producer (51 rows, exact count; class-position ports are excluded
because a backref inside a class is impossible — FIX-3/K13 — so cport
there is base-grammar machinery, never a module producer). Its failure
message names building SR-8's consultation in select_engine.c as the
required next step.

**Why.** [M4.7a]'s first pass built the consultation early — a second
EngineAnalysis in select_engine.c reading Ctx.vmonly_seen/pos/why,
unit-tested with a hand-built Ctx standing in for a producer that does
not exist. Reverted on manager review before merge: zero producers
means zero customers (D18's earn-its-axis, OS-0's deferred-by-design
precedent, D53's measured-no dispositions — the standing discipline
against unpopulated machinery), and the hand-built-Ctx test is a
control sharing a source with what it controls: it proves the plumbing
runs, not that a real producer's contract (what position does it
report? what "why" text? does it need a Ctx-level flag rather than an
AST-level one?) matches what was guessed at sample size zero. The
first VM_ONLY module (an M6 candidate — backrefs, lookaround,
atomic-groups, ...) shapes that contract from its actual need — which
per the [M4.7] design notes includes the per-PATTERN split (finite-
language backrefs determinize away; the consultation must read the
POST-pass tree, not parse-time verdicts).

**Sabotage validation:** a dummy atom-position producer wired onto the
atomic-groups row in a scratch build fired the tripwire BY NAME and
independently moved check_class_ports' pinned atom-port count 23→24 —
an unplanned second confirmation the sabotage reached the binary.
Reverted; zero diff confirmed before commit.

**Revisit when:** a module wires the first VM_ONLY producer
(aport.kind moves off PORT_NONE on any of the 51 rows). The tripwire
then fails by design, and its failure message is the trigger to build
SR-8's consultation — designed against that producer's real
requirements rather than a synthetic one.
## D56 — a compile-side resource cap may count what a stage SPENDS, not only what it emits ([M4.7b], 2026-08-18)

**Decision.** `PCREC_MAX_SUBSET_ELEMS` joins limits.h as a bound on the
COMPILER's own working set — total NFA-state-list elements interned by the
subset construction — alongside caps that until now all bounded the ARTIFACT
(state counts, table entries, emitted nodes, replication factors). And a
library-side corollary: every allocation on the compile path reports through
`ctx_nomem()` and none of them calls `abort()`.

**Why the new axis.** Every existing cap in that file is grounded in emitter
cost (R1 A-3) — how big the generated C is, how long gcc takes on it. K7 is the
case where those are silent by construction: unanchored `a{20000}` builds
20,001 DFA states (a twentieth of the 32000 cap) whose state-SETS average
10,000, so it spends 845 MB and 63 s and COMPILES, and the artifact it produces
is unremarkable. A cap on what is emitted cannot see a cost paid before
emission. The number is derived from the test corpus's measured maximum
(24,050,003, `((a)|bc){0,4000}d`) doubled, not from a target — the entry
records the measurement, the cost at the ceiling, and what it narrows.

**Why the narrowing is accepted.** Exact repeats above `a{9795}` now
refuse where they used to compile (bisected: `a{9795}` compiles,
`a{9796}` refuses). This is a real behaviour change and it is
deliberate: those compiles cost 63 s (n=20000) and 154 s (n=30000),
and D45's own standard says a compile needing that much is a failure
rather than a slow box. The boundary for this family already existed
at 65535 (the state cap); the budget moves it and does not invent it,
and the refusal reuses the existing "too complex for the DFA engine"
wording per D26 rather than opening a tier.

**The lever, and the point past which it stops being one.** A
vendored user who needs the old boundary raises the number, and
limits.h prices three points, each measured with the budget removed
(which for this family IS the pre-lane compiler, since the nfa.c fix
does not touch exact repeats): 205,000,000 restores `a{20000}` at
845 MB and 63-99 s; 460,000,000 restores `a{30000}` at 1.87 GB and
109 s; and above roughly 500,000,000 the budget STOPS BINDING
entirely — the pre-existing 32000-state cap takes over, which is
where `a{65535}` refuses, at 2.1 GB. There is nothing to buy beyond
that point, and that saturation is the part a reader could not have
guessed: raising the number buys repeat count only as its SQUARE ROOT
(2.2x the budget for 1.5x the reach), until it buys nothing at all.

**Why abort() had to go, and why the blast radius was small.** pcrec is a
LIBRARY. A caller who sets a memory limit does so precisely to survive a bad
pattern, and `abort()` in an allocator wrapper kills that caller's process with
no diagnostic — K7's own entry calls this the worst failure on its list, worse
than the SIGKILL it was filed for. The conversion was cheap because
`compile_driver`'s error path already frees wholesale: `job_cleanup` releases
the arena and every Job-owned array, so a longjmp from any allocation site
leaks nothing. Only `pcrec_minimize_dfa`'s five local tables are not Job-owned,
and they free by hand before failing. Two aborts stay, deliberately:
`DFA_INVARIANT` (a "cannot happen" check, not an allocation failure) and
`syntax_dump.c`'s detached `StrBuf`s (no compile, no `pcrec_error`, nowhere to
report).

**What was REJECTED, and it is the part worth remembering.** A third bound — a
closure-WORK countdown charged per NFA-state visit — was built, wired and
measured during this lane, because three shapes in K7's own repro list still
exceeded 20 s of CPU. It was reverted unbuilt-upon: `a{0,25000}` spends 300,024
closure steps against a corpus maximum of 240,508,032, so no achievable budget
catches it, and per-stage timing then showed the 15 s was in
`pcrec_minimize_dfa` (now K25), a pass this accounting does not and should not
reach. Shipping it would have added a limit, a Ctx field and a decrement in the
compiler's hottest loop for a bound nothing trips — unpopulated machinery, the
same call D53 and [M4.7a]'s reverted socket made.

**Revisit when:** a legitimate pattern is MEASURED needing more than the
element budget (raise it with the measurement, and note the budget buys memory
quadratically in the repeat count, not linearly); or K25's minimization cost is
fixed, at which point `tests/resource/`'s 45 s CPU budget should come back to
~10 s, which is what the construction side alone needs.

## D57 — rx_info's struct-TAG spelling is BLESSED as the contract; the design's bare typedef is dead (Frank, 2026-08-18, thirty-first session, at the [M4.7g] close)

**Decision.** The emitted reflection structure keeps its shipped
spelling: `struct rx_info { ... };` with
`extern const struct rx_info <prefix>_info;` — a struct tag, no bare
typedef. The design sketch's typedef form (match_api_m4.md §5) is not
restored. This closes the open ruling carried since the [M4.4] freeze
(2026-08-14) and re-confirmed by the [M4.7f] spec lane.

**Why.** The collision is structural, not stylistic: under the default
prefix, the instance is the literal identifier `rx_info`, so a bare
typedef of the same name cannot coexist with it. The alternative —
renaming the instance (e.g. `rx_info_data`) to buy the typedef back —
would break every existing consumer and the test corpus for a purely
cosmetic gain, three days after docs/spec/match_api.md began stating
the struct-tag spelling as the as-built contract. Blessing the shipped
form costs zero code and makes the spec's §2/§6 text simply TRUE
rather than provisionally true.

**Consequence.** docs/spec/match_api.md's note that this spelling was
"still an open Frank ruling" is updated to cite this decision (folded
into the [M4.7g] panel fix pass); match_api_m4.md's §5 sketch keeps
its graduation-pointer flag as historical record.

**Revisit when:** a compat surface ([V-A]) or a binding generator
([V-B]) measurably needs a typedef'd name — that consumer can ship a
`typedef struct rx_info rx_info_t;` in ITS OWN header without touching
the emitted contract.

## D58 — encoding seam prelude before M6; encoding is PER-PATTERN (Frank, 2026-08-18, thirty-second session)

**Decision.** Three rulings from one design thread, made before any M6
work started (M6 remains the next milestone per the thirty-first
session's ruling; this inserts a prelude in front of it):

1. **Ordering: [M5-SEAM] → M6 → the rest of M5.** DD-12's residual
   seam (the per-encoding runtime header) is built NOW as a prelude,
   with the byte-identity backend only; M6 proceeds on top of it; the
   rest of M5 (UTF-8 lowering, \p{...}, DD-1 folding, the UTF oracle
   twin) follows M6. Chosen over full-M5-first (a large milestone that
   delays all M6 surface) and over M6-as-ruled-with-brief-discipline
   (which accepts a bounded retrofit of M6's encoding-sensitive sites
   and relies on discipline plus review alone).
2. **Encoding is a PER-PATTERN scalar.** One encoding per compile call
   (pcrec_options field + `--encoding`), never process- or
   file-global; mixed encodings in one compilation unit or binary are
   SUPPORTED BY CONSTRUCTION (self-contained artifacts, distinct
   prefixes, each embedding exactly one encoding's residual block).
   Recorded as requirement (8) on the DD-12 row.
3. **Seam scope** (path delegated to the manager per the D47.5 item-5
   precedent): `--encoding=byte` default with utf8 CLEANLY REFUSED
   until M5; the residual-header embed mechanism with the byte
   backend; `<prefix>_next_pos` as the first pulled entry (spec §3.1's
   find-all advance moves onto it, resolving that section's recorded
   byte-vs-character caveat); a codegen structural check that residual
   entries are never called from hot-loop labels; K27's fix rides
   (this is the emitter-touching wave known_issues.md scheduled it
   for), as does the stale D56 "VM engine arrives in M4" diagnostic
   text.

**Why.** Frank raised the concern that emitted `s+1` advances are
byte-encoding assumptions a UTF milestone would have to rewrite.
Checked against a freshly emitted artifact (this session): the hot
path has NO external advance loop to rewrite — unanchoredness is the
automaton's state-0 self-loop plus the memchr skip, and the reverse
pass is a plain byte walk — so under DD-12's architecture the emitter
is not rewritten for UTF under ANY ordering; UTF-8 is lowered INTO the
byte automaton upstream of the engine split, and engines stay
encoding-blind (also answered in-session: the seam is keyed off
encoding, emission off engine, and the axes never multiply —
N_encodings + N_engines, not N×N). The genuine coupling is the
enumerable RESIDUE: the §3.1 find-all empty-match advance today, plus
lookbehind's back-step, \G, and caseless backref comparison when M6
lands. Building the seam first means M6 lanes are born onto it and M5
later drops in the UTF-8 backend without touching M6 code. Honest risk
stated at ruling time: a seam with one backend is unvalidated until
the second arrives; mitigant: DD-12 enumerates the UTF-8 backend's
needs concretely (≤3-continuation-byte skips, self-synchronization,
bytes-forever offsets).

**Revisit when:** M5's UTF-8 backend lands — the second consumer is
the seam's validation event; any interface change it forces gets
recorded against this entry.

## D59 — module `named-groups`: sort `rx_info.groups` by NAME; its three rows reclassify VM_ONLY -> ANY_ENGINE instead of building SR-8 (namedgroups lane, 2026-08-18, [M6.3])

**Decision, part 1 (the sort key), SCOPED to today's table.** For every
row this module can produce today — `rx_group_entry.ref` is
NULL/empty, "the primary's own groups" (match_api.md §2's own wording)
— `rx_info.groups` sorts by NAME, byte-exact `strcmp` order, CASE-
SENSITIVE (measured, both oracles: `(?<name>a)(?<NAME>b)` is two
distinct groups under libpcre2 10.46 and python3 `re` alike, and stays
two distinct groups under `(?i)`/`PCRE2_CASELESS` — caseless affects
MATCHING, never name IDENTITY, so this module's duplicate-name check
and this sort both apply zero case folding). Measured against libpcre2
10.46 (tests/probes/probe_named_groups.c): `PCRE2_INFO_NAMETABLE`, the
construct this module's whole reflection surface mirrors, is ITSELF
sorted by name this same way (a 3-name pattern declared
`zeta`/`alpha`/`mu` by opening-paren order comes back
`alpha`/`mu`/`zeta`), which both confirms name-sort is the natural,
bsearch-friendly choice or PCRE2 would not use it for the identical
purpose, and removes any temptation to invent a pcrec-only convention
where an external precedent already exists and is trivial to reproduce
(`qsort` in src/gen/emit_dfa.c's `emit_info_def`, one comparator).

**The scoping matters and is deliberate, not an oversight**: `ref` is
the ABI's own reserved cross-pattern-reference dimension (match_api.md
§2 — "NULL/empty for the primary's own groups... its non-empty form is
a labeled insertion path that nothing in pcrec can produce today").
Once a producer for non-empty `ref` exists, the table's effective key
becomes the COMPOUND `(ref, name)`, not `name` alone — a future
producer choosing where a `ref`-bearing row sorts relative to the
primary's own rows is EXPLICITLY UNFIXED by this decision, exactly the
way `ref` itself was left unfixed until a producer needed it. Duplicate-
name detection stays PER-PATTERN regardless: two patterns can legally
declare the same name (disambiguated by `ref`, never refused), and a
single compile call structurally cannot see another compile call's
names to collide with in the first place. This decision fixes ONLY the
column this module actually populates.

**Decision, part 2 (the engine reclassification).** The three
declaring rows (`(?<name>a)`, `(?'name'...)`, `(?P<name>a)` — GROUP/
GROUP_T rows in registry.c) move their `engines` mask from `VM_ONLY`
to `ANY_ENGINE`, wired with `pcrec_ngport_declare`
(src/parse/mod_named_groups.c) as their producer.
`tests/registry/registry_check.c`'s `check_engine_capability_tripwire`
— D55's own tripwire, whose comment and failure message both say the
next step is "build SR-8's lowering-time engines-column consultation
in select_engine.c" — fired exactly as D55 predicted the day the first
VM_ONLY producer landed. SR-8 was NOT built. Instead: a named group's
AST is, after parsing, an ordinary `A_CAP` node — bit-for-bit what a
plain `(...)` group's AST already is, with the SAME numbering rule
(opening-paren order; a named group counts even under `(?n)`, which
suppresses a plain group's number, measured — probe step 9). No new
information reaches the AST that would let a hypothetical SR-8
consultation decide anything a plain-group-shaped analysis could not.
The PRE-EXISTING generic capture-forcing rule
(src/opt/select_engine.c's `forces_captures`: `ENGM_VM` whenever
`cx->want_caps && cx->ncap > 0`) therefore already sends every
captures-wanted, named-group-bearing pattern to the VM, and a
`--no-captures` build compiles it on the DFA exactly as it would a
plain group — verified directly (`--no-captures '(?<x>a)(?<y>b)'`
selects `ENGM_DFA`, both entries stamp `slot: -1`; the captures-on
build of the same pattern selects `ENGM_VM`). So `VM_ONLY` on these
three rows was never a fact about the CONSTRUCT — it was the M6.0
premise note's blanket default for every not-yet-analyzed M6 module,
carried forward unexamined until a producer forced the question.
`ANY_ENGINE` is the row's actual classification, and `qualifying`
(the tripwire's own population, previously 51) drops to 48 because
these three rows genuinely stop needing the guard, not because the
guard was loosened.

**Why not build SR-8 anyway, since a producer is now here?** D55's
own reasoning for deferring SR-8 was that a synthetic producer "proves
the plumbing runs, not that a real producer's contract... matches what
was guessed at sample size zero." Named-groups IS the real producer
D55 waited for, and its real contract turns out to need NO new
consultation at all — the existing capture-forcing rule already
answers the only question SR-8 would have asked for this construct.
Building unpopulated machinery to answer a question this producer does
not pose would repeat exactly the mistake D55's "Why" section
describes reverting. SR-8 remains owed to whichever FUTURE module
actually needs a general engines-column consultation (lookaround,
lookbehind's back-step, atomic-groups' cut semantics, and backrefs are
all live candidates — none is an ordinary A_CAP node, so none gets this
module's free ride).

**Revisit when:** a future VM_ONLY-masked module wires a producer whose
AST shape is NOT already covered by an existing forcing rule
(`forces_captures` or a future sibling) — that is the real trigger for
building SR-8, now with two data points (the deferral that held, and
the one construct that didn't need it) instead of zero.

## D60 — emitted UNIVERSAL constants unify under PCREC_*, per-prefix spellings DELETED, no aliases (Frank, 2026-08-18, thirty-third session)

**Decision.** Every emitted macro whose VALUE is artifact-independent
moves to ONE canonical, prefix-free spelling in the prefix-independent
ABI block (`PCREC_RX_ABI_H`): `PCREC_ERR_STEPS` (-2), `PCREC_ERR_FRAMES`
(-3), `PCREC_ERR_WORK` (-4), `PCREC_ERR_FLOOR` (-4), `PCREC_UNSET`
(`((ptrdiff_t)-1)`), and the D46 stamp BIT constants (the rung/strategy/
prune bit VALUES — the per-artifact OR'd masks stay prefixed). The
`<PREFIX>_*` spellings of these constants are DELETED, not aliased —
Frank: "I don't see the advantage on keeping them separate," consistent
with the two standing no-alias precedents (PCREC_ENC_BYTE, D58 era;
`<prefix>_span` retirement, D44.2). What STAYS per-prefix is exactly the
set whose values genuinely vary per artifact: `<PREFIX>_NCAPS`, the
budget macros, the stamp MASKS (`_VM_RUNGS`/`_VM_STRATS`/`_VM_PRUNES`),
`_VM_PREFILTER`/`_VM_PRUNE_CEILING`, and the feature stamps' per-artifact
values. The membership rule is intensional — "is the value a property of
pcrec's contract or of THIS artifact?" — and the implementing lane
enumerates the extensional list by grepping the emitter, not this entry.

**Why.** The give-up VALUES were already unified (D49); only the names
were prefixed, which made generic callers (the future single-entry
finder/dispatcher Frank sketched this session — `rx_find_search_fn`
returning an unknown artifact's entry — and [V-E] multi-pattern units)
spell a universal fact through an arbitrary artifact's prefix. PCREC_*
spelling per D38's naming addendum ("the native surface is uniformly
PCREC_*"; feature stamps set the emitted-artifact precedent). NOT RX_*:
that is the DEFAULT PREFIX's own uppercase, so RX_-spelled canonicals
would collide with default-prefix artifacts' macros and turn any
replacement-text drift into a -Werror redefinition error. Placement in
the guarded ABI block is forced by self-containment: no shared header
file may be required, so a unified definition must be EMITTED, and the
block is the once-per-TU emission mechanism whose byte-identity the
[M5-SEAM] cross-prefix check already enforces.

**Costs accepted**: spec §4/§5 re-quotes under the verification ledger;
codegen/stamp pin updates; the ABI-block identity check re-baselines;
the macro family's emission site splits (universal → block, varying →
per-prefix). Timing: a SMALL STANDALONE lane ([ABI-NS] plan row), before
[M6.2]'s first implementation wave lands so wave authors write PCREC_*
from birth; explicitly NOT part of [M6-READ], whose charter is "no ABI
change of any kind". The future finder work ([OS-0]) adds its
`rx_searchfn` typedef to the same block in its own later, deliberate
change — bundling was considered and rejected because [OS-0] has no
schedule.

**Revisit when:** the first external consumer appears (v1 boundary) — at
that point deletions of public spellings stop being free.

**ADDENDUM (Frank, same day): ENGINE constants join the set.** Spec §6
documents `rx_info.engine` as "1 = DFA, 2 = VM" with the values spelled
`ENGM_DFA`/`ENGM_VM` in an emitted COMMENT only — "no such constant is
#defined anywhere, so compare against the numbers." That is a universal
pcrec-contract namespace with no emitted names, exactly D60's membership
rule, so [ABI-NS] adds `PCREC_ENGINE_DFA` (1) and `PCREC_ENGINE_VM` (2)
to the ABI block (values pinned to today's stamped numbers — this names
the existing contract, it does not renumber it), rewrites the emitted
`.engine` comment to reference them, and re-quotes spec §6's engine
paragraph. The internal `ENGM_*` enum (src/opt/select_engine.c) stays
internal; the lane must NOT export that spelling — D38's PCREC_* rule
governs the emitted surface.

**MERGE NOTE (2026-08-18, at landing): the names PRE-EXISTED.**
lib/pcrec.h already spelled PCREC_ENGINE_DFA/PCREC_ENGINE_VM as enum
members of the pcrec_options.engine REQUEST axis (same values 1/2) —
this addendum was written without grepping the public header, and the
lane found the collision as a real include-order hard error. Resolution
(approved): the ruling's effect is ONE vocabulary for engine identity
across request (opt.engine) and outcome (info.engine); lib/pcrec.h's
two members became #defines byte-identical to the artifact's emission
(AUTO stays an enum member — no artifact twin), and the byte-identity
obligation between header and artifact gained its own permanent
both-include-orders codegen check. The other 13 names have no pcrec.h
twins (grepped individually at landing).

## D61 — the caps array's PRIMARY PREFIX is permanent: caps[1..ngroups] are this pattern's own groups, insertions APPEND (Frank, 2026-08-18, thirty-third session)

**Decision.** On any captures-on build: `caps[0]` is the whole match;
`caps[k]` is the PRIMARY pattern's own group `k` (its own left-to-right
numbering) for `1 <= k <= ngroups`; `ngroups <= ncaps - 1` (equality on
every build pcrec emits today). Slots above `ngroups` are RESERVED for
future insertion/composition mechanisms: a producer of ref-bearing
groups (match_api.md §2's "labeled insertion path") APPENDS its
delivered slots after the primary prefix and NEVER interleaves with or
renumbers slots `1..ngroups`. `ngroups` thereby gains a precise forward
meaning — the stable prefix length of this pattern's own groups — and a
caller indexing `caps` by the pattern's own group numbers is safe
against every future insertion feature.

**Why.** Frank: "we don't plan on inserting referenced regex capture
groups into the middle of the caps array." The promise is cheap because
it pins the caps LAYOUT, not the group NUMBERING: `rx_group_entry.slot`
is already the number->slot indirection, so even a future feature
wanting textual-splice NUMBERING for inserted groups can have it while
the layout promise holds — the numbers land in `.number`, the appended
positions in `.slot`. What the decision narrows: §3.3's recorded slot
latitude ("a future in which a build delivers a DIFFERENT slot for a
group") now applies to REF-BEARING rows only; for the primary's own
groups on a captures-on build, slot == number is PERMANENT. Companions:
D59 (per-pattern dedup, ref-scoped sort key), the same session's
insertion-namespace discussion (cross-pattern name collisions legal,
keyed (ref, name)).

**Revisit when:** the first ref-bearing producer is designed — it
inherits the append-only constraint as a requirement, not a choice.

## D62 — Q8 ruled: multiline-$ is a parse-resolved FLAG on the node; the principle is "node KINDS encode structure, node FIELDS encode parse-resolved modifier state" (Frank, 2026-08-18, thirty-third session)

**Decision.** The D47.5 cure (assertions_design.md §8; D47.5 ruling-5
addendum) spells multiline-$ as a parse-resolved FIELD on the `A_EOL`
node — no `A_EOL_M` node kind. The governing principle, stated by this
ruling: node KINDS encode STRUCTURE (`A_CAT`/`A_ALT`/`A_REP`...), and
mrl.c:18-24's exhaustive-switch-no-default rule earns its keep exactly
there; node FIELDS encode PARSE-RESOLVED MODIFIER STATE, where
`r->greedy` already lives. The flag is therefore the CONSISTENT choice
in both lanes at once — and the kind-doubling pressure the alternative
creates (`A_REP_LAZY`, one kind per modifier) is dissolved rather than
resolved. Three controls travel with the flag, replacing the node
kind's compile alarm for the KNOWN consumer:
1. the WIDENED D47.5 test cells (the scoped `(?m:...)`/`(?m)...(?-m)`
   miscompile rows, not only the leading-(?m) shape);
2. a PERMANENT sabotage row flipping the flag's reader off — must go
   red;
3. a comment obligation on the Ast field itself: any analysis that
   exempts or special-cases `$` must consult `.multiline`.
The residual is ACCEPTED and stated: a FUTURE analysis's author must
read the field comment — tests cover imagined consumers, and the
compile alarm that would cover unimagined ones is forgone. Bounded:
AST-walking analyses are rare (four today). NOT adopted: extending
default-less switch discipline to the four remaining `default:` sites
(it protects against new KINDS, which this ruling makes rarer; stays
available as general code health, not load-bearing for Q8).

**Revisit when:** a fifth AST analysis lands (the reviewer checks flag
awareness against control 3), or a genuinely STRUCTURAL `$` variant
appears that no field can express.

**D62 addendum — the modifier resolves into the CHOICE OF NODE ([DD-11.5] P2c, D168 add. 1; lane ctxbuild, 2026-10-19)**
- **Ruling superseded:** "multiline-`$` is a parse-resolved FLAG on the node" no longer
  holds. The parser resolves `(?m)` at the `^`/`$` itself into WHICH node it builds:
  `(?m)^`/`(?m)$` are `A_CTX` rows (`MLINE_BOL`/`MLINE_EOL`) of the one 9-cell truth
  table `src/core/ctxfn.def`; a plain `^`/`$` is `A_BOL`/`A_EOL` with no payload.
  `Ast.u.anch.multiline`, `N_BOT_M`/`N_EOL_M` and their arms are deleted.
- **Principle kept:** kinds encode structure, and a kind is still never doubled per
  modifier (no `A_EOL_M`); the modifier maps onto an existing GENERAL kind with data.
  `$`/`\Z`/`^`/`\A` keep their AST kinds as structure (P2d/P2e, D168 add. 3, decide
  `\A`/`\z`).
- **Control 3 retired:** its residual (an analysis matching `case A_EOL:` and forgetting
  the field) has no field to forget; `(?m)` anchors reach every exhaustive switch as
  `A_CTX`, which `-Wswitch` already forces each analysis to classify.

## D63 — Q3 ruled: the ENG_ATTEMPT CANDIDATE-START PREFILTER, chartered as a general tool (option 1); DD-7's reverse BOT variant UNPARKED as the sequenced follow-on (option 3 after 1) (Frank, 2026-08-18, thirty-third session)

**Decision, three parts.**

1. **Option (1) proceeds**: ENG_ATTEMPT gains a candidate-start
   prefilter (assertions_design.md §3.7.2's memchr('\n') form for
   `(?m)^`), landing in the design's wave C with its stated fallback.
2. **Chartered as a TOOL, not a one-off** (Frank: "a tool in the
   toolchest"): the mechanism is "derive the compile-time
   candidate-start set, emit the skip" — ENG_ATTEMPT's first instance
   of the scan-avoidance family ENG_UNANCH has always had (it currently
   has NONE of the five mechanisms, which is the structural gap behind
   the measured O(n²)). Instances: `(?m)^` (first, MEASURED, 85–185x on
   the linear arm); D8's `^`-on-some-branches slow shape (second,
   PREDICTED — its interior attempts serve the non-^ branches, whose
   FIRST set is the interior start state s1's own out-byte row; gated
   on its own measurement, which also answers half of [OS-4]'s parked
   question); partial `\G` (third, same structure, wave D's
   population). Fully-anchored and whole-pattern-\G shapes get nothing
   — one attempt already.
3. **Option (3) follows (1)**: DD-7's reverse BOT variant is UNPARKED
   as sequenced follow-on work, queued behind the assertions module
   (M6.2 waves complete first). The gate it sat behind — "a measured
   loss existing first" — is now SATISFIED: the quadratic
   crossing-body curve (3.99x/doubling, 1996x at n=64k) is measured,
   and the prefilter deliberately does not rescue it. When it lands,
   `(?m)^`-anchored patterns route to ENG_UNANCH and the prefilter's
   (?m)^ instance is superseded there — accepted at ruling time; the
   prefilter's other instances (D8 shape, partial \G) remain its
   customers, and the interim is not shipped as an embarrassment.

**Implementation constraint (the overlap question, answered at ruling
time)**: the prefilter's two halves split on the existing house line —
the CANDIDATE-SET DERIVATION (state row → byte set → memchr-vs-bitmap
choice → table emission) is the SAME question ENG_UNANCH already
answers about its wrapped start state, and MUST be factored into one
shared helper serving both emitters (the pcrec_emit_dfa_engine
one-site-two-callers shape; M2.12's forked-scan-avoidance lesson is
the reason this is a constraint, not a preference). The LOOP
INTEGRATION differs structurally (in-scan skip vs between-attempts
advance composing with the three-way start dispatch) and stays
per-engine. The (?m)^ predecessor-byte twist (candidate defined by
s[pos-1]=='\n', +1) is the derivation helper's one new case.

**Revisit when:** the D8-shape instance's measurement lands (its
result feeds [OS-4]); DD-7's variant lands (re-measure which instances
retain customers).

## D64 — Q1 ruled: NO newline axis; LF stays hardwired ("\n = \n for now"); the future shape is a TYPED COMPILE-TIME DEFINITION, parked on DD-11 until lookaround + insertion machinery exist (Frank, 2026-08-18, thirty-third session)

**Decision.** No `pcrec_options.newline` axis is declared. The
assertions module's wave C builds `(?m)`/`\Z` against the hardwired LF
definition — the fold D23's precedent points at, chosen directly rather
than tested-first (the panel had already refuted the design's
semantic-namespace exemption from D18; Frank's ruling supersedes the
fold-test ceremony by simply taking the fold). ONE constraint travels
into the wave briefs: newline-REFERENCE SITES are written
DEFINITION-SHAPED — each consumer (the (?m)^ boundary test, (?m)$'s,
\Z's, dot's complement) consumes "the newline definition" as a handed-in
class/tiny-pattern with LF the only definition supplied — never a
scattered literal '\n' comparison. Costs nothing now; keeps the future
open at exactly the width of the recorded architecture below.

**The parked architecture (Frank's brainstorm, recorded on DD-11 for
"the appropriate time").** Newline as a NAMED COMPILE-TIME DEFINITION
consumed by the future pattern-insertion machinery (D61's thread), with
Frank's TYPING RULE resolving the negation wrinkle: a CLASS-valued
definition ([\n], [\n\r\0]) is negatable, so `[^\n]`/dot compose
conceptually; a SEQUENCE-valued definition (CRLF as \r\n, or
(?:\n|\n\r)) makes a class-context use a COMPILE ERROR — typing, not
complement machinery. Boundary consumers ((?m)^ as positive lookbehind
of the definition, (?m)$ as positive lookahead) route through GENERAL
lookaround — correct for any definition shape, possibly at a
performance cost vs the specialized single-byte context mechanisms the
assertions design builds for LF. BOTH threads therefore require module
`lookaround` (M6.6, deliberately last) plus the insertion machinery —
which is what "the appropriate time" means: revisit after those exist.
\R would be the pure insertion instance when it comes.

**Revisit when:** M6.6 lands lookaround AND the first insertion
producer exists; or a real customer demands a non-LF convention sooner
(then DD-11 re-opens with this architecture as the leading candidate).

## D65 — registry BUILT-STATUS ratified wholesale: per-construct, derived at dump time, three-valued (Frank, 2026-08-21, thirty-fifth session)

**Decision.** The registry built-status memo
(docs/design/registry_built_status_memo.md, REGSTATUS lane) is RATIFIED
WHOLESALE, all five recommendations: (1) per-CONSTRUCT granularity —
module `assertions` sat at 3/8, 5/8, 6/8, 7/8 built across its five
waves, so a per-module value would have lied at four of five
checkpoints; (2) DERIVED AT DUMP TIME — `--list-syntax` gains a column
computed by driving each row's own syntax through a gate-forced-open
doorway call (the isolated-Ctx machinery --probe-ask/--explain already
use); never a hand-declared column (ext.c's own UNBUILT comment already
declined "a second built column somebody would have to keep in sync
with the ports"); (3) THREE-VALUED vocabulary — built / unbuilt / "—"
(RS_BASE and RS_REJECTED rows, where the question does not apply), plus
a registry_check DEFECT ASSERTION (not a rendered value) for a row
whose own well-formed syntax produces neither a clean answer nor the
enabled-but-unbuilt refusal shape; (4) the "How to read the generated
index" section SHRINKS, not deletes — the RS_BASE-is-a-base-grammar
explanation stays, the shipped-status-lives-in-the-prose caveat
retires with the column that obsoletes it; (5) the many-names-one-row
wrinkle (modifiers' twelve letters share one port whose switch decides
each) needs NO schema change — driving each row's OWN syntax resolves
it — and is recorded so the choice is deliberate when the next
many-names-one-row module arrives.

**Why.** The [M6.2] repair slice refuted the row-flip repair and named
this field as the real fix; the memo found the compiler already
computes built-ness per construct (RegRow port kinds + the
enabled-but-unbuilt refusal), so the index can expose an existing fact
with the same cannot-drift property (SR-4) the rest of the generated
section has, rather than adding a second source of truth.

**Consumers.** --list-syntax and the generated index change;
registry_check gains the defect assertion; PC-3, tests/reject, the
RS_BASE=>ROADMAP_NONE pairing, and the gate-CLOSED diagnostics
deliberately do NOT change. Interacts with [DOC-DRV] (the page
restructure), which lands separately and later.

**Revisit when:** a module whose constructs cannot be probed by
compiling the row's own syntax arrives (the memo's Q5 wrinkle in a
form the per-row probe cannot resolve), or the isolated-Ctx probe
machinery changes shape.

## D66 — tranche C (D63 prefilter second instance + DD-7 reverse BOT) RE-BASED onto the DD-11 core-reduction work: optimize the CORE lookbehind-anchor form, not ^'s special case (Frank, 2026-08-21, thirty-fifth session)

**Decision.** The two [M6.2] post-module queue engine items — D63's
second prefilter instance (the 83x partial-anchor gap) and DD-7's
reverse BOT variant (the (?m)^ 1996x quadratic) — now DEPEND ON the
[DD-11] definitions/reduction work rather than being implemented
against `^`'s current special-cased machinery. Frank's direction:
simplify constructs down to core rx elements with expansion via
replacement rx keyed on flags, and SAVE THE OPTIMIZATION EFFORT for
the core forms, so every construct that desugars to a
lookbehind-shaped anchor benefits from one optimizer.

**The two answered questions.** (1) `^` reduces: the start=0 variant
ALREADY IS `\A` internally (wave A: one node, A_BOL); the (?m) variant
is `(?:\A|(?<=\n)(?!\z))` — the U11b carve-out as a conjunct, with the
D27 corpus as the ready-made oracle for the replacement — pending only
one-byte fixed lookbehind, which is [M6.6]. A one-byte fixed
lookbehind is an alphabet-context assertion, i.e. exactly the
machinery waves B/C built; the existing context mechanism becomes the
LOWERING TARGET of the core form, not a bypassed special case.
(2) Optimization generalizes and strengthens: candidate-start
derivation from a leading fixed lookbehind (memchr its anchor byte;
\A -> position 0) and reverse-machine boundary evaluation
(mechanism 4 generalized) cover (?m)^, \b-leading patterns, \G-ish
shapes and user-written lookbehind anchors with ONE optimizer; the
1996x and 83x measurements become its first two test cases instead of
its whole scope.

**Accepted tradeoffs, on the record.** The measured gaps stay unfixed
until M6.6 + the DD-11 design + the core optimizer land (a long
chain — deliberate); the desugar must not pessimize the shipped
special cases (guard: the house identity-gate discipline — byte
identity for unaffected populations, measured equivalence for
desugared ones; precedent: DD-11's reduction-scope probe showed
quantifier sugar collapsing byte-identically).

**Revisit when:** [M6.6] lands lookaround (the dependency's first
link), or a production user hits the (?m)^ quadratic hard enough that
an interim special-case fix earns its keep as a stopgap (then this
decision is the record of what the real fix is).

## D67 — SR-8 IS BUILT in [M6.4.2], as the generic POST-DISCHARGE consultation over producer-stamped engines masks; D55's deferral and the \K exception retire (manager, 2026-08-22, thirty-sixth session, under Frank's autonomous-run grant; found by the [M6.5.1] lane against its own design)

**Decision.** The lowering-time engine-capability consultation [SR-8]
describes is built in [M6.4.2], the atomic-groups implementation, in
the shape D55 already specified: every AST node produced by an
RS_MODULE row carries its row's `engines` mask, STAMPED BY THE
PRODUCER at construction; ONE generic `EngineAnalysis` walks the
POST-DISCHARGE tree and ANDs the stamps, with `why_pos`/`why` taken
from the first DFA-excluding node's row. `forces_kreset` retires into
it (same verdict, same position); `tests/registry/registry_check.c`'s
named `\K` exception retires; the tripwire's demand becomes the
generic assertion that every VM_ONLY row with a producer refuses
`--engine=dfa` by name, with a sabotage row that un-stamps a node.
Backrefs' forcing ([M6.5]) then falls out of its twelve rows with no
per-module analysis.

**Why.** `registry_check.c:1422-1424` says, in the tripwire's own
words, "If a SECOND construct arrives here, do not add a second
exception: two is when the generic consultation has earned its axis
and SR-8 is the right build." `\K` was the first construct; `(?>` is
the second. The atomic-groups design (4c5f508 §8) had ruled "second
named exception"; the backrefs design (4cd461f §6.1) had ruled a third
— and its lane, measuring the tripwire population against its own
text, found that backrefs would not be a third exception but TWELVE
(`\k<name>` `\g{-1}` `\1`..`\9` `(?P=n)`, all VM_ONLY, all staying
VM_ONLY because they genuinely are not DFA-capable). Both designs
were reversed by their panels (R31 M-1, R32 M-1). The per-pattern
split Frank's 2026-08-12 notes demand is preserved: the free discharge
(and later [ENG-CUT] / the finite-language expansion) DELETES or
REWRITES nodes before the consultation runs, so the column stays a
conservative per-row fact and the per-pattern answer is what the
post-pass tree says.

**Contract (the three traps the [M6.5.1] lane named, adopted):**
(1) `forces_captures` is REQUEST-derived (a property of the generation
request, no row behind it) and does NOT retire; two kinds of forcing
remain, and the `--engine=dfa` branch-ordering fix (the captures
branch advising `--no-captures` when a construct is the real reason)
reads "take the captures branch only when no NODE-derived analysis
contributed a why" — implemented by recording a SECOND why, the first
node-derived exclusion, leaving RX_ENGINE_WHY's first-row rule
unchanged. (2) Shared constructors that do not know their row
(`pcrec_ast_class_from_bits`, MOD-0.3c) are a deliberate decision when
the first VM_ONLY set-producer arrives; the default stamp is
ANY_ENGINE, which fails in the UNSOUND direction — the generic
tripwire is what keeps catching it. (3) A discharge's output must not
inherit the discharged node's stamp: the discharged node is not
copied; its replacement's NEW nodes are born ANY_ENGINE; nodes copied
from the body keep their own stamps. Corollary ruled for the emitter
(R31 N2): "under an atomic lift" is THREADED context, never a stored
node flag, for the same reason — a flag describing a parent the
discharge deleted goes stale.

**Supersedes.** D55's "deferred to the first VM_ONLY producer" (the
second has arrived); D59 part 2's exception route for rows that
genuinely stay VM_ONLY (named-groups' reclassification was correct
because those rows lower to both engines; `(?>` and the backref rows
do not — the column cannot be made true by editing it, which is the
first both-directions evidence the column has had).

**Revisit when:** a module needs a per-pattern answer the
discharge-before-consultation order cannot express (a construct that
is DFA-capable only in some CONTEXTS of the same tree without a
rewrite that removes it) — that is the day the consultation needs a
context argument.

## D68 — U9 ruled: pcrec keeps the DERIVED possessive semantics and DOCUMENTS the deviation from libpcre2 10.46; the divergence is classified as a suspected PCRE2 defect (Frank, 2026-08-22, thirty-sixth session)

**Decision.** On the U9 family — a possessive or atomic BOUNDED repeat
`{m,n}+` of a GROUP preceded by a backtrack point that actually consumed
(`a?(?:b){0,4}+a` on "a"; the atomic spelling `(a?)(?>(b){0,4})a`) —
pcrec answers what the documented semantics, python `re` and a hand
derivation give: MATCH (0,1). libpcre2 10.46 says NO MATCH. pcrec does
NOT reproduce libpcre2 here. The deviation is documented on the
compliance page and in docs/dev/upstream_issues.md U9 (status
`suspected-bug`: a candidate upstream report), and the two cells live in
module atomic-groups' own corpus as python-verified blocks with a LOUD
per-block exclusion from the libpcre2 verifier; tests/known_fail no
longer carries them (it holds pcrec BUGS; this is not one).

**Why.** D26 makes PCRE2 the source of truth for what a pattern MATCHES
— written for PCRE2-the-specification. U9 is a place where PCRE2-the-
implementation contradicts its own documented meaning of a possessive
quantifier (retreat into ITS OWN loop is forbidden, not retreat into a
preceding item), agrees with neither python nor the definition, and has
a boundary known only empirically (three conjuncts, each necessary —
character item, `*+`, or a prefix that consumed nothing all MATCH in
libpcre2). Reproducing it would mean encoding an uncharacterised quirk
into the VM's cut machinery (extending a cut backward over a preceding
frame, only for bounded group repeats) and diverging from two independent
oracles. upstream_issues.md exists for exactly this category, and U1 is
the precedent: pcrec keeps the correct semantics and the oracle excludes
the quirk with a citable rationale.

**Mechanics.** The known-fail ratchet's role ("if pcrec ever changes to
reproduce U9 this fires") is carried instead by the corpus cells
themselves: they assert (0,1), so a change toward libpcre2 goes RED in
the module's own suite. The libpcre2 verifier over tests/atomic_groups/
skips the marked blocks and COUNTS the skips; the count is asserted.

**Revisit when:** PCRE2 fixes or documents the behaviour (re-measure the
three conjuncts on the new release; if it matches the derivation, drop
the exclusion and the annotation); or an upstream report is filed and
answered (record the answer on U9).

## D69 — mech re-run policy is TIERED by what changed (Frank, 2026-08-23)

A sabotage row's verdict is a property of the PAIR (compiler, corpus). It
flips when (1) its SAB_HARNESS_TARGET changes — exact, grep-able; (2a) its
anchor drifts — caught STATICALLY by scripts/m6read_check_sab_anchors.py
in seconds, already on the merge bar; (2b) a compiler change elsewhere
MASKS or unreaches the sabotaged path (S108's single-site shape) — not
derivable from a diff, only a run finds it. No row has yet been observed
flipping DETECTED→UNDETECTED from a compiler change alone (the undetected
rows to date were undetected from birth). The full 118-row matrix costs
~60 min per run and was the manager's every-merge bar, not a documented
obligation (docs/testing.md: "run manually … when a sabotage table's
figures are in doubt").

RULING (Frank: "I am ok with this risk"):
- docs / test-infrastructure-only change → the anchor tripwire only;
- tests changed, src unchanged → tripwire + the rows whose target is among
  the changed files (single-row runs);
- src changed → tripwire + the rows whose SAB_FILE or target changed;
- module or milestone CLOSE → the FULL matrix (where 2b's risk
  concentrates, and where a lane's new rows run anyway).
An UNDETECTED row from any of these is a finding diagnosed by measurement
(the 2026-08-22 lesson), never by reading. The accepted risk is 2b between
closes; the retro-diff of the archived matrices rides [TT-8] as evidence of
its rate. Revisit if a 2b flip is ever observed outside a close.

## D70 — the AST's per-kind fields move into a TAGGED UNION of payload structs; A_LOOK lands as a union member, never as more top-level fields (Frank, 2026-08-23)

**Context.** `struct Ast` was union-by-convention: per-kind fields sit on
the one node type and are dead for other kinds (`cls[32]` A_CLASS-only,
`rmin`/`rmax` A_REP, `capno` A_CAP, `multiline` A_BOL/A_EOL). The
lookaround design's ASK 1 proposed continuing the convention (three
`look_*` flags + a width-table pointer on the node). Frank: "I'm not
worried about memory but complexity and flexibility. Using a union of
types is a fine way to deal with it."

**Decision.** One `A_LOOK` kind (ASK 1's first half stands), and the
per-kind fields — existing AND new — move into a tagged union of per-kind
payload structs (`n->u.rep.rmin`, `n->u.cls.bits`, `n->u.cap.no`,
`n->u.look.behind/neg/atomic/widths/nbranch`, …), keyed by the existing
`AKind k`. Fields the migration survey measures as genuinely CROSS-kind
stay common fields, with the survey recorded. No module may add a new
top-level per-kind field after this lands; new kinds add a union member.

**Why.** Complexity and flexibility, not memory: `u.rep.rmin` carries its
ownership in its name; accretion of top-level fields per new module stops;
and one general mechanism replaces the per-module temptation to attach
payloads ad hoc (the no-parallel-mechanisms rule, same day's memory file).
The union is NOT a checking mechanism — C does not police union member
access — so D62's discipline (parse-resolved state, per-field comments,
per-field sabotage rows) carries over unchanged; the union buys reading
and containment, not enforcement.

**How it lands.** As the OPENING wave of [M6.6.2] (before the design's
wave A2), a PURE refactor: ~200+ mechanical access-site renames, zero
behaviour change, gated by BYTE-IDENTITY of every emitted artifact over
the full corpus plus `make test` — the same gate discipline the identity
gates use, and cheap post-[TT-6] (corpus ≈ 1:04). A_LOOK's payload then
joins the union in the design's own waves. The design doc's §3.1 field
sketch is AMENDED by this decision (and its `int look_widths[]` sketch
reads as an arena `int *` — recorded here so the implementer does not
build a flexible-array member).

**Revisit when:** a field's ownership is contested by a second kind (then
it becomes common with a comment, not a union pun), or a future
allocation-model change makes the arena pointer in a payload wrong.

## D71 — the [DD-14] subroutine-call rulings: a diagnostic generation axis for the recursion counter, a caller-provided frame buffer, registry FAMILIES for the index layer (Frank, 2026-08-23)

**Context.** The subroutines design (docs/design/subroutines_design.md,
R34-approved and merged a59bbb5/77fa209) put six ASKs to Frank. Three of
the rulings shape mechanisms other modules will reuse, so they are
recorded here rather than only on the plan row.

**Decisions.**
1. **`PCREC_ERR_RECURSE` is reserved and `ERR_FLOOR` moves −4 → −5 NOW**
   (an ABI fact, a one-time pre-v1 renumber across the eight
   source-of-truth sites), but the recursion-depth COUNTER is NOT in the
   default artifact: it is a DIAGNOSTIC GENERATION AXIS in [V-H]'s
   namespace — `--trace`'s shape, a separate emitted variant the artifact
   stamps, never a runtime flag — and even under that axis it is emitted
   only when the post-discharge tree contains a call. A call-free
   pattern's artifact is byte-identical across the axis (the identity
   gate asserts it). The default artifact's give-up for a deep call is
   `PCREC_ERR_FRAMES`; "rebuild with the diagnostic axis to learn which
   bound" is the documented story.
2. **The resume-frame buffer becomes CALLER-PROVIDED** (pointer +
   capacity in the run struct instead of the inline
   `resume_stack[<PREFIX>_RESUME_FRAMES]` array; NULL → the stamped
   default, unchanged behaviour). A caller may hand over an mmap'd,
   lazily-committed reservation and get PCRE2-depth recursion with pcrec
   still never allocating; the stamped default (larger for call-bearing
   patterns per ASK 2, both implied subject sizes in the release note) is
   a DEFAULT, not the limit. Takes the frame array off the C stack
   ([TS-4]/DD-10's musl concern). A deliberate pre-v1 API addition — new
   entry point or run-state object, shape decided at
   docs/spec/match_api.md under D40, versioning per [DD-3].
3. **Registry rows keep their byte-keyed dispatch identity (R6 stands);
   the INDEX layer gains a `family` field.** `--list-syntax` and the
   compliance page print one line per family with a canonical syntax
   (`(?N)`) and the resolver rule; D65 `built` derives per member (a
   family reads built only if every member does); SR-8 witnesses are
   required per RESOLVER-DISTINGUISHED shape (`(?1)` `(?01)` `(?10)`
   `(?00)`), not per digit. Lands at [M6.6.2] wave F, whose twelve
   alpha-spelling alias rows are its first customer. Frank's
   "dogfood" idea — the syntax column as a pattern pcrec compiles — is
   noted under [SR-10]/[DD-13] as a future CHECK on the table, never its
   dispatch.
4. **`(?(DEFINE)...)` joins module `recursion`** as a tailed row on the
   `(?(` doorway, lowered as the `{0}`-callee shape (no code at the
   lexical position, a callee region for calls) — one row, zero new
   mechanism; the rest of `(?(` stays `conditionals`'. Interim: the
   compliance page documents the two exact substitutes.
5. **The D27 corpus for this module gains a PERL ARM** (perl 5.40.1 on
   the box): the construct family's origin and the one oracle predating
   PCRE2's atomicity change; plus the SPLICE-vs-LINKAGE self-oracle as a
   wave-G bar.
6. **Rung admission declines every call-bearing body now**; the
   non-nullable-only lift through the call-graph fixpoint is chartered,
   a measured general lift is not.

**Why.** (1) D18/D23: an option compiles away; a give-up whose type names
its cause is worth having but not worth paying for in every artifact.
(2) No fixed number is right for a data-dependent depth; the caller is.
(3) The dispatch and the index answer different questions ("which row
fires" vs "what does PCRE2's surface look like") and were conflated by
row=construct. (4) Subroutines without DEFINE is half a feature; the
`{0}` layout rule the R34 verifier forced already IS DEFINE's semantics.

**Revisit when:** a second diagnostic axis wants the [V-H] namespace
(then the group is designed, not the flag); the match-API spec fixes
the buffer's entry-point shape; the family field's first customer (wave
F) measures the index change.

## D72 — `PCREC_ERR_INTERNAL (-6)` is minted BELOW the floor in [DD-14]'s ABI event, and the lookbehind end-check returns it (manager ruling 2026-08-24 ~09:5x, CONFIRMED by Frank 2026-08-24 ~10:2x)

**Context.** D71.1 charters a one-time pre-v1 renumber: `PCREC_ERR_RECURSE
(-5)`, `PCREC_ERR_FLOOR` −4 → −5. Independently, [M6.6.2] wave D's
lookbehind end-check (a42cd0e finding (b)) needed a hard return out of the
matcher on its negative arm — a FALSE-MATCH guard, not a resource give-up —
and, with no code meaning "internal error" and a renumber it did not own
pending, chose `RX_R_FRAMES` BY ELIMINATION with a comment asking for this
ruling "at DD-14 clearance". Clearance came without it; the session runs
autonomously.

**Decision.** In the same ABI event, `#define PCREC_ERR_INTERNAL (-6)`,
strictly BELOW `PCREC_ERR_FLOOR`, with a per-prefix `_R_INTERNAL` sentinel
propagated through the search entry like the give-ups. Its meaning: the
artifact detected an inconsistency between its own analyses (here: the
width table and the emitter) — NOT a give-up; nothing a caller can raise a
bound against. The lookbehind negative arm returns it and its elimination
comment is retired. The harness driver prints `internal` and exits 3;
`run.sh` keeps that a HARD failure even under the new `gu` directive — no
`.rxt` cell may EXPECT an internal error (sabotage rows are where an
artifact's self-detection is exercised).

**Why.** (1) The renumber is chartered as ONE event; minting later would be
a second. (2) D49 reserved "strictly below the floor" for an abort
semantic and F2's caller obligation `if (ret < PCREC_ERR_FLOOR)
__builtin_trap();` is exactly the treatment an internal error deserves —
placing it INSIDE `[FLOOR, -2]` would let a caller's "raise a bound and
retry" logic loop on a miscompile. (3) The lookbehind site's own comment
says the code it returns today is a diagnostic lie chosen for lack of a
truthful one.

**Cost of reversal.** One `#define`, one sentinel, one return site, one
name in the [ABI-NS] lists; pre-v1.

**Revisit when:** a second producer of `_R_INTERNAL`
appears (then the code's doc gains a list of its producers, and a
sabotage row asserts each).

## D73 — the stamped resume/trail default for call-bearing patterns STAYS at 2048/3072; depth is the caller-provided buffer's job; the musl-128 KB limit is a documented user-facing fact (Frank, 2026-08-24)

**Context.** D71 item 2 carried ASK 2's ruling "a LARGER stamped default
for call-bearing patterns". The [DD-14.FB] spec lane MEASURED the cost
that ruling did not have a number for: the run struct lives on the C
stack of the un-suffixed entries (131,144 B call-bearing at 2048/3072 —
`rx_search`'s frame 131,296 B by `-fstack-usage`), which already
SIGSEGVs a musl-default 128 KB thread (K33); the trail binds before the
frames (2.0 frames vs 9.0 trail entries per nesting level of
`^(a(?1)?b)$`), so the shipped default gives up at n = 342 (a 684-byte
subject) and raising frames alone changes nothing; and the real depth
remedy is the caller-provided buffer (`_in` entries: 224 B frame; a 64 MB
MAP_NORESERVE reservation matches 800 KB in 0.056 s).

**Decision (Frank).** KEEP the default at 2048/3072 — option (a). D71
item 2's "larger" is superseded by this ruling. The path around the
limit for callers who need depth or a small thread stack is the
caller-provided frame buffer; the limit only bites unusual patterns
(recursive calls at depth). **The eventual USER DOCS must state it**:
the default capacity, the subject-size it implies for recursive
patterns, the musl/small-stack caveat, and the `_in` entries as the
remedy — a release-note and reference-page obligation, not a footnote.

**Why.** (b) doubles the C-stack cost TS-4 objects to; (c) lowers depth
for every glibc caller to serve a platform that has the opt-in anyway.

**Revisit when:** [DD-14.FB]'s code half lands (K33's status then); the
user docs are written ([REL-META]); a measured population of recursive
patterns says the default is wrong in practice.


**Correction (2026-08-25, [SPEC-1.1] re-measurement, docs/spec/limits.md):** the numbers above were the SPEC lane's at ruling time; the shipped code half measures `rx_search`'s frame at 131,216 B and `_search_in`'s at 144 B, and "gives up at n = 342" reads precisely as: n = 342 (a 684-byte subject) MATCHES and n = 343 (686 bytes) is the first give-up. The spec is the contract; this entry is the record.

## D74 — K34 is a DOCUMENTED DIVERGENCE, not a bug: pcrec does not adopt PCRE2's five-conjunct recursion-loop guard; the runaway is a property of the pattern, and an OPTIONAL static analysis that names it is the parked remedy (Frank, 2026-08-25)

**Context.** K34 (found by the [DD-14.D27] blinded author): on a runaway
LEFT recursion — `(a|(?1)a)b` on `"a"` — libpcre2 10.46 concludes a
clean NOMATCH where pcrec gives up with `PCREC_ERR_FRAMES`. Lane srK34
(07e09aa, 65/65 cells pinned from pcre2_match.c) measured the rule
PCRE2 actually applies: −52 iff inside an active recursion AND a nearest
ancestor recursion of the same group exists AND the subject pointer is
that ancestor's caller's pointer AND PCRE2's `last_used_ptr` high-water
mark (the furthest byte ANY opcode has examined, bumped on backtrack
returns and assertion completions) is unchanged AND the check is not
disabled. Conjunct 4 is why a failed base case that peeks one byte
defers the guard indefinitely, why 199 same-position recursions can
match (§3.3), and why the unanchored runaways get a nomatch rather than
−52. The inverse divergence also exists: `((?1)?a)`/`((?1)*a)` on `"a"`
— pcrec matches (0,1) where PCRE2 returns −52.

**Decision (Frank, 2026-08-25, fortieth session).** DO NOT ADOPT. A
faithful copy needs a stored subject pointer per active recursion frame
AND a `last_used_ptr` equivalent threaded through every fail-and-return
site of the emitted matcher — a new piece of state on the hottest path
of the whole VM emitter, to reproduce an implementation artefact of one
engine's backtracker (PCRE2 itself ships a flag to switch it off) — and
it would buy class 1 (the 11 parked cells) by flipping class 2 from a
match to a give-up. The give-up STAYS as pcrec's documented answer
(OK-LIMITED's second limit kind on the compliance page; K34's entry);
the 11 D27 cells stay parked under the ratchet, visible as
pcrec-wrong-by-capability. One asymmetry in pcrec's favour: the frames
give-up is bounded by the caller's frame budget (D73's default, the
`_in` sizing surface), so the caller has a knob; PCRE2's −52 has none
but disabling the check.

**Frank's framing, which changes where the remedy lives.** The defect
is in the PATTERN, not the language: `(a|(?1)a)b` re-enters group 1 at
the same subject position before consuming anything (left recursion
with zero progress); the same language written `(a(?1)?)b` or
`(a|a(?1))b` — or `a+b` — recurses only after consuming, and both
engines conclude. So the useful thing is to TELL the author ahead of
time: an OPTIONAL pattern analysis that names such issues. It is a
WARNING, never a refusal — the pattern is legal and matches on positive
subjects, and §3.3's deliberate same-position recursion is not a defect.
PARKED as plan row [PAT-LINT] (the compiler already computes minimum
widths — wave E's root-minw guard — so "a call edge to group G reachable
from G's own entry through a zero-minimum-width prefix" is the first
rule; the row lists what else belongs).

**Revisit when:** the bench loop surfaces a real pattern that hits the
give-up; [PAT-LINT] is chartered.

## D75 — DEAD-CAPTURE ELISION is CONFIRMED as ruled at wave G, option (i), and GENERAL: a group no emitted code can write leaves engine selection only; it is still declared and reported UNSET as PCRE2 does (manager ruling 2026-08-24, CONFIRMED by Frank 2026-08-25)

**Context.** `(?(DEFINE)X)` is, by PCRE2's own definition, a group that is
never executed inline — it lowers to the shape pcrec already had for
`X{0}`, a group under a zero repetition, and only `(?&name)` calls
reach it; a call is capture-transparent, so the group's own span can
never be written. D42.2's `RX_NCAPS > 1 ⇒ VM` sent every DEFINE-style
pattern to the backtracking VM (the factored email specimen: 23× the
hand-inlined original and a STEPS give-up) while the inlined form got
the DFA with the skip prefilter.

**Decision.** `pcrec_has_live_capture`: a group whose only occurrence is
under a zero repetition is DEAD, and engine selection counts LIVE
captures only. Option (i) of the three under D26: the dead group stays
DECLARED (RX_NCAPS, the name table, the group numbering — the exact
tier) and is reported UNSET, byte for byte libpcre2's answer; only the
engine choice moves. (ii) "any capture ⇒ VM" fails the specimen bar for
no semantic gain; (iii) dropping the group from the declaration
renumbers groups — wrong. The rule is GENERAL — keyed on the structural
fact, not on whether a call is present — because `(?(DEFINE)…)`,
`(?:…){0}` and `(a){0}b` are one shape to the compiler and a
call-presence clause would have been a `recursion` special case for a
non-recursion fact (memory: general mechanisms, not special cases).
Measured consequence: exactly four call-free corpus patterns move
VM→DFA (`(a){0}`, `(a){0,0}b`, `(()|$){0}b`, `(()|^){0}[b]`) with
spans, captures and ABI unchanged (the gate's semantic control: the
reference's VM vs this build's DFA on span and every group pair, 44
cells, 0). Frank's reading on confirmation: a straight-up win for the
general rule — the optimization working more generally. Where the
gate's exception list lives: D76.

**D75 ADDENDUM (Frank, 2026-08-25).** The dead-capture rule is a GENERAL
ENGINE-SELECTION change, not a recursion-module feature — it lives in
`src/opt/atomic.c` (`pcrec_has_live_capture`) with its only consumer in
`src/opt/select_engine.c`, no module code, and would be correct in a
pcrec with no `recursion` module at all. It shipped inside wave G because
the email specimen exposed it; that is shipping order, and the identity
gate's four-pattern exception list is the RESIDUE of the shipping order
(comparison (A) pins a pre-module commit, and no pre-module commit
contains the general rule), not a property of the module. Owed: the
prose that describes it moves out of `docs/design/subroutines_design.md`'s
framing into engine selection's, and the gate's comment says "general
change landed with wave G" — see D76 and the doc row it charters.

## D76 — the identity gate's TWO PINS have two different owners: the PROGRAM-REGION pin is the module's promise (pre-module, never moves); the WHOLE-FILE pin is the `abi` number's (a scaffolding change IS an abi bump and a re-pin, in the same change) (manager ruling 2026-08-25 ~03:3x, RESHAPED and CONFIRMED by Frank 2026-08-25)

**Context.** [DD-14.FB] moved every emitted file's scaffolding (the run
struct, the `_in` entries, ~180 lines of declarations and comments)
across the `abi` 2→3 boundary, so "whole file byte-identical to the
pre-module reference" became unsatisfiable for every pattern. The lane
measured line-stripping and it fails both ways (an exact-line filter
also strips generic lines and the two anchored entry signatures —
blinding the gate to the §10.8 promise — and position-dependent blank
lines still differ); code-only comparison was rejected because it
trades away the comment sensitivity that caught [M6.6.2] wave E's
37-byte prose move. The manager ruled the SPLIT: (A) the program region
vs the unchanged pre-module pin `ac4917d`; (B) the whole file vs a pin
moved to `8fc1e51`, the wave's last src-touching commit. Frank's
reading: correct, but as stated it PUNTS — future changes are going to,
and should, change comments and other output; that is what abi versions
reflect.

**Decision (Frank).** The two comparisons have two OWNERS:

1. **(A) program region vs the pre-module pin** carries the MODULE's
   promise — adding `recursion` changed no byte of any call-free
   pattern's matcher — and never moves. Its exception list is D75's
   four patterns, asserted both directions with the semantic control.
2. **(B) whole file** is owned by the emitted `abi` number
   (`rx_info.abi`, stamped by `emit_dfa.c`). The pin IS, by definition,
   the commit that introduced the current abi number; within an abi
   number the emitted output is byte-exact whole-file, comments
   included; ANY change to the emitted scaffolding — comments,
   declarations, layout — is an abi bump and a re-pin in the same
   change. Pre-v1 that is free (D40); post-v1 it becomes the binding
   event it should be, which is exactly the discipline wanted — nobody
   casually changes emitted output after v1.

**Consequences.** The gate's pin check becomes STRUCTURAL — the pin's
stamped abi must equal the compiler's (replacing the ad-hoc
`RESUME_FRAME_SIZE` probe, which encodes one wave's boundary); a lane
that changes emitted scaffolding without bumping `abi` fails (B) and is
told why. Plan row [TT-11] charters the change. `docs/testing.md` and
`tests/codegen/CLAUDE.md` state the two owners.

### D76 addendum — the bump ritual maintains ONE change log, and it is `docs/spec/match_api.md` §6 [since moved: `docs/dev/history/abi_changelog.md`] ([REVW.A1], 2026-09-19)

D76 rules what a bump IS and what it re-pins; it never named where the
HISTORY is written, so the history grew four homes and three of them
drifted. Measured at `abi` 27:

| home | state before this ruling |
|---|---|
| `src/gen/emit_dfa.c`'s comment log (449 lines) | **8 transitions missing**, entries out of numerical order |
| `tests/codegen/run_codegen_tests.sh`'s failure message | missing `20->21` and `21->22` |
| `src/gen/CLAUDE.md`'s `##` sections | last abi-numbered section is `17->18`; never a log, read as one |
| `docs/spec/match_api.md` §6 [now `docs/dev/history/abi_changelog.md`] | **complete and gap-free, `2` through `27`** |

The fourth is the one lens 4's A1 finding did not count (a population
nobody censused — `docs/dev/learnings.md` §3's own shape). It is complete
BECAUSE every bump's D76/D94 ritual already touches it: the spec hunk is
part of the ritual, so §6 is maintained by the same act that takes the
bump, while the three narrative copies were maintained by nothing.

**THE RULING.** `docs/spec/match_api.md` §6 [now `docs/dev/history/abi_changelog.md`] is THE `abi` change log, and a
bump's ritual maintains it and no other. The `emit_dfa.c` log is cut to a
pointer; `src/gen/CLAUDE.md` gains a pointer and keeps its per-milestone
DESIGN sections, which are topic record and explicitly not a log. The
codegen suite's transition string stays — **a check is not a home**: it is
a failure message for a reader who meets the red without the spec open,
it is updated FROM §6, and its two missing transitions were backfilled
from §6 in the same change, with a comment at its site saying which
direction the copying goes. Nothing about what a bump IS changes; this
addendum names the one document the ritual writes to.

### D76 addendum 2 — the `abi` change log lives in `docs/dev/history/abi_changelog.md` ([SPEC-CLEAN], manager ruling at the specnum merge, 2026-10-09)

The facts-only rewrite of `docs/spec/match_api.md` (lane specclean; D80's "the spec carries no build history") moved the change log out of the spec, verbatim. The ONE-LOG rule of the addendum above stands, and only the home moves. A bump now (1) adds its entry to `docs/dev/history/abi_changelog.md` and (2) updates the spec's current-number sentence (`match_api.md` §6, the `#abi` paragraph). Every other reader of the number is still found by grep, as D94 says. The readers that named the log's old home were re-pointed in the same change: `src/gen/emit_dfa.c`'s comment, `src/gen/CLAUDE.md`, and `tests/codegen/run_codegen_tests.sh`'s comment. `make test-spec-history` keeps the log from drifting back into the spec. First user: VMLAZY's abi 72 (kit R-12), which re-homes its entry at its main-merge.

## D77 — no end-anchored generation axis now: the `(?:P)\z` idiom stands; the axis is built later UNDER MEASUREMENT or not at all (Frank, 2026-08-25)

**Context.** pcrec-bench's whole-subject regime (PCRE2
`ANCHORED|ENDANCHORED`) has no pcrec entry; `_match_caps(...) == n` is
sufficient-not-necessary (`a|ab` on "ab": leftmost-first prefix [0,1),
length test NO, PCRE2 ENDANCHORED (0,2)), and the ruled idiom
`(?:P)\z` + the anchored entry is exact but a separate artifact whose
DFA skip loop cannot skip the final byte. `ENDANCHORED` is ratified as a
GENERATION-AXIS disposition (D38, docs/pcre2_options.md); [OS-4] is
where it would be built — the row whose original charter is that the
EXISTING anchoring split has never been measured to earn its keep (D18).

**Decision (Frank).** Not now. The idiom IS the pattern language's way
of saying end-anchored, and options compile away (D18); the axis would
add one-artifact-for-both-regimes and close the final-byte skip gap —
and the gap is a FOLD ON THE IDIOM (the skip loop reasoning about `\z`),
a general optimization for every `\z` user, already a [DD-13] candidate
for the bench loop. Build the axis later under a measured number if the
bench shows the cost at rank; otherwise never. The GENERAL RULE, stated
for the record: **no artificial timelines; when we would be better
served building something later under measurement, wait and see, and
focus on builds we will not have to rebuild or roll back.**

## D78 — pcrec ↔ pcrec-bench: DURABLE rulings, priorities and pins travel by two single-writer files in the bench repo; live coordination stays interprocess; the pcrec manager RUNS the bench, the bench session BUILDS it (Frank, 2026-08-25)

**Context.** The post-spine loop is edit → measure. Its priorities and
pins were being sent by SendMessage to pcrecdev2, which might be down or
mid-task, and its runs went through `git archive` + build + a whole
sub-bench (many minutes) for every question.

**Decision (Frank).** (1) `pcrec-bench/docs/dev/inbox_from_pcrec.md` —
written and committed (single-file, `[inbox]` prefix) ONLY by the pcrec
manager, and the ONLY file the pcrec manager writes in that repo (the
skill file edit of 2026-08-25 was Frank's explicit instruction);
pcrec-bench's session reads it at wake, moves items to its plan.md, and
appends one `ack:` line per item. `outbox_to_pcrec.md` is the reverse,
read by the pcrec manager at wake. Numbered items, never deleted. This
is NOT a ban on interprocess messages — when both sessions are up,
questions and coordination flow live as before; the files are the
avenue for what must survive a session boundary. pcrec stays read-only
from the bench (bench BD2). (2) The bench session's purpose is building
and expanding the bench; the pcrec manager runs it as needed from a
bench WORKTREE (not a clone — the store is append-only and must not
fork). (3) The loop is made fast by three bench features (inbox I-4): a
SCRATCH record tier that never enters the canonical store; `quick`, one
cell inline; and a `pcrec-local` testee taking a provided binary +
flags, scratch-tier by construction. First inbox c576c5b: I-1 re-pin
692c2e8, I-2 the ruled sub-bench order, I-3 the DFA stamp blocker, I-4
the loop features. The bench skill carries the protocol (its §0, §1
step 1a). Incident, same hour: D78's first write landed in the BENCH's
decisions.md because a `cd` earlier in the compound command persisted
(reverted, 91e9251) — the situation-index row now says absolute paths.

## D79 — THE FEATURE SPINE IS COMPLETE; the organizing structure from here is the bench LOOP, with a four-item entry queue (Frank, 2026-08-25, fortieth session)

**Context.** Frank's 2026-08-24 direction (memory: post-spine
direction) deferred "what is the spine" to [DD-14]'s close. Done: base
syntax, both engines, the optimization pass, the frozen M4 ABI, the
five ruled M6 modules and `recursion`; every mainstream construct
compiles, the exotic ones refuse cleanly by module name.

**Decision (Frank: "I agree completely").** The spine is COMPLETE. What
replaces it is the loop — bench → outliers where pcrec loses → GENERAL
optimizations → repeat — and its entry queue, in order:

1. [CHK-1], the check-infrastructure batch (D-ruling 5), starts now.
2. [DD-13]'s DFA stamps (`RX_ENGINE` / `RX_DFA_PREFILTER`; abi 3→4 +
   gate re-pin, D76) — small; follows [CHK-1] for [TT-11]'s gate.
3. The bench re-pin (692c2e8) and the first two sub-benches (bench side;
   the pcrec manager runs cells, D78) → the first outlier list.
4. General optimization lanes from the outliers, one at a time, each
   landing with its bench row as the exercising case.

DISPOSITIONS of the candidates: [LIB] part (1) — the multi-pattern
.rxt with definitions — rides [DD-13]'s format work when chartered;
[LIB] parts (2)/(3) (the `--lib` include, the shipped store) are a
PRODUCT milestone after the loop has run, not spine. [EMIT-SET] is
chartered together with [ENG-PGO]'s profile attachment (D71: a second
diagnostic axis is the trigger to design the GROUP, not the flag), and
the profile attachment is chartered by the FIRST OUTLIER whose cause
the strategy stamps cannot explain — D77's under-measurement rule with
a concrete trigger. M5, M7, M6.5(f), conditionals, branch-reset,
callouts, the ENG-* rows: not spine; each enters through the loop
(a bench outlier or the [PC-2] survey names it) or by ruling. Nothing
else starts unprompted.

**D69 ADDENDUM (2026-08-25, fortieth session, [TT-5]'s close).** D69's
tiered mech re-run policy was adopted on the premise "no row has yet
been observed flipping DETECTED→UNDETECTED from a compiler change
alone". That premise has since FAILED: row S70's four escape witnesses
were all implemented by later waves (compiler changes elsewhere), the
witnesses stopped reaching the sabotaged site, and the row certified
nothing from [M6.5.2] until the 180-row full matrix on 17469b6 scored it
UNDETECTED — the accepted risk materialized once, silently, for two
milestones. D69 STANDS (Frank re-affirmed the tiering at [TT-5]'s
close); the mitigation is [MECH-REACH] — a per-row reach assertion on
the CLEAN tree makes most of class (2b) derivable in seconds without a
matrix run — which is why it is first in [CHK-1]. Until it lands, the
full matrix at every module close is the only detector for this class.

## D80 — TWO documentation tiers with two audiences: `docs/spec/` is the dense CONTRACT (AI/contributor-grade, priority, maintained with every change — its consolidation pass starts NOW); `docs/guide/` is the human use-case GUIDE (lower priority, basically maintained, no edge cases) (Frank, 2026-08-25)

**Context.** D73's user-docs obligation on [REL-META] (the 2048/3072
default, the 684-byte give-up, K33, the `_in` remedy) had no home:
`docs/spec/match_api.md` §10 states the contract exactly; README is 48
lines with no word on limits. The manager proposed waiting for
[REL-META]'s README pass. Frank's ruling reshapes the question.

**Decision (Frank).** Two "user" doc sections; the difference is the
CONSUMER — AI vs human.

1. **`docs/spec/` — the "legal", dense contract.** Describes what we
   are producing and its quirks and shortcomings. Audience: anyone
   wanting to figure out EXACTLY what to expect, why some obscure edge
   case is not working, or what they need to do to add value to this
   project. Maintaining it is a PRIORITY and a burden — every change
   must review/update it — which is why it was delayed until the
   surface was stable-ish. **That time is now**: the spine is complete
   (D79), so the spec consolidation pass is chartered as [SPEC-1] and
   the rule "a change to a contract updates docs/spec in the same
   change" is standing (CLAUDE.md situation index).
2. **`docs/guide/` — the user-friendly guide.** A simplified version
   for a user wishing to use the product: a guide to the different USE
   CASES, referencing the spec for details. Lower priority; basically
   maintained; does NOT need edge-case details. Chartered as [GUIDE-1].

D73's obligation lands in BOTH, at each tier's depth: the spec's
limits/give-ups section carries the numbers and the mechanism; the
guide's recursion use case says "deep recursion needs the `_in` entry
with a buffer; see the spec". [REL-META]'s README pass references the
guide rather than restating it.

## D81 — the D46 stamp family SPLITS: SELECTION FACTS are unconditional on every artifact (`RX_ENGINE`, the prefilter kind, the DFA scan shape); CAPACITY/ACTIVITY macros stay VM-only (manager ruling for lane srStamp 2026-08-25, shipped 78249e6)

**Context.** match_api.md §6.3 ruled the D46 macros VM-only ("a DFA
artifact has nothing to report") and warned that a consumer `#if`-ing
on `RX_ENGINE` writes code that fails on half the artifacts. Wave G
falsified the premise — the DFA has a byte-class skip prefilter, a real
selection — and pcrec-bench (inbox I-3) could not bucket DFA rows by
mechanism. The warning was an argument FOR the change: a conditional
stamp is what makes `#if` unsafe; an unconditional one is the fix.

**Decision.** (a) SELECTION FACTS — which engine, which scan-avoidance
mechanism — are present on EVERY artifact with an engine-appropriate
value: `<P>_ENGINE` ("vm"/"dfa", ONE emitter `pcrec_emit_engine_stamp`
so the spellings cannot drift), `<P>_DFA_SCAN` ("unanchored"/"attempt"
— the [OS-4] axis, not derivable from anything else a consumer reads),
`<P>_DFA_PREFILTER` (five values: none, memchr, byte-class,
memchr-bounded, byte-class-bounded — the `-bounded` pair is [DD-13](b)
made readable: `(?:orig)\z` stamps byte-class-bounded, `orig`
byte-class). The prefilter axis keeps ENGINE-SPECIFIC names because the
value sets are different vocabularies, not one vocabulary with two
readings. `RX_ENGINE_WHY` stays VM-only: it mirrors a NULL
`rx_info.engine_why`. (b) CAPACITY/ACTIVITY macros (`_VM_RUNGS`,
`_STRATS`, `_PRUNES`, `_CALL_*`, `_ROOT_MINW`, budgets, frame/trail
sizes) stay VM-only exactly as before — they report what the VM DID.
No `rx_info` field for the scan shape: that is a struct-layout event on
a struct D44.5 called final; not taken with this change. NEXT stamp
candidate ([DD-13]): the M2.1 self-loop skip (`pick_skip_states`), a
per-state activity count — family (b), naming decision owed.

**The general hazard this exposed:** any check that used the ABSENCE
of a D46 macro as its DFA discriminator was wrong the moment (a)
landed — two in run_codegen_tests.sh and one in tests/parse; the
discriminator is the VALUE (`RX_ENGINE "vm"`) or the artifact's own
shape (`goto rx_L0;`), never the presence of a stamp.

**D76 ADDENDUM — abi 3→4, the first exercise of D76 by a change that is
NOT a struct-layout event.** No `rx_info` field was added and no offset
moved; three `#define` lines joined every DFA artifact's scaffolding.
That is exactly what `abi` versions: the EMITTED SCAFFOLDING, not
`struct rx_info`. The run demonstrated the division cleanly — comparison
(A) "did behaviour move": UNCHANGED vs `ac4917d` (2206/2211/2207/2210
with the four named wave-G elisions); comparison (B) "did bytes move":
re-pinned to 5991d4c, 2210/2211/2211/2210; the [TT-11] refusal fired on
the old pin 8fc1e51 ("'.abi = 4' vs '.abi = 3'") before any sweep — its
first real event. A future scaffolding-only change must expect (A) green
against its ancient pin AND a (B) re-pin, and must not read (A)'s
greenness as licence to skip the bump. Sites carrying the number:
emit_dfa.c (`.abi = 4`), match_api.md §6¶17, run_codegen_tests.sh's
[DD-14.FB] §10.4 check. The merge was `--no-ff`, so 5991d4c survives as
the pin.

**D40 ADDENDUM (Frank, 2026-08-25 ~21:3x, fortieth session).** Sensitivity
to interface changes is good — but there are NO CONSUMERS until release,
so pre-v1 abi changes "should be deliberate and methodical but CAN
happen". The ritual (D76: bump + re-pin in the same change; D80: the
spec hunk travels with it) is the discipline; avoiding a layout change
because it is a layout change is not. Applied at once: [DD-13c]'s abi-6
event gains `rx_info` mirrors for the selection facts (`scan`,
`prefilter`) rather than a future second event. Resetting the abi
number to 1 at the 1.0 release was raised and left open — "honestly,
it's not a big deal" — a release-mechanics item for [REL-META].
**ADDENDUM 2026-08-28 (Frank, forty-fourth session): RULED YES — the
abi number resets to 1 at the 1.0 release ("yes when we are at 1.0").
Recorded on [REL-META]; nothing changes before then.

## D82 — the emitted artifact's gcc compile time is an ACCEPTABLE TRADEOFF for a layered emitted form (Frank, 2026-08-26 ~15:0x, forty-first session)

**Context.** Two things were on the table at once: [OPT-3] STEP 2's
pre-multiplied table (a representation change that landed as ~20 new
branch sites in `emit_unanchored`, the 459-line function every DFA axis
lands in), and the measured fact that gcc's time on a VM artifact is
~6× a DFA artifact's for the same size (0.36 s vs 0.06 s at -O2), all
of it optimizer passes over a 1,059-block CFG. The question was whether
the emitter should be reorganized so that representation decisions are
SELECTED (a candidate list of representation objects, first applicable,
the stamp = the chosen object's name) and the emitted C written ONCE
against an OPAQUE state token with a per-form accessor block of
`static inline` functions — leaving gcc to flatten the accessors and
make the low-level choices (layout, hints, unrolling). That design
costs gcc work: more inline functions to flatten, and any future
per-form specialization the emitter delegates to gcc rather than
pre-computing.

**Ruling.** Increased gcc compile time of the generated artifact is an
acceptable tradeoff for that layering. The artifact is compiled once,
ahead of time, by construction (APPROACH.md); its per-call and per-byte
cost is what the project optimizes (D18), and the emitter's
readability/extensibility — decisions expressed as selection over
candidates, not an if/then hierarchy; the loop skeleton emitted once —
is what keeps the next axes ([OPT-5], [OPT-3] STEP 3, the two-byte
table) cheap and correct. Compile time remains a MEASURED quantity (the
bench's compile-cost table, reporter v4's emit-c/gcc/load phases) and a
regression there is reported, not hidden; it is simply not a veto.

**Bounds.** (1) The runtime cost of the layering must be ZERO: the hot
loop's instruction sequence after gcc must equal the hand-written form
(objdump equality + the timing driver are the gate, alongside answer
identity). If gcc does not flatten an accessor, `always_inline` is the
first remedy and hand-inlining the last. (2) The abstraction is the
opaque token — step / dead / accept / index — never "a state index the
loop scales"; the dependency-chain property lives inside the accessor
block. (3) Only axes with ≥ 2 real forms get a representation object;
a one-site boolean stays a boolean (D75 addendum: no framework for its
own sake). (4) Moving the loop text is an abi bump (D76) exactly once
for the relayering; after it, representation changes move only the
accessor block.

**Consequence.** [ENG-FORM] chartered with this shape (plan.md), to run
after [OPT-3] STEP 2 merges and BEFORE [OPT-5] / STEP 3 so those land
as accessor-block entries. [CHK-2] (the axis registry check) reads the
candidate lists as the code-side registry.

## D83 — EXEMPLAR ANALYSIS is done OUTSIDE pcrec, once per file, and delivered as a FINDINGS FILE; file-general and pattern-specific analyses are two separate things (Frank, 2026-08-28, forty-second session, ruled from the bench)

**Context.** The bench's log-line sub-bench ([B11.1], 2026-08-28)
showed before any timing that a required-byte precheck's value is a
property of the SUBJECT BYTE DISTRIBUTION, not of the pattern: on
realistic log text every byte PCRE2's analysis would memchr for is
structural and present in ~100 % of chunks, so the precheck is pure
cost there, while on the email set's synthetic subjects (1 MB of `a`,
prose without `@`) it looked like 192×. The lever that follows is
exemplar-informed selection ([ENG-PGO]'s hook in [OPT-A]): choose the
RAREST candidate byte, decide whether a scan is worth emitting at all,
pick byte-test spellings — all from the statistics of the text the
artifact will actually run on.

**Decision.** pcrec does NOT manage the examination. An OUTSIDE script
examines an exemplar file and writes a standard FINDINGS FILE; pcrec
ACCEPTS that file (a flag naming it) and reads facts from it. Two
separate analyses, two separate result files, two separate builds:

1. FILE-GENERAL findings — properties of the exemplar alone (byte
   frequencies, line-length / chunk statistics, and whatever else is
   pattern-independent). Computed ONCE PER FILE by the outside script;
   the same exemplar file serves DIFFERENT patterns, so this file
   must not depend on any pattern. Built first.
2. PATTERN-SPECIFIC findings — what a particular pattern does on that
   exemplar (which candidate bytes actually skip, tier-escalation
   counts, state-visit statistics, the [ENG-PGO] question of whether
   the fast tier holds the calls). Obtained by a SPECIAL COMPILATION
   of the pattern that records statistics, run over the exemplar by
   the outside script, producing its own result file. Built ONLY when
   there is a specific question to answer (D77), later, if at all.

**Why.** pcrec stays a compiler that consumes facts rather than an
analysis tool that gathers them; the examination runs once per file
instead of once per compile; the two analyses have different
lifetimes (one exemplar, many patterns) and different costs (a
statistics-recording build exists only on demand), so their result
files and their builds are kept apart from the start.

**Consequences.** When [ENG-PGO] / the rarest-byte scan opens: the
findings-file FORMAT is a spec item (docs/spec/, D80) before either
analysis is written; the outside scripts live in scripts/ (or the
bench, which already has the exemplar corpora — to be ruled when the
work starts); `--exemplar FILE` (or whatever the flag is named) takes
the FINDINGS file, never the raw text. A built-in static frequency
table is the fallback when no findings file is given.

**Addendum (Frank, 2026-09-22, seventy-sixth session — on [OPT-FIRSTSET]'s
profile failure and [ENG-PGO]).** The I-85 profile refuted [OPT-FIRSTSET]
on one target row (json-constant's twin ×1.10 SLOWER: the candidate bytes
are common in that subject, so the skip loop finds a candidate at nearly
every step and its overhead exceeds a plain DFA walk) — a SUBJECT property
compile time cannot see. The manager proposed the fix be designed against
this decision's findings-file shape rather than a private density
heuristic; Frank agreed with two refinements that now bind: (1) THE
FINDINGS FILE IS A SET OF NAMED ANALYSIS VALUES, NOT A FREQUENCY TABLE —
`freq` is the first value, not the shape; the block is an open set a
target's config references, and a later analysis (run lengths at a
repeat, candidate-start density, escalation rates) is a new named value
in the same file, never a new mechanism. (2) TWO ANALYSES, KEPT APART: the
PATTERN-BLIND analysis reads the exemplar once and serves every pattern
(file-general facts); a PATTERN-SPECIFIC analysis is a separate,
unrelated shape (a statistics-recording build of one pattern run over
the exemplar for one question) — two result files, two builds, as ruled
above, and neither grows to absorb the other. Consequences: [OPT-FIRSTSET]'s
design note reads a named value through the findings-file consumer
interface with a profile-less static default; the same interface serves
[OPT-A]'s rarest-byte prior and [OPT-4]'s collapse decision; the `freq`
block's FORMAT work stays under [DD-13b] and is not opened by this ruling.
(3) A SET OF STATIC NAMED ANALYSES SHIPS WITH PCREC (Frank, same
conversation: "it might be helpful to have a set of static named analysis.
'html', 'tsv', etc. that can be referred to") — canned findings for common
subject classes ("html", "tsv", "json", "log", "prose", ...) that a
target's config references BY NAME, so a caller gets a subject-aware
compile without running an exemplar analysis; a caller's own findings
file is the same shape and overrides or extends a named one. Provenance
follows the tree's derived-data rule (third_party/'s shape): a reference
corpus sample compiles to the shipped table through a generator beside
it, never hand-written. Consequence: the findings-file consumer interface
is the DEFAULT path, not an expert path — [OPT-FIRSTSET]'s cost model may
assume a findings value in the common case and fall back to the static
default only when no name is given.
(4) DESIGN CONSIDERATION, NOT A RULING (Frank, same conversation:
"consider for the named analysis that it's implemented by the include or
library opcode in rxt. not specifying it be so"): a named analysis may be
a shipped .rxt file carrying findings data blocks, resolved through the
SAME `-I` library path and include/library opcode pattern libraries use
([DD-13b], D118's `-I`), so "html" resolves the way any library name
resolves and a caller's own findings file is just another include — no
parallel lookup mechanism. The design note weighs this against a
dedicated lookup and records why, either way.

## D84 — the emitted-size cap is NOT deniable but IS overridable upward; shipped BYTES are a concern in their own right, and UNPREDICTABILITY is the worse half (Frank, 2026-08-28 ~23:1x, forty-fourth session, on r40's Q2/Q4)

**Context.** The [ART-SIZE] STEP 2 design note (docs/design/
artifact_size_term.md, r40) derived a NODE cap from D45's compile
budget — a node costs gcc ~5,930× a table entry, so a byte cap that
refused the 2 MB witness would also refuse `a{1,31000}` (1.38 MB, gcc
0.34 s) — and asked two questions: whether the cap may be turned off
(Q2), and whether table-dominated artifacts that are large to ship but
cheap to compile (K41's second witness: 1.25 MB, 92 % prefilter jump
tables) are this row's concern (Q4).

**Rulings.**
1. **Q2 — "agree" with the panel's shape:** the cap is NOT deniable
   (`-fno-size-term` never reaches it — a safety refusal a flag turns
   off is not one) but IS OVERRIDABLE UPWARD: `--max-emit-nodes=N` and
   a matching `pcrec_options` field, raise-only, hard-ceilinged by
   `PCREC_MAX_VM_NODES`; the effective value is STAMPED as a selection
   fact (D81). Every other resource limit in pcrec has a per-compile
   override (limits.md §3); this one's cost falls on the caller's own
   gcc, and on the [SEL-1] fallback path "change the pattern" is not
   always available.
2. **Q4 — "agree": a large byte count makes the artifact UNUSABLE, and
   the problem being UNPREDICTABLE is worse.** Shipped size is a
   concern in its own right, not a proxy for compile time. Consequence
   for the row: the "hard emitted-size cap" of the charter is TWO caps
   over one model — predicted gcc cost (nodes; D45's obligation) and
   predicted emitted BYTES (usability) — both refusing, both
   overridable upward on the same shape (`--max-emit-bytes=N`), both
   stamped. The MECHANISM that makes witness 2 large — the VM hybrid's
   inlined prefilter scaling with a bounded-repeat count, K39 — is
   [OPT-4]'s to shrink; this row's job is that no artifact ships past
   a stated size without the caller having asked, and that the size a
   pattern will produce is PREDICTABLE from the pattern (the model,
   its stamps, the refusal naming predicted vs cap) rather than
   discovered after a 1.2 MB file appears.

**Revisit-when.** [OPT-4] lands (witness 2 should then pass under the
default byte cap rather than refuse); or the model's error on the
prefilter term (r40 F1's refit) proves too wide to cap on — then the
byte cap binds on the MEASURED emitted size at the end of emission (a
post-check, exact, refusing before the file is written) and the model
is advisory.

**ADDENDUM (Frank, 2026-08-28 ~23:3x, same session): "I'd rather it FAIL
and document how to handle oversized results."** The byte half of ruling
2 takes the revisit clause NOW rather than later: the byte cap is an
EXACT post-emission check on the MEASURED emitted size (refusing before
the file is written; no model on the byte axis — the model stays for K
selection and its threshold only), so the outcome is predictable by
construction — a fixed number, a loud refusal — instead of by
prediction. Predictability is discharged by DOCUMENTATION, not
machinery: the refusal names the measured size, the cap, and the
levers; `docs/spec/limits.md` gets the constant plus a "Handling an
oversized artifact" section (raise the cap with `--max-emit-bytes=N` /
`--max-emit-nodes=N` when the size is acceptable to you; let the size
term choose K or force `--unroll=1`; `--engine`/`--no-captures` where
the pattern admits it; split or rewrite the pattern; read the stamps to
see which term produced the bytes), and [GUIDE-1] owes the use-case
paragraph when it exists. Nothing is emitted silently past the cap.

**ADDENDUM 2 (Frank, 2026-08-28 ~23:4x): the code-bytes cap value.**
Every size in this row is bytes of the EMITTED C SOURCE,
comment-excluded (`size_count.sh`'s definition); the `.o` a user links
is ≈ 17 % of that at r = 0.99 (census §5). On that clarification Frank
ruled `PCREC_MAX_VM_EMIT_CODE_BYTES = 500000` ("then 500k is fine") —
a judgement inside the measured empty band (corpus worst 284,035;
witness 2 at 836,621), ≈ 85 KB of `.o`. The spec states the `.o`
equivalence beside each constant so the limit reads in the unit a
user ships.

**ADDENDUM 3 (Frank, 2026-08-28 ~23:5x): the caps are an EMERGENCY
FAILSAFE, not a tuning.** The total-bytes cap stays at 1,000,000 (the
lane offered a gap-centred 850,000; not taken — "we can adjust the
number but it's really more of an emergency failsafe than a tuning").
The place a caller raises a limit for a real build is the pattern-source
file: a `config` block in the grown `.rxt` format
(docs/design/dd13_format/usecases_and_outline.md §2 wave 3) carries
pcrec option lines, so `pcrec --max-emit-bytes=N` inside a config
raises the cap for every target built `with` that config — declared
beside the pattern, per target, not a command-line habit. The CLI
override exists for the single-pattern case and for the harness.

## D85 — the REPLACEMENT (definition) model is a predicate-scanned TABLE on the forms model's shape; the core rx set is what remains after replacement (Frank, 2026-08-29 ~12:0x, forty-fourth session)

**Context.** Frank asked whether the "rx replacement model" — a
construct standing for another depending on options (`$` under `(?m)`;
D66's assertion-family expansions `\b ≡ (?<=\w)(?!\w)|(?<!\w)(?=\w)`,
`(?m)^ ≡ \A|(?<=\n)(?!\z)`, `\Z ≡ (?=\n?\z)`; the possessive-suffix
desugaring; the NEWLINE convention) — could be `--list`ed. It cannot
today because the replacements are code arms, not data ([DD-11]
cross-note, 9591d14).

**Ruling.** "I'd like the model for those replacements to be similar to
the FORMS model, where it scans a table with a predicate. That table
can be the rows we currently have, expanded, or its own. That model
works because it's simple, it exposes the process, it's expandable, it
aids testing, and it reduces the core rx set to its minimal set,
thereby reducing the optimization surface." So [DD-11]'s definitions
architecture is built on [ENG-FORM]'s shape (D82, `src/gen/emit_dfa.c`
layer 1): for each replaceable construct an ORDERED list of rows
`(predicate over the option scope → definition in CORE syntax)`, the
first applicable row wins, the last row always applies (the identity —
the construct IS core, or its option-independent form), and:

1. **exposes the process** — `--list-definitions` walks the SAME table
   the parser walks (the fifth registry surface; one derivation, two
   readers — learnings §3), so the replacement in force for a construct
   under a given option set is a printed fact, never a reading of code;
2. **expandable** — a new option-dependent form is ONE row, and a new
   construct that is definable in core syntax is a list, not an engine
   change; [DD-13b]'s `name`/`lib` resolution and the [LIB] store read
   the same table (a library definition is a row whose predicate is the
   library's presence);
3. **aids testing** — each row is a unit: a structural check that the
   row's definition parses to core, a sabotage row per row (swap the
   predicate, swap the definition), and the D66 `A == B` self-oracle
   (the construct's own lowering vs its definition's) per row;
4. **reduces the core rx set to its minimum** — every construct that IS
   a replacement lowers to core constructs before the engines see it, so
   the optimizer, the engine selectors and the emitters know only the
   core set: the optimization surface shrinks to what cannot be
   expressed as a replacement.

**Where the table lives** is [DD-11]'s design question, with both
options named by Frank: the registry rows (`RegRow`, D24) gain a
definition list, or a separate table keyed by row. The design note
measures both against D82's rule 4 (only constructs with ≥ 2 real forms
get a list) and D62 (modifier state resolves at PARSE time onto the
node — a replacement chosen by option scope is a parse-time act, like
the possessive-suffix desugaring `parse.c` already performs).

**Consequences / not built now.** [DD-11] stays not-started; this
entry is its charter's shape. Revisit-when: [DD-11]'s design note
opens, or [DD-13b]'s wave 1 needs `name` resolution before [DD-11]
exists (then the table's first rows are library definitions and the
option-scoped rows follow).

## D86 — lane choices follow a THREE-WAY model: one FEATURE lane, one OPTIMIZATION lane, one ADMINISTRATIVE/STRUCTURAL lane as needed (Frank, 2026-08-29 ~14:2x, forty-fifth session)

**Context.** With the spine complete (D79) and the bench loop running
beside pcrec (D78), the manager was choosing lanes one row at a time
from a flat queue ("[DD-13b] next; then [DD-11]; optimization rows from
the bench's outliers"). Frank ruled a standing structure instead.

**Ruling.** "I'd like to structure our lane choices on a 3-way model.
One lane is feature advancement like [DD-13b] or UTF; one lane is
optimizations advancement; and one lane, as needed, but
administrative/structural advancement like [DD-11] if available and
nothing else is higher priority." So, within the 3-concurrent-lane
ceiling (skill §3), the lanes are TYPED, not merely counted:

1. **FEATURE** — what pcrec can express or accept: the .rxt format
   ([DD-13b] → [LIB]), UTF-8 ([DD-12] → [M5]), feature modules. One at
   a time.
2. **OPTIMIZATION** — what the emitted matcher costs: the bench loop's
   outlier rows ([OPT-4], [OPT-A], [OPT-3] STEP 2+, [ENG-PGO] once its
   findings file exists). One at a time. Measured need first (D77);
   general mechanisms only (memory `pcrec-general-mechanisms…`).
3. **ADMINISTRATIVE / STRUCTURAL** — as needed, not always occupied:
   registry/definition tables ([DD-11]), spec tiers ([SPEC-1] lanes),
   checks and harness rows, doc consolidation. It runs when a row is
   available AND nothing of higher priority wants the third slot (a
   second feature or optimization row that genuinely partitions, a
   critic panel, a landing).

**Consequences.** The queue in wake.md is kept as three columns, not
one list; when a lane closes, its successor is drawn from the SAME
column (a closed feature lane opens the next feature row, not the next
optimization row); the box-concurrency rule (one heavy suite at a
time; the bench window handshake) still serialises the lanes'
validation — three typed lanes is a planning shape, not three
batteries at once. Milestones still open on Frank's word (skill §1);
the model says WHICH KIND of row is proposed for each slot, not that
the slots fill themselves.

## D87 — COMPOSITION is an AST-level operation inside pcrec: assigned group numbers, lexical scope wins, a caller-scope prefix, delivery into an inline struct (Frank, 2026-08-29 ~15:2x-16:1x, forty-fifth session, ruling the [DD-13b] r44 panel's blockers)

**Context.** The [DD-13b] design note composed patterns TEXTUALLY: `(?&name)`
is PCRE2's subroutine call and the referenced definitions are appended
as a `(?(DEFINE)…)` block at the end. r44-sem measured, on libpcre2 AND
pcrec, that appending silently changes a library's meaning: an absolute
numeric reference inside a relocated body (`(\d)\1`) re-targets into the
caller's capture space (a piece that matched `77` and rejected `75`
composes into one that rejects `5-77` and MATCHES `5-75`); a caller's
`(?J)` plus a colliding name hands the library's private helper to the
caller's group; and the expansion inflates `ngroups`/`nnames`, inverting
D61's promise that slots above `ngroups` belong to composition producers.
The manager recommended REFUSING absolute references and name
collisions. Frank ruled differently, and further.

**Rulings.**

1. **Absolute numeric references are LOCAL to the pattern they are
   written in; a group's number is an ASSIGNED property** — it defaults
   to the group's position in its own pattern but can be otherwise in a
   rewrite such as composition. So the composer RENUMBERS, it does not
   refuse: `(\d)\1` in a library keeps meaning "this piece's own group 1"
   wherever it lands. Consequence: composition cannot be the textual
   DEFINE-append (PCRE2 numbers by position and has no way to say
   otherwise); it is an AST-LEVEL OPERATION INSIDE PCREC — the group node
   carries its assigned number, references bind to nodes, the slot layout
   follows the assignments. This also answers "who expands": pcrec does
   (`--source`/`--lib-path`, [LIB]'s resolver on D85's table), and the
   harness's textual EXPAND survives only as an ORACLE CONTROL on the
   population where it is valid (no absolute references, no collisions —
   exactly what python/libpcre2 can check).

2. **Names of local groups override incoming ones.** A caller's own
   `(?<w>…)` wins over an injected definition `w` — the position paper's
   "own groups win", restored. A library's internal `(?&w)` binds to the
   library's `w` (lexical scope of the file that defines it), so injected
   definitions are NAME-QUALIFIED internally by the composer; `(?J)`
   shadowing cannot reach them. Lexical scope wins in both directions.

3. **A syntax addition, a deliberate break from PCRE2: a subroutine call
   may carry a PREFIX selecting a scope**, so a definition can reference
   the CALLER's groups explicitly (spelling is the manager's — leading
   shape `(?&<scope>.<name>)` with a reserved scope word for the caller;
   names cannot contain `.` in PCRE2, so the separator is free).
   Whether a prefix may also reference CALLED groups is settled by
   ruling 5: yes, where the call is declared as delivering.

4. **The explicit-number spelling is a SERIALIZATION pcrec both emits and
   accepts, not the composition mechanism.** Frank considered ("doubtful")
   composing outside pcrec via an explicit-number syntax and a textual
   renumberer; rejected because the renumberer would need a second PCRE2
   parser (every reference form — learnings §3's drift), the oracle could
   not read the extended text, and the assigned-number concept must exist
   in pcrec regardless. `--emit-composed` (name TBD) writes the composed
   pattern with assigned numbers spelled out; the harness's A==B control
   recompiles it. If a different front end ever needs composition, the
   spelling is the interchange format.

5. **Delivery into a struct: context naming IS struct naming.** With the
   feature that loads results into a generated struct (one field per
   named group), a scope prefix is a PATH and a struct is a path: a
   definition's delivered groups appear as a NESTED, INLINE struct member
   named by the CALL SITE (`struct { rx_span local, domain; } from;`),
   declared in place — no named type per definition, so the artifact
   stays self-contained and two libraries' `email` cannot collide; the
   reference prefix spells the member path (`r.from.local` ⇔
   `(?&from.local)`). Per CALL SITE, not per definition: a definition
   called twice needs two names (defaulting to the definition's name;
   given explicitly when that repeats). A call declared as delivering
   gets the member and its slots above `ngroups` (D61's delivered
   slots); an undeclared call stays capture-transparent (PCRE2's
   default, zero cost). What cannot be a finite struct is not
   deliverable: a recursive definition, a call under a repeat — a
   delivering declaration on those is a refusal with the reason
   (iterated capture is a separate question, out of this row). Two call
   sites of one definition are DISTINCT C types (assignment needs
   `__typeof__`; gcc-dialect target; one sentence in the spec); a named
   typedef per definition is a later opt-in. Field order is
   assigned-number order — the struct is the slot table seen through
   names: one derivation for `RX_NCAPS`, the struct and `--emit-composed`.
   A library adding a delivered group changes the user's struct TYPE —
   the honest, visible version of r44-sem's "a library edit moves
   RX_NCAPS".

6. **Duplicate names within one scope path are ONE field, populated by
   the FIRST SET group of that name in number order** — PCRE2's own
   `pcre2_substring_get_byname` rule, made structural; alternation
   branches populating one field is the intended use
   (`(?<num>\d+)|0x(?<num>[0-9a-f]+)`). Scope paths differ, so a
   caller's `w` and a library's `w` never merge. The raw slot table keeps
   every duplicate as its own slot (numbering never collapses); only the
   struct view merges.

7. **Group-number assignment rules** (Frank's examples: `(3:abc)(1:xxx)(yyy)`
   → 3, 1, 2; `(3:abc)(1:xxx)(yyy)(fff)` → error; shorthand, spelling
   TBD):
   (a) 0 is the whole match; `(0:…)` is an error.
   (b) An implicit counter `c` starts at 1. An unnumbered group takes `c`
       then `c += 1`. A numbered group `(N:…)` takes `N` and RESTARTS the
       counter, `c := N+1`.
   (c) A number assigned twice, by any mix of explicit and implicit
       assignment, is a compile error naming both sites — never a silent
       renumber.
   (d) `ngroups` = the highest assigned number; `RX_NCAPS = ngroups+1`;
       numbers in `1..ngroups` held by no group are REAL SLOTS THAT ARE
       NEVER SET (`-1,-1`) — a caller's `caps[N]` is always in range.
   (e) Branch reset `(?|…)` keeps its meaning: within one alternative
       the rules apply; the same number in different alternatives is the
       feature; explicit numbers are treated like implicit ones there.
   (f) `\N`, `\g{N}`, `(?N)`, `(?(N)…)` bind to the ASSIGNED number. A
       backreference/condition on an unassigned number behaves as an
       unset group (PCRE2's rule); a CALL to an unassigned number is an
       error (no body to call).
   (g) Relative forms `(?-1)`, `\g{-1}` keep PCRE2's textual-position
       meaning and survive relocation unchanged (r44-sem verified).
   (h) Names are orthogonal to numbers (ruling 6).
   (i) Composition assigns a definition's groups a base above the
       caller's `ngroups`, preserving local order and gaps; explicit
       local numbers are RE-BASED, never copied; the caller's numbers
       are never touched.
   (j) `--emit-composed` prints every group in explicit form; the
       serialization round-trips under (a)-(d) without change.
   Spelling constraint (manager): the extension lives in the `(?` space
   so no legal PCRE2 pattern changes meaning — leading candidate
   `(?<3>abc)` (a name cannot start with a digit in PCRE2, so it is
   invalid today and free), `(?<name=3>…)` or similar for named-and-
   numbered; the note settles it.

**Open (Frank, TBD as of this entry):** nothing on the mechanism; the
spelling of the prefix, the numbered group and the delivering-call
declaration are the manager's per the 14:5x ruling. The struct-loading
feature's own plan row is the consumer of ruling 5 and must cite this
entry when it opens.

**Supersedes** in the [DD-13b] note: §2.3's textual EXPAND as the
producer (it is the control), §2.4's "impossible by construction"
collision story, §0.3 D-a, and the [DD-14.G] constraint "elision may not
change RX_NCAPS" (the bar is: emitted code byte-identical and slots
`1..ngroups` identical; delivered slots live above).

## D88 — ONE ARTIFACT PER EMITTED FILE, ALWAYS; composition of artifacts is LINKING, never a multi-pattern translation unit (Frank, 2026-08-29 ~21:5x, forty-fifth session)

**Context.** The emitted-size caps (D84), the artifact size log and the
new advisory size warning (`--warn-emit-bytes`, default 250,000) all
measure ONE artifact — the `.c` + `.h` a single compile call emits (D58's
per-call rule). Frank asked whether that accounting holds for sources
with more than one artifact ([DD-13b]'s multi-target files) and whether
[V-E]/[EMIT-SET]'s idea of "several patterns → one emitted unit" should
instead be "different files, linked at build".

**Ruling.** "Agree, record it as D88": every emitted file holds exactly
ONE artifact — one pattern, one prefix, one `.c` + `.h` — and anything
that needs more than one artifact gets more than one file, linked at
build. Consequences:
1. [DD-13b] §2.7 / r44 M10 stand as the general rule: N targets → `-o
   <dir>` writes `<dir>/<prefix>.c` + `.h` per target; a single-file
   `-o` with N > 1 targets is refused. There is no multi-artifact TU.
2. [V-E] / [EMIT-SET]: an "emission set" is a DIRECTORY of per-artifact
   files plus a manifest header, never a combined translation unit.
   R-VE-3's content-addressed sharing of tables across artifacts is a
   LINK-level concern (a shared object, if ever), deferred under D77
   with no measured need.
3. Caps, the size log, `--warn-emit-bytes` and the bench's `.so` unit
   all remain per artifact and comparable; APPROACH's self-contained
   artifact invariant and `-p` prefix isolation hold by construction.
4. The harness's own drivers that link several prefixes into one binary
   (tests/registry's definitions oracle, the atomic/lookaround
   differentials) are the model: many artifacts, one link.
Cross-notes: [DD-13b] §2.7, [V-E], [EMIT-SET], limits.md (the warning's
unit).

### D88 addendum 1 — the per-file rule is ONE EXPORTED CALL INTERFACE per file (Frank, 2026-10-12, session 109, with D163)

- **Ruling (Frank):** "the file artifact rule should be 'one exported rx call interface per file' which would be the wrapper." A file may hold several compiled machines (D163's composite: a controller over private sub-artifacts; the VM hybrid's embedded prefilter engine already did this), but it exports exactly ONE call interface: one prefix's entries + one rx_info. The rest of D88 stands: composition of independently EXPORTED artifacts is linking; there is no multi-interface translation unit.
- **[EMIT-ENTRIES] gains a category (Frank, same ruling):** "keep but leave static". Each entry is EXPORTED, KEPT STATIC (needed by an exported entry, or by the composite's controller), or OMITTED. Sub-artifact entries a controller calls are kept static; unused ones are omitted, and so are their rx_info structs.

## D89 — COMPOSITION NUMBERING: the definition's wrapper takes a group number INTERNALLY; a library's groups are NON-CAPTURING to the caller by default; delivery is BY NAME; PCRE2's grouplist arguments are TBD (2026-08-30, Frank, forty-sixth session — the Q-W1/Q-W2 rulings)

1. **Q-W1, ADOPTED with a narrowing.** A bound definition is injected as
   `(?(DEFINE)(?<name>body))` appended after the caller (closure order,
   w1_impl.md §2.4); the wrapper takes the next group number — required,
   because `callgraph.c` binds calls by `A_CAP.u.cap.no` and a second id
   space would be a second key in the binder (§2.6). That number is
   INTERNAL. The caller-visible half r45sem attached ("one permanently
   empty slot, first delivered group at `ngroups+2`") is WITHDRAWN:
   Frank — "the groups that are assigned are useless … if we use define
   as a wrapper, we should have syntax included when wrapping to redefine
   them to non-capturing".
2. **A library's groups are non-capturing from the caller's side, by a
   two-tier rule.** (a) A lib group referenced by nothing inside the lib
   (no backreference, no call targets it) is REWRITTEN to `(?:…)` in the
   composed text — truly non-capturing, zero slots, and the PCRE2 textual
   control is the same pattern byte for byte. (b) A lib group the lib
   itself needs (a backref target, a nested call target) and the wrapper
   stay capturing but HIDDEN: an engine slot above `ngroups`, absent from
   `groups[]`, no name lookup. `rx_info.ngroups` is the caller's count.
   (c) DELIVERED groups are the only lib groups the caller sees — by
   NAME in `groups[]`, slot above `ngroups`; the number is the artifact's
   business and is never authored. The caller's ordinary tool for "what
   the call matched" is its own group around the call, `(?<a>(?&dd))`.
3. **Q-W2, REFUSED for W1**: `(?R)`/`(?0)`/`(?00)`/`\g<0>` inside a bound
   definition — diagnostic "the ruling is missing, not the meaning"; the
   "0 means the lib's own wrapper" reading is reserved.
4. **PCRE2's capture-returning calls are TBD, not adopted.** PCRE2 (newer
   than the box's 10.46, which REFUSES the spelling — measured) has
   `(?&name(grouplist))`: retain the listed groups in the caller, listed
   by whole-pattern number. W1.4's delivery has these semantics — so it is
   no longer "a named deviation" (§2.8's framing is to be re-anchored) —
   but Frank rejects the numbering ("I don't like that I have to specify
   the numbers of the resulting groups … you'd have to count them out and
   know the order they were assigned"). On record as the candidate
   spelling if pcrec ever needs in-pattern syntax: `(?&dd(2))` = "pull
   dd's LOCAL group 2 in as a new caller group numbered at the call
   site, counted by parentheses", `(?&dd(2)(1))` for several,
   `(?&dd(?<digit>2))` named. In `.rxt`, delivery is declared by the
   lib's own names; no in-pattern syntax is built in W1.
5. **The Q7 residual is ACKNOWLEDGED as structural** (K42): absolute
   references after re-basing and colliding names have no external
   oracle; W-8 is valid only on W-1's population; a D27 author shares the
   oracles. Not W1.3's to discharge.
6. **PCRE2 upgrade path**: the box is at the newest packaged PCRE2 for
   its Ubuntu; a newer PCRE2 comes only from GitHub — as a git sub-repo
   in pcrec if wanted (Frank; plan row [PCRE2-UP], not started). It would
   move differential baselines (a PC-2 re-survey) and give W-8 the
   grouplist oracle.
Consequences: w1_impl.md §2.6/§2.7 and the S9b spec hunk are REVISED
before [DD-13b.W1.3] is chartered (the hidden-groups rule is a composer
rule; W1.1/W1.2 are untouched); §2.8's "named deviation" framing is
re-anchored to PCRE2's grouplist semantics at W1.4's re-check.
Cross-notes: D87, D26 (syntax follows PCRE2; refusals name the module),
memory `pcrec-general-mechanisms-not-special-cases`.

## D90 — EVERY NUMERIC LIMIT LIVES IN ONE TABLE (`src/core/limits.def`) THAT `--list-limits` DUMPS AND THE SPEC DERIVES FROM; a new number is a table row, never a bare `#define` (2026-08-30, Frank: "we tend to expose internals … consider: is there a table internally of numbers that can be a --list target")

Measured 2026-08-30: sixteen numeric limits in eight files under four
naming schemes (`PCREC_*` in limits.h — five of them; `VM_DEFAULT_STEP_
BUDGET`/`_WORK_BUDGET` in emit_vm.c; `PCREC_PREFIX_K_MAX`/`_OFSK_MAX_SET`/
`_MINW_MAX` in internal.h; `RC_NUMBER_MAX`/`BR_NUMBER_MAX` in the modules;
the NFA and subset caps spelled differently again); six with a runtime
override, one with a build-time `-D` (the anchored ceiling), the rest
none; docs/spec/limits.md §3 carries the values BY HAND — the K25 class
of staleness, and the shape under which the [OPT-5] knee would have
become one more secret number.
Ruling: [LIM-1] builds an X-macro table — `name, value, unit, kind
(compile budget | runtime capacity | size cap | selection knee), override
(flag | -D | none), spec anchor, one-line what-it-bounds` — from which
limits.h and every default derive; `pcrec --list-limits` dumps it as TSV
per table_contract.md; the registry check pins limits.md §3 against the
dump; a sabotage row catches a bare numeric `#define` outside the table.
[OPT-5]'s knee is born as a `selection knee` row, override `none` until a
measured need (D77). Folded into the same lane: the size-cap RESCUE
stamps `_ENGINE_SEL "selected"` (bench O-10 preview) so a fallback bucket
misses it — a distinct `_ENGINE_SEL` value, a D80 spec hunk, no abi bump
(a value, not scaffolding — D76). Order: [LIM-1] (admin) then [OPT-5]
(optimization), both after [DD-13b.W1.1]'s battery.
Cross-notes: D80, D76, D77, D86, docs/spec/limits.md §3, table_contract.md.

## D91 — SCALAR-FIRST BEFORE SIMD, and the two SIMD budgets (Frank, 2026-08-31, forty-seventh session)

**Ruling (Frank's words):** "i like our current methodology of trying to
get it as fast as possible without simd before we implement because i
don't want the simd crutch to hide inefficiencies or opportunities."
SIMD is layered ON TOP of an already-optimal scalar shape, never used to
paper over a structural inefficiency. The worked example that earned the
rule: [OPT-5] STEP 0 — the counted DFA's 5-6× loss to the VM was a
dependency-chain SHAPE (data-dependent loop-carried load), and the
scalar fix (the scan edge, address-only cursor) captures the win with
zero vector instructions; SIMD run-extension stacks on top as a further
multiplier. Had SIMD been reached for first, the structural defect would
have persisted underneath it on every non-SIMD path and every
future machine shape.

**The two SIMD budgets (Frank, same ruling).** SIMD emission has two
distinct sites with different dispatch economics, and designs must not
conflate them:
1. **The PREFILTER** — run ~once per match point, then scans many bytes:
   dispatch/selection cost is NOISE there. All SIMD implementations can
   live in ONE compiled artifact (one emitted helper per class shape,
   ISA ladder or dispatch-once inside), selection at runtime, no
   artifact variants. libc's own memchr (ifunc + PLT, paid today on
   every prefilter call) is the standing proof the model costs nothing
   at that site.
2. **INSIDE THE PATTERN** (e.g. a scan edge in the hot match loop) —
   potentially hit many times per match: dispatch may NOT be noise, and
   the one-helper conclusion must be re-measured at that site rather
   than inherited from the prefilter argument.

**Corollary on memchr (Frank):** memchr was the default assumption, but
where the compiler can PROVE the scan window is short (pattern-derived
bounds — minw/maxw machinery — or a counted repeat's own bound), a
short-window scan spelled as memchr is the wrong emission: measured
2026-08-30, memchr is NEVER inlined (PLT+ifunc even at constant length
8) while constant-length memcmp/scalar compares inline for free. A
proven-short window earns an inline scalar scan or constant-length
compare instead. Long-run/rest-of-subject scans stay memchr (the call
amortizes; correct as-is).

**Revisit-when:** a measured case where the scalar-optimal shape and
the SIMD-friendly shape genuinely diverge (i.e. scalar-first would
build something SIMD must then undo) — none known today; the scan
edge is evidence of the opposite.
Cross-notes: D77, D82 (the form slot SIMD drops into), [OPT-SIMD],
[OPT-5] STEP 1 rulings R1/R2, studies/simd1.

## D92 — PCRE2 IS THE MINIMUM TARGET, NOT THE SPECIFIC TARGET (Frank, 2026-08-31, forty-seventh session)

**Frank's words:** "we are at the point where pcre2 is a minimum target
more than a specific target."

**What this changes.** The project's posture toward PCRE2 moves from
destination to FLOOR. Compatibility on the shipped surface remains
guaranteed and D26 remains the law for it (what a pattern MATCHES is
exact; construct reality and module ownership exact; diagnostic wording
tiered) — nothing about the compatible surface loosens. What changes is
the ceiling: pcrec's own capabilities are the point, and exceeding
PCRE2 is a legitimate roadmap direction, not scope creep. The existing
instances that anticipated this: the M4-SUBST beyond-PCRE2 template
direction (Frank, 2026-08-13, SR-10's flagged-namespace discipline),
the AOT-only wins (compile-time group-reference checking), and now the
[OPT-5] mechanism arc — the scan edge already gives pcrec performance
semantics PCRE2 does not have, and STEP 3 (construction-time synthesis)
makes some of PCRE2's own practical limits obsolete inside pcrec.

**Disciplines that survive unchanged:** SR-10 (everything past PCRE2's
surface lives in pcrec's clearly-flagged namespace or behind opt-in, so
the D26 compatibility story stays clean); D77 (beyond-PCRE2 features
still wait for a measured need or Frank's call, not built on spec);
the reject table (what the BARE default refuses stays PCRE2-shaped —
exceeding the floor is opt-in, never a silent default divergence).

**First candidate instance, deliberately NOT acted on:**
PCREC_MAX_REPEAT = 65535 is today a D26 bound (PCRE2 refuses {65536};
so do we, with its measured error semantics). Once [OPT-5] STEP 3
lands, a counted repeat is a u64 field and the 65535 ceiling is pure
compatibility. Under this decision an OPT-IN raise (a flag or limits
override accepting counts PCRE2 refuses) becomes thinkable; the
DEFAULT keeps refusing at 65535. Left for Frank's ruling when STEP 3
is real.

**Revisit-when:** a beyond-floor divergence is proposed for the bare
default (that would need its own decision, not this one); or the
compliance page's framing ("distance to PCRE2") starts reading wrong
against a tree that exceeds it — the page then gains a "beyond the
floor" section rather than bending the survey.
Cross-notes: D26, SR-10, D77, [M4-SUBST]'s beyond-PCRE2 paragraph,
[OPT-5] STEPs 1-3, docs/pcre2_compliance.md.

## D93 — A `.rxt` SOURCE'S COMPOSED CONFIG WINS OVER A COMMAND-LINE FLAG ON THE SAME AXIS (Frank, 2026-09-01, forty-ninth session — ratifying lane w12's [DD-13b.W1.2] call)

Decision: when a `--source` build's target has a composed `config` setting
an axis and the command line sets the same axis, THE FILE WINS. Stated in
`docs/spec/cli.md` (the lane's D80 hunk); the in-tree precedent is the
harness's own `RXTFLAGS` rule ("appended LAST so a directive on the same
axis wins").

Why (Frank's framing, which is the ratification's substance): treat `.rxt`
files like C source files. A target is the artifact's DEFINITION, not
ambient user preference — "you wouldn't change a C function name via cli
options." Letting an ambient flag silently reshape a named target would
make the same target name produce different artifacts per invocation,
which also breaks H11's free identity control (every target must answer
identically to its block's own compile). The call is NARROW: flags on axes
the file does not set behave exactly as before.

The honest counterargument is on record (most CLIs let the command line
override config files); it lost to the source-code framing. Revisit-when:
a real user scenario needs a CLI override of a file-set axis — the likely
shape then is an explicit loud override flag, never a silent precedence
flip.

Cross-notes: [DD-13b.W1.2], docs/spec/cli.md, tests/harness `RXTFLAGS`,
lane report docs/dev/lanes/w12_report.md §3.2.


**ADDENDUM (Frank, 2026-09-16, sixty-sixth session — the `tune` axis):
the rule HOLDS for `--tune`, and the `--engine` exception stays
unique.** A target's `tune` config line wins over an explicit CLI
`--tune`, with a loud non-fatal stderr diagnostic naming both sources
and values; no override flag is added. Rationale (r60/D103 record,
opt_dial_design.md §1.2 as revised): `--engine`'s CLI-wins exception
had a forcing reason (a config engine can cause refusals in
comparability work) that an answer-preserving axis lacks, and a second
exception starts turning this rule into a list. The r60 panel's S2
stands: "answer-preserving ⇒ exception candidate" is explicitly NOT
the rule.

## D94 — THE ABI RITUAL'S SITE LIST IS "EVERY READER OF THE NUMBER, FOUND BY GREP", NEVER A HAND-ENUMERATED FOUR (Frank, 2026-09-01, forty-ninth session, ruling opt5d's Q6 — "agree. this is the right direction")

Decision: D76's re-pin ritual stops naming FOUR sites. At every abi bump
the lane greps the tree for readers of the number (the `.abi` stamp, every
test expectation, every spec sentence, the gate pin) and moves ALL of
them; the CLAUDE.md situation-index row says so.

Why: the four-site checklist was hand-enumerated and drifted from its
subject exactly the way this project's hand-copied counts always have —
lane opt5d found a FIFTH reader (docs/spec/match_api.md's "abi is
N" sentence, then at ~line 159, now `§6¶17`) already stale at 13 after [CC-CLANG]'s bump to
14, while the enumerated four all moved. learnings §3's one-derivation
rule applied to a checklist: enumerate by search, not by memory.

The stale fifth site is fixed at the w12 merge (which renumbers to 15
anyway). Cross-notes: D76, [CC-CLANG], docs/design/opt5_step2_twopass.md
F5/Q6.

### D89 addendum (2026-09-03 18:2x EDT, Frank, fifty-first session — the Q-W3 ruling and three companions; the lib-side interface is EXPLICIT)

Frank, on W1.3's question "is every named group in a definition
delivered?" (built as yes by lane w13): four rulings, verbatim in
substance.

1. **A group-number reference within a pattern always works, regardless
   of external reference.** Reaffirms D87 rule 1 / rule 7(i): `\N`,
   `(?N)`, `(?(N)…)` inside a definition mean the definition's OWN group N
   wherever the piece lands; the composer re-bases, never refuses, and an
   internally-referenced group is never erased (it is the HIDDEN tier of
   point 2(b) above). Measured by w13's M1 (`\1` → `\3`, meaning kept).
2. **For library use, the library explicitly provides the names it
   intends to export.** Point 2(c) above is REVISED: delivery is no
   longer "every named group"; a definition DECLARES its exported names,
   and a named group that is not exported is hidden (if referenced
   inside the lib) or erased (if not) — the three tiers w13 built already
   carry the undelivered case. Default: nothing exported. Manager's
   spelling (dd13b syntax is the manager's): a pattern-block line
   `export <ident>{, <ident>}` (the `config-list` shape `with`/`use`/
   `from` already use); naming a group the definition does not declare
   is a refusal naming both.
3. **The namespace reference syntax for subroutine calls keeps groups
   from clashing and lets the same definition be referenced twice.**
   This is format_design.md §1.5 B2/B3 as designed: a DELIVERING call
   `(?&site=name)` names a scope `site`; the delivered groups are reached
   as `site.group` (`(?&site.group)` in a pattern, `r.site.group` in the
   struct view, the string `site.group` as the `groups[]` row name);
   `(?&=name)` uses the definition's own name as the site; two
   delivering calls of one definition under two site names are two
   scopes. So a delivered `groups[]` row is site-qualified and exists
   ONLY for a delivering call — W1.3's FLAT injection of lib names into
   the caller's table (no site) is WITHDRAWN.
4. **There is a form for calling an external definition WITHOUT saving
   its named groups.** That form is the plain call `(?&name)`: PCRE2's
   own spelling with PCRE2's own capture-transparent meaning (D26 keeps
   it), which B3 already defines as the non-delivering default; Frank's
   candidate `*.name` would be a second spelling of the default and is
   not adopted. Delivery is what a site opts into with `=` (D87 rule 5:
   an undeclared call stays capture-transparent at zero cost).

OPEN, asked of Frank in the same exchange: whether a delivering call in
W1.3 RETAINS the callee's exported groups after the call returns (the
grouplist semantics of point 4 above, previously W1.4's), or whether
W1.3 lands the export list + the delivering-call syntax + the site-
qualified name table with retention following in W1.4. Manager's
recommendation: retention rides the delivering call — a delivered row
that always reads (-1,-1) is the half-feature these rulings remove.

**Addendum 2 (same exchange, 18:3x EDT).** Frank: `*.name` should instead
IMPORT the exported names WITHOUT a namespace ("handy"); pick another
spelling for the no-save call — `#`, `^` or `!`. Manager: `^` is B2's
"one scope up" segment and cannot be reused; `#` is PCRE2's comment
character under `(?x)` and reads as a number. The call family as now
ruled (every new spelling still owes the §1.5 measurement: refused by
libpcre2 10.46 before adoption):
- `(?&name)` — the plain call: capture-transparent, delivers nothing
  (PCRE2's own meaning, D87 rule 5).
- `(?&site=name)` / `(?&=name)` — deliver the definition's exports under
  the scope `site` (or its own name): rows `site.group`.
- `(?&*.name)` — deliver the definition's exports FLAT into the caller's
  own scope: rows named as exported; a clash with a caller group or with
  another flat import is a REFUSAL by name (the duplicate-declaration
  rule of §2.2; D87 rule 2's "caller wins" governed the withdrawn
  implicit injection, not an explicit import).
- an explicit no-save spelling: manager's pick if one exists is
  `(?&!.name)`, identical in meaning to the plain call; manager's
  recommendation is NOT to add it (two spellings of the default; the
  plain call is already the no-save form and PCRE2 fixes its meaning).
  Frank to confirm or override.

**Addendum 3 (18:4x EDT, Frank): "your syntax of plain call doesn't
import is a change in direction but i think its a good call. it doesn't
do anything surprising. !.rxname is therefore not needed."** RULED: the
plain call `(?&name)` is the no-delivery form; no explicit no-save
spelling exists. The family is three: plain, `site=`/`=`, `*.`.

**Addendum 4 (18:5x EDT, Frank).** (1) "You can remove capture from the
callee if it is not internally or externally referenced" — the ERASED
tier (point 2(a)) extended to the per-composition view: a group that is
neither referenced inside the definition nor exported-AND-delivered by
some delivering site in this composition is rewritten non-capturing and
spends no slot; an `export`ed name with no delivering site in the
composition is erased too (the export list declares what MAY be
delivered; the composition decides what IS). (2) RETENTION RIDES THE
DELIVERING CALL in W1.3 (manager's approach agreed): the exported hidden
slots are copied into the site's slots on the delivering site's return
path, trailed like any capture write; plain calls copy nothing; the
delivered rows and retention are ONE unit — if retention slips, the
branch merges WITHOUT the rows and both land as W1.4. The oracle for a
non-recursive definition is the body inlined textually at the site with
its groups renamed `site_x` (a legal PCRE2 pattern). (3) The flat import
is spelled `(?&*=name)`, not `*.name` — consistent with `site=name`: the
left of `=` is the destination scope and `*` is the caller's own. Owes
the §1.5 libpcre2-refusal measurement before adoption, like `site=`.

### D94 addendum (2026-09-16, from lane battriage's triage of the 2026-09-15 W23 merge battery)

D94's original 2026-09-01 lesson was that the abi-bump re-pin ritual's
site list is "every reader of the number, found by grep" rather than a
hand-enumerated checklist — because a hand-enumerated four missed a
fifth reader (docs/spec/match_api.md's own "abi is N" sentence, now `§6¶17`). The
grep half of that fix has a gap of its own, found live rather than by
inspection: `e1bf0025`'s already-ratified `[PORTFIX]` fix (the
gcc-vs-clang21 label-declaration fix, abi 24→25) re-pinned every site
its own grep found by searching for the literal old abi digit and the
two known abi-citing strings (`.abi = 24`, `ABI_EXPECT=24`, the
`match_api.md` history-chain sentences, now `docs/dev/history/abi_changelog.md`) — and that sweep, BY
CONSTRUCTION, cannot find a manifest whose rows never cite an abi
number at all but whose recorded VALUES move anyway as a consequence of
the same scaffolding change.

`tests/codegen/run_cpset_structure.sh`'s CHECK 3 (the [M5.0] stage-1
stamp-census manifest, `tests/codegen/manifests/m5_stage1_stamps.tsv`)
is exactly that manifest: `e1bf0025`'s label-emission change
(`"%s  %s:\n"` → `"%s  %s:;\n"` in `emit_scan_loop`) adds one byte per
label instance actually emitted, which moved two of the manifest's 76
`EMITTED_BYTES` rows by a small amount (+3 and +2 bytes) with the
manifest text itself never mentioning "24", "25", or `.abi` anywhere —
so grepping the old abi number, however completely, structurally
cannot surface this reader. Found live 2026-09-15 by lane `battriage`
triaging the W23 merge battery's non-chartered reds (`docs/dev/lanes/
battriage_report.md`, item (c)): the two moved rows were traced BYTE
FOR BYTE to `e1bf0025` by recompiling both witnesses with
`--emit-main` before being re-recorded, so the drift is a legitimate,
fully-accounted consequence of an already-ratified change and not an
unreviewed movement — but the ritual's own sweep did not, and could
not, have found it.

**The site-list rule (D94/CLAUDE.md's situation-index row) gains a
named reader class**, alongside "text cites the abi number":
**manifests (or any other stored artifact) recording a SIZE OR BYTE
COUNT derived from the emitted text.** These are found by asking a
different question than the grep — not "what cites the abi digit" but
"what reads a number derived from the emitted text" (`.abi` stamps,
size-log rows, identity-gate manifests, any per-pattern byte-count
pin) — and checking whether the scaffolding change being bumped moves
any of them, independent of whether their own text names the abi
value at all.

## D95 — K43 IS DISCHARGED BY AN EXCLUSION LIST IN THE LINTGEN RUNNER, NOT BY CHANGING EMITTED CODE (2026-09-04 08:4x EDT, Frank, fifty-first session)

Direction (b) (a designated-range initializer) was REFUTED by measurement
(K43's row: it moves gcc 15's CWE-457 false positive from the slot-array
read to the trail rewind, 7 artifacts clean / 2 newly red, main and the
branch exact inverses, +578 B per VM artifact) and never merged. Frank:
"1.a obviously. i have a vision of you mentioning in the future that it
turns out there was some code path where the read was uninitialized and
we didn't see it because we suppressed it. but i will accept that risk.
remove the previous change if it either harmful or otherwise burdensome."
RULED: option (a) as a DOCUMENTED EXCLUSION LIST in the LINTGEN runner
(tests/harness, the -fanalyzer compile pass) naming the false-positive
SHAPES with the K43 diagnosis beside each — not pragmas in the emitted
code (the artifacts stay free of analyzer-specific text). The accepted
risk is recorded here in Frank's words; the list is re-measured whenever
gcc moves (an entry that stops firing is removed, K35's staleness shape),
and K48's axis-aware tripwire lands in the same pass. Nothing to remove:
(b) was dropped from lane/edge1 before its merge.

## D96 — THE PER-ARTIFACT SYMBOL PREFIX APPLIES ONLY TO EXPORTED ITEMS (2026-09-04 08:4x EDT, Frank, fifty-first session; filed as [PFX-1])

Frank: "we set up the prefix naming convention under different assumptions
(that there were going to be multiple pattern items per .c file). that is
not the case (as you decided). therefore the only items getting the prefix
should be the exported items." One artifact per translation unit means
internal statics, labels and internal macros cannot collide with another
artifact's; only what a consumer sees — the entries, `rx_info`, the
documented `RX_*` stamps/macros, the header's contents, i.e. docs/spec/
match_api.md's contract — needs the per-artifact spelling. RULED as the
direction; BUILT under [PFX-1] with STEP 0 = a census of every prefixed
identifier in an artifact classified EXPORTED (in the spec) vs INTERNAL,
plus every harness site that reads an internal name (W1.3.1's four
flush_block sites are the known ones). An abi event when it lands (D76/
D94). Consequence for W1.3.1: option 1 (the harness carries the target's
prefix) is confirmed, and it shrinks to the exported names once [PFX-1]
lands — sequence [PFX-1] STEP 0 before W1.3.1's build.

**D96 addendum (08:5x EDT, Frank):** "exported" means (1) visible beyond
the .c file's compilation — through linking — or (2) in the .h file. And
a SHARED, CONSTANT higher-level header for the items that are true across
every artifact (the `PCREC_ERR_*` codes, `PCREC_UNSET`, `PCREC_ENGINE_*`,
any common types) is to be CONSIDERED, with the question "can a user
include two artifacts' .h files in one translation unit without conflict?"
TESTED. Measured at once (manager, two artifacts `-p rx` / `-p zz`, one TU
including both headers, `gcc -Wall -Wextra -Werror -c`): COMPILES CLEAN
today — every type and entry is prefixed and the shared constants are
byte-identical `#define`s in both headers, which C permits (identical
redefinition). So the mechanism that keeps two headers compatible today
is "the shared block is emitted identically everywhere", unpinned. [PFX-1]
STEP 0 gains: (a) a codegen check — two artifacts, one TU, -Werror, plus a
pin that the shared block is byte-identical across artifacts; (b) the
shared-header option weighed against APPROACH's self-containment promise
(a second file the consumer must carry vs identical duplicated blocks).

**D96 addendum 2 (09:0x EDT, Frank):** "the value of a constant additional
.h file is that there are some values that are going to be the same across
all patterns. those now get a separate version so that their header values
don't collide. ideally, we should have one version so that the same value
can be used across multiple patterns rather than different for each one."
READ AS THE DESIGN: the cross-artifact items — the error codes, `PCREC_UNSET`,
the engine ids, AND the common TYPES (today `rx_ctx` and `zz_ctx` are
distinct types of the same shape, so a consumer cannot write one routine
that drives two artifacts) — live ONCE, unprefixed (`pcrec_*`), in a shared
runtime header (`pcrec_rt.h`-shaped, versioned with the abi); a per-artifact
header carries only that artifact's exported entries and its `rx_info`.
Consumer code then becomes generic over artifacts. DELIVERY is STEP 0's
question: a separate file the consumer carries, or the same block EMBEDDED
verbatim in every artifact's header under an abi-versioned include guard
(`PCREC_RT_ABI_<n>_H`) — the second keeps APPROACH's self-containment (each
artifact still compiles alone), makes two artifacts at the SAME abi share
one definition (the guard skips the second copy) and makes two artifacts at
DIFFERENT abis fail loudly on the type redefinition, which is the right
outcome; a pin asserts the embedded block is byte-identical across
artifacts. [PFX-1] STEP 1 builds whichever STEP 0 chooses; an abi event.

**D96 addendum 3 (09:1x EDT) — VALIDATED, and addendum 2's type claim RETRACTED.**
Measured on two artifacts (`-p rx`, `-p zz`): the emitted header ALREADY
carries a shared block under `#ifndef PCREC_RX_ABI_H` (h1.h lines 9-169)
holding `rx_ctx`, the `PCREC_ERR_*` codes, `PCREC_UNSET`, `rx_callout_ref`,
`rx_group_entry` and `struct rx_info` — with a FIXED `rx_` spelling that
does NOT follow `-p`, byte-identical across the two artifacts (md5 equal).
So consumer code is ALREADY generic over artifacts: one `rx_ctx`, one
`struct rx_info` (the manager's "rx_ctx vs zz_ctx are distinct types" in
addendum 2 was wrong — the failing test compiled against a type name that
does not exist). What IS per-artifact and prefixed: the entries
(`zz_search` …), the `zz_info` instance, `zz_buffers` (sized per artifact),
the `ZZ_NCAPS`/frame macros, and the outer guard `PCREC_GEN_ZZ_H`. What is
MISSING against Frank's ideal: (1) the shared block's guard is not
abi-VERSIONED — two artifacts at different abis in one TU would silently
take the first's block (a layout change in `struct rx_info` between abis
would go unnoticed); a guard carrying the abi number makes that a loud
redefinition error (validated on a synthetic pair: same guard shares,
different guard collides); (2) nothing PINS the block byte-identical across
artifacts (true today by construction of one emitter, unasserted); (3) it is
embedded, not a separate file — which is the self-contained delivery of
exactly the "constant additional .h" Frank described; an optional
`--emit-abi-header` could write the same block as a standalone file for
consumers who want one. [PFX-1] STEP 0 therefore measures the SMALLER
change: version the guard, pin the block, classify the remaining prefixed
identifiers (internal statics/labels/macros in the .c) for the fixed
spelling.

## D58 ADDENDUM (2026-09-04, [M5.0] design merge — the seam narrows twice, ASK 7's ruled filing)

Two facts recorded against D58 in one addendum (the D47/D71 shape:
narrowings, not reversals), both surfaced by the UTF-8 design gate
(docs/design/utf8_design.md, r54-paneled and verifier-passed):

(1) **PcrecEnc gains one scalar, `max_cp`** — the per-encoding complement
universe (byte = 0xFF, utf8 = 0x10FFFF), read by exactly one caller, the
parser's negation site. Chosen over symbolic negation on three legs
(§2.7.2); the entries TABLE's interface is unchanged and [M6.6.2] wave D's
third-encoding recipe holds. The design's own §5.7.3 records the field as
the CONTIGUOUS-repertoire form of a more general question (a codepage's
repertoire is a scattered SET) — kept scalar under D77 with the trigger
named.

(2) **D58's rationale sentence is narrower than its wording**: "the hot
path has NO external advance loop" is true of ENG_UNANCH only.
ENG_ATTEMPT's start loop is a genuine external byte-arithmetic advance in
shared emitter code — harmless under the byte encoding, exposed (as wasted
mid-character starts) by the second encoding, which the first structurally
could not expose. Ruled with ASK 5: LEAVE, with oracle-validated
mid-character-startpos corpus cells as the measured record (D77 names the
loss measurement as the reopen trigger).

Why: the seam's contract is the architecture's load-bearing reuse promise;
its decision record must move the day the contract does, in the same
change (D80's spirit applied to the seam's own log). Revisit-when: a
third encoding lands (the set-complement generalisation of (1); the
self-synchronization premise per §5.7); or ENG_ATTEMPT's start loop is
measured to cost real throughput under utf8.

## D97 — PCREC_ERR_STARTPOS IS BELOW THE FLOOR: A CALLER-ARGUMENT REFUSAL IS NOT A GIVE-UP (2026-09-06, Frank's ratification "Agree with new error", fifty-sixth session; landed with [K50-BNDSTART], abi 24)

**Decision.** The startpos-boundary guard's typed code is
`PCREC_ERR_STARTPOS = (-7)`, placed BELOW `PCREC_ERR_FLOOR` (-5) beside
`PCREC_ERR_INTERNAL` (-6) — in the space D49 reserved for "a future abort
semantic" — and NOT in the give-up family above the floor.

**Why.** A mid-character caller `startpos` under `-e utf8` is a refusal of
the CALL's argument: nothing was attempted and no budget was spent. The
give-up family's contract tells a caller "retry with a larger capacity",
which is exactly the wrong signal for an argument that will never become
valid. Consequence, stated in match_api.md §4 as a contract: composed call
sites trap below the floor, so a composed callee seeing this code means the
engine broke its own boundary rule — after [K50-BNDSTART], every
engine-generated position IS a character boundary. No composed call sites
are emitted today; the trap is a contract statement, not live machinery.
The spelling is PCREC_* (shared ABI block) — the per-artifact
`<PREFIX>_ERR_*` form was deleted, not aliased, by D60/[ABI-NS].

**Revisit when.** A composed-call-site emitter lands (the trap goes live —
re-read this entry before softening it); or a second below-floor candidate
arrives and the refusal-vs-give-up test needs restating as a rule.

## D98 — THE LIBPCRE2 ORACLE BINDING IS LINK-TIME, NOT DLOPEN (Frank,
2026-09-09, "if your test/evaluation passes then make it so" — lane
linktest's P1-P5 prototype passed; lane oralink carried out the retirement)

**Decision.** Every check in this tree that compares pcrec against libpcre2
now `#include <pcre2.h>` and links `-lpcre2-8` directly
(`tests/fuzz/pcre2_abi.h`, resolved at build time by
`tests/lib/resolve_pcre2.sh` via pkg-config, with a bare compile+link
fallback). The old shape — a hand-declared ABI slice, resolved at RUNTIME by
dlopen'ing a hard-coded candidate SONAME list — is deleted, not deprecated:
no dlsym, no candidate list, no `dlinfo(RTLD_DI_LINKMAP)` ELF introspection,
no `_GNU_SOURCE`-must-be-first-`#include` ordering trap for that mechanism
(`pcre2_abi_path()`'s remaining need for `dladdr`, used for attribution and
for `pcre2_check.c`'s anti-circularity candidate pool, keeps a narrower
version of that same ordering discipline — see the header's own comment).

**Why.** Three real incidents, all downstream of ONE structural fact: dlopen's
runtime search can resolve a DIFFERENT libpcre2 than the one any
`#include <pcre2.h>`-based tool on the same box sees, because dyld/ld.so's
search order has no way to prefer "whichever library the BUILD environment
has a header for." U13 (10.46→10.48 option-run drift, classified against the
wrong library for over two weeks) and U15b (the dlopen shim resolving
darwin's SYSTEM 10.42 while every `pcre2.h`-based probe on the same box saw
Homebrew's 10.48) are the same skew measured twice; K-uprops-abi-order (a
`_GNU_SOURCE`-ordering footgun baked into the old header's Linux dlinfo path)
is the shim's OWN fragility, orthogonal to which library it found. Direct
linking cannot have the first two skews AT ALL — the compiler's header
search and the linker's library search are the SAME resolution
`resolve_pcre2.sh` queries, so there is exactly one libpcre2 in the picture,
by construction, on every box — and structurally narrows the third (dladdr
alone, no ELF-specific link-map walk, needed by only one platform's `#ifndef
__APPLE__` branch now instead of two). The linktest prototype
(`docs/dev/lanes/linktest_report.md`) measured the conversion's mechanical
cost as a one-`#include`-line diff per consumer and its behavioural cost as
a WASH (P5: bind/resolve is 3.604ms vs 3.530ms over 20 trials, inside noise;
the apparent 21%-slower full-sweep number is a candidate-POOL-SIZE confound —
the richer Homebrew binary yields more real ASCII runs to probe, not a
per-call linking cost). The retirement (lane oralink) measured PC-3 on this
darwin box moving from 194 passing / 119 failing (all attributable to
U13/U15b) to **209 passing / 0 failing**, with the residual 10.47+-only
drift (a truncated alpha-assertion near-miss family, U15b's sibling)
handled by a version-keyed exclusion (`u15b_excluded()`, `pcre2_check.c`) in
K15's own established shape rather than a new mechanism, and the POSIX
candidate-pool probe count similarly re-pinned per resolved version (149804
at 10.46, 187872 at 10.48) rather than forced to one number no real library
produces on both boxes.

**Every call is type-checked at compile time now** (the real `<pcre2.h>`
prototypes, not hand-transcribed ones) and the whole tree has **one
resolution point** — the C side via `tests/lib/resolve_pcre2.sh`, the python
ctypes side (`tests/assertions/d27/lib_pcre2.py`,
`docs/design/eng_brep_measurements/probes/pcre2_ctypes.py`) via a
`PCREC_PCRE2_PATH` env override the same shell resolver exports — so a C
oracle and a python oracle on the same box are guaranteed to read the same
library file rather than two independently-guessed ones.

**What changed shape, disclosed rather than hidden.** ABSENCE now surfaces
at BUILD time: a box with no libpcre2-8 dev headers/lib fails to LINK, full
stop, so every caller in the tree probes `resolve_pcre2.sh`'s
`PCRE2_AVAILABLE` BEFORE attempting the compile and prints its own SKIP
banner instead (D2's stranger's-`make`-must-not-fail posture is unchanged;
only WHEN the check happens moved, since a link failure cannot be caught
inside the binary the way a missing dlopen symbol could). One shape widened
as a direct, accepted consequence: `tests/registry/
definitions_oracle_check.c` used to build unconditionally via dlopen (no
header needed) and skip only its A==C libpcre2 leg at runtime when absent;
it now `#include`s the real header unconditionally too, so on a box without
libpcre2 the WHOLE comparator — including A==B, which needs no external
oracle at all — fails to build and skips with it. Splitting that binary in
two to keep A==B header-free was judged not worth the duplication for one
self-consistency leg; revisit if that leg's value is ever measured to
matter on a libpcre2-less box.

**Scope of the retirement**: every ACTIVE `make test`/`make fuzz` oracle
build (`tests/registry/pcre2_check.c`/`pc4_check.c`/
`definitions_oracle_check.c`, `tests/uprops/uprops_oracle.c`,
`tests/fuzz/pcre2_oracle.c` and `fuzz.py`'s own build of it). The header's
drop-in-compatible design (identical `Pcre2Abi` struct field names and
`pcre2_abi_load`/`_version`/`_unicode_version`/`_path` signatures) means
every OTHER file that `#include`s it (`tests/probes/*.c`, historical
one-off design-measurement tools, never part of `make test`) needs no
source change at all — only their own manual build recipe
(`tests/probes/CLAUDE.md`) gained the new `-I`/`-l` flags, since three of
those probes make an independent second `dlopen()` call for a symbol
beyond the header's own set, unaffected by how the header itself binds.
`docs/design/backtracking_vm/k18_measurements/capdiff/pcre2_batch_oracle.c` and
`tests/parse/branch_count_check.c` (a from-scratch dlopen, never routed
through this header) are deliberately untouched — the first is a frozen
historical evidence artifact like the probes, the second is an independent
oracle this charter's shared-header scope does not reach. `tests/backrefs/
fold_agreement_check.c`/`fold_agreement_utf8_check.c` were checked and are
NOT consumers of this header at all (they compare pcrec's own compiled
fold table against pcrec's own emitted residual — no runtime libpcre2
access on either side, only a comment citing a past measurement against
it), so nothing there needed conversion. `tests/mech/`'s san/lint stages
(K54) are orthogonal to this charter and untouched.

**Revisit when.** A need arises for RUNTIME multi-version swapping
(comparing the same suite run against two different libpcre2 builds without
recompiling) that a `PKG_CONFIG_PATH`/`--prefix`-rebuilt libpcre2 cannot
serve — direct linking pins one library per BUILD, which the old dlopen
shape could in principle avoid (in practice it never did: the shim always
resolved whatever ONE library its candidate list found first).

## D99 — THE `.rxt` FORMAT'S PRIMARY PURPOSE IS DEFINING RX FOR PCREC; ENGINE-ROSTER DATA LEAVES THE FORMAT'S SEMANTICS FOR AN OPAQUE AUX PRODUCTION (Frank, 2026-09-13, sixty-second session — W23-F1 and W23-F2 WITHDRAWN)

Decision, in Frank's framing: "the rxt file needs a clear purpose and
ultimately that purpose is something along the lines of a file for
defining rx, primarily for the use of pcrec. that the bench can use it
is good but shouldn't distract from the primary purpose." Consequences,
ruled together after the manager's dig into bench_rxt_needs_v1.md:

1. **W23-F1 (`configs describe`, format_design.md §2.20) is WITHDRAWN,
   not ratified.** The mechanism made one production (`config`, plus
   `use`) bimodal via a head-line mode switch — two uses smashed
   together. The collision it resolved only materializes through the
   bench's OPTIONAL roster proposals (N-42 SHOULD / N-22 SHOULD, the
   one their own note is "least sure of", offered as P-Q4 — an open
   choice, not a demand). The MUST-tier need (N-43, a config-free file
   builds nothing permanently) is one spec sentence and survives.
2. **W23-F2 (`provides` in-format, §2.16) is WITHDRAWN** — a capability
   list describes an engine, and the format does not carry engine
   knowledge as semantics. The pattern-side `tag requires=…` STAYS
   (what a pattern needs is rx-defining content).
3. **The format gains an AUX production**: structured data attachable at
   file and block level, consumer-namespaced, STRUCTURALLY parsed
   (S0-S3, so a malformed aux block cannot corrupt what follows) and
   SEMANTICALLY uninterpreted — dumped faithfully by `--list-source`,
   never read by any pcrec build or check. The bench's testee roster
   and capability declarations can live there if the bench wants
   self-describing sets; their sixteen-config pcrec matrix stays
   bench-side (it is the bench's experimental design, cross-set by
   construction). Spelling is the manager's under the 14:5x delegation.
4. **THE GRADUATION RULE**: the day something in an aux block needs
   pcrec to ACT on it, it must graduate to a real production — aux
   never grows semantics in place.
5. **D93 is untouched and decoupled**: with no configs in set files,
   D93 never reaches the bench. Its revisit-when clause stands on its
   own merits.

Why (the record Frank asked for): the F1 ratification packet presented
the mechanism ready-to-ratify without surfacing that the need underneath
was tentative — "this is the result of a simple understanding running
into the truth on the ground... i'd rather that this came back to me
during design." PROCESS LESSON, standing: when a design absorbs a need
whose SOURCE marked it tentative/least-sure, the ratification ask must
say so explicitly.

Cross-notes: format_design.md (revision 3.4 charters this), D93,
bench_rxt_needs_v1.md §2.3/§2.6, the ownership ruling (2026-09-12) whose
scope this narrows: "the set's truth lives in .rxt" covers test content
(patterns, subjects, expectations, variants, conventions), not engine
description.

## D100 — W23-F4 RULED ACCEPT: THE DERIVED-IDENTIFIER REPAIR REMOVES FREE NON-CALLABILITY; `export` IS THE PRIVACY MECHANISM (Frank, 2026-09-13, sixty-second session)

Decision: format_design.md §2.22's derived-identifier binding lands as
designed — `(?&some_id)` reaches a definition named `some-id`, with the
`x_y`-beside-`x-y` collision refused loudly. The capability this removes
(a `-`/`.`-named definition being buildable-but-structurally-uncallable,
recorded as a FEATURE at src/parse/rxt_source.c:288-291) is ACCEPTED as
lost: a call should be explicit and named rather than blocked by an
accident of PCRE2's name grammar; `export` is the format's actual
privacy mechanism (a private helper is declared by not exporting it);
the removed capability has zero current customers in either repo (D77);
and restoration is priced (a `private` marker or `no-derived-call`
schema row, one row and one arm) if a library ever wants it. The two
rxt_source.c comment sites move in the same change as the repair (SW12)
so the code never contradicts the behavior.

Consequence: the Frank queue on [DD-13b.W23] is EMPTY (F1/F2 withdrawn
by D99, F3 resolved at revision 3.1, F4 ruled here). W23 implementation
is gated only on revision 3.4's merge and its critic panel.

Cross-notes: D99, format_design.md §2.22/§7.3, r57 C-M2 (the finding
that raised it).

## D101 — HARNESS_BATCH STAYS OPT-IN: THE MEASURED FULL-SUITE WIN DOES NOT JUSTIFY DEFAULT-ON (Frank, 2026-09-13, sixty-second session — the [TT-4M-TIME] flip decision, ruled HOLD)

Decision: `HARNESS_BATCH` is NOT made `make test`'s default. It remains
the opt-in axis tt4m_harness_batching.md landed (`HARNESS_BATCH=N`,
2a's recommended N=64/P=8).

Why (Frank's framing): the preliminary numbers ([TT-4M]'s isolated-
corpus prototype ratios, 4.28x wall / 18.65x end-to-end) anticipated a
much larger saving; the measured full-suite reality is ~9.5% wall /
~8-10% CPU (docs/dev/tt4m_time.md, quiet-box pair at pin 99d2b6fe),
because the axis reaches at most 3 of `make test`'s 38 sections. "10%
is not enough win for the cost" — the cost being the flip's residuals:
SIZELOG's per-pattern CPU/wall columns silently changing meaning to
compile-only in a committed metrics log, `make mech`'s harness arm
never setting the variable, and Linux unmeasured.

Revisit-when: batching's REACH grows materially — more sections route
through tests/harness/run.sh, or `make mech`'s per-sabotage arm (the
highest-value unclaimed customer, tt4m_batch_customers.md) adopts the
lever and the combined saving is re-measured; or a Linux measurement
shows a substantially larger win there.

Cross-notes: docs/dev/tt4m_time.md, tt4m_batch_customers.md,
tt4m_harness_batching.md, [TT-4M] rows in plan.md.

## D102 — Batched checkpoint batteries + per-merge risk speculation (2026-09-16)

**Decision (Frank, 2026-09-16, discussion ratified live):** individual
merges land on `make test` + the lane's targeted suites + `make strict`;
the FULL battery (test/strict/axes/san/lint/mech) runs per BATCH of
merges — nightly on the checkpoint tip (ubuntubudu when free, per the
Linux-for-batteries rule) — not per merge. Four binding conditions:

1. **Consumers only ever take batteried pins.** External pin
   announcements (bench inbox, any future consumer) name only tips a
   battery has validated. Unbatteried merges are internal main state;
   nothing downstream inherits a battery-only defect.
2. **Batch window ≈ one day, not longer.** The deferred-detection cost
   is cold context, and a day keeps the authoring lane's reasoning
   warm. Nightly checkpoint, or sooner when a consumer waits on a pin.
3. **Attribution protocol:** a red batch battery goes to a TRIAGE LANE
   that isolates the single failing check and replays THAT CHECK across
   the batch's merge commits (minutes per candidate) — never
   battery-per-bisect-step.
4. **Risk-tier escape hatch:** docs/measurement merges need no battery
   (unchanged); harness/parser merges ride the batch by default; an
   engine-semantics or emitter-touching merge CAN demand a solo battery
   at the manager's discretion.

**Risk speculation per merge (Frank's addition, same ruling):** every
merge commit message carries a short `RISK:` block written AT THE MERGE
— blast radius, what only the battery could catch, which checks are
expected to fire if the speculation is wrong — echoed in one journal
line. Contemporaneous notes so an error caught at the checkpoint (or
later) is assessed against what the merge REVIEWER believed, not
against reconstruction. The triage protocol in (3) reads these first.

**Why:** measured — the battery is 7.5h (Linux) / ~13h (Mac) against
~30-45 min of per-merge suites, and its recent per-run yield has been
check-infrastructure staleness rather than product miscompiles (the
per-lane oracle/targeted-suite bar catches those earlier). Precedent
measured twice: the sixty-fifth session's stacked pipeline (four steps,
one battery, a quarter of the box time) and 2026-09-16's o29fix battery
validating two merges in one run.

**Explicitly NOT taken:** splitting mech into targeted-per-batch +
full-weekly tiers — mech's value is staleness in UNTOUCHED areas, and
the tier is mechanism ahead of measured need (D77). Revisit-when:
velocity is still battery-bound after a few weeks of nightly
checkpoints.

## D103 — The dial's governance: pinned-table contract, rubric-not-rule, φ on demand (2026-09-17)

**Decision (Frank, 2026-09-17, on the manager's synthesis after his
too-complicated/too-unpredictable challenge to the r60-revised STEP 1
design):**

1. **The policy table is the CONTRACT and it is PINNED.** A cell
   changes only by an explicit ruled diff — never because a
   measurement landed. Same `--tune=N` therefore never silently
   produces a different switch set across releases.
2. **The threshold rule-shape DEMOTES from assignment-rule to
   PROPOSAL RUBRIC.** It is how a cell proposal is argued
   consistently (manager applies it to the measurement, Frank
   ratifies); it never fills a cell by itself.
3. **The allowlist discipline is UNCHANGED** — no cell without a
   cited two-axis measurement. This is the half with the proven catch
   record (STEP 0's `shared` cells; rev 1's anchored-dfa point
   estimate — both caught by citation discipline, not by taste).
4. **φ drops from blocking measurement to ON-DEMAND.** The first
   build ships the four decidable positions now; φ components are
   chartered narrowly only when a specific contested cell needs one
   (anchored-dfa's −2 admission; t_mid before [CLS-TREE]'s middle
   admission). λ becomes five PINNED frontier constants from
   cls_tree_study's verified table.

**Why:** the runtime artifact is identical under both framings (a
static table); the dispute was design-process only. Hand placement
failed in both prior table versions; automatic assignment would let
re-measurement migrate cells silently. The pinned-contract +
rubric split keeps the demonstrated error-catching and deletes both
the migration hazard and a measurement campaign whose customers are
two cells (D77).

**Revisit-when:** the table's row count grows enough that per-cell
ratification becomes the bottleneck (the rubric is then re-considered
as the assignment rule it was first ruled to be, with the pin kept).

**D103 ADDENDUM (Frank, 2026-09-16 ~23:3x EDT, at the first-build
table's ratification):** the FIRST-BUILD TABLE IS RATIFIED as
presented (−2: ladder 0.95/40,000 + premul denied, anchored-dfa
excluded pending its A/B; −1: ladder 0.85/80,000; 0: defaults byte for
byte; +1: entry term 8,192; +2 declared vacuous with its
become-reachable condition). And the governing philosophy, his words:
**"in the end the dial chart is art over science. the measurements can
give us an initial placement but, edge cases in particular, we can
discuss and place where it makes sense rather than a rigid rule set."**
Operationally: the rubric proposes an INITIAL placement from the
measurement; edge cases are placed by discussion and judgment; no cell
placement is ever refused solely because a rubric window says so, and
none is admitted without its measurement (the allowlist is the floor,
the rubric is advice, the ruling is the decision).

## D104 — The library's LINKER namespace: unprefixed exports are renamed `pcrec_*`, name by name; no build-time symbol localization (Frank, 2026-09-17, sixty-seventh session)

**Decision.** The 2026-09-17 code review (lens 9, P1) found libpcrec.a
exports 259 symbols against lib/pcrec.h's 3 declarations, twelve with
no namespace prefix at all (`arena_alloc`, `arena_free`, `ctx_fail`,
`ctx_nomem`, `sb_puts`, `sb_putc`, `sb_printf`, `sb_free`, `sb_take`,
`nfa_has_asserts`, `nfa_has_bot`, `nfa_wrap_unanchored`) — a REPRODUCED
duplicate-symbol link failure against a consumer defining its own
`arena_alloc`/`sb_puts` (transcript in
docs/dev/reviews/lens_reports/lens9_public_surface.md §2.2). No prior
D-row ruled the linker namespace (D38 rules the flag-constant surface
only). Frank rules option A: **rename the twelve to `pcrec_*`, landed
NAME BY NAME** — `nfa_*` first (37 sites, one test file) as the
pattern-prover, `ctx_fail` last (249 sites, 30 files, 8 sabotage rows
re-aimed intent-verified) — each rename its own mechanical commit with
the battery between, sabotage re-aim populations found by grep per the
review's floor rule. Build-time archive symbol localization (the
option-B shape: fix all 256 non-public exports at once in the
Makefile) is REFUSED on three grounds: it is per-platform machinery
against D2's plain-GNU-make ruling (Apple vs GNU binutils diverge and
both boxes are first-class); the partial-link technique collapses
archive-member granularity, undoing the selective-member linking lens
6's rxt-cut measurement just valued; and it hides the over-export
rather than fixing the names.

**Scope.** The other ~244 exports are `pcrec_`-prefixed and
collision-safe by convention; their over-export is NOT fixed by this
row. A deliberate export-control story (localization done right, or a
visibility regime) belongs to the v1 API-versioning event lens 9's P5
names as its trigger — this row deliberately does not pre-empt it.
The P5 rider rides the same wave: `PCREC_DEFAULT_FEATURES` (an
exported data symbol, the naming rule's second unstated exception)
renames to `pcrec_default_features`, keeping match_api.md §8.2's
exception list (now §1¶3) exhaustive.

**Revisit when:** the v1 versioning event arrives (localization
reopens there as a deliberate design), or a new unprefixed export
appears (the review's follow-on register carries the static-ability
census that would catch it; until that check exists, lens 9's nm
methodology is the manual re-check).

## D105 — emit_state_legend OOM: refuse via ctx_nomem, implemented by RESTRUCTURING the allocation rather than rerouting the failure (Frank, 2026-09-17, sixty-seventh session)

**RE-RULED 2026-09-18 (Frank, after reading the k60meas measurement and
the rider's own review): BUILD IT AS RULED — option (a), via the rider's
RESTRUCTURING.** The manager had drifted to recommending a cheaper
"announce the dropped legend" option; that recommendation was priced
against the CURRENT function (five mallocs, one unbounded) and is wrong
against the RESTRUCTURED one. Frank's recall of the rider is what corrected
it. After the restructuring recorded below there is no silent-degradation
path left to announce: `path` cannot fail because it is no longer
allocated, and every remaining allocation refuses through the arena's
EXISTING general mechanism. The allocator-dependent-bytes defect is
ELIMINATED BY CONSTRUCTION rather than documented — the house rule
(`pcrec-general-mechanisms-not-special-cases`) working as intended: the
general mechanism replaces the special case instead of the special case
getting a better diagnostic. Build bar unchanged from the original entry:
full-corpus emit-diff proving byte identity (NOT an abi event — the
emitted legend text does not change), plus the ordinary battery. The
k60meas byte-identity harness already exists to do it. Scheduled as its
own slice; it also retires 40 of K60's 148 absorptions, the only ones
reachable without an injector.

**STATUS 2026-09-18: BUILT `6e14d210` (lane d105), 2026-09-18.** All three
of the rider's numbered points landed as ruled: `path` is a fixed
`LEGEND_MAX_EXAMPLE`-int local and its unbounded allocation is gone, the four
BFS arrays are `arena_alloc(&cx->arena, …)` with the bespoke failure arm and
every `free` deleted, and brief mode allocates neither `from` nor `via`. The
function takes a `Ctx *`; both callers already had one. Byte identity over
the whole corpus was the bar and it holds — see `docs/dev/lanes/d105_report.md`
for the sweep's numbers and for the two arms of `make alloc` (W1 15 -> 0, W3
25 -> 0) with their failing-direction control. NOT an `abi` event, as ruled.
The paragraph below is the pre-build status note, preserved because its
GENERAL FORM is the part worth keeping.

**STATUS 2026-09-18 (superseded by the line above): RULED, NOT BUILT — and
the project record said otherwise for a day.** This decision was never
implemented at the time it was written. Verified at
`272bf970` and on all five parked lane branches: `emit_state_legend` still
takes four raw `malloc`s (`src/gen/emit_dfa.c:3615-3618`) plus `path =
malloc(...)` (`:3660`), each returning silently on NULL; no fixed 40-int
local exists anywhere in the tree; the only commit touching that file since
the ruling is `66363dcd` (the L4-C1 function-header pass). The
sixty-seventh session's journal entry records this ruling as "IMPLEMENTED BY
RESTRUCTURING" — **that was the MANAGER misreading this decision's own
TITLE, which names the chosen APPROACH ("implemented by RESTRUCTURING the
allocation rather than rerouting the failure"), as a completed action.** No
lane was ever chartered to build it.

**How it surfaced, which is the part worth keeping**: lane `k60meas`
(2026-09-18, measuring K60) attributed 40 of 148 swallowed allocation
failures to exactly this function — **by measurement, with no knowledge that
D105 existed**. A ruling recorded as done and silently not built was found by
an instrument measuring something else. THE GENERAL FORM: a decision log
entry states a RULING; only the tree states whether it SHIPPED, and this
project has no check tying the two together (the nearest neighbour is
`w23implfix_report.md`'s "spec row S3 has never landed and its WAVE LABEL is
what made it look landed" — a label says when a row was scheduled, never
whether it shipped; this is that shape one document over).

**Re-opened for Frank** rather than quietly built to the original ruling: the
measurement that did not exist in September 17 now prices it. This site is
27% of K60's absorptions, the ONLY one of K60's mechanisms a user can meet
without an injector, and it sits in a function whose own comment argues a
legend is never worth failing a compile over — so "refuse via ctx_nomem" is
worth re-confirming against evidence the original ruling did not have, not
assumed still-correct because it was once ruled. See
`docs/dev/k60_measurement.md` §6 and the K60 amendment in `known_issues.md`.


**Decision.** The 2026-09-17 code review (lens 8, F3) found
`emit_state_legend` (src/gen/emit_dfa.c:3600) is the compile path's ONE
allocation site that neither refuses nor aborts on failure — it silently
emits an artifact without the legend, so pcrec can emit two different
exit-0 artifacts for one input with allocator state the only difference,
under the byte-identity gates' feet. Frank rules the (a) option — the
compile REFUSES via ctx_nomem, consistent with K7's tree-wide rule — and
adds an algorithm rider: review for an incremental construction that
reduces the failure chance itself. The review (manager, same session,
from the code) found the rider dissolves most of the problem:

1. The `path` array is allocated at `maxd+1` ints where `maxd` is the
   deepest BYTE distance — unbounded by state count (a scan edge costs
   its whole span; `[a-z]{0,16384}` puts maxd at 16,384, the function's
   own :3606 comment) — while rendering reads only `path[0..39]`
   (`LEGEND_MAX_EXAMPLE`). It becomes a fixed 40-int stack array (store
   only when the fill index is below 40); the unbounded allocation is
   DELETED.
2. The four BFS arrays (dist/from/via/queue, 16n bytes) move from raw
   malloc to the Job's arena with the Ctx attached — ruling (a) lands
   through the EXISTING general mechanism (arena failure routes through
   ctx_nomem), the bespoke free-and-return failure path is deleted
   rather than patched, and the frees go with it (arena frees
   wholesale). Proportionality: 16n bytes of scratch beside an n*ncls
   transition table means a failure here was a doomed compile anyway.
3. Brief mode (n > LEGEND_MAX_STATES — every large machine) reads only
   `dist`, so `from`/`via` are not allocated there: the scratch halves
   exactly where machines are biggest.

**NOT an abi event**: the emitted legend bytes are unchanged; the
validation bar is a full-corpus emit-diff (cmtfix methodology) proving
byte identity, plus the ordinary battery. Lands in the review's FIX-NOW
wave with lens 8's other items. The ":3616 'a legend is never worth
failing a compile over'" comment is superseded by this row and is
replaced by a pointer to it in the same change.

**Revisit when:** a second silent-degradation site appears (the rule is
now zero exceptions — lens 8's probed-and-held list verified 75 of 76
sites already conform, and F1+this row close the last two).

## D106 — [DD-8] OPENED for the table-mechanism adoption, sequenced as a wave-1 emission-kit customer; scope (tabular-only vs +sibling line contract) left to Frank (Frank, 2026-09-17, sixty-seventh session)

**Decision.** Frank opens [DD-8] (`docs/dev/plan.md`, STATE:started) for
the long-planned adoption of `docs/spec/table_contract.md` by
`--emit-ir`. The plan (table_contract.md's "Sections" note, added by
Frank 2026-08-21) was to bring `--emit-ir`'s tabular sections under the
ruled `#section`/`#header` contract so its consumers parse BY
DECLARATION rather than by remembered shape; the 2026-09-17 code review
independently confirmed the need (EP2 + lens 10: the `--emit-ir` listing
`irsb` sits OUTSIDE all four byte-identity gates, its only comparator is
`tests/codegen/run_ir_listing.sh`, whose extractors have gone stale once
already).

**Correction recorded at the opening:** the "standard table emit
mechanism" is a shared *library* only on the CONSUMER side
(`tests/lib/table.sh`). On the PRODUCER (C) side there is NO shared
emitter today — lens 2 counted five independent TSV row emitters and two
incompatible escapers — and building the one kit is exactly the review's
wave-1 charter (lens 10, `sb_field`/`sb_row`/`sb_join`). So DD-8's
adoption is sequenced as a CUSTOMER of that kit, gated on its table-row
primitive: the IR sections emit through the kit, not a one-off producer
built now that wave 1 would then reconcile (the general-mechanism rule).

**The absolute constraint (DD-8's own, unchanged):** the listing derives
from the same walk the emitter does — the `VEvent` stream — never a
parallel description. Adoption re-shapes how that stream RENDERS; it adds
no second table producer.

**Left open for Frank — SCOPE:** (a) the tabular SECTIONS only (slot
legend, label table, the RUNGS/STRATEGIES/PRUNES sections) adopt the
already-ruled Sections mechanism — a low-risk mechanism-adoption on an
existing ruled format; or (b) that PLUS a NEW sibling line-oriented
contract for the program-listing BODY (a header-declared line grammar so
`run_ir_listing.sh`'s body extractors also parse by declaration). (b) is
genuinely new design (a new contract document/section), not adoption of
an existing one. Manager lean: do (a) as the wave-1-customer change, and
decide (b) separately AFTER seeing whether the tabular conversion alone
quiets `run_ir_listing.sh` — bundling a new-contract design into a
mechanism-adoption change mixes two risk classes.

**Revisit when:** wave 1's table-row primitive lands (the gate); the
scope question is answered; `--emit-dot` / enriched-trace remain
separately not-started within the row.

## D106 ADDENDUM — --emit-ir scope refined (Frank, 2026-09-17, sixty-seventh session): machine-first output; the completeness/DFA/IR-as-back-end direction

Frank's five follow-ups at the DD-8 opening, recorded:

1. **MACHINE-FIRST OUTPUT, RULED.** The adopted `--emit-ir` renders as
   the table-contract TSV (every section, including the PROGRAM body, is
   a `#section` with its own columns — `label|op|args|target|note`); a
   wrapper script pretty-prints for humans if wanted. One rendering, one
   source of truth (the `VEvent` walk), no drift. Settles the earlier
   a-vs-(a+b) scope question: the body fits columns, so NO separate
   "sibling line-oriented contract" is needed — it is all option (a).

2. **COMPLETENESS — measured PARTIAL.** Today's listing is complete for
   CONTROL STRUCTURE (every label, op, branch target, `PUSH resume`
   label, and the CHOICE POINTS preference order — the full backtracker
   logic) but LOSSY on operands: a class scan (`\w+`) shows its rung role
   ("span-loop cursor {1,}, POSSESSIFIED") and NOT the class membership;
   MRL clamp arithmetic, encoding-seam specifics and exact budgets are
   summarized, not serialized. So a reader can reconstruct the SHAPE and
   backtracking behavior but cannot regenerate the matcher. It is a
   debugging listing, not a serialization — and making it LOSSLESS is a
   separable design choice AND the precondition for item 5.

3. **PREFILTER DFA — mentioned, not described; could be.** A hybrid's
   inlined prefilter DFA appears as one header line + the PRUNING ceiling
   line; no states, tables or scan structure. It could be added cheaply:
   the prefilter is emitted by the shared `pcrec_emit_dfa_engine` (full
   DFA in hand), and `emit_dfa.c` ALREADY builds a human-readable state
   legend (`emit_state_legend`, the D105 function) as C comments.

4. **DFA OUTPUT — future, well-motivated.** `--emit-ir` REFUSES on a
   pure-DFA artifact today (VM-only). A DFA section (states, transition
   tables, scan edges, accept states, the legend) is the "automaton
   picture" §10 said DD-8's NAME suggests; its content largely EXISTS
   (D105's legend, the tables). Items 3 and 4 are one future section — a
   DFA listing covering both the hybrid prefilter and pure-DFA artifacts.
   `--emit-dot` is its graphical sibling (still not-started).

5. **IR-AS-CONSUMED-BACK-END (gcc-style) — a named DIRECTION, not
   chartered (D77).** Frank's question: divide workload by emitting a
   real IR that a SEPARATE C back-end consumes, the way gcc stages
   front-end -> GIMPLE -> RTL -> back-end. Assessment: pcrec is already
   staged (parse->NFA->DFA->opt->gen) and already carries back-end-shaped
   seams (the D58 encoding seam; the lens-10 emission kit factors text
   production into primitives — the back-end's text layer). But today
   `gen/` walks the DFA/AST and emits C in ONE pass; `--emit-ir` is a
   BYPRODUCT (the VEvent stream), not a consumed input. Making it a real
   IR INVERTS the derive-from-the-walk rule (the IR becomes the source of
   truth; C is derived from it) and splits `gen/` into "AST/DFA -> IR" and
   "IR -> C". Benefits: testability (a back-end checked against IR
   fixtures; the IR is the checkable contract the byte-identity gates
   struggle to be), retargeting (IR -> Rust/LLVM/bytecode), independent
   front/back-end development. Cost/tension: pcrec's whole value is
   per-pattern SPECIALIZATION (the axes, the rungs — hundreds of
   pattern-specific form decisions), so the IR must carry ALL of them or
   the back-end loses the speed that justifies the project — which is
   exactly item 2's completeness requirement. THE PATH: items 2->3->4 ARE
   item 5's first three steps — a lossless VM IR (2), extended over the
   DFA (3,4), IS the consumable contract (5) needs; each step is
   independently useful as better debugging. Build under a measured
   trigger (a second back-end target, or the workload-division actually
   needed), never speculatively. Recorded as direction; a design note is
   its charter when the trigger appears.

## D106 ADDENDUM 2 — --emit-ir stays a DEBUG tool; multi-target back-end (Rust/C++/JS) recorded as an undetailed future direction (Frank, 2026-09-17)

Frank's refinement of item 5 above: `--emit-ir` stays a DEBUGGING-level
tool — it is NOT being elevated into the lossless IR contract, and the
completeness gap (item 2) is fine to leave as-is for a debug listing.
SEPARATELY, the retargeting value is real: a future effort could split
the chain so a back-end consumes an internal representation and emits
**Rust, C++, or JavaScript** instead of (or beside) C. Recorded as a
direction only, deliberately UNDETAILED and D77-gated — no design, no
plan row, no IR-format work now. The trigger is a concrete second-target
need; when it appears, a design note is its charter. Note the split this
implies is a REAL internal IR consumed by a back-end (item 5's
inversion), which is a different artifact from today's debug `--emit-ir`
byproduct — the two should not be conflated.

## D106 ADDENDUM 3 — review ruling cleanup: Q3 resolved by the machine-first decision; two minors dispositioned by the manager (2026-09-17)

- **Q3 (lens 10 L10-6, the `--emit-ir` listing column width) — RESOLVED
  by D106's machine-first decision, Frank agreeing.** The adopted
  `--emit-ir` renders as unpadded tab-separated fields, so column WIDTH
  is not part of the contract at all. Therefore `emit_vm.c:8165`'s
  `slot[48]` listing-column truncation is FREE to move when that buffer
  retires in the emission-kit's fragment stage (review wave 2) — it is
  not a contract width. No separate ruling needed; folded here.

- **MINOR, manager-decided (Frank: "you decide minor"):**
  - **F2 (lens 3, the [ART-SIZE] bar/threshold split)** — resolve by
    MOVING `SIZE_TERM_BAR_DEFAULT` (src/core/compile.c) into `limits.def`
    as a row, so both parameters of the one unroll-K size-term ladder
    live in the one ruled home (D90's spirit; the "beside its one reader"
    rationale applied equally to the threshold, which is already a row).
    It rides the same config-consolidation change as Q6's outcome
    (`SIZE_TERM_BAR_DEFAULT` is one of the 8 name-invisible constants Q6
    would force to be classified, and "make it a row" IS its
    classification). Wave 4.
  - **P5 (lens 9, the `PCREC_*` 47-contract/113-internal namespace
    split)** — NO ACTION now; it is correctly a DESIGN-EVENT on a
    standing trigger (v1 versioning, or a second collision). D104 already
    closes the immediate linker-collision problem (the 12 unprefixed
    exports). The trigger stands; re-opens there.

## D107 — limits detector: INVERT the name-keyed filter (Frank, 2026-09-17, sixty-seventh session)

Q6 ruled. `tests/registry/limits_check.sh`'s D90 enforcement stops
filtering candidate numeric `#define`s by ceiling-vocabulary in the
IDENTIFIER (`MAX|_MIN_|CAP|LIMIT|BUDGET|THRESHOLD|_LEN|DEPTH|NEST`) and
instead scans ALL numeric `#define`s/enum members in `src`/`cli`/`lib`,
requiring each to be a `limits.def` row, on the limits allowlist, or on a
NEW second allowlist for the non-limit kinds (sentinels, API enum values,
schema versions). Rationale: the name filter has now missed a live
constant TWICE (r53/[ENG-ISL] `VM_ISL_MIN_BRANCHES`; lens 3 F1's 14
name-invisible constants, 8 of them argued-at-site but never offered for
a ruling), and both prior repairs WIDENED the vocabulary — the patch that
fails again the next time a knee is spelled `C_ENTER` or `WEIGHT`.
Inverting converts "the check knows the words people used" into "every
number is dispositioned," which is what D90's text claims. One-time cost:
~14 allowlist lines with reasons; the arm gains its own sabotage row (a
name-shape-invisible `#define`; none plants one today). Lands in review
wave 4 (CLI+config); F2's `SIZE_TERM_BAR_DEFAULT` -> limits.def row is
one of the 14 dispositions (D106 addendum 3). Blast radius: one check
file, zero source, zero emitted bytes.

## D108 — the emission kit is built as a back-end TEXT LAYER, forward-compatible with the future IR-consuming back-end (Frank, 2026-09-17, sixty-seventh session)

Frank's constraint on the 2026-09-17 code review's WAVE 1 (the lens-10
emission kit) and DD-8's `--emit-ir` table adoption: build them so they
would still fit when the future IR-emitter structure (D106 item 5 /
addendum 2 — the gcc-style front-end -> IR -> separate back-end split,
possibly emitting Rust/C++/JS) arrives, WITHOUT building that structure
now. Concretely, two design rules the wave-1 and DD-8 briefs carry:

1. **The kit's primitives take DATA and produce TEXT; they do not reach
   back into compiler state.** `sb_field`/`sb_row`/`sb_join` and the
   fragment primitives operate on values handed to them, never on the
   live walk / `Ctx` / DFA. A back-end that gets its data from a
   DESERIALIZED IR instead of the live walk must be able to call the same
   primitives unchanged — so no primitive may assume "the walk is
   happening right now."
2. **Keep the walk -> event -> render boundary clean.** The walk APPENDS
   to the event stream (today the `VEvent` stream); a RENDERER consumes
   that stream to produce text/tables. This is already DD-8's
   derive-from-the-walk rule; the forward-compat addition is that the
   render step must consume the EVENT STREAM, not re-walk the AST/DFA, so
   that a future back-end producing the same event stream from a
   deserialized IR gets the same rendering for free. That makes the event
   stream the natural seam the IR would later serialize.

This is a NON-FORECLOSURE constraint, not a build order: it costs the
kit nothing today (a data-in/text-out primitive and a stream-consuming
renderer are the right shape regardless) and it means the eventual IR
back-end reuses the text layer and the render path rather than rebuilding
them. D77 still gates actually building the IR back-end; this only
ensures the kit does not have to be redone when it is.

## D109 — K60's LADDER class: carry the OOM in a per-attempt `Ctx` field, tested first at the recovery point; disposition (1)'s cross-attempt flag is struck (Frank, 2026-09-18, lane k60fix, landing k60_measurement.md §4.4)

`docs/dev/known_issues.md` K60: a genuine `ctx_nomem` allocation failure
arriving on a non-final `compile_driver` attempt could be silently
absorbed — 108 of 148 measured absorptions (lane k60meas) — by the
`[ART-SIZE]` size-term ladder's own blanket "this K is out" catch at the
one recovery point (`compile_driver`'s single `setjmp`), and
structurally by any later rung's eligibility test, since none of them
could tell "this K did not fit" apart from "the allocator is out of
memory".

**Landed, per Frank's 2026-09-18 ruling on K60's own entry**: `ctx_nomem`
sets a new `Ctx` field, `cx.failed_nomem` (`src/core/internal.h`),
before its `longjmp`; the `setjmp` handler tests it FIRST, ahead of the
ladder's catch and every other rung's eligibility test, and propagates
immediately (`job_cleanup`; `return -1`) — no stored state. `Ctx` is a
loop-local `memset` to 0 at the top of every `compile_driver` attempt
(`compile.c:704-706`), so the field is per-arrival BY CONSTRUCTION: it
starts false on every attempt, nothing resets it and nothing can go
stale, which is exactly the property K60's own disposition (1) — a
CROSS-attempt flag reset at the top of the loop — lacked, and which
`k60_measurement.md` §2.4 measured was never actually the tree's defect
(`size_cap_refused`/`dfa_overflowed` already have this shape; zero of
148 absorptions were attributable to a stale flag). **Disposition (1) is
STRUCK as refuted, not merely deferred.**

**The spelling is `if (setjmp(cx.jb))` unchanged**, never
`v = setjmp(cx.jb)`: C11 7.13.1.1p2 permits only the bare call as a
controlling expression, a comparison against a constant, or `!` — a
value ASSIGNED from `setjmp` and read after is outside that list. The
measurement lane's own probe used the assigning form (acceptable for a
probe dropped at merge); this is the standards-clean spelling with the
identical per-arrival property, named in advance by
`k60_measurement.md` §4.4.

**Scope, and why disposition (3) is not taken either.** The fix
addresses ONLY `ctx_nomem`-routed absorption (mechanism (B), the ladder
catch — measured 108/108 eliminated). K60's OTHER mechanism (A),
`emit_state_legend`'s silent degradation on a raw, unrouted `malloc`
failure (`src/gen/emit_dfa.c`), never reaches this recovery point at
all and is untouched by construction (0/40 eliminated) — it is D105's
own territory (this decision does not restate D105; see that entry).
"Rule the masking acceptable" (disposition (3)) is therefore not a
choice this decision makes for mechanism (A): it remains open, assigned
to lane d105.

**Revisit when**: a sixth `setjmp` site is added to this tree (five
exist today; four of them take one unconditional action on any nonzero
return and read no per-attempt `Ctx` field, so this decision does not
touch them) — check whether it needs the same `failed_nomem` test, by
the same reasoning as here rather than by copying the code.

**Addendum ([ARENA-SCOPES] F1, 2026-11-25, owner's build go; design D-4):** the premise still holds: the arena registry lives inside `cx.arena`, which those four handlers already read through `pcrec_arena_free`, and the lent pair (F4) is read by arena.c only, so no handler reads a new per-attempt Ctx field.

**Addendum ([CHECKERS] U2c-2, 2026-12-03, r159 ruling `build-catch` by the manager; lane u2c2): the revisit trigger fired and is answered.** The trigger's count was already stale (src/ held four `setjmp` sites, compile.c's and three in syntax_dump.c, plus the test tier's own); U2c-2 adds a fifth in src/, the DECLINE FRAME, and (manager R-1 on the owner's frame-unwind direction, 2026-12-03, verbatim: "Can we standardize the policy like (illustrative not proscribed) the target knows to unwrap the arenas to that point. I'd rather not have custom gotos everywhere"; the owner's setjmp-memory direction the same day: "If you're putting another setjmp path be sure the memory management is solid.") ONE recovery-frame mechanism every landing of a compile ATTEMPT uses (the three syntax_dump.c doorways keep their own `setjmp`: each owns a one-shot `Ctx` that dies at its landing, outside the mechanism by construction, carried row FRAME-DOORWAYS) (src/core/frame.c: a frame's marks of every per-attempt registry, ONE declared table of unwindable registries, ONE landing `pcrec_frame_land`; `compile_driver`'s handler arms and lands through it, so its top no longer hand-calls the scope unwind and the trace stack reset): `pcrec_build_dfa` arms a DECLINE frame (on the `Ctx.frame` stack) around an OPTIONAL DFA build only, and the one decline function (`dfa_decline`, src/ir/dfa.c, over the declared `decline_kinds[]` table) jumps there on an optional machine's cap. It needs NO `failed_nomem` test, by this decision's own reasoning: the frame RECEIVES only declines; `pcrec_ctx_fail` and `pcrec_ctx_nomem` inside an armed build still unwind to `compile_driver`, so an allocation failure can never be absorbed as a decline (the K60 class). Its stale case (a refusal unwinding past the frame's pop) is closed at `compile_driver`'s landing, which makes the attempt's FAIL frame the innermost again on every arrival (the FORCE loop resumes the same `Ctx`), and the EMITTING success exit pops that frame, refusing unless it is the innermost (the two describe exits return before it with no pop: their `Ctx` dies at the return, so nothing reads the stack after). **r160 (lane u2c2fix):** [SEL-1]'s overflow record is written on `dfa_decline`'s MANDATORY arm only, so an optional decline writes none, the three hand save/restore blocks in compile.c are gone, and an internal error on the decline path lands UNLABELLED (a refusal, never a silent DFA-to-VM retry); every save/restore pair a FAIL landing that RESUMES (FIT_FORCE_NEXT) can skip is a row of the table (`Ctx.opt`, the build site, the facts' quiet depth, and in a trace build the predicate stack's quiet depth and the running conjunct; the facts' `used` record, an accumulator, became a quiet DEPTH that suppresses marking, since a mark-at-arm restore would erase it on a resume); and the `arena-top` row (DECLINE frames only) releases a declined build's arena at the landing, the owner's "unwrap the arenas to that point" (its precondition proved in docs/dev/lanes/u2c2fix_report.md). A FAIL frame's `jmp_buf` must be `&cx->jb` (checked at the arm; RETIRED by r163, below). The compile still has ONE recovery point per pipeline: [SEL-1]'s retry reads only MANDATORY overflows, and an optional overflow was never a selection input. Revisit when: a frame is armed around something that can fail for a reason other than a declared decline kind, or a decline kind is added whose optional arm must not discard the build's work. See docs/design/checkers/checkers.md §3.11 ("The ONE decline exit").

**Addendum (r163, lane u2c2fix2, 2026-12-04; the owner's setjmp-memory ruling "If you're putting another setjmp path be sure the memory management is solid" and frame-unwind ruling "I'd rather not have custom gotos everywhere"): the force loop's resume is a frame, not a fit row.** `pcrec_ctx_fail` now RAISES through the frame layer's declared receive table (r160 U1; src/core/frame.c `frame_receives[exit][kind]`: a FAIL exit is received by the innermost FAIL frame and passes DECLINE frames; a decline is received by a DECLINE frame and refused by a FAIL frame), so a FAIL frame may own any `jmp_buf`, and the arm check above is gone. `--emit-facts`' force loop arms one FAIL frame per forced ask (`pf_force_one`, src/facts/facts.c) whose marks are the ask's entry values; a forced ask's failure lands there, records `decline:force-failed`, and the loop continues, so `FIT_FORCE_NEXT`, `goto facts_force` and the `forcing` fit row are DELETED, and `compile_driver`'s handler never resumes. The recovery points stay one per pipeline plus scoped frames, each landing through the ONE `pcrec_frame_land`; what a resuming landing can read is restored by rows (`parse-context`, a sub-parse's pushed `ParseSave` records, shared by `pcrec_eol_tail` and `rxt_compose.c`'s `rc_bind`; `facts-arms`), never by code at the landing. The memory rule this answers: the arena-top precondition's proof lives in frame.c, and the POISON arena variant (every `make asan` tree) makes any read through a released block an ASan report (docs/testing.md "The setjmp-memory gate").

## D110 — `tests/core/alloc_check.c`'s population expectations become FLOORS, not equality pins; the resource-arm's own verdict is asserted in `make test`; `make alloc` gains a battery stage (Frank, 2026-09-18, lane allocpins)

`docs/dev/lanes/d105_report.md` §2 measured the hazard a per-witness
population expectation exists to catch (K35 — an absorption pin alone
reads PASS if the witness stops reaching the compile at all) and its §5.2
recorded the trade-off left open: putting the population numbers where
`make test` can see them taxes every future refactor that legitimately
moves an allocation count, and leaving them out leaves a silent-absorption
plant undetectable. Between D105 landing and this ruling, `[REVW.2]`'s wave
2 slices A+C measured the tax side directly — `tests/core/alloc_check.c`'s
W4 population moved 158 → 162 under two BYTE-NEUTRAL, SIZE-NEUTRAL
refactors (`sb_fragf`'s fragment retirement changing the arena-call SHAPE,
nothing a caller can observe) — which an equality pin cannot distinguish
from K35's actual hazard, a population FALLING toward empty or partial.

**Ruling, three parts, agreed to the manager's proposed plan:**

1. **The population expectations become FLOORS.** Each `Witness` in
   `tests/core/alloc_check.c` carries `min_total`, set at ruling time to
   HALF the then-measured population (W1 57 → 28, W2 11 → 5, W3 303 → 151,
   W4 162 → 81): failure is `swept total < min_total`, never `!=`. An
   ordinary refactor's incidental movement (four allocations out of 162,
   the measured instance) has wide margin below its floor; a real collapse
   — the witness losing reach, or a chunk of what it swept quietly
   dropping out — still trips it. The ABSORBED expectations
   (`expect_absorbed_single`/`_sustained`) stay EXACT, in both directions:
   both K60 classes are closed (D105 + D109), so every witness pins zero
   absorbed and any absorption anywhere is a regression, which is a
   different claim from the population's shape and does not share the
   floor's brittleness.

2. **The resource arm asserts `absorbed = 0` so a silent-absorption plant
   is detectable.** `tests/resource/run_resource_tests.sh` section 2b —
   the one `alloc_check.c` caller inside `make test` — ran argument-free
   and greped only `KILLED THE PROCESS BY SIGNAL`, deliberately declining
   the "succeeded through anyway" outcome while K60 was open (a known,
   filed, disposed defect `make test` was not to fail for). With both
   classes closed, that decline is no longer earning anything: it now also
   asserts `alloc_check`'s own rc and the absence of any `SUCCEEDED
   THROUGH` line, so a plant reopening either class — S259 (D109's
   `cx.failed_nomem` propagation neutered, the ladder class) or S260 (the
   D105 legend-class shape replanted into `emit_state_legend`) — is
   DETECTED via `make test`'s own resource section, not only via the
   opt-in `make alloc` target a stranger's `make test` never runs.

3. **`make alloc` gains its own battery stage; `make test` is NOT
   touched.** `scripts/battery.sh` gains an `alloc` stage (after `san`,
   before `lint`) running `make alloc` unchanged — the per-witness floors
   and the full single-shot/sustained sweep get a standing home in the
   merge/close battery, same opt-in shape as `san`/`lint`/`ubsan`/`asan`.
   `make test` itself carries only section 2b's coarser rc-level check
   (part 2), per Frank's own scope concern: the per-witness detail stays
   where a legitimate allocation-shape refactor pays no tax to see it move.

See `docs/dev/known_issues.md` K60 and `docs/dev/decisions.md` D105/D109
for the two classes this ruling assumes closed; `tests/core/alloc_check.c`'s
own `Witness` struct comment for the floor rule stated where the numbers
live; `tests/mech/sabotages/S259_*`/`S260_*` for the two rows this ruling's
part 2 makes detectable.

**Revisit when**: a future defect is filed against one of these witnesses
with a non-zero absorption count (the ratchet the exact-absorption
expectation exists for still applies) — or when a floor's own margin turns
out too tight against a real refactor, in which case the floor moves with
the measurement recorded, not silently.

**Addendum (2026-11-28, [ARENA-SCOPES] F4, K163, lanes f4/f4fix/f4flag):** F4 adds a second per-attempt `Ctx` channel fact in D109's class: `lent`, `chan_uses` and `lent_base` live in the `Ctx`, are zeroed by the same per-attempt `memset` in compile.c, and are read at the OUTER recovery point (`walk_part`, after the part's stores) rather than at the setjmp. See docs/design/arena_scopes.md D-4/D-7 and known_issues K163.

## D111 — The optimization-axis table gets ONE SOURCE, `src/core/axes.def`, with every reader derived from it (Frank, 2026-09-19, seventy-first session: "Yes. I like single source")

The 2026-09-17 code review's L1-X9 (synthesis_collation.md §2.2) found the
axis table — each axis's name, its `-fno-X` spelling, its option bit in
`lib/pcrec.h`, its stamp and its dump text — kept in THREE hand-maintained
sources reconciled by TWO awk scrapers, with three hand-typed consumers
(`cli_parse`'s 20 `-fno-X` arms, `emit_predicate_axes` in
`src/dump/axes_dump.c` — 178 lines, no `if`, no loop — and the `--tune`
menu, a second spelling of the alias table D103 already made `tune.c`'s
one home). Wave 4 was told to PROPOSE it, not build it, because the fix's
A3 cost inverts: the two scrapers are DELETED, not re-aimed — a check that
reconciles three sources has nothing to reconcile once there is one.

RULED: build it. One X-macro table in the shape `limits.def` already
uses; the CLI arms, the dump function, the menu and the header enumeration
are DERIVED from it; the two scrapers go. This is the general-mechanism
rule (memory `pcrec-general-mechanisms-not-special-cases`, D75 addendum)
applied to configuration: one home, derived readers, no parallel
spellings. It moves no emitted byte and no answer; it is not an abi event.
D80 applies to whatever the derivation makes visible (the dump text, help
text, the spec's citations of `cli/main.c` lines — re-aimed by grep).

Ship shape of the public header, the manager's lean pending the w4facts
sheet: the enumeration in `lib/pcrec.h` is GENERATED at build time (the
`make gen-tables` pattern, third_party/'s rule "a data source compiles to
generated tables") so the only public header stays one self-contained
file; the header does not `#include` the `.def`. [REVW.4] carries X9 as a
build item. [EMIT-VERB]'s "axes.def row or not" sub-question is answered
by this ruling: it is a row.

## D112 — Emitted comments are OFF by default; the artifact keeps only its ESSENTIAL comments, and "essential" is a class, not a list (Frank, 2026-09-19, seventy-first session)

[EMIT-VERB] was ruled a boolean this morning (plan row). Asked for the
default, Frank: "If no one reads comments, realistically comments should
be off by default", and on the shape: "In a nod to some future levels
change, I'd say the switch removes all 'non essential' comments, which
should be most all."

MEASURED before ruling (manager, twelve artifacts, six patterns × both
engines, comments stripped by regex): comment text is 43-53% of a default
artifact's bytes; the object file cannot change (the C compiler discards
them). Roughly 15-20 test scripts grep comment text in emitted artifacts
(rough grep; the building lane counts them exactly).

RULED:
1. DEFAULT OFF. The opt-in is `-fcomments` (force spelling; the axes.def
   row carries the default polarity — D111's table shape admits it).
2. TWO CLASSES of emitted comment. ESSENTIAL: provenance — the one-line
   generated-by header naming pcrec and the abi, and the pattern echo, so
   a file in someone else's repository still says what it is and what it
   matches. Everything else is NON-ESSENTIAL and is what the switch
   removes — "most all". The class is decided at the emission site (the
   kit's render-time gate, D108), and it is the SEAM a future levels axis
   extends: levels would subdivide NON-ESSENTIAL, never touch ESSENTIAL.
   Nobody builds levels until a need is measured (D77).
3. Stamps are not comments (they are `#define`s the gates read); the size
   cap stays comment-excluded (limits.def:160) — no setting can rescue or
   refuse a pattern; the win is source size and readability, never sold
   as a performance axis ([ART-SIZE]: comments vs `.o` r=0.43).
4. TWO EVENTS, one lane. First the flag lands with the default still ON —
   byte-neutral on emit_sweep.py's four streams, plus the corpus-wide
   proof that `.o` files are byte-identical with comments on and off, and
   the exact list of comment-reading checks. Then the FLIP in its own
   commit as the abi event: abi 26 → 27, every identity gate re-pinned by
   grep (D76/D94), the size log re-baselined, docs/spec/ hunks (D80), an
   inbox note to the bench. Comment-reading checks convert to reading
   STAMPS where the fact has a stamp, and pass `-fcomments` only where the
   comment IS the thing under test (run_comment_escape.sh). Implement-
   then-replace, so a red gate has a triage boundary.
5. SEQUENCED after [REVW.4]'s X9 lands: the first new row on the table.

### D111 addendum — the header ship shape as DELIVERED (lane w4, 2026-09-19): the bit is spelled ONCE, in `lib/pcrec.h`; `axes.def` names it as a TOKEN

The lean above (a generated block in the public header regenerated by
`make gen-tables`, plus a drift check) was priced by the lane at 650-700
lines against the brief's ~150-line stop threshold — the flags enum is
578 lines for 26 enumerators, ~552 of them the per-bit prose that IS the
header's documentation — and declined per that stop condition. What
ships: a `PCREC_AXIS(deny_macro, deny_flag, force_macro, force_flag,
default_state)` row names the bit by its enumerator TOKEN and the X-macro
stringifies it where a name is wanted, so the value lives only where it
is a contract (the public header, byte-identical across the wave) and the
table holds no copy to drift from. The reference is compiler-checked
(an unknown token fails the build); the seam the lean worried about is
already covered by `axes_registry_check.sh`'s pre-existing arm (every
`1u << N` bit in the header must be named by `--list-axes` on some row),
driven red by deleting a row. Accepted by the manager: smaller in every
column, and stricter — no generator, no marker, no second check. The
`default_state` column ships with no reader on purpose: [EMIT-VERB]'s
`-fcomments` row (D112) is its first customer.

### D94 addendum — after the grep, RUN THE SUITES THAT COUNT (lane w4, 2026-09-19; second recorded instance)

The re-pin ritual finds a moved number's readers by grepping for the
number. It is structurally blind to a reader that never CITES the number
but moves with it: `run_registry_tests.sh` guards `limits_check.sh`'s
PASS-LINE COUNT as the literal `22`, and wave 4's item 2 took that count
to 24 without touching any text the grep could find — item 4's registry
run caught it, one commit late (95537791). First instance:
battriage_report.md's EMITTED_BYTES manifests after the abi-25 label fix.
The ritual gains a line: after the grep, run every suite that COUNTS
things over the area touched (registry, codegen, rxtsource, the size
log) before claiming the re-pin complete. CLAUDE.md's situation row
carries the pointer.

## D113 — After abi 27 lands: the interrupted-row audit, then a 0.1 BETA release, then bench-driven planning (Frank, 2026-09-19, seventy-first session)

Frank's planning ruling, in sequence: (1) **[PLAN-AUDIT]** — every
`STATE:started` row (43 today) is dispositioned with Frank from a
read-only census (lane planaudit): complete-in-place, finish, fold or
park; the finish rows run to completion before anything new starts.
(2) **[REL-1] the 0.1 release, a BETA** — "0.1" is the number (NOT 1.0:
D81's abi-reset-to-1 does NOT fire; the emitted abi keeps counting);
the repository is ALREADY public, so the release is the "open for
business" sign: the REL-META survey's row set, the user guide
([GUIDE-1], docs/guide/ is empty today), a README rewrite (its status
section still calls M3/M4/M5 roadmap), the compliance document
refreshed as the public "what is supported" page, a version constant +
git tag + GitHub release, a stranger's-build check from a fresh clone on
both boxes, and the contribution posture the survey names. (3)
**[BENCH-REVIEW] + [BACKLOG-TRIAGE]** — deferred until reached because
the bench is actively producing: the inputs are the bench's reports
(including findings that need attention — a pcrec HANG on an evil
adversarial pattern is one) and, for pure optimization priority, the
bench's new SUMMARY MATRIX (every engine × every test case), which shows
where pcrec stands; the 97 not-started rows are triaged into the
three-lane columns (D86) alongside the rows the review proposes, and
Frank ratifies a ranked future-work list. Positioning unchanged (memory
`pcrec-post-spine-direction`): the fastest COMPLETE pcre.

### D104 STATUS — BUILT, and the population was 34 (lane w5, 2026-09-19)

Landed on `lane/w5` as [REVW.5] item 6, in ten commits grouped by blast
radius. **`nm -g build/libpcrec.a` now shows 295 exports and ZERO without a
`pcrec_` prefix.** The population was 34 at the branch point, not the 12 D104
named or the 29 the addendum below priced: `sb_cmt_open`, `sb_cmt_close`,
`sb_comments` and `sb_len_uncut` landed with [EMIT-VERB] between the addendum
and the lane, by the same mechanism — `static` dropped so the emission kit
could cross a translation-unit boundary. The names in THIS ROW and the
addendum below are left at their old spellings deliberately: a ruling records
what was ruled, and rewriting its subject falsifies the record. The live tree
carries only the new spellings.

### D104 addendum — the rename population is 29, the cadence is per-commit witnesses + `make test` while iterating + ONE battery at the wave's close (Frank, 2026-09-19, seventy-first session)

The w5facts sheet re-measured the non-`pcrec_` exports of libpcrec.a at
abi 27: 29, not 12 — waves 1/2/U dropped `static` from 17 emission-kit
primitives (`sb_fragf`, `sb_row`, `sb_join`, `mrl_sat_add`, `vm_fadd`, …)
and no wave report flagged them as this class. By D104's own criterion
they are the same hazard (`sb_puts` was the reproduced collision), so the
ruling covers them; its cadence ("the battery between" renames) would be
29 batteries and does not scale. Frank: option 1 — "1 looks good" — and,
on "why not all at once": GROUP BY BLAST RADIUS. Symbols with no sabotage
anchor and no reader outside src/ land in ONE mechanical commit; every
symbol with anchors or external readers gets its OWN commit (attribution
is by inspection or `git bisect` with the red check as the probe — minutes
per probe; one commit of 29 renames leaves nothing to bisect over).
`nfa_*` first, `ctx_fail` last, as ruled. WITNESSES: per commit — build,
strict, `emit_sweep.py` (a rename cannot move an emitted byte; prove it),
the re-aimed rows driven solo; while iterating — `make test` (24 min on
Linux) until green; at the wave's close — ONE full battery for the record
and the matrix as a whole. The battery's other stages add nothing a rename
can touch (sanitizers do not see names; axes compares answers; alloc
counts allocations).

## D114 — The four dead exports are DELETED; D113 step 1 shrinks to [OPT-EDGE] and [REL-1] follows it; the three larger finish rows park into [BACKLOG-TRIAGE] (Frank, 2026-09-21, seventy-fourth session)

Frank's three-word ruling on the manager's wake-up assessment — "delete the
dead exports, agree on sequencing, proceed":

1. **Dead exports.** [ORG-7] found four `pcrec_` exports with no caller
   anywhere in the tree, not even in their own translation unit
   (`pcrec_emit_abi_types`, `pcrec_nfa_has_asserts`,
   `pcrec_rxt_schema_opens_group`, `pcrec_rxt_source_ncols`; tour4_report.md's
   table). They are deleted, with their declarations, header comments and
   every reader a grep finds. A caller that appears later re-exports on its
   own evidence. Dead exports are the same hazard class D104 priced (a
   name with no reader is a collision waiting for one).
2. **Sequencing of D113 step 1 against [REL-1].** The audit's six FINISH
   rows do not all run before the beta. [LIM-2] closes IN PLACE (N1 closed
   the practical problem 2026-09-04; the study's own M1 bar makes N2
   vacuous at a 14.3% ceiling closed fraction — the manager's D77 reading,
   reported, not a separate ruling). [OPT-EDGE]'s two owed measurements
   run now as the "another effort". [ENG-ISL], [DD-13b.W1.3]/[DD-13] and
   [CLS-TREE] PARK into [BACKLOG-TRIAGE], where the bench's summary matrix
   ranks them against everything else rather than audit order alone
   deciding that a large class-matching rebuild precedes the beta.
3. **Then [REL-1].** A read-only pre-flight survey runs alongside the
   measurement so the milestone expands into substeps from facts, not from
   the charter's wording.

The wave's four small owed items (census regeneration, S154's witness,
K62, the deletion above) are one admin lane, [ADMIN-0921].

**Addendum (Frank, 2026-09-21, seventy-fifth session — the sequencing
LIFTED for the small rows).** I-82 (the [OPT-EDGE] re-run) sits in the
bench's queue behind a viewer wave, so "OPT-EDGE then REL-1" no longer
means same-day. Frank agreed with the manager's recommendation: REL-1.1
(README), REL-1.2 (compliance page) and REL-1.4 (version plumbing) —
all S, none touching the scanner, the limits table or anything the
ladder compiles — START NOW; REL-1.4's own start still waits on the
"what the constant versions" ruling. REL-1.3/1.5/1.6/1.7/1.8 stay held
for the milestone proper. The only coupling with the floor decision is
two abi bumps in sequence (the header stamp; a floor move if measured),
which is two rituals, not a conflict.

## D115 — The product version is a semver string that versions the TOOL, independent of `abi`: `0.1.0-beta`, reported by `--version`, exported from lib/pcrec.h, stamped in the emitted header (Frank, 2026-09-21, seventy-fifth session)

**Context.** [REL-1.4]. The tree had no product version at all
(rel1pre_facts.md §4: no `--version`, no version macro, no tags, no
install rule). The only number in the tree is `abi` (27), which versions
the EMITTED SCAFFOLDING per artifact under D76/D94 and which D113/D114
rule the beta must not reset. A `v0.1` tag with nothing behind it in
the source would be a bare label.

**Decision (Frank: "agree").** One constant, `PCREC_VERSION`, a semver
string `"0.1.0-beta"`, in the public header lib/pcrec.h (a library user
reads it), printed by a new CLI flag `--version`, stamped as one line in
the emitted header of every artifact (a generated file records which
pcrec wrote it), and seeding a root CHANGELOG.md. The git tag ([REL-1.8])
is `v0.1.0-beta`, matching the string exactly; dropping the pre-release
suffix later is a one-line change.

**Why independent of `abi`.** The two answer different questions: abi
answers "can my consumer code compile against this artifact" and bumps
whenever scaffolding changes, far more often than releases; the version
answers "which pcrec did I run". Tying them would give the release
number no meaning of its own; a 0.1.x point release shipping several
abi bumps is the truthful picture. Rejected: a bare `0.1` pair (no room
for point releases or the beta marker), a date version (says nothing
about compatibility), reusing abi (conflates the axes; D113 already
rules it untouched).

**The cost, accepted.** The emitted-header stamp is scaffolding text, so
landing it is abi 27→28 with the full grep-every-reader re-pin (D94:
the `.abi` stamp, the identity gates' (B) pin, the resource suite's
byte-size figures, every spec sentence); the alternative — an artifact
that cannot say which pcrec produced it — is worse for a support page
that asks users to report versions. The spec hunk is docs/spec/cli.md
(the flag) + docs/spec/match_api.md §6 (the abi log entry, now `docs/dev/history/abi_changelog.md`, and the stamp
line's wording, `§6¶17`), D80.

## D116 — The public root CLAUDE.md keeps its content behind a three-line preface; the README is BRIEF AND FRIENDLY with no drifting numbers, and the user guide waits on an interface discussion (Frank, 2026-09-21, seventy-fifth session)

**Ruling 3 of the [REL-1] pre-flight (Frank: "agree 2").** The repo is
public and root CLAUDE.md — the lane/manager process, the situation
index, box rules — is the first file many visitors and every cloning AI
agent read. The problem rel1pre_facts.md §7 names is a missing line
between "our process" and "your obligations", not the process itself.
So: a preface at the top of CLAUDE.md saying it is the maintainers'
internal working agreement with their tooling and that contributors
read README.md / CONTRIBUTING.md instead. Nothing moves: every path the
skills, BOILERPLATE.md and the memory files cite stays valid. Rejected:
leave as is (the beta's "open for business" sign would point a newcomer
at a manager's runbook); move the process under docs/dev/ (a
re-pointing exercise across the whole process layer for a cosmetic
gain, and a split runbook for a future maintainer).

**The README (Frank, same session, superseding [REL-1.1]'s first
landing 9bf01318 which was thorough but dense):** "a better README that
is maintained ... brief and friendly ... every line means another line
to maintain ... point to specs for details." The README is a rundown of
current features, a simple how-to-use, what space pcrec targets, where
it is going, what it is good at — and nothing else. Not production, so
no bells and whistles. MAINTAINED means it carries NO number that
drifts (no abi digit, no test counts, no file inventories of docs/spec/):
anything derivable points at the artifact that derives it (`--list-*`,
the compliance page, the spec). Feature changes are the only event that
touches it; that is the maintenance contract.

**The user guide ([REL-1.3]/[GUIDE-1]) HOLDS** until Frank and the
manager discuss the pcrec interface ("i want to put docs together but i
want to discuss the pcrec interface a touch"). A one-page digest of the
current public interface (CLI, library, generated artifact) is the
basis for that discussion; the guide's chapters follow whatever it
settles.

## D117 — [OPT-EDGE] CLOSES on measured-no-gap: `PCREC_MIN_SCAN_CHAIN` stays at 2; the m=2 bimodality is named as box-side measurement noise, not a mechanism of the edge (manager's D77 reading of I-82 / O-43, 2026-09-21, seventy-fifth session)

**The measurement.** I-82 (bench executor, ubuntubudu, pcrec pin
89d986c3 = 8607a83d + two doc-only commits, load1 < 0.7 throughout):
the scan-edge ladder (4 rungs × 15 rounds, four arms) and two floor runs
(8 m×family cells × 15 rounds each), on the harness FIXED by lane edgefix
(0cf627fb) — every I-81 failure class gone, 15/15 valid rounds per rung,
both median/IQR blocks printed by the harness itself. Logs archived at
studies/scan_edge_ladder/runs/2026-09-21-i82-89d986c3/ with the fit
script (fit.py) and its output; the analysis is
docs/dev/lanes/edgefit_report.md (lane edgefit).

**The floor (D77's test, per the study README: a limit moves only inside
a measured gap).** Zero of 16 cells separate: on every m ∈ {2,3,4,8} ×
{exact, nullable}, both runs, |median − 1| ≤ the cell's own IQR AND 1.0
lies inside the round-to-round min..max. m=3/4/8 sit at ~1.00 with IQR
≤ 0.03 (exact) — the edge neither costs nor saves time at those chain
lengths, and its SIZE win (limits.def:371, unconditional) remains the
standing reason to admit m=2. `PCREC_MIN_SCAN_CHAIN` STAYS AT 2; no
abi event; the 2026-09-04 measured-no-gap finding is re-confirmed on a
third independent pass with the harness's own summaries.

**The m=2 bimodality, named.** The signature is real and reproduces
(2026-09-04 edge2, O-42 raw, O-43 fixed-harness summaries: m=2 exact
medians 1.06 / 1.44, IQR 0.67 / 0.83, rounds split between a ~1.0 mode
and a ~1.8 mode). It is NOT a mechanism of the scan edge: which BINARY
moves flips between runs (in three of four run×family cells the edge
binary's absolute time jumps +52..81% in HIGH rounds; in run2/exact the
noedge binary halves while edge stays flat), neither round index
(r ≈ 0.2-0.3) nor the immediately preceding cell in measurement order
(r = 0.62 then −0.08; mode-match rate exactly 50%) predicts the mode,
and it appears only on the SHORTEST-chain cell — the cheapest subject,
hence the most sensitive to whatever the box does between rounds
(frequency/scheduling class; not diagnosed further — the answer to the
floor question does not depend on it). Recorded so the next reader of
an m=2 spike does not re-open the floor on it.

**The ladder, recorded.** Over per-rung medians, the shared-sentinel
dispatch's arms (`after`, `step11`) fit b ≈ −0.001..−0.002 ns/byte/rung
against the old per-edge if-chain's b ≈ −0.27; the README's isolation
(before − after, never noedge) reads 1.00, 0.57, 0.22, 0.24 ns/byte at
k = 1..4 — a saving at every k, not flat and not linear, because each
rung is a structurally different subject (deepest near-miss at k=4).
"Flat" is therefore shown for this ladder, not proven subject-invariant;
no [OPT-5] claim depended on it being more.

**Disposition.** [OPT-EDGE] CLOSED — the last of D113 step 1's finish
rows; the two owed measurements are on file. tuning.md §2.18's
measurement paragraph and limits.def:371's measurement text gain the
2026-09-21 re-confirmation (the .def string is `--list-limits` output —
its readers are re-pinned by grep in the same change). [REL-1] proceeds
without it.

## D118 — The CLI takes the gcc SHAPE: positional operands are INPUT FILES, the literal pattern moves behind `--pattern`, `-I` is `--lib-path`'s short form, and a Makefile example (rxt → .c → gcc → one .a) is the row's test case; pcrec does NOT invoke gcc itself (Frank, 2026-09-21, seventy-fifth session)

**Context.** The interface discussion (D116; docs/dev/lanes/iface_digest.md).
Frank: the CLI compiles from a positional pattern, which "was fine for
early dev but makes usage in make files, et al trickier. shouldn't the
cli ui look more like gcc?" Fact on the table: compiling from a file has
existed since [DD-13b.W1.2] (2026-08-31) as `--source FILE` + `--target`
+ `--lib-path`, with `-o DIR` for several targets — flag-selected, the
file the second-class citizen. The CLI's uses in order of weight once
the beta ships: (1) the BUILD STEP in a Makefile, (2) introspection
(`--list-*`, `--explain`), (3) trying a pattern. The current shape
serves (3); the gcc shape serves (1).

**Decision.**
1. Positional operands are INPUT FILES (`.rxt` sources — the format
   stays the one docs/spec/rxt_format.md defines; no new extension).
   `pcrec -o foo.c foo.rxt`; several files, or a multi-target file, with
   `-o DIR` (each target's prefix names its pair; a prefix collision
   across inputs is an error). An operand that is not an existing file
   is an ERROR — never a fallback to "treat it as a pattern".
   `--source FILE` is RETIRED: the operand IS the mechanism (memory
   `pcrec-general-mechanisms-not-special-cases` — no parallel spelling
   kept alive); its callers (the rxtsource suite and friends) migrate in
   the same change.
2. The literal pattern is `--pattern 'X'` (`-e` is encoding, `-p` is
   prefix; the long form only). The harness passes patterns positionally
   in ~23k calls, nearly all through ONE wrapper (`pcrec_run`,
   tests/lib/gen_timeout.sh) that already isolates the last argument —
   the wrapper inserts the flag; direct call sites are a bounded grep,
   COUNTED before the flip (lane clicensus) and migrated under review.
3. `-I DIR` is the short spelling of `--lib-path DIR` (one mechanism, two
   spellings, as gcc's own long options are); order is the search order.
4. NOT NOW: a `-M`-style dependency file for `lib` references. No
   Makefile with library references exists to need it (D77: named, not
   built). NOT AT ALL, Frank's lean: pcrec does not run gcc itself —
   the Makefile does, which is the point of the shape.
5. THE TEST CASE is a Makefile example, Frank's shape: `.rxt` sources →
   `pcrec -o gen/ src/*.rxt` → `$(CC) -c gen/*.c` → `ar rcs` ONE `.a`;
   a suite section runs it from a scratch copy and checks the archive
   holds every target's entry symbols (nm) and that a tiny consumer
   links and matches. It lives under a new top-level `examples/`
   (its own CLAUDE.md; a "Where things are" row; the README's how-to
   points at it).

**Sequencing.** A new [REL-1] row, [REL-1.10], AHEAD of the guide
([REL-1.3]): the guide documents the shape the beta ships with. The
spec hunk is docs/spec/cli.md's usage line and `--source` section
(D80); the README example changes with it.

**Addendum (manager, 2026-09-21, from lane clicensus's census —
docs/dev/lanes/clicensus_report.md).** (i) THE QUERY MODES: the rule is
uniform — a literal PATTERN is always `--pattern`, so `--count-groups`
becomes `--count-groups --pattern 'X'`; `--probe-ask WANT CONSTRUCT`'s
CONSTRUCT is a syntax fragment, not a pattern and not a file, and
becomes the flag's own second argument (flag-owned, consumed like
`--explain SYNTAX`, never through the operand slot). A positional operand
in a query mode is an error. (ii) `cli_operand` accepts N operands
(today `--` routes everything to a slot that refuses a second one — the
"several files" behaviour is a change to the slot, not a renaming);
`--` keeps its meaning (end of options; what follows are operands, i.e.
files). (iii) THE WRAPPER DOES NOT INSERT ANYTHING: `pcrec_run` is a
pass-through that reads the last argument only to route hostile
constructs to the watchdog — the census found no safe uniform
insertion rule (it would wrongly touch `--explain`/`--list-source`
values). Call sites migrate EXPLICITLY, `-- "$pat"` → `--pattern "$pat"`
(the pattern stays last, so the hostile heuristic is undisturbed), by a
scripted rewrite whose before/after census must reconcile site for site:
510 wrapper-mediated calls / 78 files, ~200 direct shell lines, ~61
`SAB_REACH` strings in tests/mech/sabotages/ (the population easiest to
under-count), 25 Python subprocess files (a lower bound — enumerate),
98 `--source`/`--target`/`--lib-path` occurrences / 7 files (69 in the
rxtsource suite), 6 bare-positional calls in
studies/form_char_twins/gen_base.sh (never run by make — migrate anyway,
with a note). (iv) The `.rxt` `config` block's raw-flags line is a second
parser caller; no corpus file carries a positional pattern there today
(5 flags-only fixture lines) — the spec sentence says a pattern there is
`--pattern` too.

## D119 — THE OPTIMIZATION LOOP: bench targets grouped by CAUSE, one mechanism per implementation, a measured-gap landing bar, algorithmic only (no SIMD until the end), constrained to the engine architecture; PCRE2 is the correctness model, the FASTEST engine with an algorithmic advantage is the performance target; cycle 1 starts on the bench's `capability` subbench (Frank, 2026-09-21, seventy-fifth session)

**Frank's charter.** "Early in the project I wanted to get to this
point — most features implemented, code mature, strong testing suite,
and a bench. We will have that now. I'd like to try a few cycles of
grabbing items from the bench and trying to figure out how to make them
faster ... as a lane beside fixing bugs and admin." The loop: analysis
finds n targets (by priority, grouped by cause) → diagnose why pcrec is
slower → a set of analyses each with a plan → batch into implementation
→ correctness (surgical) → bench individually (the bench's dev
carve-out) → `make test` on the set for regression → cycle → full suite.
Frank's constraints, verbatim in spirit: NO SIMD at this juncture,
algorithmic improvements only, SIMD at the end; CONSTRAINED TO OUR
ENGINE ARCHITECTURE — "if it turns out it would require something wholly
different that's a deferral at best"; PCRE2 is the correctness model but
NOT the ceiling — "weigh against the fastest engine that has algorithmic
advantage"; start with the `capability` subbench (pcrec-bench
bench/capability, made for this purpose, examples already there).

**The manager's feedback, adopted (Frank: "I agree").**
1. THE UNIT IS A MECHANISM, NOT A TARGET. A target is a symptom; the
   batch is "these mechanisms", never "these patterns" (memory
   `pcrec-general-mechanisms-not-special-cases`).
2. PRIORITY RULE (the bench scoring-rule item, ruled here): rank a row
   by pcrec's ratio to the FASTEST engine on that row whose advantage is
   algorithmic (a subset engine's win counts — it is a mechanism to
   mine), weighted by pattern class so one exotic row cannot outrank a
   family; PCRE2 remains the correctness reference for every row.
3. A CAUSE TAXONOMY up front, bucketed first by the D81 stamps (a
   query, not a study): engine selection (VM where the DFA could serve),
   prefilter miss, scan shape, state blow-up / size cap, VM backtracking
   cost, per-call overhead under find-all, UTF-8 cost; plus the
   FUNDAMENTAL bucket — engine-shape causes (e.g. backtracking-heavy
   rows against a JIT) get a recorded no-go/deferral disposition, which
   is a result, not a failure.
4. THE LANDING BAR IS A MEASURED GAP (D77 applied to speedups): a
   mechanism lands only if its target cells' median improvement exceeds
   their IQR AND no carve-out cell regresses by more than its IQR; size
   is the second axis — a speedup that grows artifacts materially takes
   a `--tune` position, not the default.
5. EVERY MECHANISM IS AN AXIS: a `-fno-` deny flag on landing, hence the
   answer-identity sweep denied/forced (`make test-axes`), its own
   sabotage row with a reach witness, and an independent revert. That is
   what "surgical correctness" means here.
6. CYCLE SIZE: ~5 targets per analysis wave, ≤3 mechanisms per
   implementation batch, so the optimization lane stays ONE lane beside
   bugs and admin (D86).

**Mechanics already in the tree.** [OPT-5]'s step-0 profile method for
"why slower" (on Linux via the executor — the ladder taught that the Mac
lies under load); the window handshake + pinned/scratch tiers for
individual benching (memory `pcrec-bench-status`); identity gates,
emit_sweep and test-axes for the set; the battery before any merge;
the full suite at cycle end; an executive summary after each bench
ledger (memory `pcrec-exec-summary-after-bench-reports`).

**Sequencing.** After the beta tag ([REL-1.8]): cycle 1's analysis step
IS [BENCH-REVIEW] + [BACKLOG-TRIAGE] (D113 step 3) on the `capability`
subbench, where the parked rows ([ENG-ISL], [CLS-TREE], [DD-13]) compete
with fresh findings for the same lane. Plan rows: [OPTLOOP] (the
standing loop) with per-cycle children [OPTLOOP.N.analysis] /
[OPTLOOP.N.impl].

**Addendum (Frank, 2026-09-22, seventy-sixth session — THE LOOP'S ITERATION
POLICY: repeat, adaptive, searching).** "Cycle 2 should do repeat on
capabilities until under threshold however if a test warrants deeper
investigation that would be helped by diving into a different bench then
let's do that. Also, consider opening a new subbench if there is anything
that should be more thoroughly dissected. Adaptive. Searching." So: (1) the
loop REPEATS on `capability` — each cycle re-ranks the same subbench at the
new pin and takes the next mechanisms — UNTIL the losing population is
under threshold; (2) a row that warrants deeper investigation may take the
cycle INTO ANOTHER SUBBENCH where that investigation is better served
(altwide for alternation shapes, bounded for counted repeats, loglines for
find-all, ...) — the subbench follows the question, not a schedule; (3) a
NEW SUBBENCH is opened (an inbox request to the bench, which builds; pcrec
runs — D78) when something deserves more thorough dissection than any
existing set gives it. THE THRESHOLD is not yet named by Frank; the
manager's proposed operationalization, pending his word: a cycle on
`capability` ends when every ranked cell either sits within its own IQR
band of its algorithmic SCALAR target (cycle1_analysis.md §0's criterion)
or carries a recorded disposition (fundamental / SIMD-phase deferral /
module gap / size-cap own row), with the captures-vs-captures view
(cycle1_caps_view.md) as the population, not the best-variant view.

**Addendum (Frank, 2026-09-22, seventy-seventh session — THE THRESHOLD IS
RATIFIED).** Frank's "Proceed on all" to the queue that carried the
proposal above as its fourth item: the operationalization stands as
written — a `capability` cycle ends when every ranked cell (captures-vs-
captures population) either sits within its own IQR band of its
algorithmic scalar target or carries a recorded disposition. Cycle 2
opens on the I-87 ledger (O-45) at pin 8d716693.

**Addendum (Frank, 2026-09-23 ~08:5x, seventy-seventh session — THE POPULATION
IS TWO CLASS-PURE LEDGERS).** "I meant that we should compare capturing vs
capturing and non-capturing vs non-capturing engine runs. If an engine is
run non-capturing on a pattern, then we can't compare that to a capturing
engine run — they are almost completely different things with different
objectives." So the threshold, the ranking and the bar are each computed
TWICE: once over the capturing class (every testee config that assigns
captures, pcrec's shipped default among them) and once over the
non-capturing class (pcrec auto-nocaps against every config declared
non-capturing); a cell never crosses classes, and a config is in exactly
one class by declaration. The cycle-1 "91 of 125" was the MIXED
best-variant view and is retired as a headline; the caps-vs-caps figure is
84/123 (cycle1_caps_view.md); the nocaps-vs-nocaps ledger has not yet been
rendered — it is owed from the existing after-report (lane nocapsview) and
from every capability report hereafter (bench inbox I-99).

**Nuance (Frank, same hour):** "it's possible a capturing competitive engine
is faster than our non-capturing. That would be surprising. We should
validate that this isn't true. We should have the data to do a query." So
beside the two class-pure ledgers stands ONE cross-class QUERY, not a
ranking: every cell where a CAPTURING competitor beats pcrec's
NON-capturing run beyond the cell's IQR and the null band is a FINDING by
definition (our engine doing less work and still losing) and is what the
next analysis wave explains first. Rendered by lane nocapsview from the
O-45 report; a standing query in every capability report hereafter.

## D120 — ONE ORGANIZED PATTERN-ANALYSIS RECORD, computed once and read by every step, replaces the ad-hoc per-pass walks; chartered on the two-customer trigger, timing TBD (Frank, 2026-09-22, seventy-seventh session)

**Frank's direction, verbatim in substance.** "We are doing a bunch of
analysis in various places. You are starting to use them in different
locations but it's ad hoc. Let's consider a more organized method of
analyzing the pattern such that various steps can access it. The usual
two incidents have probably occurred to consider moving forward on this.
Timing TBD."

**The two incidents (the D77 trigger, named).** (1) `reqbyte.c`'s necessary
set and `reqpos_2b.md`'s run are the SAME bottom-up walk with a second
accumulator, beside `prefix_k.c`'s fixed-offset tier-1 analysis and
`mrl.c`'s width analysis, each a separate pass over the lowered tree with
its own exhaustive switch; (2) the byte-frequency prior
(`pcrec_byte_freq_ppm`) now has THREE readers — [OPT-K]'s selection, the
freq pick, 2b's `i` and window choice — reached by three call sites with
the encoding rule restated at each (`reqbyte_freq_pick.md` §3). The
pattern: each optimization discovers a fact about the pattern, computes it
in its own file, and stores it in its own `Job` field; a later consumer
either recomputes it or reaches across files for it.

**What is chartered (not started).** A plan row ([PATFACTS]) whose first
step is an INVENTORY, not a design: every analysis in the tree (file,
question answered, tree level it walks — parsed vs lowered, its `Job`
field, its consumers, its encoding dependence), the redundancies, and the
facts computed twice or reached ad hoc. Then a design through the four
lenses (memory `pcrec-design-evaluation-lenses`): one per-pattern analysis
record (a `PatFacts` computed after `pcrec_lower_enc`, or a family of
memoized queries) that every opt pass, engine selection and both emitters
read; the general mechanism, not a parallel one (memory
`pcrec-general-mechanisms-not-special-cases`). Implement-then-replace is
fine: new analyses (the run, the freq pick) may land in today's shape and
migrate. Timing is Frank's; nothing in cycle 2 waits on it.

**Addendum (Frank, 2026-09-22 ~23:5x): "Patfacts scheduled after cycle 2
or 3 as you see."** The manager's schedule: the inventory (step 1,
read-only) during cycle 3's measurement waits, after batch 2 has landed
and been measured; design and implement-then-replace after cycle 3's
batch. Recorded in the plan row.

## D121 — [VAR] VARIABLES ARE PASSED BY NAME, RESOLVED ONCE PER ENTRY CALL, AND RIDE `rx_ctx` — `rx_matchfn` is untouched, composition passes the environment through unchanged (Frank, 2026-09-23, seventy-eighth session)

**Context.** The [VAR] design (lane vardesign, four notes under
docs/design/) proposed compile-time index macros (`RX_VAR_<NAME>`) as the
caller's ABI and a trailing `const rx_var *vars` parameter on the
var-bearing artifact's existing entries, declining a run-time resolver
because "the names are known at compile time" (variables_common.md §3.2).
The D6 panel (docs/dev/reviews/2026-09-23-r1-var-design.md, MECH-B2) found
that `<prefix>_match` IS `rx_matchfn` — the fixed-literal type a callout
binding (`rx_callout_ref.fn`) or a composed submatcher invokes — so the
parameter made a var-bearing artifact no longer composable. The manager's
first recommendation was a second typedef (`rx_varmatchfn`) plus
"not composable in the MVP". Reading `rx_ctx` showed the better shape: the
signature is frozen but the STRUCT appends (pcrec.h's own comment calls
that "the only shape the frozen rx_matchfn signature leaves open").

**Frank's argument (verbatim in substance).** A callout to another compiled
pattern exists for COMPOSITION of large shared pieces (space) — anything
small or bespoke is inline or a subroutine call. In every remaining case
the inner artifact was compiled without knowledge of the outer's layout,
so no index scheme can be aligned across separately compiled artifacts
(an enum is an index in disguise). Therefore the passed variables carry a
NAME; the artifact's variable-handling code resolves the names it needs at
run start; the same structure is passed unchanged to whoever needs it;
unknown variables are ignored. "There is a small startup cost but if a
caller is using variables they should expect some cost. For low N, the
cost is minimal." And on composition: "the use of variables in a callout
has a cost so it better be worth it to the user."

**Ruled.**
1. `rx_var` = `{const char *name; const unsigned char *p; size_t len;}` —
   `p == NULL` is UNSET, `len == 0` with `p != NULL` is EMPTY (the
   two-state model of variables_common.md §2.2 unchanged). Index macros
   are NOT the caller's ABI (they may survive as the artifact's internal
   resolved-table indices).
2. The environment rides `rx_ctx`: `const rx_var *vars; size_t nvars;`
   APPENDED (an `abi` event, D76/D94 ritual, match_api.md §2 hunk under
   D80). `rx_matchfn` is untouched; a composed call passes the ctx through.
   The notes' objection to riding `rx_ctx` was about `user`'s PER-BINDING
   semantics; a new per-call field is not reached by it. Top-level
   `<prefix>_search`-family entries of a var-bearing artifact take the same
   pair (present exactly when meaningful, D18; the `_in` descriptor
   precedent is the alternative spelling — [PROPOSED] in the notes).
3. Resolution ONCE PER ENTRY CALL, after the artifact's own `rx_ctx` fill
   and before the attempt loop: a static const table of the names the
   artifact mentions, a LINEAR scan of the supplied array (length check,
   then memcmp, first match wins) into a small stack table the match loop
   reads. The hot path is exactly the span compare already designed
   (vm_bref's shape); D23's 26% was a per-POSITION indirection and does not
   apply. Sorted search / hashing wait on a measurement (D77).
4. ABSENT name == UNSET; UNKNOWN names ignored; duplicates: first wins. No
   new error code beyond `PCREC_ERR_UNSET_VAR`.
5. Composition: a var-bearing INNER artifact resolves its names on every
   invocation (can be per position) — a documented cost on var-bearing
   inner artifacts only; measured before any caching (a cache is bound
   state, forbidden by match_api.md §5.3). Today the callout invocation
   site is a designed ABI without an emitted producer.
6. DECLINED with a named re-open condition: the same inner artifact
   composed twice in one master with DIFFERENT values for one name
   (per-instance parameterization = definitions territory; re-open on a
   measured need).
7. The MVP goes STRAIGHT to names — no index-first phase (an index ABI
   would be a parallel mechanism thrown away; memory
   `pcrec-general-mechanisms-not-special-cases`). The rx_info var-name
   table (promoted into the MVP by TEST-F1) lets the .rxt driver pass
   name/value lines through verbatim and lets a caller validate a set.

**Applied by** lane varnames (docs-only; the four notes + the review file's
MECH-B2 disposition), same day.

**D121 addendum (Frank, 2026-09-23 ~13:3x) — the common note's open
questions ruled.** variables_common.md §7: Q1 no `flags` word on `rx_var`;
Q2 `${!name}` is spent on the caller's environment; Q3 UTF-8 validation of a
value is unconditional in the MVP (re-open only under a profile); Q4 BOTH
spellings are accepted in a pattern — `${!name}` is "definitely a variable"
everywhere, a bare `${name}` is the variable wherever the consumer gives the
spelling no other meaning (a pattern), and the capture group where it does
(a replacement, D38); Q5 the operator phases are decided AFTER the MVP's
initial development; Q6 the module is `vars`. Same day: the pattern-side
oracle's splice is wrapped `(?:…)` because a variable reference is one node
(variables_common.md §3.6).
Frank (~13:5x) also RATIFIED the replacement-side scope rule as written
(variables_common.md §1.3/§3.4): in a template a bare `${a}` is ALWAYS the
capture group, never a fallback to the variable; a template naming a group
the pattern lacks is a compile-time refusal, pointed at `${!a}` when the
variable set holds that name.
Frank (~14:1x), reading variables_pattern.md: "why a new var_match form
instead of merging bref_match?" — RULED: ONE seam entry pair per encoding.
The existing backreference entry's reference side becomes a pointer +
length (in place of the offset pair); vm_bref passes `subject + start,
end - start`, A_VAR passes the resolved value. The note's own "mechanical
substitution" sentence was the tell: two bodies that differ only in how
they index the reference side are one function. Sent to lane varmvp before
its M6; the D94 grep covers the residual's readers.

## D122 — ONE LITERAL-SEARCH KIT: every site that scans for or verifies a literal (prefilter, pre-check, offset-k skip, VM literal run, REQ_RUN) emits through ONE parameterized primitive; a dominated pre-check is ELIDED; facts a pre-pass verified are CARRIED into the matcher (Frank, 2026-09-25, seventy-ninth session)

Context: the batch-2 reading (cycle2_batch2_reading.md §4.1) traced
`router-prefix-order`'s +80.8% to tier 2b's pre-check running memchr on the
SAME byte the DFA prefilter scans right after, restarting per occurrence
(315 → 39,098 calls). Frank asked whether the `/user` prefix should be
searched as a string; the manager's answer: yes, and in the PREFILTER — a
literal prefix at a fixed offset is the candidate-start search, which
cuts DFA attempts from every `/` to every `/user` and leaves the pre-check
nothing to dismiss.

Ruled (Frank, same conversation — "we don't want a bunch of different but
otherwise the same string search algorithms depending on where they are
used"):
1. ONE KIT. A literal search/verify is one emitted primitive, parameterized
   by the run (with [WORD-FOLD]'s K/T mask per position, so exact and
   caseless are one vocabulary), its offset relative to the candidate
   start, and a FORM chosen at compile time from the frequency prior
   (memchr+verify / skip search / inline loop — the cycle-3 run-form rule).
   The sites that today carry their own scanner (DFA_PF_MEMCHR, prefix-k
   memchr-at-k, rx_ofsskip, the REQ_BYTE/REQ_RUN pre-check loop, the VM's
   per-byte literal chain) become CALLERS. Reason given: SIMD comes last
   (D119), and it must slot into one place, not N bespoke ones.
   Implement-then-replace applies (memory: general mechanisms).
2. ELIDE the pre-check wherever a later pass dominates it (the prefilter
   scans the same byte/run, or the verified run IS the candidate start).
3. CARRY VERIFIED FACTS FORWARD ("advanced juju"): a prefilter or pre-pass
   that verified a literal at a candidate knows things the matcher then
   re-checks — e.g. the DFA can enter at δ*(s0, run) instead of s0 and
   skip re-reading the run; the VM can resume after the literal; bounds
   checks covered by the verified span are dead. Direction, not yet a
   design: its facts are [PATFACTS] (D120) customers.

D122 ADDENDUM (Frank, same conversation, minutes later): **the kit is an
OUTCOME, not a mandate.** "I don't want it to be artificially chosen by
mandate — if it works in a number of places, great. I don't want it to
require the mask if the use case doesn't need it." So: (a) a site becomes
a caller only where the shared primitive fits it as well as its own form
would, on the measurement; a site whose needs genuinely differ keeps its
own form, with the reason recorded (the rule is the Teddy clause of
[OPT-A]: a rejection with its reason is a result). (b) Capabilities are
PAY-FOR-WHAT-YOU-USE: an all-exact run emits the plain exact compare
(constant-length memcmp / memchr), never a K=0xFF mask; the K/T mask form
appears only where a position is caseless or another non-singleton cube.
The same for the offset, the form choice and any later SIMD path — each is
present only where the case needs it. What (1) rules out is only the
failure it names: two implementations of the SAME search, differing by
where they are called from.

D122 ADDENDUM 2 (Frank, 2026-09-25, answering docs/design/literal_scan/compare_stack.md §7):
(1) ORDER: S3 (the WAF attribution read) runs before S2 ([OPT-VMLIT]); S1
(router/keyword elision, exact) and S3 may run side by side.
(2) THE CUBE'S HOME — Frank: "is it a lib/ type situation?" YES: the byte
cube (cube_of over an interval set → K,T) is a shared COMPILE-TIME fact like
fold.c, so its one definition lives in src/core/ (the internal shared layer;
lib/ is the public header only) with its own agreement check — never inside
whichever member (the kit or [CLS-TREE]) needs it first. D77 still decides
WHEN it lands (on its first customer); this rules WHERE. The three copies
outside src/ (studies/cls_tree_study discover.c/kit.py, docs/dev/optloop/wf)
are then checked against it or retired.
(3) THE PRIOR'S ENCODING GATE moves INTO the accessor (one derivation);
the abi bump it costs (offset-k selections move under utf8) is acceptable —
"I don't mind bumping abi if that is only concern."
(4) SIMD HELD, generally, and the design ORGANIZES AROUND it: "do what we can
algorithmically" (memchr's libc SIMD is the accepted baseline, not ours);
every form choice in the kit (L2 compare, L3 scan) is TABLE-DRIVEN — an
ordered candidate list of rows {deny flag, applies predicate, cost}, total
fallback last — so a SIMD form later drops in as ONE ROW whose predicate
includes the arch capability, and its deny flag gives it an answer-identity
axis for free. The shape already exists: emit_dfa.c's DFA_SELECT
(dfa_pfs[], dfa_scans[], dfa_reprs[], dfa_matches[]); the kit reuses or
generalises it (not a parallel selector). Reason recorded: once SIMD
arrives, testing becomes arch-specific; the rows keep that contained.
Teddy-class multi-literal is therefore NOT in scope now — a future SIMD row.

D122 ADDENDUM 3 (Frank, 2026-09-25): "SWAR is fine — I want to avoid ARCH-SPECIFIC
techniques until later." The hold's line is ARCH-SPECIFICITY, not data
parallelism: portable-C SWAR over uint64_t (no intrinsics, no ISA predicate)
is admitted now as an ordinary row; intrinsics/ISA-gated forms are the held
SIMD rows. (Consistent with [WORD-FOLD]'s 2026-09-11 charter sentence.)

## D123 — [FINDINGS]: a named analysis is a BUNDLE; composition happens INSIDE a bundle by `include`, never in a config precedence list (Frank, 2026-09-25, seventy-ninth session, answering docs/design/findings/requirements.md §3 Q1/Q2)

Context: requirements.md §0 finding 4 — the shipped schema's `config …
analysis <list>` and DD-13's `analysis freq <ident>` disagree on the unit.
Frank asked for explicit use cases (manager's five: json-shape + own
vocabulary; a privacy-stripped exemplar keeping only its byte table; an old
findings file after a new kind ships; a CLI experiment; nothing specified)
and chose predictability:
1. `analysis <name>` selects a BUNDLE — every data block of that name,
   across kinds (Q1 (a)).
2. COMPOSITION IS AUTHORED ONCE, INSIDE A BUNDLE (option B): a bundle that
   builds on another says `include <other>` and adds/overrides its own
   blocks; resolution is per KIND along that bundle's own include chain
   (own block first, then the included bundle's, then the shipped default).
   A config names ONE analysis; the CLI override replaces that one name
   (with a diagnostic when it overrides a config). No precedence list in the
   config — one composition mechanism (include), not two that both merge.
   This also answers Q2's merge rule: per-kind, first-found along the
   chain, no blending inside a value (R8/R9).
3. DEFERRED to its own later effort (Frank: "lets save it for another
   effort"): SELECTIVE include — naming WHICH kinds to take from an
   included bundle (e.g. take json's byte table but let its run table fall
   to the default instead). Not designed now; the design note records it
   as an open extension point and must not preclude it.
Consequence: the spec sentence "`analysis <list>` names data blocks"
becomes "names one analysis (a bundle)" in the design change's spec hunk.

D123 ADDENDUM (Frank, same session, answering requirements.md §3 Q3):
EMBED the shipped named analyses in libpcrec (the `uprops` derived-data
shape: third_party-style corpus sample → generator → compiled table); the
built-in store is the LAST stop of `include <name>` resolution, so a user's
own same-named bundle found first shadows it (the route before the built-in
store — `-I` include path vs dedicated lookup — stays the design note's
weighing, D83 (4)). INSPECTION is NOT a bespoke dump: it follows the TABLE
CONTRACT (docs/spec/table_contract.md) and the existing `--list-*` CLI
pattern — a NAME LIST command (one row per built-in analysis: name, kinds,
provenance summary, value digest, size) and a NAME DETAILS command (one
analysis; its values as named `#section`s per kind, plus provenance), both
conforming producers at birth. Design question left open: whether the
details output also round-trips as an includable `.rxt` (the
copy-edit-shadow workflow) or that stays a separate concern.
D123 ADDENDUM 2 (Frank, same session): the round-trip question is answered
— constructing an includable `.rxt` from the details table is a LATER HELPER
SCRIPT (it reads the table-contract output; not a compiler feature, not in
this design). Q4: STAMP ALWAYS, the default included — the source name per
consumed kind + a digest over the CONSUMED VALUES ONLY (a pattern that never
reads a kind does not move when that kind's table changes; provenance edits
move nothing, R20); one abi event shared with the prior-gate accessor move
(D122 addendum 2 (3)).
D123 ADDENDUM 3 (Frank, same session, requirements.md §3 Q5 + Q8):
Q5 = (a): the run-level estimator MEASUREMENT runs now (corpus arithmetic,
no src/) — and its DATA IS KEPT for [FINDINGS] to consume (derived tables,
the scoring, the corpus fetch manifest with url/sha256/licence; raw samples
committed only where the licence permits, per Q9's pending ruling).
Q8 = the ANALYZER (exemplar scanner): a python PROTOTYPE is acceptable; the
END scanner is C (a separate zero-dependency binary, like pcrec). It reads
STDIN (at least optionally) for streaming; ONE-PASS is the ideal (Frank
expects it may not be achievable for every analysis — the design states per
analysis whether it is one-pass, and a non-one-pass analysis says so rather
than silently buffering); each scan/analysis is SWITCHABLE (on/off per
kind); THREADED is a bonus, not a requirement. Q8's counter-sharing rule
stands: the analyzer and the shipped-analysis generators share one counting
implementation (R27b), so the C end state serves both.
D123 ADDENDUM 3a (Frank, same session): parallelism need not be threads —
"a set of different scripts or switches on the same script that are run in
parallel processes to achieve threading if that makes it easier. threading
is pita." Process-level parallelism (one process per switched-on scan, or
per input shard, merged after) satisfies the bonus; the merge step must be
order-independent so the result is deterministic.
D123 ADDENDUM 4 (Frank, same session, requirements.md §3 Q6): (b) — the
encoding key describes the DATA (what the exemplar text was, what the table
counts), not the compile; a measured byte histogram serves byte-level
decisions for any text encoding; utf8 compiles take utf8/ascii-keyed tables
and cpfreq for per-code-point decisions. GOVERNING PRINCIPLE, binding on the
design ("it shouldn't be hidden rules … the goal should be a clear, user
visible and editable"; Frank explicitly NOT specifying the mechanism, e.g.
"include or similar references"): every applicability fact is DECLARED IN
THE DATA, not hardcoded in the compiler — which encodings/decision kinds a
table serves, any derivation (cpfreq → byte view) stated as a visible,
editable reference, and the hand default's own restriction (its flat
0x80–0xFF half is not usable outside `byte`) written INTO the default bundle
where the details listing shows it and a user bundle can override it. The
compiler's only fixed rule is "use what the data declares"; the stamp
records the declaration that was applied.
D123 ADDENDUM 5 (Frank, same session, Q7): the shipped DEFAULT stays
byte-identical to today's hand table, repackaged as the `default` bundle
(`provenance source authored`, cited priors listed, its byte-only
restriction DECLARED in the bundle per addendum 4). Regenerating it from a
corpus is its OWN later row, measured against runest's data and the first
shipped analyses — never bundled into the plumbing change.
D123 ADDENDUM 6 (Frank, same session, Q9): (a) — small permissively
licensed samples committed in-tree under third_party/'s rule (PROVENANCE.md +
generate.py beside the data); synthetic only for a class with no licensable
sample, labelled `fidelity synthesized`; manifest-only (re-fetch) where the
licence forbids redistribution. PREFERENCE: "ideally there is some online
source that they can be reliably retrieved from" — prefer sources with a
STABLE, versioned retrieval point (a tagged release, a DOI/archive snapshot,
a pinned commit), recorded in the manifest with sha256, so every committed
sample is also independently re-derivable.
D123 ADDENDUM 7 (Frank, same session, Q10): the FIRST shipped named analyses
are only classes with a measured customer — web-request traffic (C6, the WAF
cells / S4(a)'s run pick) and log lines (C4); nothing else ships until a
census shows it moves an artifact's decision (R31/R35, D77). json/prose stay
measurement controls. With this, requirements.md §3 Q1–Q10 are all ruled
(Q1/Q2 D123 body; Q3 addendum; Q4 addendum 2; Q5/Q8 addenda 3/3a; Q6
addendum 4; Q7 addendum 5; Q9 addendum 6; Q10 here).

D122 ADDENDUM 4 (Frank, 2026-09-25, on the S1 run-pinned placement; "make
sure such a change is well-considered and critiqued — it's close to the
vital organs"):
1. S1 takes OPTION B: `prefix_k.c` stays a pure ANALYSIS that publishes the
   fact "run R is pinned at offset o"; the DECISION is ONE new row in
   `dfa_pfs[]` (deny `-fno-run-prefilter`), emitting the existing
   `<p>_ofsskip` with the run term. No decision table inside prefix_k.c —
   one selector decides every scan form (the S1 note's first "stage-1 table"
   shape is withdrawn: it steered form selection through a second table).
2. `dfa_pfs[]` IS THE ENGINE-NEUTRAL CANDIDATE-FINDING TABLE (compare_stack
   L3) — "same table, different hats": every row answers "the next position
   ≥ p where a match could start"; only the CONSUMER differs (the DFA
   re-enters its machine there — `reseeds`; the VM begins an attempt
   there). The VM hybrid already reuses it (emit_vm.c:10758). When
   [OPT-VMSEED] is built, the no-DFA VM's seed is added as rows / a VM
   consumer hook on THIS table (generalized, renamed if useful,
   implement-then-replace) — NEVER a VM-local search table. Engine appears
   only in a row's predicate and its emit hook. A later arch-specific scan
   is then one row serving both engines.
3. PROCESS BAR for any change to this table's shape (S1's row, the
   engine-neutral generalization, VMSEED): a design revision, then a FULL
   D6 panel (not a light one) with distinct lenses — answer soundness,
   selection/axis semantics (deny flags, test-axes, stamps, D76), the
   hybrid/VM consumer contract — before any build; the build then passes
   answer-identity over corpus × every startpos × all engines, the identity
   gates, test-axes, ASan/UBSan on moved artifacts, and a sabotage row per
   new predicate.

## D124 — ONE ARTIFACT, TWO EMISSION STRATEGIES: mechanisms are organized by the QUESTION they answer, not by engine; the engine is a row predicate and a consumer hat; the execution cores and their contracts stay distinct (Frank, 2026-09-25, seventy-ninth session)

Frank: "we treat vm and dfa as two different engines and partition thus,
but really they are two ways of emitting code into the same artifact. the
lines are already blurred. they are both choices in each other path: vm
using prefilter, dfa using edges." The tree already shows it: the VM hybrid
calls the DFA's candidate scan (emit_vm.c:10758); the DFA emits VM-shaped
scan edges and [ENG-ISL] plans VM-in-DFA islands; both share the req_admit
prologue, the span_match residual, the fold table and the frequency prior;
engine choice is per pattern and heading to per region.
THE GUIDELINE (manager's proposal, adopted — "record the approach"):
1. ORGANIZE BY QUESTION. Each mechanism is designed against the question it
   answers — where can a match start (compare_stack L3), does this span
   match (L2), what facts does the pattern have ([PATFACTS], D120), which
   check runs where (L4) — with ONE table/record per question for the
   whole artifact. The engine appears only as a ROW PREDICATE and a
   CONSUMER HOOK ("same table, different hats"; D122 addendum 4).
2. AN ENGINE-LOCAL COPY OF A SHARED DECISION IS A DEFECT (the class of a
   second fold spelling): no VM-local search table, no DFA-only copy of a
   fact the VM needs.
3. THE EXECUTION CORES STAY DISTINCT, AND THEIR CONTRACTS ARE EXPLICIT: the
   DFA steps states without backtracking, reseeds after a scan, has fixed
   per-byte cost; the VM backtracks, keeps frames, carries the step budget
   and captures. Every shared row states what it guarantees to EACH
   consumer — K64 was a shared decision correct for the DFA consumer and
   wrong for the VM's step budget. Changes to those contracts take the full
   D6 bar (D122 addendum 4 item 3).
4. CONVERGE BY IMPLEMENT-THEN-REPLACE, NEVER BIG-BANG: emit_dfa.c/emit_vm.c
   stay engine-partitioned files until rows touching them move a piece
   (S1 → dfa_pfs[] consumer hook; [OPT-VMSEED] → the table engine-neutral;
   [PATFACTS] → one analysis record).
5. A DESIGN-LENS QUESTION, beside the four standing lenses: "is this a
   question both emissions share? then one table, engine hats."
6. TESTING IS UNCHANGED: the engine axes (--engine, the deny flags) stay —
   they are how the emission choices are proven answer-identical; this
   guideline governs how code is organized, not what is tested.
APPROACH.md ("two engines") is amended AFTER [PATFACTS] step 2 so the
rewrite describes a concrete structure, not an aspiration.
D123 ADDENDUM 8 (Frank, same session, answering the [FINDINGS] D6 panel's
ruling asks — review compiled by the revision lane):
1. K65's fix shape = (a): on VM routes with no DFA in front, pre-check EVERY
   member of the necessary set (any absent member proves NOMATCH), so the
   give-up is independent of the pick and of findings.
2. D93 KEEPS ITS SINGLE EXCEPTION (`--engine`). Frank: "it was your idea
   that the file wins over cli. you've been chipping away at it" — so
   `--analysis` on the CLI is FILL-ONLY: it applies only when the target's
   config names no analysis, never overrides it; an experiment is spelled
   as a config VARIANT in the file (`config waf-prose from waf` / `analysis
   prose`, then `--target waf-prose`), so the experiment is in the
   contract. Supersedes the "CLI replaces the one name" clause of D123
   item 2. `--analysis` inside a config's own `pcrec` line is refused.
3. The FIRST RESOLUTION STOP is the compiling `.rxt` FILE ITSELF ONLY (no
   `lib` closure, no new include splice); bundles in other files are found
   via `-I DIR/<name>.rxt`, then the embedded store. A BOONIES row
   re-examines this under stated triggers ([FINDINGS-S1-REVISIT]).
4. ONE `include` per bundle now (the chain stays linear, readable at the
   line). Multiple includes only LATER, together with selective include,
   and only when every line names its kinds (`include json kinds=freq`) so
   disjointness is visible at the include lines; notes kept in a BOONIES
   row ([FINDINGS-SELINC]).
5. Analysis names are lowercase-only, matched by EXACT directory-entry name
   (no case-insensitive filesystem surprises); ONE bundle per `-I` file; a
   file that exists but lacks the bundle FALLS THROUGH to the next stop
   with a note (never a hard error).
6. The design's own §16: terminal default taken by identity — yes; `log`
   sourcing — one sourcing-lane attempt, then a labelled synthesized
   corpus; no `--analysis` path sugar — Frank: "ok as long as these are
   small or reversible" (all three are).

## D125 — THE CLOSE-OUT SEQUENCE: close tail pieces first, then finish active items (holding the next optimization cycle), then reassess and finish older/parked items against today's architecture, then stop and take stock (Frank, 2026-09-26, eightieth session)

Frank, verbatim: "I want to close currently open items before others.
Close items (finish tail pieces) mentioned. Then let's finish active items
and close those (hold next opt cycle). Then finish some of the older items
although they may need reassessment consider new items and changed
architecture. Then when all that's done, let's stop and consider where we
are."

Four phases, in order:

1. **PHASE 1 — TAILS.** Close the rows that are stale-tagged `STATE:started`
   but whose own text already shows the work is done or ruled: finish the
   small residual pieces (a sabotage re-run, a stale-text correction, a
   verified merge citation) and flip the STATE tag. This is the lane the
   close-out sequence itself was chartered through (`lane/closetails`,
   source table `/tmp/pcrec_closeplan.md`).
2. **PHASE 2 — ACTIVE ROWS.** Finish [OPT-LITSCAN] (S1 step 6 onward),
   [FINDINGS] (B1/B2/B4/B5/B6), and the in-flight [OPTLOOP] cycle, then
   close what completes. **The NEXT optimization cycle is HELD** — cycle 2
   analysis/implementation does not open until Frank lifts the hold.
3. **PHASE 3 — OLDER/PARKED ROWS.** Every older or parked row (the "not
   before REL-1" parking lot — [ENG-ISL], [DD-13], [CLS-TREE] and kin; the
   D77-tail rows named in `/tmp/pcrec_closeplan.md`) is REASSESSED against
   TODAY's architecture (D122/D124's "one artifact, two emission
   strategies", the shipped literal-search kit, [PATFACTS]) before any
   further work on it — a row chartered against an earlier tree may no
   longer be the right shape, or may already be subsumed.
4. **PHASE 4 — STOP AND TAKE STOCK.** When phases 1-3 are done, stop; no
   new phase opens without Frank's word.

**New rows may be FILED at any phase (nothing here blocks capturing a
finding) but may NOT be SCHEDULED — i.e., no new row starts work — ahead of
its phase's turn.** A row's own text may note "closes/depends on this
sequence"; that is process bookkeeping, not a schedule jump.

This ordering supersedes no existing D77/D86 lane-column discipline; it is
a SEQUENCE ruling laid on top of it for this stretch of work.

**D125 addendum 1 (Frank, 2026-09-26 ~22:xx, eighty-first session) — [PATFACTS]
step 2 moves AHEAD of [FINDINGS] B1 and [OPT-LITSCAN] S2 in phase 2.** Frank:
"Would it be cleaner to open the item for organizing pattern findings now? I
feel the more we do without it, the more it will take to organize into it."
The manager agreed and Frank ruled "I agree with your approach". The evidence:
(1) [OPT-REQRUN-ENC] (the same session) was a two-copies-of-one-decision
defect. `rb_pick` and `rn_scan_index` each held their own non-byte decline
and disagreed, which is D120's incident class. (2) B1 is "the accessor"
that the prior's utf8 gate moves into (compare_stack.md §7 Q3, "[PATFACTS]'s
shape"). Built first, it would be a parallel mechanism that [PATFACTS] then
replaces (memory `pcrec-general-mechanisms-not-special-cases`). (3) S2
consumes D122(3)'s carried verified facts, a named [PATFACTS] customer.
(4) The step-1 inventory (2026-09-25) had already been overtaken by
K65/K66, S1 steps 1-6 and [OPT-REQRUN-ENC]. So: step 2 (the design, with an
inventory delta refresh first, then a D6 panel) runs now. B1 and S2 are
built as the record's FIRST CUSTOMERS, and existing analyses migrate one at
a time under the identity gates (step 3). This is a reorder INSIDE phase 2
(a chartered prerequisite of two active rows), not new scope. The
[OPTLOOP] cycle close stays bench-paced and proceeds in parallel. The
phase-1 tails ([OPT-REQRUN-ENC], K68) finish first as already running.

## D126 — [PATFACTS] step-2 design RULED: Q1-Q11 all yes, including the `src/facts/` analysis layer (Frank, 2026-09-26, eighty-first session)

**Context.** The design is `docs/design/patfacts/design.md` revision 2
(lane pfdesign + lane pfrev, merged 2026-09-26). The D6 panel is
`docs/dev/reviews/2026-09-26-r1-patfacts-design.md` (three critics; every
FIX applied in revision 2). Frank asked mid-panel whether keeping each
analysis in its first consumer's pass file "cause[s] crazy
interdependencies when area A writes the analysis but it's used by
unrelated area B or even C". The architecture critic's verdict was ADOPT
WITH CARVE-OUTS, and revision 2 made the layer the proposed layout (Q11).

**Decision (Frank: "Yes to all").**
- Q1: three sealed epochs, E1 eager at its seal.
- Q2: lazy memoized accessors.
- Q3: fact denies are fact-level ("nothing to find" for every consumer),
  with per-flag consumer lists in the spec.
- Q4: the prior's NONE answer spelled once per question kind. This
  amends `findings/design.md` §6.1-6.3 before B1.
- Q5: the record excludes route/emission decisions (D124).
- Q6: S2a now. S2b is deferred to its bench trigger.
- Q7: file the row deriving `strategy_denials` from the axes definitions
  (`[AXES-DENY-MASK]`).
- Q8: `--emit-facts` is a DEBUG LISTING with a spec page.
- Q9: fact-valued stamps render from the facts renderers; decision
  stamps are captured.
- Q10: unasked facts are forced only after the artifact is complete,
  never refusing a successful compile.
- Q11: the `src/facts/` analysis layer, with carve-outs (a)-(e):
  - (a) `internal.h` split first (step 3.0a);
  - (b) rate readers join B1's primitives;
  - (c) decisions stay in their passes;
  - (d) the encoding descriptor is a declared input;
  - (e) one relocation per commit under the zero-movers gate.
  An include-graph + link-symbol check replaces the name grep.

**Manager ruling alongside (panel finding A10).** The dump's
non-perturbation check (§11.6-1) is HELD, not shipped. Lane pfrev measured
no pattern on which it can fail (REQ_BYTE is asked on every route probed),
and a check with no failing witness is theatre. It is built when a fact
exists whose early force could change a stamp (D77).

**Consequence.** Step 3 opens with 3.0a (the `internal.h` split), then
3.0 (the skeleton, the facts dump, the first relocations). [FINDINGS] B1
follows as the machinery's first customer; 3.0 is a hard prerequisite.

## D127 — [OPT-LITSCAN] F5 RULED BUILD: the VM's one-compare literal run starts at L >= 3; a 2-byte run stays the byte chain (Frank, 2026-09-28, eighty-third session)

**Context.** S2a (abi 41) made every exact VM literal run of length >= 2 ONE
constant-length compare (`pos + L <= n && !memcmp(...)`). The [B108] read
(pcrec-bench O-64..O-67; docs/dev/optloop/b108_reading.md) measured L=2 in
four regimes:
- success path: 0.929, the smallest gain in the L-sweep (0.253 at L=40);
- first-byte failure: null (x1.007 / x1.000);
- entry cost: `bnd-l2` +1.54 ns per call;
- per-position failing path with the VM running: `logparse-atomic-removed`
  short search +3.4% (it survived the align64 placement twin);
  `asr-lb-fixed` +30% (Mac scratch, F4).
No cell shows a 2-byte run paying.

**Decision.** F5 is BUILD, not measure-first. Its filed trigger was a
confirmation twin, which the measurements above already answer. The
single-compare form applies to runs of L >= 3; runs of L = 2 keep the
early-exit byte chain. The length floor is part of the lit-run row's
predicate (D122 addendum 2: one row, one deny, `-fno-lit-run` unchanged).
Frank's reason: "that makes the cost flatter but the benefits (budget)
cleaner". With the floor, the one-compare-per-run budget charge (limits.md
§3.1) applies only where the compare replaces a real chain.

**Consequences.** An abi event (42 -> 43) with the D76/D94 ritual. The movers
are the artifacts whose only lit-run sites are 2-byte runs; they return to
the pre-S2a byte chain. reqpos_2b.md §1.2's 62.7%-at-L=2 figure is a RELATED
population, so the mover count is measured, not assumed. Validation is the
usual mover census + identity gates + sabotage (a row planting L >= 2 back),
then a bench pass as confirmation, not as a gate. D125 phase 2: this is a
tail of an active row, so it is schedulable now.

**Also owed (not ruled here):** session 82's manager rulings, still not
recorded in this log: `-fno-lit-run` required by D122 add. 2 (4); B1's
committed pre-parsed `.inc`; syslogbase's byte mover as a manifest row; S2a
memcmp -> S4's overlapping-load emitter; K69 disposition (a). They go to a
D128 when next touched.

## D128 — SESSION-82 AND SESSION-84 MANAGER RULINGS RECORDED (admin88, 2026-09-28, closing D127's own owed list)

**Context.** D127's tail listed five session-82 rulings never logged here,
and the eighty-fourth session (2026-09-28, `dev_journal.md`) produced
several more of the same shape — decisions already acted on in a lane
report or a plan.md row, never formalized as a decision entry. This row
is bookkeeping, not new judgment: each item below is a POINTER to where
the ruling already lives, not a re-derivation.

**Session 82 rulings (D127's owed list):**
1. **`-fno-lit-run` is REQUIRED, not optional**, per D122 addendum 2 (4)'s
   "every kit form choice is a row with its own deny" — ratified when
   `[OPT-LITSCAN]` S2a shipped bit 33 (`docs/dev/plan.md`'s `[OPT-LITSCAN]`
   row, S2a delivery note).
2. **`[FINDINGS]` B1's committed pre-parsed `.inc` files are ACCEPTED**
   as a deliberate departure from design.md §8.2's "never commit a
   generated `.inc`" — ruled per the `GEN_TABLES`/`fold_tables.inc`
   precedent (`docs/dev/lanes/findb1_report.md` §4.1, "RULED (manager):
   the committed `.inc` files are ACCEPTED").
3. **syslogbase's `RX_VM_PREFILTER_LANG_WHY` byte-count mover (+385 B
   scaffolding) is a MANIFEST ROW**, not a gate-widening trigger — ruled
   at `[FINDINGS]` B1's merge (`dev_journal.md`, 2026-09-27 eighty-second
   session: "ruled a manifest row, gate not widened"). `[SIZE-CMT-CLASS]`
   was filed separately for the +385 code-byte/artifact question.
4. **S2a's memcmp form does NOT change now; S4 builds ONE overlapping-load
   emitter** and S2a's exact arm moves onto it (mask elided) in S4's own
   abi event, carrying S2a's measured 5.6-7.6% exact win — ruled on
   `docs/dev/memcmp_lowering_study.md`'s findings, recorded verbatim in
   `[OPT-LITSCAN]`'s own plan.md row ("MANAGER DISPOSITION: no P4 change
   now; S4 builds ONE overlapping-load emitter...").
5. **K69 disposition (a)**: the node-nullability disagreement on `A_CALL`
   is resolved by the LEAST fixpoint, moved into `callgraph.c` — fixed,
   `docs/dev/known_issues.md` K69, abi 41 -> 42.

**2026-09-28 (eighty-fourth session) rulings:**
6. **`[FINDINGS]` B4 HELD, option (c)**: no reader has a trigger yet — C6
   needs unbuilt S4, C3's cells are S1-dominated, C2 has only 16 synthetic
   movers. `lane/findb4` (`e054d1ce`) stays parked, its data half landing
   with S4.
7. **`[FIND-TIE]` RULED**: the run reader's DATA tie follows its NONE
   order (rightmost), the one inconsistent PICK spelling in the findings
   readers. Built same day (lane findtie): abi 43 -> 44, S329.
8. **The `[BACKLOG-TRIAGE]`-era phase-3 dispositions are ALL AGREED**
   (`docs/dev/ph3_reassessment_2026-09-28.md`): RE-CHARTER `[DD-11.5]`;
   RE-CHARTER `[CLS-TREE]` (re-baselined, `docs/dev/ucp_study.md` §G.4);
   CLOSE-AND-FILE `[DD-8]` (table-mechanism half done; `--emit-dot` +
   DFA/prefilter listing filed as a new row); RE-PARK `[TT-4M]`,
   `[OPT-3]`, `[OPT-5]`, `[ENG-ABS]`, `[ENG-ISL]`, `[DD-13]`,
   `[DD-13b.W1.3]`, each on the trigger stated in the reassessment doc.
9. **`[CC-CLANG]` STEP 3 CLOSES** against the bench's standing cc axis
   rather than being re-chartered: O-70 re-ran `[B33]`'s cc-gate-census
   (`[B24]`'s per-config cc axis) at pin `a32bc86e` and found PARITY
   still holds, byte mode only — the utf8 gate was not exercised and is
   recorded as an open note, not a blocker.

**Consequences.** No code or design changes; this closes D127's own
"also owed" list and gives the 2026-09-28 rulings a citable decision
number. The plan.md rows named in items 6-9 carry their own detailed
disposition text — this entry is the index, not the substance.

## D129 — [CLS-TREE] design note ruled; S5 dropped for the island; [UCP] next (Frank, 2026-09-28, eighty-fifth session)

**Context.** `docs/design/cls_tree_design.md` (lane clsdes88, merged 48ae27dd) put Q1-Q7 to Frank (§8). The note's headline: the ubuntubudu ns/char run refutes the sectioning DP's λ·Σops speed term (r = -0.00 on member subjects; 17/36 pairwise orderings), so the pinned λ constants select among matchers of equal speed.

**Rulings.**
1. **Q1 YES:** the five λ constants are re-proposed as ONE ruled diff after S0's calibration; the λ row stays "reservation" until then. The calibration timing arm (note §7(b), `make -C studies/cls_tree_study bench2 CC=gcc`) runs on the BENCH box via the pcrecdev2 executor, queued behind [B115].
2. **Q2 YES:** retire `-fno-cls-fold`; one kit-level deny `-fno-cls-kit` ("emit today's class forms").
3. **Q3 YES:** +2's huge-bitmap content is the same DP at a high λ with whole-set tables as candidates — no +2-only mechanism.
4. **Q4 REVISED — S5 (minimal-automaton splice) is DROPPED.** Frank: "why use a DFA to do a lookup? what about binary search?" The splice shrinks no artifact (the emitted DFAs are already the class's minimal automata, 299/453 states) and buys compile time only. The ISLAND (the DFA leaves for one character: decode, kit test — binary search / page table / bitmap as the dial picks — resume or die; note §3.4) shrinks the DFA route AND removes K67's class share (the class is never expanded into byte structure). The island is built by [UCP] (Q6). Residual question, measured not assumed: whether the all-byte DFA route stays faster per char for small/medium classes at speed-leaning --tune — a dial choice, not a second mechanism.
5. **Q5 REVISED — [OPT-CLSPACK] is NOT closed.** Its size question is answered by the kit's byte tier (zero `.rodata`, 41/41 corpus classes), but its STEP 0 measured the shared atom table 24% faster than the bit array at N=16, and the kit's inline tests were never timed against it. Frank: "time it" — added to the byte-tier timing arm (note §7 b2). Frank's shared utf class table ([XART-TABLES], [UCD-RECORD]) becomes a first-class INPUT to the [UCP] design (a shared table is one more kit/predicate form, as an option).
6. **Q6 YES:** the island is out of [CLS-TREE]'s staging; its interface is fixed by note §3.4.
7. **Q7 — [UCP] IS NEXT** (Frank: "let's do UCP next while we're in the neighborhood"): staging S0 → S1 → S3 → S4, then S2. S4 makes `\p{Xwd}`-sized classes buildable on the VM (UCP's prerequisite).

**Consequences.** [CLS-TREE] S0 (calibration plumbing + Mac-side measurements a1-a5) is chartered now; the [UCP] design lane opens alongside it (both Mac-side; no Linux heavy runs while [B115] holds the box). Note §6/§8 carry the pre-ruling text; this entry supersedes them on Q4/Q5.

## D130 — [UCP] design note ruled: Q1-Q9 all YES (Frank, 2026-09-28, eighty-fifth session)

`docs/design/ucp_design.md` (lane ucpdes, merged 36cc0485; critic-run no-spiderweb fixes 26d17351). Frank: "I agree to all 9."
1. UCP is OPT-IN (`--ucp`, `(*UCP)`), not the default under `-e utf8`. A diagnostic for utf8 `\w`/`\b`/`\d` with no UCP decision is filed, not designed.
2. O-71: `-e utf8` ENABLES `unicode-props` and `ucp`. `(*UTF)` is accepted under utf8 and refused by name under `-e byte`.
3. At U1, the WIDE UCP sets and UCP `\b` under utf8 are REFUSED by name until a kit-sized route exists (S4 for the VM, U3 for the DFA). The small tier and the whole byte tier ship at U1.
4. The byte tier (UCP without UTF, Latin-1 fold) ships in U1.
5. `(?aD)/(?aS)/(?aW)/(?aP)/(?aT)/(?a)` become real in U1, as one `DEF_UCP` tag per family.
6. U2 (`A_CTX` + the one-character-lookaround recognizer, with §2.4's per-machine context-set TABLE) ships under [UCP], before the island.
7. U3's trigger is the b-island hand-twin measurement on ubuntubudu. θ is proposed only after it, as a ruled diff.
8. [UCD-RECORD] and [XART-TABLES] stay unscheduled; the island's predicate interface admits the record as a producer.
9. The oracle store's `OracleId.config` gains `UCP` at U1.
Staging: U0 → U1 now (one lane); U2 after; U3 needs [CLS-TREE] S1+S3 plus the b-island trigger; U4 needs S4.

**D130 addendum 1 (2026-11-11, lane ucpu3fix RULES-8, U3 complete via lane ucax3).** U3 lifts U1's wide-set refusal under `-e utf8` by PARITY: a wide UCP set compiles as the class its `\p{..}` spelling is, on the all-byte route. Example: `(*UCP)\w+` is byte-identical to `\p{Xwd}+` (613 KB).

This is not the kit-sized DFA route item 3 conditioned the lift on: such patterns move from "refused by name" to "shipped large, degraded or refused by size", like any large `\p{..}` class. `PCREC_UCP_NARROW_MAX_INTERVALS` is retired with the route table (review r4 ucpu3 RULES-9). The kit-sized route stays OWED under [CLS-TREE] / the kit producer.

## D131 — [CLS-TREE] S0 calibration ruled; [OPT-CLSPACK] promoted; [FINDINGS] B115 dispositions (Frank, 2026-09-29, eighty-fifth session)

Frank: "I agree with you on all" (on the manager's ten-item status list). Sources: docs/dev/lanes/clsfit_report.md, cls_tree_design.md §1.7 + addendum (O-76/O-77), bench O-74 (ledger 2026-09-29-b115-findings-tiers-f7f5a143).
1. **The --tune class-form table is RULED as proposed by clsfit.** It is one kit constant K (λ=4) plus a first-match table giving three programs:
   - −2 = −1: the smaller of K and page3w.
   - 0 = +1: page3w if K has ≥16 sections and page3w ≤ 1.26·K, else K.
   - +2: the smaller of page2w and bitmap1 wherever 0 chose page3w, else as 0.
   z_mid (1.26) and the 16-section gate are placements Frank may move. Apply clsfit's verbatim diff to opt_dial_design.md §4 and tuning.md's λ row.
2. **The sectioning DP drops its speed term** and stays only as K's size optimizer. The refitted per-probe model (timefit_s0.py) becomes the rubric's instrument. Frank's option-2 trigger (D129 addendum on the table model) is met.
3. **+1 does NOT take page2w** on \p{L}/Xan.
4. **D129 Q5's premise is amended:** the kit's byte tier wins on .rodata only. Under a fair dispatch it is the SLOWEST byte form at every N (+13/+16/+19% vs the bitmap, O-77).
5. **S2 is re-scoped:** the kit's byte forms are SIZE-leaning --tune positions only. The default byte-class form stays a table.
6. **[OPT-CLSPACK] is PROMOTED to build:** the shared atom table is the default byte-class table from N ≈ 11 live class sites up (≤ 64 atoms), because it ties the bitmap on time (O-77) and is smaller there. Per-site bitmaps stay below that N.
7. **[FINDINGS] DECLARED:** a bundle is recommended only after a DOMAIN-MATCH check, because weblog made iso-ts ×1.47/×1.84 slower (O-74). The check's design is filed, not built. PROFILED is the honest positive result (never slower; stack-frame ×0.72).
8. **[SEL-COST] is pulled forward** into the next opt cycle's queue, on O-74's email whole-subject finding (forced VM ×0.648 floor / ×0.856 orig vs auto). It is the first measured selection loss outside the syntax subbench.
9. **The B115 executive summary is written** (standing rule), even though the run is scratch tier.
10. **Next work:** [UCP] U2 is chartered. [CLS-TREE] S1 runs alongside it (disjoint: the kit in src/, no emitter calls it).

**D131 ADDENDUM 1 (manager, 2026-09-29, lane clss1).** The kit DP's size model runs about 13% LOW for K: it omits a per-matcher dispatch/prologue text of ~530-690 B (K53 twelve, λ=4). With the model's own bytes, the 0/+1 row would pick page3w on 2/12 instead of the 12/12 clsfit measured. RULED:
- K's byte ESTIMATE, as read by the SELECTION table, gains a fitted dispatch/prologue term: its own data cell with provenance (sweep_k53 λ=4, measured − model).
- z_mid stays 1.26, because Frank placed it against measured bytes.
- The DP's own sectioning model is unchanged. Recalibrating the DP text model is filed as a known bias (a follow-up row).

## D132 — K75 ruled M1; an opt-in START ALIGNMENT, shared with [UTF-VALID] (Frank, 2026-09-30, eighty-seventh session)

**Context.** K75: under `-e utf8`, a non-empty match that ends before a stray continuation byte makes the spec find-all loop (match_api.md §3.1) resume ON that byte. K50 refuses a caller's startpos on a continuation byte, so the loop stops and loses every later match. Measurement: docs/dev/k75_measurement.md. PCRE2 decides by the BYTE (it draws no line between a byte inside a valid character, a stray and a truncated sequence's tail). Frank asked whether M1 means "sometimes error, sometimes silent skip". Answer given: the error is for a position the CALLER hands in (K50, PCRE2's BADUTFOFFSET); positions pcrec's loop computes are always boundaries; a continuation byte is never a match start, so stepping over one loses no match (K74's empty-match family excepted, which M1 does not change).

**RULED.**
1. **K75 = M1, protocol only.** After a non-empty match the §3.1 loop resumes at `<prefix>_next_pos(s, n, end - 1)`. No emitted change, no abi event. The spec says outright: a startpos the caller passes in must be a character boundary; positions pcrec computes always are. D80 applies (spec hunk in the same change; `rxt_format.md` `mc`; the find-all expectations; the bench's find-all formula gets the same alignment through an I-note).
2. **A new OPT-IN START ALIGNMENT (Frank's words: "skip to the first valid character at the very start (not start of each match) ... that way the user can split a text arbitrarily on bytes and the tool will align itself before it begins").** When the option is on, a caller's startpos on a continuation byte is advanced to the first character start ONCE, at entry, instead of being refused. It is not per match: the loop already produces boundaries (item 1). [UTF-VALID]'s check, when both options are on, STARTS AT THE ALIGNED POSITION.
3. The option's spelling, its place (a third value of the `startpos-guard` axis beside refuse/off, or its own axis), exactly what "first valid character" skips (continuation bytes only, PCRE2's raw skip, or also invalid leads), and how it sets [UTF-VALID]'s lookbehind step-back range are settled in the [UTF-VALID] design note as a new section, and ruled with it. It builds in the same abi event as [UTF-VALID] if both are ruled for building.

## D133 — [UTF-VALID] ruled: everything as recommended; start alignment is for a MISALIGNED POINTER (Frank, 2026-09-30, eighty-seventh session)

**RULED.** docs/design/utf_valid_design.md §8 Q1-Q11 all as recommended: PCRE2's checked range `[startpos − LB, n)` with the raw continuation-skip step-back; build `whole` now and record `extent` unbuilt behind the §2.4 trigger; the compile-time contract axis `-futf-check` (default off; `=extent` reserved); `<prefix>_valid_upto(s, n, startpos)` in EVERY artifact; one code `PCREC_ERR_UTF` (-9); find-all under `whole` = validate once, loop on the default artifact; one shared validator (precheck, offset entry, `[VAR]`'s `var_valid`); the ASCII fast path; inert under `byte`; K50 guard first, then the check; -9 propagates at a composed call site. One abi event.

**D132 item 3, the start alignment, ruled** with it: spelled `-fstartpos-guard=align` (a third value of the existing axis beside refuse/off); it skips continuation bytes only, forward, once at entry.
**Framing (Frank, correcting the manager's):** the option's purpose is NOT to tolerate invalid UTF-8; it is to cope with a MISALIGNED POINTER into valid text (a caller that split a buffer on arbitrary bytes). So there is NO validation carve-out: the character the pointer landed inside lies BEHIND it, and validation — including Q1's `[aligned − LB, n)` step-back — runs behind the pointer exactly as for any startpos. Bytes behind the pointer are the caller's real text and are checked as such; a buffer that itself begins mid-character is ill-formed data, and the validator reports it.

## D134 — [UCP] U3 chartered as a CAPABILITY route, queued behind [UTF-VALID] (Frank, 2026-09-30, eighty-seventh session)

**Context.** The U3 island hand-twin (docs/design/ucp_measurements/u3_island_twin.md) was measured NOT a speed win where an all-byte DFA exists (slower in 14/16 cells, 1.2-1.65x on latin1/mixed). Where NO all-byte form exists (non-byte-expressible context, UCP `\b`), today's route is the VM hybrid. There the island DFA is 4-5x faster on ASCII/latin1 and 1.35-2.8x slower on mixed/CJK, where the hybrid's prefilter skips text. Its answers are libpcre2-identical.

**RULED (Frank's summary: "the island is slower than dfa but sometimes adds capability dfa doesn't have allowing us to avoid vm").** Option (a):
1. U3 is built ONLY for patterns with no all-byte DFA form. Where an all-byte form exists, it stays the choice; the island never competes with it.
2. The island is chosen over the VM hybrid by a ROW in the engine-selection first-match table (memory pcrec-decisions-as-first-match-tables). The row's predicate is MEASURED first: the lane locates the island-vs-hybrid break-even (text class, prefilter strength) before the row lands, so the island is selected only where it beats the VM.
3. Sequencing: after [UTF-VALID] lands (both touch the utf8 entry scaffolding).

**D134 addendum 1 (2026-11-11, lane ucpu3fix RULES-2, U3 complete via lane ucax3).** Item 2's MEASURED island-vs-hybrid row is met only vacuously at U3: no hybrid exists for UCP `\b` under utf8 until U4 lets the VM read the set, so the char-step DFA is a capability row (`ENGM_DFA` mask), not a priced one.

The measured row is owed. Trigger: U4 or the D134 timing measurement, whichever comes first; it is due before the `island` row's mask changes. Evidence to start from: `u3_island_twin.md` has the island 1.35-2.8x slower than the hybrid on mixed and CJK subjects; the method card (arm `cs`) is UNMEASURED. U4 is PARKED as a new start under D194 (Frank's go starts it).

## D135 — the drop-the-prefilter size-ladder rung, and a FAST-OR-FAIL switch over every degrading rung (Frank, 2026-09-30, eighty-seventh session)

**Context.** After [CLS-TREE] S4, `(\p{Xwd})` under `-e utf8` is refused at default settings on total emitted bytes (1,026,701 > 1,000,000). Almost all of that is the VM hybrid's byte-DFA prefilter (docs/dev/lanes/s4build_report.md §3). The size-cap attempt ladder in `compile_driver` already has rungs that trade run speed for size: [OPT-4]/[SEL-1] prefilter collapse (denied by `-fno-prefilter-collapse`), [K53-SELRETRY]'s optional-contributor drop, and [K59-PREMUL]'s premultiplied-table drop.

**RULED.**
1. **A new, general rung: drop the VM hybrid's prefilter** when the artifact is over the size cap. It is not an Xwd special case. It goes LAST among the rungs, because it is a pure speed loss, after the rungs that cost less at run time. The lane measures every rung's run-time cost to confirm that order, and the stamp names the rung, following the existing `*_WHY "size cap retry, ..."` pattern.
2. **FAST-OR-FAIL (Frank: "i want to be able to turn off the dropping rung attempts. sometimes you want it fast-or-fail").** One caller switch denies EVERY rung that makes the artifact slower to make it fit, the existing ones and this one alike. With the switch set, an over-cap pattern is refused rather than shipped degraded. The existing per-rung denies stay. The switch is the general mechanism over them, one predicate on the ladder's rows (memory pcrec-decisions-as-first-match-tables), not a list of special cases. Rungs that cost no run-time speed are not "degrading" and stay allowed; the lane classifies each rung with measurements, and the spec lists the classification. Spelling and spec: the lane proposes and the manager rules (D80: the spec hunk lands in the same change).

## D136 — two opt-in checks wired into counted runs (Frank, 2026-09-30, eighty-seventh session)

**Context.** docs/dev/lanes/silentred_report.md: `test-encoding-checks` and `test-recursion-identity` were both red on main, and nobody noticed, because neither is in `make test` (only mech arms and hand runs reach them). This is the second time an opt-in gate has gone silently stale (the D118 -> [VAR] revival had PAIRS=0 for two days).

**RULED (as recommended).**
1. `test-encoding-checks` joins `TEST_SECTIONS`, so it runs in `make test` and in CI (+~10 min, bounded by `ENC_MAX_BLOCKS=250`).
2. `test-recursion-identity` joins the merge battery (`scripts/battery.sh`), not `make test` (it builds two reference compilers, ~35 min).

**Addendum 2026-10-29 ([RECID-A], manager ruling; lane recida): comparison (A) is RE-BASED, not given a ninth exception.** (A) no longer compares against the never-moving pre-module pin `ac4917d`; it compares the program region of every call-free pattern against `ABASEPIN` (`RECURSION_IDENTITY_ABASE`), a ruled post-module main commit that already carries every change the eight canonicalizing exceptions absorbed, and its exception machinery is deleted. A landing that moves a call-free region on purpose re-pins `ABASEPIN` in the same change, as (B)'s `FILEPIN` moves at an abi bump. `ac4917d` stays as `REFCOMMIT` for the per-axis positive control and the elision control only. Why: the pin had cost two triage lanes and went red a third time; a ninth exception (K128's label renumbering and the counter rung's split guard/counter slot) was the same trap again. Account: docs/testing.md "[RECID-A]", docs/dev/lanes/recida_report.md.

## D137 — parked rows: satisfy their measurement and bench needs; every optimization row lives under [OPTLOOP] (Frank, 2026-09-30, eighty-seventh session)

**Context.** Eight rows sat STATE:started but parked (OPT-3, OPT-5, TT-4M, ENG-ISL, DD-13, DD-13b.W1.3, the OPTLOOP parent, ENG-ABS). Each had shipped a piece and was waiting on a measurement, a bench cell, a sequencing word or a hold.

**RULED (Frank: "lets get the measurement and bench needs satisfied for these. the opt lanes that are not under the umbrella of the optloop (if any) need to be put there for when we start that up- measured decisions").**
1. The measurements and bench cells these rows wait on are COMMISSIONED now, not left as triggers nobody pulls: pcrec-side measurements as lanes (heavy runs on ubuntubudu), bench-side needs as I-notes to pcrecdev2 through the inbox (D78).
2. Every optimization row outside [OPTLOOP] (including parked OPT-* rows, ENG-ABS's first mechanism, and not-started opt rows) moves under the [OPTLOOP] umbrella as a CANDIDATE for its next cycle, carrying its measured evidence and its measurement need. D125's hold on the next cycle is unchanged. When the cycle opens, its selection is by measurement (D119).
3. Non-optimization parked rows (DD-13/DD-13b, TT-4M harness timing) keep their own homes, but their measurement needs are commissioned too.

## D138 — [CLS-TREE] S2 rulings Q1-Q4 (Frank, 2026-09-30, eighty-seventh session)

Context: lane clss2 (docs/dev/lanes/clss2_report.md on lane/clss2). D129 (the fold becomes a kit member, `-fno-cls-fold` retires) and D131 item 5 (the kit's byte forms are for size-leaning positions only; the default byte-class form stays a table) disagreed about the default fold once S2 landed.

1. **Q1, the default form for caseless-letter VM class sites = (C), MEASURE FIRST.** The default positions (0/+1/+2) keep the fold, byte-identical; the kit's CUBES serve all 8 one-cube classes at -2/-1. The default fold is ONE ROWS row, so a later flip is one row. Lane formchar2 measures it (instruction counts: fold 4, atom 3 on x86 / 4-6 on arm64; size: fold -5.6..-6% .text on ci-256; population: 19 default-route patterns, none hot). Frank rules the default on its timing. The manager's first framing ("the size loss is large, 20%") was corrected to the measured ~6% .text.
2. **Q2 = the 'byte-range' ROWS row first, at every position**: one-interval classes stay inline, `vm_cls_shape` retires into ROWS + TAB_ROWS, and 'byte-table' at 0..+2 means today's TAB_ROWS choice. Accepted AS BUILT, including the 10 default movers (utf8 wide classes that are one interval <= U+00FF: a B1 table became one compare).
3. **Q3 = (a)**: `-fno-cls-fold`, bit 24 and `RX_VM_CLS_FOLDS` are KEPT until Q1's measurement rules. If the default flips to table, they retire in that change (the bit left unassigned with a "retired" comment, no alias). If the fold stays, the flag stays permanently as that row's deny.
4. **Q4 = accepted as built**: a scan-edge axis-I `kit` body ahead of 'bitmap', at -2/-1 only, for non-range classes; `-fno-cls-kit` denies it; its own commit and abi event; default DFA artifacts unchanged.

**Addendum 2026-09-30 (Frank, eighty-seventh session): Q1 RULED, the fold STAYS the default.** Evidence: docs/dev/lanes/formchar2_report.md §4a/§5 (merged 59748d54). On x86 the fold/table ratio is 0.984/0.975/0.977 (search/find-all/match) over 10 witnesses, with a noise floor of at most 0.32%. The bench's ci256 penalty did not reproduce (0.988/0.969/1.002). The whole object is 2-14% smaller on 9 of 10 witnesses. The only real penalty is waf744 (+1.2% throughput, +28% match on a 21-byte subject), a forced-VM-only shape with a default-route population of 0. Per Q3, `-fno-cls-fold`, bit 24 and `RX_VM_CLS_FOLDS` are now PERMANENT as that ROWS row's deny. The waf744 x86 regime is filed as [CLS-FOLD-WAF744] (boonies, unscheduled). Building an atom-table selection for large-N repeated-constant shapes needs a measured default-route pattern with about 100 or more sites of one constant (D77); none exists.

## D139 — [CLS-TREE] S2 review fixes: the kit only where smaller; the scan edge consumes the general class table's form directly (Frank, 2026-09-30, eighty-seventh session)

Context: review r3 (docs/dev/reviews/2026-09-30-r3-cls-tree-s2.md). No answer mover. But (E-M3) the byte-kit row was taken unconditionally at -2/-1 and measured BIGGER than the table on 4 of 5 witnesses (+108..+352 B), and (E-M2) the scan edge's own body table (dfa_scans[]: its own `range` predicate, the kit via ROWS, else a 256-byte bitmap) sent ROWS' byte-fold pairs to the largest form at -2.

**RULED.**
1. **The byte-kit row gets the smaller-than predicate** the wide rows already carry (P3_SMALLER's shape). The kit is chosen at -2/-1 only where it is smaller than the table choice. The dead `> 255u` bound in the byte kit goes. The -2/-1 census reports BYTES. This narrows D131 item 5's premise: the kit's byte forms are the size form only where measured smaller.
2. **The scan edge has NO class decision and NO mapping of its own** (Frank: "does it need a mapping? why can't it use the same structure the table recommends?"). It asks the general class table (ROWS) for the class's form at the artifact's position, and emits that form through the SAME emitter the VM uses: range compare, fold compare, kit matcher, table read. `dfa_scans[]`'s class bodies and `pcrec_scan_range` as a selector retire. What stays scan-edge-specific is only the loop around the test.
   - The TABLE REPRESENTATION (256-byte byte table vs 32-byte bitmap vs shared atom) is a row of the general table's table-choice sub-table (TAB_ROWS), not a scan-edge special case. The current per-context choice is kept as that row's predicate unless measured otherwise.
   - Default positions: D138 Q1 still holds (the default fold is the one ROWS row a later measurement flips). Where the VM's and the scan edge's spellings of the same form differ in text, ONE spelling serves both (the tighter), and any default artifact whose text moves is measured and reported (it is an abi event; its answers must be identical).
3. `-fno-cls-fold` / `-fno-cls-kit` deny their ROWS rows wherever the table is read, on the VM and the DFA alike. The spec says so, and the stale "VM-route only" text is fixed.

## D140 — [PF-KNOW] chartered: a speculative research lane on what a successful prefilter PROVES to the VM, and DFA/VM class-table sharing (Frank, 2026-09-30, eighty-seventh session)

**Charter (Frank's words):** "when we use prefilter on a vm, is there elements of the vm that can presume certain conditions apply such that they can skip certain tests in such a way as to make the operation faster? For instance, if the pre filter is successful, one can presume a fixed prefix matches and skip ahead to the next piece. But if we trace the pre filter with the vm, there might be other pieces that we can prove as well such as class membership, even special case dfa-approved look-arounds. Another element- if the dfa uses class tables, is there overlap to allow the same table for vm? My strong guess is no but I'd like that validated."

**Shape.** RESEARCH ONLY: a design/measurement note, no src/ change, no scheduling of a build. The model is fable at high effort (Frank's choice). It is filed as an [OPTLOOP] candidate (D137), and its output feeds the next cycle's measured selection (D119). Its conclusions must be measured: the dynamic frequency of each skippable test on the corpus/bench-derived patterns, and an upper-bound speedup from a hand twin where cheap. Refutations are an acceptable result, including of the manager's and Frank's own guesses.

## D141 — [EST-REGISTRY] chartered, UNSCHEDULED: one table for every estimation weight, bias, threshold and fitted constant (Frank, 2026-09-30, eighty-seventh session)

**Context.** Frank: "can we save our weights, bias, etc for estimations in a single table? i am concerned there are a bunch of magic numbers scattered around for this". Today clskit.c's `PLACE` struct (src/gen/clskit.c:76-118) is one home with provenance comments, for the class kit only. Limits already have the general shape: limits.h plus the D107 detector (tests/registry/limits_check.sh). Every other estimator (engine-selection costs, reseed thresholds, prefilter and size estimates such as the size-cap diagnostic's source-to-.o ratio, DFA/VM cost terms) keeps its numbers inline or local.

**CHARTERED, UNSCHEDULED (Frank: "charter it, but unscheduled").** When scheduled:
1. A census of every estimation/selection constant: where it lives, and whether its provenance is written anywhere.
2. One registry, `estimates.def` (the X-macro shape of facts.def/axes.def). Each row: name, value, units, kind (RULED by Frank / FITTED by measurement), provenance for fitted values (data set, box, date, residuals), and the citing decision. `PLACE` folds into it.
3. A D107-style detector that flags numeric literals in estimator/selection code not drawn from the registry.
4. Visible through `--list` ([LIST-TABLES]).
No artifact changes: a refactor plus a check, with identity proven by the sweep. Until it is scheduled, new estimation constants go into `PLACE` or carry their provenance inline.

## D142 — [PF-KNOW] closed; the RX_VM_PREFILTER_LANG "exact" wording; the PCRE2_UTF lookbehind clipping is a stated divergence (Frank, 2026-09-30, eighty-seventh session)

1. **[PF-KNOW] is CLOSED as research-complete** (docs/design/pf_know.md). Its findings live under [OPTLOOP]: the prefix/whole-program skip is a member of the one-pass row with a D77 trigger (a match-dense bench cell where a hybrid's VM share is ≥10% of time on Linux); the Q2 evidence is added to [OPT-D]. No lane opens from it.
2. **`RX_VM_PREFILTER_LANG "exact"` gets NO new stamp line (no abi event).** The spec sentence says the stamp reports the count-collapse axis only, and that whether the prefilter proves the window END (mrl_win) is read from the reseed stamp's `exact` row. pf_know.md §2.2/§8.4 measured "exact" on 76 lookbehind / 47 lookahead / 132 atomic / 53 `\K` hybrids whose end is unproven.
3. **PCRE2_UTF's backward-read clipping is a STATED DIVERGENCE.** Under PCRE2_UTF, libpcre2 treats startpos − LB as the subject start for lookbehind/`\b` reads, even on valid text (`(?<=\ba)b` on "xab" from 2 → (2,3) under PCRE2_UTF, but no match from 0 or without UTF). pcrec reads the real bytes. That is 4 cells per config, pinned exactly (docs/dev/lanes/uvbuild_report.md §5). The spec states it beside the [UTF-VALID] contract (D26 tiering: what a pattern matches is exact, and a deliberate, stated divergence is the only allowed exception).

## D143 — K79/K80: the prefix is RENDERED onto finished text; the shared block's guard carries the abi (lane k7980, 2026-09-30, abi 53 -> 54)

1. **The emitters never see the caller's `-p` prefix.** `compile_driver` gives them a fixed two-byte placeholder (`\x01q`; upper `\x01Q` by plain `toupper`) and `pcrec_sb_render_prefix` writes the real spelling onto the finished `.c`/`.h`/listing after every decision. So every length pcrec decides on (the VM entry-shape knee, the size term, both emitted-size caps) is measured at a canonical two-byte prefix. **Why this and not a correction at each decision:** several hundred sites put the prefix into text through `%s`, fragments and derived names, so counting it back out at each decision is a second spelling of the emission that a new site silently escapes (memory: general mechanisms). A double compile at `-p rx` was the other general form, and it doubles every non-`rx` compile. **Why two bytes:** a `-p rx` artifact is then byte-identical to before. **The surprising consequence:** the caps bound the CANONICAL length, so an artifact at a long prefix can exceed a cap's number in real bytes (under a third at the 60-byte maximum). A name should not decide whether a pattern compiles, and the caps are failsafes against pathological emission, which a prefix cannot cause. **The seam it creates:** prefix-derived text must not pass through an escaper or a case transform other than `pcrec_sb_upper`. The header guard and `rx_info.name`'s default were the two sites that did. A raw stray `\x01` at render is an internal error.
2. **K80: one guard whose VALUE is the abi, with an `#error` on any other value** (`#if defined(PCREC_RX_ABI_H) && (PCREC_RX_ABI_H + 0) != 54`), not an abi-keyed guard NAME. Keyed names let both blocks through, and the failure, if any, is a `struct` redefinition that does not name the cause. `+ 0` refuses a pre-54 artifact included first. A pre-54 artifact included after a 54 one is unreachable by any emission and stays silent.
3. **Not done, same class:** `header_name` and a set `rx_info.name` are caller-chosen text that still enters the measured length once each. A tag byte per name extends the mechanism when a measured case appears (D77).

## D144 — The optimization loop's two-tier acceptance: alpha per optimization, a batch gate per round (Frank, 2026-10-03, eighty-ninth session)

Purpose: development velocity against a long test tail. Lifts D125's hold on opening the next [OPTLOOP] cycle; D119's selection rules (cause-grouped, measured gap, algorithmic, scalar before SIMD) stand.

1. **Alpha acceptance (per optimization, own commit):** `make test` green, plus TARGETED timing on the optimization's own witness cells. The timing comes from pcrec-side scratch measurement on the Linux box, pinned to one core with `taskset`, with a stated noise floor, so day work never waits on a bench window. An alpha-accepted optimization merges and its row CLOSES.
2. **Batch gate (per round of several optimizations):** the long tail runs once against one pinned commit — the full Linux `make test`, `test-axes`, the mech matrix, `san`, and a WIDE bench reading (the bench's night window). Green with good bench numbers is FINAL approval.
3. **Regressions found at the batch gate become NEW ISSUE ROWS**, not reverts — unless it is a disaster. A DISASTER is any WRONG ANSWER (correctness never waits for a batch), or a size/compile-time blowup past the existing tripwires; a disaster means denying the optimization by default or reverting it at once.
4. **Every optimization carries its own deny flag (`-fno-X`)**, as the deny/force bit convention already requires: batch-gate triage flips flags instead of bisecting, and the flag is the interim kill switch while a regression row is open.
5. **Push at batch boundaries**, not per commit (a push cancels the running CI job; the batch gate pins one commit). Abi bumps and re-pins still travel with each optimization's own commit (D76/D94).
6. **Round 1:** [OPT-HYB-RESEED-XCALL], [OPT-LITSCAN] S4 with [WORD-FOLD], [SEL-COST] step 1 with [SEL-SIZE] as its first instance. **Before round 2, the manager and Frank read the CURRENT bench numbers for outlier opportunities** — the existing candidate list is not to be prioritized merely because its rows exist (Frank: "I don't want to overly prioritize the current list just because they exist").

**D144 addendum 1 (Frank, 2026-10-03): nanosecond-scale timings are not percentages.** A per-call figure of a few nanoseconds (e.g. "5.7 -> 9.5 ns") is inside the instrument's own resolution — timer granularity, frequency scaling and code alignment move it by that much unaided — so a percentage of it is meaningless and is never reported or used as a verdict. Alpha timing therefore: (1) measures in calibrated loops long enough to read in milliseconds (the bench's Contract 3 shape, each timed loop >= ~50 ms, many calls per loop), on the Linux box, `taskset`-pinned, quiet box, never the loaded Mac; (2) reports small per-call costs as an ABSOLUTE delta next to the noise floor measured the same way (base vs deny, which are the same program, read as the floor), never as a ratio; (3) treats any delta inside that floor as NULL — neither a win nor a regression — and files nothing for it. A short-call cost becomes an issue row only if it clears the floor on the pinned Linux loop measurement. Mac scratch numbers are directional only and never a verdict either way.

**D144 addendum 4 (Frank, 2026-10-08, ninety-ninth session): SIMD verdicts come from pcrec-bench, run on the hardware each form targets; the pcrec manager COORDINATES the resources.**
- **Why.** Not all hardware is equal. To show that a SIMD form is worth it, there must be a performance test, and pcrec-bench already is one. Rather than build a second performance format, use the bench, which Frank wants to use for this eventually anyway.
- **Rule.** Short informal benches (hand twins, alpha scripts, Mac scratch) may run anywhere and are DIRECTIONAL only. An OFFICIAL verdict on a SIMD form (its acceptance under D147 addendum 11) needs a pcrec-bench run on hardware that exercises that form. The bench therefore runs on several boxes, not only its home box, as different SIMD parts are tested:
  - ubuntubudu (budu-ryzen1600, Zen 1: SSE fine, AVX2 split into 2×128 uops, no AVX-512, slow PDEP/PEXT);
  - this Linux dev box (192.168.1.17, Ryzen 7 7700X, Zen 4: native AVX2 and full AVX-512);
  - the Mac (arm64/NEON; D147 addendum 8's aarch64 rule still governs what a Mac reading may accept).
- **Coordination.** This box is pcrec's primary dev area, so the pcrec MANAGER coordinates every bench run on it with all interested parties: the kit (pcrecdev3), the bench (pcrecdev2) and pcrec's own lanes. It is one heavy run at a time, scheduled through main's slot channel. The kit never writes to pcrec-bench. A SIMD batch's acceptance comes to main as a bench request, and main carries it to the bench inbox (D78) and schedules the box.
- **Consequence for the kit's priority.** Zen 1 makes SSE (16 B) the form with the widest reach, so it goes first. AVX2 and AVX-512 are NOT filed for lack of hardware, because this box runs both natively. Their order is the R-9 design pass's to argue.
- **The algorithmic loop is unchanged.** D144's alpha/batch-gate tiers still govern non-SIMD [OPTLOOP] rows.
**D144 addendum 2 (Frank, 2026-10-03): the GAP REPORT — [OPT-GAPREPORT].** A repeatable report answering "where are we really behind, apples to apples, on current data", run at selected [OPTLOOP] round boundaries (after a wide bench reading; not every round) as the input to the next round's selection, so the candidate list is never prioritized merely because rows exist. Manager's criteria (the report's contract):
1. **Input is the bench's own published matrices and reports, at their latest measured pin** — never re-derived from its raw ledgers (memory: ask the bench dev, never reverse-engineer). Bench-only questions are listed for relay.
2. **Apples to apples:** same subject, same regime, same compile flags (`-O2`), MEASURED records only (not inconclusive-spread). Comparators are grouped by semantics: pcre2-jit is the PRIMARY peer (same semantics; "fastest complete pcre"); rust/re2/vectorscan/oniguruma are REFERENCE CEILINGS, flagged where their semantics differ (leftmost-longest or DFA-only modes, no backtracking features, capture support), never silently pooled with the peer.
3. **The gap metric** is pcrec's best DEFAULT (auto) configuration against the comparator, as a ratio only where both sides are well above the timer floor; per-call nanosecond cells are reported as absolute deltas against the measured floor (addendum 1). Forced-engine arms explain a gap; they do not define one.
4. **Priority = gap size × breadth × realism**, grouped BY CAUSE (the D81 stamps: engine, prefilter, rungs, view/edge forms), D119-filtered (algorithmic, engine-constrained, scalar before SIMD). Realism ranks real-text sub-benches above synthetic ones; breadth counts cells sharing one cause.
5. **Each cause group** names its existing plan row (or "NEW — file it"), the cells, the measured gap, the best estimate of attainable upside with its basis, and what measurement would settle it.
6. **The report also lists where pcrec LEADS** (a sanity check on the comparison) and the gaps it could NOT judge (missing arms, inconclusive cells, semantic mismatches): an honest denominator.
The FIRST instance is the pre-round-2 bench outlier read Frank asked for (D144 item 6).

## D145 — Generated-output licence exception (Frank, 2026-10-04, ninetieth session)

**Decision:** LICENSE gains a generated-output exception under the MIT text: the C source pcrec emits (including pcrec source text copied into it) carries no notice obligation; users choose its terms. pcrec itself stays MIT.
**Why:** [MEMFN] R1 (docs/design/memfn/requirements.md §7 Q1) found the MIT licence silent on emitted artifacts; injected kernel text would land in users' programs. Models: Bison's and GCC's runtime exceptions.
**Consequence:** third-party kernel TEXT may be injected into generated output only under terms compatible with this exception (0BSD, CC0, Unlicense, or a licence carrying its own output exception); MIT/BSD/Apache text is ideas-only unless a later ruling says otherwise. The emitted text itself is NOT changed (that would be an abi event); the exception lives in LICENSE.
**Revisit-when:** a kernel source we want to inject carries a licence outside that list.

**D145 addendum 1 — pcrec-authored text moved into the kit is relicensed 0BSD (Frank, 2026-10-06, ninety-second session; the kit's R-4/R4c Q1).** R4c (memfn/docs/requests.md R-4) moves pcrec's own emitter text (the composite PRE site and the offset-skip trio, from `src/gen/emit_dfa.c`/`emit_vm.c`) into `memfn/`, whose admission rule (this decision's Consequence; memfn/PROVENANCE.md) allows only 0BSD/CC0/Unlicense text. pcrec is MIT and Frank DiCostanzo is its sole copyright holder (LICENSE; git authorship of both files is his two identities only). RULED: text AUTHORED IN PCREC that moves into the kit is relicensed 0BSD by its author; pcrec's own copy stays MIT. Each moved block's PROVENANCE.md entry reads `pcrec <commit> (relicensed 0BSD by its author, D145 addendum 1)`. Scope: pcrec-authored text only — third-party text keeps this decision's original rule (ideas-only unless its licence is on the list). Revisit-when: pcrec accepts outside contributions to a file whose text later moves into the kit (then the contributor's grant is needed, or the text is rewritten).

## D146 — [MEMFN] is DELEGATION, not a price market; the project is pcrec-memory-functions (Frank, 2026-10-05, ninetieth session)

**Decision:** pcrec hands a search SITE to the memory-functions kit as a description: the operation, its operands, pcrec's proven facts (span bounds, anchoring, a density hint), and fusion hooks. The kit returns the code for that site. The kit owns every choice inside it: SIMD forms, the always-present scalar fallback, short-span loop-free paths, libc calls. pcrec does no cost comparison and carries no architecture knowledge (Q12's refinement). This supersedes integration.md rev 2's K0 price query and its cross-project cost units. pcrec's existing scalar forms for delegated sites migrate into the kit as its scalar arms, implement-then-replace, byte-identical at first. The two projects are TIGHTLY COUPLED, like pcrec-bench: when pcrec needs compound work ("this check followed by this check", a scan fused with a verify or a handoff), the kit provides it. Name: **pcrec-memory-functions**.
**Why:** the r2 panel showed the cross-project price layer recreates the measurement-regime, shared-source and recalibration problems at the project boundary. Delegation keeps those concerns inside the kit, where its own exhaustive tests and timed control live.
**Guard:** pcrec's own bench/alpha timings with the kit on vs off. That control does not share a source with the kit.
**Revisit-when:** a delegated site's kit code is measured worse than pcrec's pre-migration form and the kit cannot fix it.
- **Addendum 1 (target tokens; owner 2026-11-07, filed at K0's landing 2026-11-08, merge d9df92c0d; docs/design/memfn/target_seam_units.md §4, §6):** targets are opaque tokens in pcrec. The target table (families, targets, features, the region and guard text, the run-time CPU predicate, the host default) is the kit's, returned per token as facts and text; pcrec validates a token only by asking the kit, at option parse, and passes it across the seam. pcrec keeps the structure: the list, parts, stems, the controller, entries and stamps. Facts and C spellings are separate structs (mf_target/mf_family vs mf_target_c/mf_family_c), so another emitter's spellings sit beside the C ones (owner 2026-11-07: code may be emitted as C or Rust). Supersedes target_seam.md §6.4's draft addendum.

## D147 — Layers: the scalar algorithm stays live and improvable forever; SIMD is a layer; each layer must be the best it can be on its own (Frank, 2026-10-05, ninetieth session)

**Decision:** pcrec continues scalar ALGORITHMIC improvement indefinitely. SIMD is a LAYER on top of the scalar algorithm and never a substitute for it. Each layer is measured, accepted and improved on its own:
- **The scalar layer** (the algorithm: what is searched, the plan, handoffs, fused predicates, the scalar kernels) must be the best it can be with SIMD OFF. Its improvements land and are accepted on SIMD-off measurements.
- **The SIMD layer** must beat the CURRENT best scalar layer on its own merits (never an old or frozen scalar).
- Every acceptance reading for a change that touches searching reports BOTH layers (SIMD-off and SIMD-on).

This generalizes D91 (scalar-first, "the SIMD crutch must not hide inefficiencies") from an ordering into a permanent structure.

**Consequences for [MEMFN] (D146):**
1. The kit's scalar arms ARE the scalar layer. They stay live, improvable code, not frozen text. integration.md's "frozen pre-migration baseline" exists only as a per-migration-step byte-identity COMPARATOR. It is not the permanent SIMD-off arm and never pins the scalar layer.
2. The SIMD-off profile/axis runs the CURRENT scalar layer.
3. Kit work and pcrec scalar work proceed in parallel. A scalar improvement is accepted on its own; a SIMD form is re-measured against the improved scalar.

**Rulings recorded with this:** [MEMFN] Q35 YES (the integration.md §8+§14 contract is the design of record, revised by panels as migration finds gaps). Q36 YES: the kit lives IN-TREE as its own subtree `memfn/` (own CLAUDE.md, journal section, two-file request ledger, `pcrec_mf_*` symbols, 0BSD). A dedicated long-lived session may work it in its own worktree. Extraction to a separate repo waits for a measured trigger: a stable API across several migration steps AND a real second consumer. Frank's reason for not extracting now: the contract is pcrec's own emitted text and every kit byte move is a pcrec abi event, so the projects are synchronous and tightly coupled, unlike the asynchronous bench.

**D147 addendum (Frank, 2026-10-05):** [MEMFN] Q37 YES — the kit's own text is 0BSD. Translated Rust `memchr` (Unlicense) files carry per-file provenance.

**D147 addendum 2 (Frank, 2026-10-05):** [MEMFN] Q38 YES as revised. The three profiles are SIMD-off = the current live scalar layer (`-fno-memfn-simd`), portable (the default during the SIMD hold), and native (default OFF, `-fmemfn-native`, D112 shape). The frozen pre-migration text is a per-step comparator only.

**CASCADING CAPABILITIES stay on the table:** one artifact MAY carry several ISA levels with a run-time pick between them, decided CASE BY CASE, where the dispatch is cheap enough for the site.

- The facts on file (docs/design/memfn/linux_results.md, isa_selection.md): on Linux x86, `__builtin_cpu_supports` costs 0.4-0.6 ns per call, and a cached word is free but illegal as an artifact static (§5.3). On Darwin, `__builtin_cpu_supports` answers 0 for every feature. On aarch64, NEON is always present (SVE needs getauxval).
- So the likely first home is D91 budget 1 (prefilter sites, where the dispatch is noise beside the scan), x86 first.
- The KIT decides and measures it as one of its own forms, under the layer rule: the cascade must beat the single-level form at that site. pcrec stays arch-blind.
- Folds into integration.md at its next revision.

**D147 addendum 3 (Frank, 2026-10-05):** [MEMFN] Q39 YES. `<PREFIX>_MEMFN_FORMS` goes on every artifact: the forms used, or `none` when the artifact matches its SIMD-off compile, plus the carried levels if a site cascades. No kit version in it. It lands as its own abi event (R4a′) before M1's replace, with the byte-count re-pins.

**D147 addendum 4 (Frank, 2026-10-05):** [MEMFN] Q40 YES, as revised by D147.
- At M5 the scan planner (prefix_k's model) moves into the kit as LIVE scalar-layer code. A frozen copy serves only as M5's byte-identity comparator.
- pcrec keeps one semantic row: a necessary byte set exists beyond offset 0.
- The kit plans the scan, and the reseed becomes unconditional.
- `<PREFIX>_DFA_PREFILTER` reports pcrec's row; `MEMFN_FORMS` shows the kit's plan.
- An abi event, with a movers census and a bench note.

**D147 addendum 5 (Frank, 2026-10-05):**
- **[MEMFN] Q41 YES.** M1 is the composite PRE site plus the offset-skip trio. runcmp becomes M1b. M1 runs after the handoff merge and K85's re-measure. After M1, the migrated emitters are kit work.
- **Q42 REVERSED: migrate EVERY search site, the newline `memchr` (M4) included, without waiting for a performance customer.** Frank's reasons:
  1. a half-migrated tree makes everyone remember which sites are which;
  2. having every search in one place exposes cross-site (set) opportunities that a scattered tree hides.

  This is a ruled exception to D77's measured-need trigger: the trigger is completeness. Each step stays byte-identical (zero movers), so the risk is mechanical.
- **Required with it:** a CHECKED SITE MANIFEST. Every emitted search site is listed as kit-delegated or pending, and a check fails on any unlisted site, so nobody has to remember. The memchr ratchet's end state is 0 outside the kit.

**D147 addendum 6 (Frank, 2026-10-05): [MEMFN] Q50 YES, and THE MEANING OF THE SIMD SWITCH.**
- **SIMD OFF:** the artifact is PORTABLE C. It contains the scalar layer: plain C, SWAR on ordinary integers, and libc calls (libc does its own dispatch). It compiles and runs on any target.
- **SIMD ON:** the artifact as compiled is optimized via hardware to a specific CPU architecture and MAY OR MAY NOT EXECUTE ELSEWHERE.
- **What sits inside SIMD-on is the kit's choice, per site:** which forms, which levels, any cascade (addendum 2), any fallback arm. No portability promise is made for it.
- **The stamp records when a libc call is used,** so a reader knows the SIMD-off artifact delegates to libc's own dispatch.
- **This replaces the three-profile wording of addendum 2 (off / portable / native) with ONE switch and a meaning.** Whether a narrower "baseline-ISA" SIMD-on form exists is a kit form question, not a pcrec profile.

**D147 addendum 7 (Frank, 2026-10-05):** SIMD is OFF BY DEFAULT until the SIMD hold (D91/D119) lifts. Turning it on by default is its own ruled event (D112 shape). Callers opt in with the switch. Superseded proposals: Q51 (withdraw the SIMD-off arm) and Q52 (stamp keyed on the native flag) are REJECTED; D147's both-layers reading and Q39's stamp stand.

**D147 addendum 8 (Frank, 2026-10-05):** [MEMFN] Q43 YES. SIMD-on forms tuned for aarch64 are not ACCEPTED until Frank admits Mac measurements as verdict-grade for those cells, or an aarch64 Linux box exists. x86 Linux gives the verdicts. The SIMD-off (portable) layer is unaffected.

**D147 addendum 8.1 (Frank, 2026-12-10, to the kit via /q; NEON V Q-7 / review r209 SLOT-4):** owner, verbatim: "SLOT-4: agree with lean". For the NEON V form's OWN cells (docs/design/memfn/neon_v.md), Mac (aarch64) pcrec-bench readings are verdict-grade. It admits no x86 form, no other aarch64 form, and no SIMD-on default flip (still its own ruled event). Readings carry the core-class record; efficiency-core runs are refused; the official verdict is a pcrec-bench run on the Mac. Addendum 8 still governs every other aarch64 SIMD form. Consequence: NEON V's Q-1 (an arm64 SIMD-on testee in pcrec-bench) is a real need at its build, a bench inbox item then. Record: the kit's [responses] notice on lane/memfn-r51.

**D147 addendum 8.2 (Frank, 2026-12-10, to the kit; NEON V Q-3; and the BUILD GO "NEON V: go" on neon_v.md rev 2.2, plan row [KIT-NEONV]):** owner, verbatim: "Q-3: agree with your lean". For the NEON V form, the C6-N acceptance reads the gcc-16 cells (gcc-16 is the house compiler on the Mac). An Apple-clang cell (`on-a64-clang`) is a REPORTED reading: a LOSS there is recorded in the card and the bench report, never blocks, and re-opens nothing on its own (the C6c precedent for the x86 V). Record: the kit's [responses] notice d6e2dc4f5 on lane/memfn-r51.

**D147 addendum 8.3 (manager, 2026-12-11, NEON V Q-2, answered to the kit by message; recorded here at review r224's FREEZE NOTE):** the arm64 level's MEMFN_FORMS stamp is `span-vector@q16` and its SIMD-layer deny row is `span-vector-q16` (keyed by form and level on the vrun-w16/vrun-w32 precedent; both arch-blind tokens, distinct from every other level's). Two conditions: (a) the existing `span-vector` deny still denies EVERY level of the form, q16 included, shown by a standing test cell; (b) the new deny is caller-facing (`--memfn=no-span-vector-q16`), so its docs/spec/registry.md §6 row and tuning.md §2.43 switch line ship in the same change (D80) and say what the caller sees, never how the kit builds it (D174).

**D147 addendum 9 (Frank, 2026-10-05):**
- **Rulings:** [MEMFN] Q44 (the dial interaction is ruled at R4d as a D103 diff), Q45 (state in the spec whose libc is measured), Q46 (two single-writer files), Q48 (optional sites: file, don't build) and Q49 (opt-in-only kit arms need no abi bump at landing; own pins and axes) are all YES as recommended.
- **Q47 REFINED, the KIT'S OWN OPTION SPACE:**
  - pcrec keeps exactly ONE axis for this: the layer switch `-fmemfn-simd`.
  - The kit's per-form switches live in a KIT-OWNED option namespace, `--memfn=<opt>[,<opt>…]`, defined by a registry inside memfn/ (not pcrec's axes.def). pcrec passes the string through uninterpreted, so pcrec proper is not muddied.
  - `--list-axes` prints pcrec's axes and then a `memfn` section read from the kit registry. That is ONE enumeration point for test-axes, the identity gates and the registry check.
  - A spec-pinned floor on the kit section's member count is the independent control against a stale kit registry.
- **D144 item 4 (every optimization its own deny) is met inside the kit's namespace.**

**D144 addendum 3 (Frank, 2026-10-05): one batch gate may cover TWO rounds.**
- **The gate:** the full Linux `make test`, the test-axes sweep over every flag, full mech, `make san`, and the wide bench night. It runs once per two rounds (rounds 2+3 share the next gate; round 1's gate finishes 2026-10-05 night).
- **The per-change alpha tier is strengthened to compensate.** Each change still gets its own `make test`, its targeted Linux timing, a test-axes sweep of its own flags and its own mech rows. It also gets a NEW ASan/UBSan pass over its own movers whenever it changes how emitted code reads memory.
- **An EARLY full gate is forced by:**
  - a wrong answer anywhere;
  - a tripwire or sanitizer report;
  - a shared-mechanism change with a large cross-engine mover population, where Frank rules an early gate worthwhile;
  - a bench request.
- **Cost accepted:** a gate finding spans two rounds. The per-change alphas and their own deny flags keep it bisectable.

**Round 2 SELECTED (Frank, same day):**
- **Core:** finish K82 (the handoff's Linux alpha, then K85's re-measure) and START-SET ([OPT-FIRSTSET] + [OPT-VMSEED], D124 shape), the main new algorithmic work.
- **Cheap side items:** the SEL-LIT desk read (VM-beats-auto across every set's existing VM column, under [SEL-COST]) and K87's pcrec-side twin.
- **Housekeeping:** file NULLABLE-ANCH and U8-PICK as rows (unscheduled), and mark [OPT-VMSEED] a round-2 candidate.

## D148 — START-SET: "where can a match begin?" is ONE candidate-finding table with a start-set fact, two engine hats and one deny (Frank, 2026-10-05, ninetieth session)

Design of record: `docs/design/startset.md` (lane startset, merged 46b059b1; census and differentials in `docs/design/startset/`, report `docs/dev/lanes/startset_report.md`). It joins [OPT-FIRSTSET] and [OPT-VMSEED] under D124 (one question, the engine a row predicate and a consumer hat) and D122 addendum 4 (the seed is rows on `dfa_pfs[]` made engine-neutral, never a VM-local table).

Frank agreed with all nine recommendations of startset.md §9:
- **Q1 YES:** the shape is ruled as D148. The new core fact is `start_set`: the AST first-byte set with zero-width nodes erased, on the lowered tree. It feeds four new rows (`first-memchr[-bounded]` and `first-class[-bounded]`). The DFA hat scans T = S∩E and re-seeds through `pf_emit_ofs_reseed`. The VM hat seeks the next byte in S at the attempt-loop entry and at each retry. A FULL D6 panel precedes stage 0. It was launched the same day, as review r4 (critics ssc-sound, ssc-checks, ssc-cost), and its findings revise the note before build.
- **Q2 YES:** rename `dfa_pfs[]` → `cand_rows[]` (`DfaPf` → `CandRow`, `DfaSel` → `CandSel`) as its own no-mover commit AFTER stage 3, never mid-build.
- **Q3 NO force flag:** deny only (`-fno-start-set`, bit 47). This deliberately departs from the "deny AND force" default, on the `-fno-run-prefilter`/`-fno-req-handoff` precedent.
- **Q4 NO unification** with `possessify.c`'s `first_of`. They work at different tree levels and with different zero-width policies. PATFACTS' inventory records them as two facts that answer two questions.
- **Q5 YES:** the VM hat is built before the DFA hat.
- **Q6 YES:** the give-up allowance becomes a spec sentence: a give-up may turn into the unbounded answer, never the reverse (measured population: 11 corpus blocks).
- **Q7 NO early batch gate.** The per-change test-axes sweep of `-fno-start-set` × `--engine=vm` covers the large `--engine=vm` population.
- **Q8 YES:** the six cells already served by offset-set rows (asr-wb, asr-nwb, asr-b-ascii, stack-frame ×2, github-pat) are re-bucketed out of START-SET in the next gap report, after the bench re-measures at abi ≥ 61.
- **Q9 YES:** stage 4 (the run-offset seed, [OPT-REQPOS] tier 2's VM instance) is built only if a K82 forced-VM cell is still past the floor after stage 2.

## D149 — Tuning constants are suspect: measured, derived, or left to the compiler; never adopted silently (Frank, 2026-10-05, ninetieth session)

Frank gave this direction to the kit session (memfn `responses.md` N-1, on the R-1 `swar` probe's 16-byte, 2x hot loop, an unmeasured default inherited from `ffl`'s 2xVW shape). It also reached the pcrec manager the same day. It binds pcrec AND the kit, not only [MEMFN]:
- **Covered constants:** every unroll width, block size, short-span cut-over, density or size threshold, and similar hand-picked number in a kit form, a pcrec emitter, a selection predicate or a cost model.
- **Each one is one of three things:** MEASURED (with its regime named, per the standing design question 1), DERIVED (from a stated quantity), or LEFT TO THE COMPILER (a shape where the compiler picks, e.g. the unroll).
- **No silent adoption:** a constant that is none of these yet is LABELLED in place as an unmeasured default. That is a comment where it lives, plus a line in its design note.
- **Reviews and panels flag every unlabelled one.** Panel r4 on START-SET (ssc-cost F10) is the first application.
- **No retroactive sweep.** Nothing changes early. Existing constants are labelled when their code is next touched, and the label is a measurement's trigger, not a build order (D77).

**D148 addendum 1 (Frank, 2026-10-05): the DFA hat's set is T = S ∩ E\*.**
- **The bug.** D6 panel r4 (critic ssc-sound F1) found the rev-1 rule T = S ∩ E UNSOUND, a BLOCKER. When S\E is non-empty on a seeded machine, it deletes matches even with the re-seed: a skipped byte in E\S changes the context, and a later start whose byte is in S\E is never stopped at. There are 6 corpus witnesses, e.g. `(?:(?<=a)z|w)` on "aza".
- **Ruled: option (a), T = S ∩ E\*,** where E\* = s0's escape set plus the union over every seed state. Option (c), declining the row when S ⊄ E, is the fallback if measurement shows (a) unsound anywhere.
- **Frank's direction: the set argument is not a proof, so the EDGES carry the evidence.** The revision (lane ssrev, rev 2) must show by MUTATION that the planned tests SEE each wrong variant at answer level, not only structurally:
  - the old S∩E;
  - E\* missing any one seed state;
  - E\* missing s0;
  - the re-seed removed;
  - an unconditional re-seed on \G;
  - the seek placed before UTF validation.

  It must also carry an oracle-verified edge-case list: multi-byte and nested lookbehind context across the skip; \b/\B in both polarities; (?m) under each newline convention; UTF-8 continuation-byte context; caseless; search_from > 0; subject start, end and empty subjects; \G; hybrid and count-collapsed machines.

**D148 addendum 2 (Frank, 2026-10-05): startset.md rev 2's questions Q-R1..Q-R6 are ruled as recommended** (`docs/design/startset.md` §9b; panel r4 consolidated in `docs/dev/reviews/2026-10-05-r4-startset.md`):
- **Q-R1:** the DFA hat scans T = S ∩ E\* (addendum 1), admitted iff T ⊊ E, with a build assertion that T == S. Measured E\* = all 256 bytes on every seeded machine, so the scanned set is S.
- **Q-R2:** no early batch gate, on a corrected basis. Stage 2 delivers, as named and floored artifacts, the `run_axes.sh` product arm (`--engine=vm` vs `-fno-start-set --engine=vm`), the every-startpos differential, and a forced-VM read on a second subject class.
- **Q-R3:** the give-up spec sentence (Q6) names CAPACITY give-ups (FRAMES, trail, the caller `_in` buffers) as well as step and work meters.
- **Q-R4:** stage 4's trigger becomes a NEED trigger. Build it only if handing the pre-check candidate to the seek saves more than the floor on the bench's 4 `run_present_unbounded` cells. **Frank's caution, recorded as the expectation:** he doubts this is ever worth it for a single byte, and the mechanism may cost more in selection complexity ("the compiler trying to figure out how to profit from this single byte") than it gains. So stage 4 is DEMOTED to FILED, NOT PLANNED. Its trigger is a measurement only, and a fired trigger comes back to Frank with that cost stated, never straight to a build.
- **Q-R5:** the VM hat ships the table-scan form only at stage 2; the memchr form measured ×0.6 at 80% density. A MASS-based admission is filed behind the dense guard cells.
- **Q-R6:** `<PREFIX>_VM_START_SCAN` goes on EVERY artifact of both engine families, `none` where n/a, per the K82 Q3 precedent.
- **Still owed before stage 0:** lane ssedge's edge-case cells and mutation-detection table (addendum 1).

**D147 addendum 10 (Frank, 2026-10-05): [MEMFN] Q53-Q55 are ruled as the kit recommended** (integration.md rev 4.6 §23; light panel r5, `docs/dev/reviews/2026-10-05-r5-memfn-rev45.md`):
- **Q53 YES:** a separate `<PREFIX>_MEMFN_LIBC` line. It is a source-level inventory of the whole artifact's libc calls, excluding fixed-size idiom `memcpy` loads. Its control derives the names from the compile (`nm -u` of an `-O0 -fno-builtin` object) and shares no source with the line. It is born in R4a′.
- **Q54 YES:** N7 is listed `pending` in the site manifest, with three corrections: the cite is D58/DD-12, not D23; the definition widens to "search or span-compare site"; C17 scans `src/enc/`. M7 bumps MF_VOCAB.
- **Q55 ACCEPTED:** `<PREFIX>_MEMFN_FORMS` is constant `none` on every default artifact until R4f. Attribution is written down outside the artifact: the bench's recorded build recipe; C11's FORMS half UNREACHED until the first SIMD-on form; R4d's D80 spec hunk (panel item A3); DFA_PREFILTER_OFFSETS already shows M5′'s offsets. An always-present `<PREFIX>_MEMFN_OPTS` line is FILED, not built.
- **Panel r5's blocker is fixed in rev 4.6:** on no-DFA routes the set-leads lead is REQUIRED, being K65's only test of that member; it is OPTIONAL iff `pcrec_artifact_has_dfa_scan`.
- **Next:** R-3 (R4a, then R4a′) is filed to the kit.

**D147 addendum 11 (Frank, 2026-10-08, ninety-ninth session): SIMD is NO LONGER LAST — the "I'm not left handed" strategy.** The memfn kit's SIMD layer (`-fmemfn-simd`, default OFF) is an INDEPENDENT optimization path, parallel to the scalar one.
- **Why the old rule existed, and why it lifts.** "SIMD last" (D119's sequencing, and [OPT-SIMD]'s HELD-to-the-end state) protected one thing: the scalar version had to be optimized as far as it could go without SIMD muddying the comparison. The kit's layering (D146 delegation, D147 layers) now switches SIMD on and off per artifact, and the scalar arms stay the live, improvable OFF arm. So the two are two paths, and each can be optimized without waiting on the other. Making that split possible was part of the refactor's purpose. Frank's name for it: the "I'm not left handed" strategy.
- **Scope.** This supersedes "SIMD last" for the OPT-IN kit layer only. The default path stays algorithmic under D119, and default-ON stays its own ruled event.
- **Acceptance, per form.** A SIMD form must be measurably FASTER than the CURRENT non-SIMD layer at its sites (Linux verdict, both layers reported, D144/D147; D147 addendum 8's aarch64 rule unchanged), OR show a specific named benefit such as code space. The bar exists because SIMD imposes restrictions: an ISA requirement and no portability promise. Every unroll width, block size or cut-over is measured, derived or left to the compiler (memory `pcrec-suspect-tuning-constants`, D149).
- **Capacity split (Frank, same day):** "2 parts migrating to 1 part simd until the migration is done, then you're unlocked." The kit runs 2 migration lanes to 1 SIMD lane, and its heavy slots go 2:1 when both threads have a run queued. Heavy runs still go through main's slot channel, one heavy suite at a time on the box. The split lifts when the migration's end state lands (M5′: C17 has 0 pending, C12 has 0 outside the kit).
- **First step:** R-9, the R4e′ DESIGN pass plus a D6 panel (design only, no pcrec bytes, no slot). Batches of SIMD sites then come as separate requests.
- **Consequences:** `[OPT-SIMD]` is re-stated as opened for the kit layer; integration.md §22 R4e′'s trigger cites this addendum, revised on the kit's next design branch.


**D147 addendum 12 (Frank, 2026-10-08): N6 is RETIRED from the site manifest — it was misfiled (memfn R-10 Q-R10-1).** N6, `vm_rev_emit`'s "backward walk" on the reverse-deterministic rung, was listed `pending` under Q42/Q54 as if it were a search loop. R-10's scoping (docs/dev/lanes/m6scope_report.md §0, §3.2) found that it is the VM's one-position engine step mirrored: `if (pos > floor && test) { pos--; goto L; }` per node, interleaved with labels, dispatch, replication and capture writes. Its forward twin, `scan_position++; goto L;`, was never listed, because §R4.3.4 excludes engine steps. Migrating it would hand the kit pcrec's own test text in parentheses. Frank: "it was misfiled ... it shouldn't be in the kit." The ruling deletes the manifest row, the `walk-back` vocabulary line and its C12 ceiling row. No compiler code or emitted byte changes, and nothing replaces it. A REAL backward scan over a byte range, if pcrec ever grows one, would be a search site and get its own row then.

**D147 addendum 13 (Frank, 2026-10-08): what "a SIMD form is faster" means. PRELIMINARY: Frank's words, "preliminary and can be revisited".** The definition: *a SIMD form is faster when, in a same-host, same-window pcrec-bench run against its scalar twin, its target cells' median whole-call time improves beyond the noise band, no other cell regresses beyond the floor, and that holds on each instruction-set tier where the form would be selected.* Its parts:
- **The baseline is the scalar twin.** The same pattern, compiler and host, built with and without `-fmemfn-simd`. Not other engines, not an older pcrec.
- **The trap.** Many scalar sites already call glibc `memchr`/`memcmp`, which are SIMD internally on x86. At those sites the bar is "the kit's inline SIMD beats libc's SIMD plus the call". Expect the wins at sites libc cannot serve: byte-set classifiers, fused gate+verify, multi-byte classes.
- **A declared population, two-sided.** The target cells' median gain clears the noise band, and no other cell regresses beyond the floor. Short-call costs are read as absolute deltas, never percentages (D144 addendum 1). A form that wins long scans but costs short calls is a trade, not a win.
- **Whole-call, not kernel.** Measured at the matcher call on pcrec-bench (D144 addendum 4); kernel microbenchmarks are directional.
- **Per instruction-set tier.** A form is judged as same-host ratios on each tier it would be selected for (SSE, AVX2, AVX-512, NEON). It may be accepted on one tier and declined on another (Zen 1 runs AVX2 as 2×128).
- **Net of costs.** Code-size growth and the portability restriction count. The named-benefit escape (addendum 11) needs that benefit measured.
- **Default-ON is a stricter, separate bar:** no regression anywhere on the whole bench, plus a portability decision.

**Revisit when:** the first SIMD batch's bench reading shows the definition mis-sorting a form, or R-9's design pass or panel proposes a better measurement regime.
## D150 — [ARTREV]: a bottom-up artifact review, run as a bounded, iterating experiment beside the optimization loop (Frank, 2026-10-05, ninety-second session)

**Decision.** Frank: "generate a bunch of artifacts then have the code be
reviewed and look for optimizations, then a test and timing compare of that
one artifact ... look for optimization leads bottom up, no SIMD, deliverable
is a report of results with suggestions, formalize process ... independent
of main workflow", and then "give the artifact review lane the ability to
test and bench so it can iterate, but bound it". The process is
`docs/dev/optloop/artrev/charter.md`: a stratified selection of bench-timed
artifacts at one pinned main sha; one BLIND reviewer per artifact (a D27 cell:
`docs/spec/` + the harness + its artifact, no `src/`/design/plan) that iterates
read -> hand twin -> answer identity -> scratch timing under mechanical bounds
(6 leads, 4 revisions, 3 timing runs each, 10-minute watchdog per run, 6 h per
lane, every attempt logged, SIMD/flag patches rejected by the harness); a
FRESH confirmer that re-times only the final twins on ubuntubudu by day
against a null twin; a non-blind generalizer that maps each confirmed lead
to its emitter site and counts its population; a report with filed (not
scheduled) [OPTLOOP] candidate rows. Pilot of 3 artifacts first (one with two
independent reviewers, to measure whether dual review pays), then a full run
of ~12-15 only if the pilot confirms a win or a large-population lead.

**Why.** Every shipped optimization so far was found top-down from a losing
bench cell. Reading the emitted code directly asks a different question:
what does this code do that it need not do, including on cells pcrec
already wins. Blindness to the emitter is D27's lesson applied to
performance. Iteration in the reviewer's own hands is what makes a lead
converge; the independent confirmer and the logged attempts keep the
iteration from grading itself (learnings §3).

**Not.** Not an optimization round: nothing is built in `src/`, no abi
moves, no D119/D144 gate is bypassed — leads enter [OPTLOOP] as candidates.
Mac timing is never reported. The Linux box stays the bench's at night.

**Revisit when.** The pilot gate reads (yield numbers in the journal); or a
confirmed lead's population census says it is general enough to schedule.

**Addendum 1 (Frank, same evening): a reviewer NOTEBOOK.** Reviewers keep
notes between runs so a later reviewer sees what was already discovered
(charter §3.2): one append-only file per reviewer run under
`artrev/notebook/`, read at start, the confirmer's Linux verdicts added
beside it, artifact-level knowledge only (blindness to the emitter holds),
each lead tagged `fresh` or `notebook:<entry>`; the dual-review pilot pair
is isolated from each other's entries so its overlap stays a measurement of
independent review.

**D148 addendum 3 — the DFA hat's set is T = S (Frank, 2026-10-06, ninety-second session; Q-F1 of the ss3 D6 panel).** RETRACTS addendum 1's "`E*` is all 256 bytes on every seeded machine, so `S ∩ E*` ≡ `S`". That was a population measurement (94 rows, 13.58M cells) whose population held no machine where a byte of `S` leaves every seed state where it is; `(?<=\w) *a` is one (the space keeps the non-word seed and keeps the word-context thread in ` *`). As built, the intersection dropped that start byte and the `T == S` build assertion refused valid patterns at default flags; admitted silently it would have lost `(1,3)` on `"x a"` (libpcre2 agrees with the deny build). The DFA hat's set is **`T = S`**, admitted iff `T ⊊ E`; a start byte outside `E` declines the row, so the artifact is the plain row's. `E*` has no role in the predicate; the build guard is the re-seed's premise read off the machine (`dfa_reseed_exact`). Found by the panel's COMPILE-ONLY fuzz (4 hits in 9,000), which every answer differential is blind to; that arm now runs in `test-startset` (pre-fix 70 hits at its seed, fixed 0 over 69,000). Lane ssfix3, lane/ssbuild3 @ c9154808; panel docs/dev/reviews/2026-10-06-r-ss3-panel.md. Q3/Q4 of the same report remain open.

**D148 addendum 4 — Q3: the G1 elision on a one-byte `T`, accepted CONDITIONALLY (Frank, 2026-10-06).** On the 28 stage-3 movers whose DFA-hat set `T` is one byte equal to the required byte, G1 marks the `memchr` pre-check `dominated` and drops it (the hat's own seek on that byte repeats the pre-check's stretch; on byte-absent subjects both are one pass). Answer-identical (the differential covers all 28). Frank: "are we keeping the faster version?" — so the elision is accepted for merge, and the stage-3 Linux alpha's G1 cells time each of the 28 with and without the pre-check (`-fno-req-byte` as the arm on the same artifacts). If the elided form is equal or faster everywhere, the ruling stands. If it is slower on ANY cell beyond the program-identical null band, G1 KEEPS the pre-check for that shape — a G1 rule change filed as an issue and fixed before the round's batch gate, so the faster form is what ships. Q4 (the unmeasured `T ⊊ E` admission) remains open, measured by the same alpha's null cells.

## D151 — Where to start: one candidate-row contract; [ENG-TACTICS] re-scoped to the reverse-walk row (Frank, 2026-10-06, ninety-second session)

**Decision.** Frank asked whether there is a general strategy around not starting at the beginning, whether a DFA run backwards from the middle can record the match start, and whether that works as a prefilter. The study `docs/design/where_to_start.md` (lane startstudy) answers yes to all three: every shipped start mechanism is one candidate ROW (landmark, scanner, hit→candidate mapping EXACT / WINDOW / LOWER-BOUND / PRESENCE, verifier); the missing mapping is EXACT for a landmark behind an UNBOUNDED prefix — a reverse walk of P from the landmark, exact under gates G1 (P free of backref/call/atomic/possessive) and G2 (P fixed-width or cannot consume every byte of L), modelled against libpcre2 10.48 with 0 wrong gated over 330k searches + 57k find-alls and all six mutations detected; as a prefilter only P must be backref-free, which gives backref/linked-call VM patterns their first prefilter. Frank ruled the note's six questions as recommended:
1. [ENG-TACTICS] is RE-SCOPED to tactics (b)+(c) as ONE reverse-walk candidate row (two hats, D124); tactic (a) goes to [OPT-VMSEED] stage 4; [ARTREV] I1 (A01's -72%) MERGES into it.
2. It stays in BOONIES until its D77 trigger: a hand twin of capability/dup-param-detect (memchr '=', walk back over `\w`, one anchored VM attempt) that wins the VM cell — run now ("check").
3. Rust's third G2 arm (disjoint class separator): NO until the presence-only population is recounted under it.
4. Give-up posture: D148 Q6's one-way sentence applies unchanged (a give-up may become an answer, never the reverse); not the handoff's Q10 posture.
5. Two tables (`dfa_pfs[]`, `req_uses[]`) stay until the `handoff-rev` row exists; they fold into one in the `dfa_pfs[]` → `cand_rows[]` rename D148 already schedules, as a no-mover commit.
6. Admission F: report 1x/2x/8x populations; build with 2x labelled UNMEASURED (D149) until measured.
Also owed before any build: the soundness model re-run once against the 10.46 reference.

**Noted interaction.** G1 excludes possessive parts of P, so [ARTREV]'s possessify-arms suggestion would remove patterns like doubled-word from the walk's reach unless the gate reads the PRE-possessify tree (sound, since possessify only rewrites answer-preserving shapes). A design point for whichever is built first.

**Revisit when.** The dup-param-detect twin reads (trigger met or not); the inner-landmark-split fact is designed (the census's stand-in reader parses 85% bench / 73% corpus).

**D148 addendum 5 — Q3 settled: G1 stays as built (Frank, 2026-10-06, after the stage-3 Linux alpha).** Addendum 4's trigger fired by its letter: with a scratch "keep" arm (hat plus pre-check; the ruled `-fno-req-byte` arm is byte-identical on these artifacts and could not isolate it), the elided form is FASTER on 41 of 60 mover cells (-0.02..-0.12 ns/B, one pass instead of two, on byte-PRESENT subjects) and SLOWER beyond the null band on 9 (+3..+9 ns per call, +0.4-0.5%), all byte-ABSENT memchr-floor subjects where the pre-check would have returned before the hat ran. Byte presence is not knowable at compile time (identical one-byte-T patterns win when the byte is present), so a "keep for this shape" rule would forfeit the 41 wins. Ruling: NO G1 change — the faster form on the population is the elided one; the 9 cells are the hat's per-call ENTRY term, filed as K90's addendum (I4) and fixed at its source (a cheap hat entry / first-position peel, shared by both hats). Q4 (the `T ⊊ E` admission) is settled by the same alpha: every one- and two-byte narrowing wins 6-50%; the admission stays. docs/dev/lanes/alphas3_report.md; alpha_s3_results/q3_per_mover.md.

**D151 addendum 1 — fold FIRST (Frank, 2026-10-06, start_table.md Q1).** Revises item 5: the two tables (and every other start mechanism) fold into the ONE unified start table (`cand_rows[]`, docs/design/start_table.md) as a no-mover refactor BEFORE the `handoff-rev` reverse-walk row or any other new start row is built, so each new row is a one-row addition. GATED: the fold starts only after the note's revision 2 (lane starttabrev, per the light D6 panel docs/dev/reviews/2026-10-06-r-starttable-panel.md) clears a short focused re-check; then step C0 (the sweep extension), then C1-C7.

**D151 addendum 2 — three rulings recorded (Frank, 2026-10-06, the start-table lane's questions Q3-Q5).** (1) Decision families: [DEC-FALLBACK] keeps today's tokens, a pure no-mover; separating the name token from the why token is a later, separate abi row. (2) Streamlining: two serial no-mover refactors, A = the start-table fold (C0, C1-C7 + C5b, `cand_route_of`, the checked handoff graph) and B = [DEC-FALLBACK] (`fit_rungs[]` plus [SEL-1]'s overflow rungs, tokens kept); B ABSORBS the note's Q8 (the prefilter admission ternary, `select_engine.c:862`), which is folded into [DEC-FALLBACK] and not its own row; order A first, B's STEP 0 census after A's C7 merges; the movers (G1 declines EXACTPRED, attempt-start, D-2b, [TIE-ALIGN]/D-4, [DEC-POSDOM], token separation) are later separate rows, never folded into A or B. (3) memfn sequencing: the kit's R4c (`memfn/docs/requests.md` R-4, main `05c33ce0`; the composite PRE site and the offset-skip trio's search TEXT move behind memfn, zero movers) lands BEFORE C1-C7, and C0 (the `emit_sweep` extension, no `src/`) runs in parallel with it; C1-C7 re-derive their edit set (instruments re-run) on post-R4c main; after R4c, edits to migrated emitter text are kit work (D146/D147) while start DECISION reads stay pcrec-side, the kit listing 18 such reads (B1-B18) inside the migrated emitters, which the fold's edit set takes as input; the kit awaits C0's full I2 (every axis x both comment tiers), so ping the kit when C0 merges. Recorded in docs/design/start_table.md §3.2, §6 (R-Q3..R-Q5) and §R.1.

**D151 addendum 3 — the start-table note's remaining open questions ruled (Frank, 2026-10-06, docs/design/start_table.md §6 Q2-Q7, Q10; Q1, Q8, Q9 were already ruled).** (Q2) ONE single `cand_rows[]` for every slot, each row tagged with a `slot` field, the walk takes a slot; NOT per-slot arrays. Frank: "otherwise logic is spread around which is the opposite of what we want". (Q3) The compile-time selection trace `-DPCREC_CAND_TRACE`: YES, CONDITIONAL on an experiment in C0 ("test the theory, seems brittle"): (1) detection, planted selection changes on a scratch branch (row-order swap, predicate flip, route mis-key, a row change where the bytes stay identical), recording trace-diff vs byte-sweep detection per plant; (2) brittleness, across selection-neutral commits (rename, function move, emitter reformat) any trace diff is a false alarm; (3) bar: catches every plant, zero false alarms, else the refactor drops the trace and relies on bytes + deny-delta counts and the note says why. (Q4, D-1) G1 declines `EXACTPRED` rows (option 1) as its OWN later row after C7, GATED ON MEASURING the 33 artifacts (27 DFA + 6 HYB, auto/byte) first (D77); if restoring the pre-check is slower, the right fix may be a correct dominance argument for predecessor scans instead; nothing inside the fold. The note's illustration is corrected: N9 `memchr` does not fire on a plain literal such as `ERROR` (`offset-set`, offsets `0,1*`, rarity-picked); it fires for e.g. `E[0-9]+`. (Q5, D-2) Option (a): a third value `attempt-start`, a later LOW-priority row batched with the next abi event (no standalone bump), with the D80 spec hunk fixing `match_api.md §6.3.4¶11`'s contradiction and a bench adapter note. (Q6, D-2b) FILE, don't fix; the D77 trigger is a bench or real-world pattern that pays for the full-position search. (Q7) Census scripts: `call_graph.py` + `inventory.tsv` + `inventory_check.py` move to `tests/codegen/` as a standing check (a new start decision fails `make test-codegen` until dispositioned), WITH its run time measured at landing, its own sabotage row (an undispositioned decision planted must FAIL) and a robustness verdict on `call_graph.py`'s parse (not robust enough to gate on: it stays design evidence); `deny_census.py`'s DIFFER counts become C0's `emit_sweep` floors; `row_census.py` goes to `tests/codegen/` as the trace hit-counter's cross-check if the trace passes Q3's experiment, arms pinned as floors; `sabotage_anchors.py`, `refactor_edit_set.tsv`, `anchor_agree.py` stay as design evidence. (Q10, D-4) YES: [TIE-ALIGN] is re-scoped to ONE landmark-candidate ranking with ONE tie rule, read by the run reader, the run pin and `prefix_k`; a form mover (answers identical), its own abi event after C7, gated on D119's bench bar; census = D-4's utf8 families plus the byte-arm `\d\dxyz` shapes. It fits [PATFACTS] (manager's answer to Frank's question) as ONE `PF_DERIVED` fact ("a function of core facts and the byte-rate"): the run pin already lives in facts (`src/facts/facts.c:265` calls `pcrec_run_pin` with `pcrec_find_byte_rate`) and `prefix_k`'s pick (`src/opt/prefix_k.c`) is the outside re-ranker that creates D-4. STEP 0 read: `prefix_k.c` reads no compile option (its inputs are the byte-rate via `pcrec_find_set_ppm` and the `kset_walk` fact), so no `--tune` effect needs routing today; if the cost model gains one, it enters via the fact's deny/input mechanism or stays outside facts as policy over the fact-provided ranking. Recorded in docs/design/start_table.md §6 and §R.1.

**D151 addendum 4 — rev-inner's trigger moves to the DFA route; rank third (Frank, 2026-10-09, session 103, locate_finish §8 Q6).** Frank: "it has clear use case in dfa, correct? this is just vm. i don't quite see the connection". He was right. Item 2's one trigger (the VM `dup-param-detect` twin) let a VM-only weakness rank the whole row: E1/LR-S5 leave the backreference population only a LOWER bound. On the DFA route G4 holds by construction (no references), so the row has its full per-occurrence form there, and walk_survey's K12 class measured that population: 38 bench cells / 23 patterns, est. 15.8 ms (+6.1 ms K7), top cells `loglines/ipv6`, `altwide/sfx-64`, `\S+@\S+`; 118 corpus patterns static. That census did not apply G2, so it is an upper estimate. RULED: (1) STAGE 1 = the DFA hat, triggered by a hand-twin on the top K12 cells, counted after G2. (2) STAGE 2 = the VM hat in its LOWER form, keeping item 2's `dup-param-detect` twin as ITS trigger (the REVEND stage-2 shape). (3) RANK: third, after [START-LANDING] (50.9 ms) and REVEND (30.9 ms), on the DFA estimate alone. It is on the next [OPTLOOP] candidate list, not BOONIES. Still gated on the start-table fold (addendum 1) and, per locate_finish §6, on [GIVEUP-DIFF] for the VM stage.

**D151 addendum 5 — G2 gains the FACTOR-FREE arm (Frank, 2026-10-11, session 106, et1twin_report.md §5 Q1).** Frank asked why L inside P matters; the answer is the FLOOR. Each candidate's reverse walk stops at the previous hit to keep the search linear, and that floor is sound only if no match's P can span an earlier occurrence of L (`[a-z]+xy` on `abxcdxy`: the floored walk from the second `x` reports start 3, while the leftmost match starts at 0). Rust's two arms (fixed_width(P); bytes(L) disjoint from alphabet(P)) are sufficient tests of that property. RULED: G2 = fixed_width(P) ∨ ¬(bytes(L) ⊆ alphabet(P)) ∨ (no string of P contains L as a factor ∧ L is border-free). The third arm is the exact condition §2.2's own argument uses, decided on P's automaton (a product with L's occurrence automaton; border-freeness is a property of L alone), never from a pattern list. It is NOT the disjoint-separator arm item 3 ruled NO on. CONDITIONS: the third arm is its own conjunct with its own sabotage row; `rinner_model.py` is re-run with the arm swapped in against libpcre2 10.46 (the gated rows were 0 wrong; 145,598 is the ungated split-ambiguous check count, where the ungated tactic is wrong 19 + 1 times — wording corrected 2026-10-11 per rinmodel_report.md; DONE: lane rinmodel, 0 wrong arm-only, factor and border negative controls fire); a light critic review of the argument goes BEFORE the build relies on it. Admits altwide/sfx-64/256/512 (twin -93.3% throughput, scratch tier). Manager calls recorded with it: Q2 YES (inner_split read per top-level branch, the general form; ipv6 needs it); Q3 NO (`\S+@\S+` is K7-shaped, not rev-inner).

**D151 addendum 6 — Q2 REVISED and addendum 5's conditions, after the critic review (manager, 2026-10-11, session 106; docs/dev/reviews/2026-10-11-r1-rinner-g2.md).** The manager's Q2 call in addendum 5 (inner_split per top-level branch, verify the whole R) is UNSOUND under every G2 arm when the branches' P_i differ (F1: `(?:[ab]+:x|b:y)` on `ab:y` returns NOMATCH, truth (1,4)). REVISED: stage 1 admits ONE common L across branches; per occurrence it verifies at each branch's own minimum start s*_i(j) in increasing order, and the first success wins. Equal P_i (ipv6) is the degenerate case. Distinct landmarks per branch (F2) are deferred as an unlock with cross-literal conditions. The third arm's conditions: the FLOOR is the start of the previous VERIFIED occurrence + 1, reading that byte for view context (F3); factor and border tests run over L's case-fold variant set (F4); the method is P's trimmed NFA x a KMP/Aho-Corasick automaton, never P's DFA (F7); the model re-run follows F6. Family lens: the G2 arms become a first-match witness table inside ONE derived fact on the P x landmark product (where a start can lie relative to a landmark occurrence); reach-back is an unlock.

**D151 addendum 7 — branches must COMPOSE (manager, 2026-10-11, session 106; lane rincensus, docs/dev/lanes/rincensus_report.md).** Under addendum 6's common L, the per-branch G2 verdicts must compose. Fixed width is a WEAK arm: mixed widths, or a fixed branch beside a strong one, are unsound (`(?:aq|[abq]{5}q)` on `bbaqbq` answers (2,4), truth (0,6); 372 wrong / 71,394 shaped checks, 0 with the rule). RULED: every branch is STRONG (L's bytes cannot occur in it; or factor-free and border-free; or width 0), OR every branch has fixed width and all widths are the SAME. Census at F=2, strict reading: outside loglines/ipv6 and altwide/sfx-*, 6 LIVE bench patterns (~2.43 ms upper estimate, 2.30 of it loglines/ipv4) and 79 LIVE corpus patterns. G3 as written declines altwide/sfx-* (its L is the byte today's handoff scan already keys on, ratio 1.00), although its twin wins -93% (exact start against a handoff window): G3's comparator is open, see [ENG-TACTICS].

## D152 — Why pcrec uses first-match decision tables (the standing rationale; Frank asked for it so tables are built for a reason, not by fiat; 2026-10-06)

A decision table is an ordered list of rows, each a predicate over facts plus an action; the first row whose predicate holds and is not denied executes; the last row is always sound. Its purpose is to make a choice the compiler makes ONE artifact that can be inspected, checked and extended, instead of logic dispersed through control flow.

**Advantages.**
- **Explicit precedence:** row order is the priority, written and reviewable — not an accident of which `if` runs first.
- **Checkable totality and reachability:** prove a fallback row always exists, find rows that can never fire, count each row's population (K35).
- **Shared machinery once:** deny flags, `*_WHY` stamps, `--list-axes` listing, tracing, hit counters and `--tune` positions attach per row. Dispersed sites re-implement them and drift — the 2026-10-06 survey (docs/design/decision_families_survey.md) found exactly that: deny bits missing from the `rx_info` mask at ad-hoc sites, "why" stamps rebuilt from side flags, a listing and a stamp disagreeing on the same decision.
- **One predicate, one definition:** dispersed sites re-derive the same condition in different words and diverge (the survey: one condition in five wordings; five tie rules for one pick).
- **Composable soundness:** each row needs only its own argument (predicate ⇒ action valid); first-match plus an always-sound last row gives the whole table's correctness.
- **Cheap extension:** a new mechanism is one row and a predicate, not a hunt for every site (K84/K89: sites selecting a row by name string).

**When a table is the wrong tool:** a single yes/no; a choice that is really a cost comparison across all options (an argmin is a planner, not first-match — D151 avoided that); anything evaluated per call in the matcher at run time. **Costs:** one indirection; a refactor that must be proven no-mover; overlapping predicates can hide order subtleties, so the order itself needs review.

**The test** for building one: does the choice have several options, interacting preconditions, and attached machinery (deny/stamp/listing/trace) on every outcome? If yes, a table is cheaper to get right and to keep right. Related: memory `pcrec-decisions-as-first-match-tables`, D124, D148, D151.

## D153 — [OPTLOOP] round 3 is SELECTED and runs BEHIND THE REMODEL: refactors first (Frank, 2026-10-06)

**Decision.** Frank ruled round 3's draft selection (docs/dev/optloop/round3_selection.md):
1. **Principle, "don't live in a house we're remodeling" (Frank: "it's ok to focus on the remodel").** The in-flight refactors take priority over round 3 until complete: [START-TABLE] C1-C7 + C5b; then refactor B [DEC-FALLBACK] (which absorbs the prefilter admission ternary, its Q8); and memfn's zero-mover migration steps (R4c/M1 now; the later steps in docs/design/memfn/integration.md §22, e.g. R4g M2 PF migrate, R4h M3 in-loop migrate). A round-3 row that touches a site under remodel sequences AFTER the refactor that owns it; remodel work has priority for lane slots.
2. **Overlap column.** round3_selection.md's table gains a "remodel overlap" column (the draft missed this direction), filled by the manager: 3a-1 -> refactor B; 3a-2, 3a-3 -> none; 3a-4 -> likely refactor A (confirm at its twin step); 3b-5 -> A + memfn (gated); 3b-6 -> A + memfn; 3b-7 -> B; 3b-8 -> memfn M3 (R4h); backups per row.
3. **Q16 ruled.** [NULLABLE-ANCH] may run now (B's site is not under construction; it is one predicate, B later folds the corrected predicate); [CTX-PREFILTER] waits for B. Net runnable now: [ART-POSS-ARMS], [ART-TRAIL-ELIDE] (after POSS-ARMS), [NULLABLE-ANCH].
4. **Procedural questions.** Kanban rule YES (skip a gated row whose gate has not cleared, pull the next ungated one, never wait). The 2+3 batch gate pins on whatever is alpha-accepted; un-landed gated rows move to round 4's gate (YES). K90 + K91 + [OPT-HYB-RESEED-POLICY] (and K83 once sized) are ONE retry-slot row [START-DENSE], gated on C7, with one shared [MEMFN] request and backup B3 (YES). The possessify/G1 reading, [ART-TRAIL-ELIDE] as algorithmic, and [NULLABLE-ANCH]'s predicate-only scope accepted as the draft recommends. [U8-PICK] stays at rank 4 with its remodel overlap marked.
5. [OPT-ENDTERM] is filed as a plan row; the five bench relay questions are recorded as owed to pcrecdev2 (the bench is not contacted).

**Why.** Building a row on a site mid-remodel moves the edit set the refactor's instruments re-derive, and every start-row mover is a one-row addition after C7 (start_table.md §4). The general-mechanisms and forest-for-trees rules say fold first, then add.

**Revisit when.** C7 and refactor B merge (the gated rows open), or round 3's runnable trio drains with remodel lanes still full.

## D154 — K93's fix stays AS BUILT: one possessify verdict per called body, under the join of every call site's context (Frank, 2026-10-07, ninety-fourth session)

**Context.** K93: possessify gave a quantifier inside a subroutine-call target the verdict of the group's LEXICAL follow, but every call site re-runs the body under its own follow (`(a+)b(?1)a` on `abaa`: NOMATCH, where PCRE2 says (0,4)). Frank's direction mid-lane: a non-recursive call should be a call to the group's TEXT, each spliced copy getting its own verdict; shared bodies (recursive, linked) decline; no copies beyond the splice pass's own decision. The lane (k93fix) had already built a different design and never received that message.

**Decision.** Keep the design as built. `src/opt/possessify.c` joins every call site's context (follow / encl / may_end) into a per-group table keyed by group number (0 = root, for `(?R)`), drives it to a fixpoint with context-only walks, and walks each group once under lexical ∪ joined. One mechanism for every call kind, the atomic free discharge included, and no copies, so code size cannot grow. Frank's per-copy design is FILED as [POSS-CALL-COPY], an optimization row that recovers the possessive marks the join gives up in spliced copies. It gets built when a measurement shows those marks cost something (D77).

**Why.** Both designs are sound. The built one is general (no recursion-only clause), validated (critic SOUND-WITH-NITS, fuzz + 10.46 sweep 0 diffs, both boxes' make test green), and costs nothing measurable today: 0 of 12 bench call patterns move, and 1 corpus mark is lost with its answer unchanged. Per-copy is strictly more optimization and needs a pass reorder; that is an optimization question, not a correctness one.

**Revisit when.** [POSS-CALL-COPY]'s trigger fires, or [ART-POSS-ARMS] (which widens the same verdict) needs per-site contexts.

**D154 addendum 1 (Frank, 2026-10-07): `(?R)` follows the SOUND answer.** `(?:b(?R)a|a+)` on `baa` is (0,3), equal to PCRE2 under `NO_AUTO_POSSESS`. PCRE2 10.46's default (1,3) is a PCRE2 bug ("it's a bug"): its auto-possess pass is not call-aware for `(?R)`. This is recorded as U18 and goes upstream through the bench's reporting process (I-133). pcrec builds no mode that reproduces it. Stakes at ruling: 0 corpus and 0 bench rows; only k93.rxt's three cells, which carry PCRE2's default as skipped `under pcre2-auto-possess` lines.

## D58 ADDENDUM 2 (2026-10-08, [MEMFN] R-8 / M7 — the residual text gains ONE kit site token; still no callback)

**Context.** M7 migrates N7, the residual's byte-wise span compare (`<prefix>_span_match[_caseless]`), into the kit (D146/D147). The kit renders code, but the residual is text that `src/enc/` owns (enc.h, "WHY TEXT AND NOT A CALLBACK"). The m7scope lane proposed a render CALLBACK passed into `pcrec_enc_emit_defs`. The kit session recommended a no-callback form instead (responses.md, lane/memfn-m7 a5b017ea, Q-R8-3).

**Decision (manager, under D58 item 3's delegated seam path).** Take the NO-CALLBACK form:
1. A backend's residual text may carry ONE kit site token where a delegated loop sits. Besides `$`, it is the only special spelling `pcrec_enc_emit_text` recognises. It is spelled so that ordinary C cannot contain it, and its "no other occurrence" rule is checked as `$`'s is.
2. Beside its text, a backend exports per-entry SITE DATA: the fold kind (none / ASCII / UCP), the fold hook text and the failure statement text. This is data, not code. Prefer a keyed side table to a new `PcrecEncEntry` column (`-Wextra` initializer risk).
3. The gen layer reads that data, describes the site to the kit, and passes the rendered strings into `pcrec_enc_emit_defs`, which substitutes them as it substitutes `$`. Data flows enc → gen → kit → gen → enc. `src/enc/` never calls up and never includes a kit or gen header.
4. The backend keeps everything else: the signature and braces, the `return`, the fold function and its table, and every comment and declaration. A backend whose compare is not byte-wise (utf8's caseless per-character walk) simply does not use the token.

**Why.** The backend stays a string plus data, so a backend author still writes C, not emitter code. The third-encoding recipe stays inside `src/enc/`: a new backend adds text, a site-data row, and its table row, all in this directory. A callback would invert the layer order (enc calling into gen/kit) and give a backend a code dependency the seam exists to prevent.

**In the same change (M7's REPLACE commit):** enc.h's "WHY TEXT AND NOT A CALLBACK" paragraph and the third-encoding recipe gain the token and the site data; `src/enc/CLAUDE.md` likewise.

**Revisit when.** A backend needs a delegated site that is not one contiguous statement (then a second token or a structured placeholder is the question), or N7U (utf8's per-character caseless compare) migrates and needs a decode hook.

## D155 — [MEMFN] R-9, the SIMD design pass: Q-R9-1..9 ruled (Frank, 2026-10-08, hundredth session)

Ruled with the kit session (pcrecdev3) on R-9's question list (`memfn/docs/responses.md` at the lane/memfn-m7 tip; design on lane/memfn-r9 @ fbc4a410, panel r9 + follow-up r9fu). The manager relayed it to Frank and he confirmed it 2026-10-08.

1. **Q-R9-1** — resolved by D144 addendum 4 (SIMD verdicts come from pcrec-bench runs on each form's hardware).
2. **Q-R9-2** — a SIMD level is judged on EVERY bench box that runs it: a loss anywhere blocks the level, and a win somewhere is required. Rows may land first as CANDIDATE behind the OFF switch. This is the reading of D147 addendum 13 (preliminary until now).
3. **Q-R9-3** — pcrec states plan_pos2.
4. **Q-R9-4** — "fastest wins": code space is never a SIMD named benefit; the bar is measurably faster only.
5. **Q-R9-5** — a later SIMD loss never blocks a scalar change.
6. **Q-R9-6, the FLOOR RULE** — SIMD-on = SIMD-off plus CPU-guarded blocks only; compiled without the feature it is byte-identical scalar; checked by C18. **AMENDMENT (Frank):** no `#if`/`#ifdef` inside function bodies. The SIMD choice lives at FILE SCOPE (per-level `static inline` helpers selected by `#if`), and the body makes one plain call. The SIMD-off artifact routes through the helper too — a one-time, measured byte move and abi event — so the floor rule stays exact. This goes into the next R-9 design revision.
7. **Q-R9-7** — one deny per (form, width), carried by one `--memfn=` flag.
8. **Q-R9-8** — a dependency on libgcc's ISA cascade is allowed, guarded and stated in the spec.
9. **Q-R9-9** — the D84 size caps exclude guarded SIMD bytes; each row carries its own bound instead.

**Facts recorded with it (kit):** every batch-1 site already calls glibc `memchr`, so SIMD batch 1 is narrowed to the fused pair search (fn-pair). gcc 15.2 rebuilds `set1` broadcasts at every function entry, even from a `static const` (r9fu); [MEMFN-ENTRYSINK] is corrected accordingly.

**Filed with it:** [MEMFN-RTDISPATCH] (plan.md, under [MEMFN-ENTRYSINK]), runtime dispatch, not scheduled.

**Revisit when.** The first SIMD batch's bench verdicts arrive (Q-R9-2's every-box rule meets real data), or a hot-loop SIMD form exists while more than one architecture is selected (then [MEMFN-RTDISPATCH]'s trigger).

**D155 addendum 1 (Frank, 2026-10-08, confirmed to the manager): Q-R9-10 and Q-R9-11.**
- **Q-R9-10, shape (c)** (raised by the D155 design revision, lane/memfn-r9 @ c0b61c16). A delegated function is written ONCE, and its whole body is the `#if`/`#elif`/`#else` chain, one helper call per arm. An intermediate shape (b), a file-scope ALL-CAPS level macro `<PREFIX>_<FN>_LEVEL`, was ruled and then superseded the same day; it is not the rule. **This amends item 6's "no `#if` inside function bodies" to: "A function that does work never contains `#if`. A selector function's whole body may be the `#if` chain, one call per arm, and nothing else."**
- **Q-R9-11** (kit-decided). The frequency class becomes a `freq` column in `DELEG_SITES`, built only when [MEMFN-RTDISPATCH] triggers, not an `MF_P_INLOOP` policy flag.

Text: `memfn/docs/responses.md` (lane/memfn-m7 tip).

**D155 addendum 2 (Frank, 2026-10-09, session 101): SIMD bytes are neutral to SIZE DECISIONS, and REPORTED, but have no aggregate cap.** This reaffirms Q-R9-9 and extends it to RQ-3's scope.
- **Neutral.** Every reader that takes a SELECTION decision from emitted length reads `len_uncut − simd_guarded` through one helper: the VM entry-shape knee, the `fit_rungs[]` size measurement, the size term, and the size-quoting stamps. Turning SIMD on therefore moves no rung, ladder step, engine or stamp value. A SIMD-on vs SIMD-off comparison measures the SIMD form and nothing else, and the floor rule (SIMD-on = SIMD-off + guarded text) holds by construction.
- **Reported.** Every artifact stamps its guarded byte count, so the real size is never invisible.
- **No aggregate budget.** Frank: "simd is generally a fixed overhead unlike e.g. dfa state explosions." The guarded total is at most the per-row bound (Q-R9-9) times the number of SIMD sites, and the kit already bounds the site count (DELEG_SITES' use ceiling). A separate guarded-bytes budget would be an unmeasured tuning constant guarding against a growth law that does not exist. In its place is a CHECK: the stamped total is no more than the sum of the per-row bounds over the rendered sites.
- **Revisit when** a SIMD form's size grows with the pattern (per-pattern tables, unrolls keyed to a width the pattern sets) rather than per site, since that would break the fixed-overhead premise. Also revisit if gcc compile time on SIMD-on artifacts shows a measured cost.

**D147 addendum 14 (Frank, 2026-10-09, session 101; recorded after D155 for append order): N7U is RETIRED, and the kit is ENCODING-BLIND (memfn R-12 Q-R12-3).** N7U, utf8's caseless span compare `u8_defs_bref_ci`, the encoding residual `<prefix>_span_match_caseless` under `-e utf8`, leaves the site manifest by ruling, as N6 did (addendum 12).
- **The rule** (into integration.md §R4.3.4 beside Q-R10-11): a walk whose unit is the encoding's CHARACTER, with a decode on either operand, belongs to the encoding. Its byte-domain sub-loops are kit sites. Frank: "Kit shouldn't, now at least and unless strong counter evidence emerges, know about encoding. Best I could say would be a passed lower() type encoding function but then what role is memfn playing?" The kit's role is rendering byte-domain loops from proven facts, the place a SIMD layer can pay. A callback-per-unit contract would host the encoding's logic and leave the kit nothing to optimise.
- **Why this site is special.** It is the one compare against text known only at RUN time (a backreference's capture, a `${name}` value; both share `span_match_caseless`) under a multi-byte encoding, where folds change length (`ſ` 2 bytes -> `s`, U+212A 3 bytes -> `k`). Compile-time caseless literals and classes are not affected: the fold closure lowers them into the automaton, and the kit sees only single-byte or two-member-cube positions.
- **Filed, not built (D77):** an ASCII/single-byte-fold fast path inside `span_match_caseless`. When both spans are ASCII, the compare is a masked byte compare, which is the kit's run-compare form. That is the byte-domain sub-loop the rule makes a kit site. Trigger: a measured bench or corpus cell where a caseless backreference or variable under utf8 costs time.
- **Revisit when** strong counter-evidence shows a character-domain compare the kit could render better than the encoding without becoming encoding-aware.


### D155 addendum 3 — the emission shape is a GUIDELINE, not a hard rule; composable body pieces allowed (Frank, 2026-10-11, session 108, on R-17's Q-R17-2)

- **Ruling (Frank):** "those kit emit restrictions were for when kit simply was choosing one fn or another. I'm not sure they apply. They were more guidelines or goals than hard rules. Also, it might be that kit emits lower level instructions into the body that compose to the result rather than a function that handles the whole effort. Each lower level function definition might have ifdef inside it to guide its implementation. That said, if the code can be neatly put into a function then that works too and I agree with A. Consider that the start position queue idea might need local storage and therefore might need the kit function to access it or even decide if it should be emitted or not. So the kit can emit code into the body but should avoid ifdef code there. One method is to encapsulate a arch-versioned function in the header but there may be others."
- **What stands:** NO `#if`/`#ifdef` in the code the kit emits into a function BODY. Architecture choice lives inside lower-level helper DEFINITIONS (an arch-versioned helper in the header is one way; others allowed).
- **What relaxes:** item 6 / Q-R9-10's single-call shape (one selector whose whole body is the `#if` chain) was written for the fixed-choice era; it is now a GUIDELINE. The kit may emit composable lower-level pieces into the body, and may emit and own LOCAL STORAGE the body needs (e.g. the stateful forms' start-position queue / carried mask, D161 addendum 2) — including deciding whether it is emitted at all.
- **Q-R17-2 RULED: (A)** — one routing event, where the code fits neatly in a function; composable body pieces are allowed where it does not. Timing per the manager's advice: after the kit's follow-up measurement and the D161 window-search design, so the PF sites move once.

### D155 addendum 4 — kit search code = readable BODY TEXT over a small per-WIDTH set of PRIMITIVES (Frank, 2026-10-12, given to the kit directly; filed by main from the kit's relay, lane/memfn-r17 cbf0d27e)

- **Direction (Frank):** "i like your idea of a set of primitives to be used in the body. it provides a lot of flexibility to customize the solution."
- **Shape (kit's proposal, adopted):** per width (32/16-byte vector, SWAR word): a vector type, `load_vector` (owns byte order), the term masks eq / cube / range, `first_lane`. Defined ONCE per file in a guarded shared helper block keyed to the abi and a helper-set version (K80's ABI-block precedent), because artifacts in one translation unit share an architecture but use several widths, and SIMD-on / SIMD-off artifacts may mix in one file. Forms compose the primitives in the body; the architecture lives only in the primitive definitions; helper names carry a reserved kit stem.
- **Manager notes:** consistent with addendum 3 (composable body pieces) and D157 (main describes facts; the primitive set is the kit's method, so pcrec's site fields never name a primitive). The shared block is emitted scaffolding: it lands in R17-a (the no-mover seam) and any byte it moves is a pcrec abi event in the same commit (D146/D147, memfn/CLAUDE.md). **Correction (kit rev 2.3, 2026-10-12): the block is emitted only on USE, so it first appears in R17-b (inside R17-b's abi event), not R17-a; R17-a stays a zero-mover. Per-width sub-blocks (W8/V16/V32; a SIMD-off artifact carries W8 only); the helper-set version key is DROPPED (K80's valued guard already rejects a mixed-abi TU).**
- **Addendum 4.1 (Frank, 2026-10-12, to the kit; relayed, lane/memfn-r17 latest):** "i like your hide behind primitives idea. ultimately its a performance issue and avx512 does handle them extremely cleanly." A STATEFUL FIND's body contract is a queue-style `next_candidate(&state, lo)`; each width implements the state behind it (carried mask, position ring, or another form) in the addendum-4 primitives. Which form is a per-width, per-box PERFORMANCE choice and never changes the body. AVX-512 fits as a later width row behind the same interface; it stays UNFILED until requested, verdict on the targeted hardware (D144 addendum 4; memory pcrec-bench-box-cpu).

### D155 addendum 5 — runtime ISA dispatch is a COMPOUND-CONTROLLER fact (Frank, 2026-10-17, given to the kit directly; filed by main from the kit's relay, lane/memfn-r23 responses.md)

- **Ruling:** when `[MEMFN-RTDISPATCH]` triggers, each ISA level is a separate target-attributed PART (gcc compiles one ISA per function body; per-function `target()` lets one artifact carry several levels). The controller works out which level runs, and the facts decide which part is chosen. A one-shot search pays the feature check per call (Frank: "search can pay the cost", ~0.44-0.59 ns on Linux x86, `docs/design/memfn/linux_results.md`). The iterator keeps the decision in its caller-held state (D165), "where intercall data is saved", so repeated and inter-call use pays no repeated check. The decision is NEVER an artifact static (match_api.md §5.3). No new caller struct, so NOT an [IFACE-PUSH] item. The SIMD-off artifact stays portable C; the dual-ISA artifact is a SIMD-on form with a scalar floor.
- **Context:** grid2 shows SWAR has its place, and one artifact must eventually carry SIMD and non-SIMD forms. A predicate on the SIMD rung inside the cascade was weighed first and dropped once it was clear that one function body is one ISA and a target-attributed helper is not inlined into a default caller.
- **Trigger unchanged (D77):** more than one architecture selected for runtime support AND a hot-loop SIMD form. NOT scheduled.
- **Consequences:** B4's cascade keeps its rung guards a general predicate list (not `reach` alone), so an ISA term later is a row, not a remodel. Cross-reference: D163's part-layout (compound_entries.md rev 4) — an ISA level is one more part the controller selects among.

## D156 — Search is LOCATE × FINISH; [OPT-REVEND] is designed in that frame with a full D6 panel before any build (Frank, 2026-10-09, hundred-and-second session)

- **The rule (Frank: "look for the general rule to expand. We have dfa prefilter then vm now. This is the same but the prefilter is reverse").** Every search is two independent choices. LOCATE: a DFA walk, defined by its seed and direction, that yields the match span or a bound on it (forward from `search_from` then reverse for the start — today's DFA route and the hybrid's prefilter; reverse from the subject end — [OPT-REVEND]; reverse+forward from an inner landmark — [ENG-TACTICS] reverse-inner). FINISH: compute what the locate step left unknown (nothing when the span is exact and no captures are needed; an anchored forward DFA run when the end is still undecided; the VM over the exact span when captures are needed — today's hybrid finisher; a VM search from a lower bound when the locator is inexact — backreferences, a collapsed prefilter). The hybrid is forward-DFA × VM-over-span; REVEND with captures is reverse-from-end × the same finisher, so its "stage 2" is not a separate mechanism.
- **Consequence for the start table.** A locate row hands a TYPED result (exact span / span with end undecided / lower bound / nomatch) and a separate first-match FINISH table chooses the finisher from that type and the capture need — `where_to_start.md` §1.1's (landmark, scanner, mapping, verifier) contract made into two tables. Existing members (the hybrid prefilter, K82's handoff, the offset tables) are surveyed as locate rows (sibling-of-a-family lens).
- **Frank's other points this session, folded in.** Without captures the walk alone answers: for `\z` the answer is (s*, n); for `$`/`\Z` the seed that reached s* is the end, and a forward run is needed only when both seeds reach it (form C, walk-only). A fixed-width pattern's span is fully determined by the end. W1's forward pass is the same redundancy. Q1 (REVEND before W1) is decided by revrev's numbers, not a prediction (revq1 measured form B 1.4-1.55x slower than W1 on matching bounded tails).
- **Process.** revrev (rev 2, walk-only twin and timing) finishes as briefed; a fresh opus design lane then writes the locate × finish design; a FULL D6 panel reviews it before any `src/` change.
- **Revisit when** a locator appears whose output is not expressible as one of the typed results.

### D156 addendum 3 — [START-LANDING] Q1: build Λ; DFA tagging is its own row (Frank, 2026-10-09, session 103)

- **RULED: build Λ (the one-character fact) as `landing`'s admission.** The exact condition is not built here. Frank: "if you don't want to crack open the dfa i agree. primarily because once we do, we might also look at 'tagging' states that clearly show a capture group and thats a bigger fish."
- **The framing that settled it** (Frank's): a DFA failure-and-restart is the same restart a VM's attempt loop makes. It is folded into one transition, so the scan never passes back through idle and the recorded landing goes stale (`ab` on "aab"). Λ is the class where every restart passes through idle. The general form tracks restarts INSIDE the DFA, i.e. tagged-DFA start tracking.
- **Filed:** [ENG-TDFA] (start tags + capture tags, unscheduled). It subsumes [START-LANDING-EXC]. When built, its start half replaces Λ's admission predicate in place: same `landing` row, same record, no parallel mechanism.

### D156 addendum 4 — [START-LANDING] Q2: the post-loop skip; optimize the happy path (Frank, 2026-10-09, session 103)

- **RULED: the skip as designed**, with Fix A recorded and the hostile-input cell standing. Frank: "we 'tolerate' invalid utf but i don't want to enable it. invalid subjects simply don't match... the purpose of the approach is that its faster assuming the caller has clean data", then "I accept it as is. utf comes with certain costs. i would like to note to the implementation to try and optimize the happy path."
- **Why a guard at all:** without it, `landing` reports an ill-formed byte INSIDE a match (utf8 `.` on `C3 61`: (0,2) where today and PCRE2 give (1,2)). The guard enforces "an ill-formed sequence matches nothing"; it adds no tolerance.
- **Q3 RULED (same session): agree.** RECOVER asks carry a HAND, FINISH's `CandSel.hand` filter applied to one more slot, spelled as the product's masks (EXISTS vs WINDOW). The rows that answer without walking take only EXISTS. Whichever of [START-LANDING] and locate_finish L2.2 lands second builds it, keyed on the path derivation.
- **Q4 RULED (same session): `end-minus-width` before `landing`**, by dominance: identical answers on the overlap (7.89 M cells), strictly smaller needs. Frank found the question answer-free ("they're the same picture"), so an order that changes no answer and no measured cost is the manager's call, not a question.
- **The implementation note** (start_landing.md §9 Q2) binds SL2: nothing in the loop; a cheap well-formed check; no guard under `-futf-check`; a no-guard timing arm; BOUNDARY vs DECODABLE START named apart in the seam vocabulary.

## D157 — memfn RQ-2 states RARITY AS A RANKED ARRAY, not a second pick (Frank, 2026-10-09, hundred-and-second session)

- **Ruling.** Frank: "that field feels specific. are we proscribing a method when we send the pick2 field? ... what if we sent an ordered array of N possible choices and it could pick2 or whatever it needed?" Then: "i like the general approach". This amends D155 item 3 / Q-R9-3 (a). pcrec does NOT send `mf_pred.plan_pos2` (a second filter position chosen by pcrec with a pcrec-side distance rule). It sends the site's candidate positions, rarest first, each with its prior rate: `rank_n` (0 = no facts), `rank_pos[MF_RANK_MAX]`, `rank_ppm[MF_RANK_MAX]`, appended last in `mf_pred`, under one MF_SITE_ABI bump.
- **Why.** D146's boundary is that pcrec states FACTS and the kit chooses FORMS. Rarity order and rates are facts; any rule about which or how many positions to use is a method, and choosing methods is the kit's job. The contract carries the facts only and implies no use of them (Frank, same day: "lets try not to presume the method that will be chosen- thats memfn's job"). pcrec's own scalar pick (KA) is unchanged. The [U8-PICK] utf8 prior will improve the ranking with no interface change.
- **Contract details.** `MF_RANK_MAX` is a declared limit with a stated derivation. Entries past `rank_n` are never read (no presumed values). Zero pcrec movers SIMD-off and SIMD-on until a kit row consumes it.
- **Revisit when** a kit form needs a fact the ranking cannot express (e.g. joint pair rates, which [OPT-REQPOS] showed are not products of marginals).

### D156 addendum 1 — build order after the locate × finish panels (Frank, 2026-10-09)

- **Q1′ RULED: REVEND before [START-LANDING]** ("i agree with you. bird in the hand. revend"). The order is L0 (the no-mover path derivation + folds, docs/design/locate_finish.md rev 2.1 §5), then REVEND's L1 + L2. [START-LANDING] gets its design pass in parallel (§7.3's RECOVER placement: `pinned`, `landing`, `end-minus-width`, `reverse-pass`) and enters the next [OPTLOOP] round ranked by its measured estimate.
- **Q2 RULED: stage 2 IS BUILT with stage 1** (Frank: "wait but it should be built. we can create some patterns for it"). This overrides the FILED leaning. The REVEND build carries stage 2: the reverse-from-end locator on the capture/VM route, FINISH's VM hat over the walk's span. Its conditions are the panels' LR-S3 (ENDSET never reaches VM verify-at) and LR-S4 (the RETRY path unreached on exact hybrids, asserted by the twin). The population is CREATED: capture-bearing end-pinned corpus patterns (e.g. `(\d+)$`, `(\w+)\.txt$`, `(\s*)\z`, lazy and alternation tie shapes), with libpcre2-verified expectations, plus bench wishlist entries for long-subject cells.

### D156 addendum 2 — the stamp rule is GENERATED from the path (Frank, 2026-10-09, session 103)

- **locate_finish §8 Q3 RULED: agree** (Frank: "q3. agree"). The stamps of the LOCATE × FINISH slots are generated from the path derivation (`docs/design/locate_finish.md` §2.7). A slot ON the path stamps its selection. A slot OFF the path stamps its ABSENCE. The locator is named once, from the path. This is the STANDING rule for every future path-changing locator (`empty`, `rev-end`, [START-LANDING]'s RECOVER rows, rev-inner), not a `rev-end` table. There is no new `RX_LOCATE` stamp, and REQ_WHY stays at four tokens (presence is asked, LR-G6).
- **What it moves, taken deliberately:** F-12 (the `empty` body's `RX_END_WINDOW`, population 0) and LR-G8's `FIN1` on `caller ⊓ empty`. The latter moves the 53 corpus `empty` artifacts' `_match` to `return 0` and gives `RX_DFA_MATCH` a third value. Both land inside REVEND L2's abi event. The bench inbox note names the new value for the adapter's closed enum and `selfcheck.py:3707`.
- **Relation to [STAMP-REVIEW]:** this confirms that row's interim note. Whether stamps survive at all is still [STAMP-REVIEW]'s question. If they move into `rx_info` sections ([RXINFO-REMODEL]), the same path derivation generates them.

## D158 — Optimizations never reduce any pattern's ability to complete (Frank, 2026-10-09, session 103)

- **The rule (Frank: "optimizations can't reduce the ability of any pattern to complete").** For every pattern, subject and caller budget setting (step, work, frames, trail), if the build with an optimization DENIED answers, the default build answers too. An optimization may turn a give-up into an answer (ONE_WAY). It may never turn an answer into a give-up. This is a correctness property of every optimization, not a documented trade. A violator is a defect (a K row), never an allowance entry. Answer identity under unbounded budgets is unchanged (D47.3).
- **locate_finish §8 Q4 RULED: agree (lfre2's form).** ONE preamble sentence in `docs/spec/tuning.md` §2 states the rule above for a caller's budget. It also covers the rows with no deny (RETRY `exact`/`clamped`/`retry-anchored`, checked by the twin, LR-S11). Each ONE_WAY row that has a deny gets a per-entry MARKER. This lands with [GIVEUP-DIFF] (GIVEUP1 made direction-checked, LR-G5), worded as D148 Q6's.
- **Consequences.** (1) GIVEUP1's direction check is the rule's gate. Its budget-ladder arm covers every budget kind, not only steps. (2) The rule has one KNOWN violator, filed as K102: possessification's WORK charge. `tuning.md` §2.1 and `limits.md` §7 describe it as a two-way trade, and those sentences become wrong when K102 is fixed. (3) A future optimization that moves cost from one budget to another must charge no more on any budget than the denied build does. That bound is part of its design, not something to find out after landing.
- **Revisit when** an optimization's value REQUIRES charging more on some budget than the denied build. Then the rule needs a caller-visible exception, which is Frank's call, not a lane's.

### D158 addendum 1 — K102 accepted for now; the single effort budget is filed (Frank, 2026-10-09, session 103)

- **Accepted rule-breaker:** K102 (possessify's re-categorization of steps into WORK) stays as shipped for now. It is the ONE accepted exception to D158. [GIVEUP-DIFF]'s direction check may carry it only as an exact-key allowance CITING K102, never as a count or blanket allowance. Any other violator is still a defect.
- **Why not fix it inside the two-counter model:** measured on K102's witness, the effort is conserved (1,194 off vs 1,199 on) and only its category moves. Any fix inside two separately tunable counters is a per-optimization special case. Frank: a single budget may be the better usability choice regardless ("explaining the 2-3 budgets someone has to dial in and why is tricky"), as an abstract effort counter with per-piece weights as the dials. Filed as [EFFORT-BUDGET], unscheduled, study first ("someone needs to game this out").

## D159 — Encoding scope: non-UTF byte encodings are OUT of scope; other UTFs wait for a consumer; [ENC-DATA] cancelled (Frank, 2026-10-09, session 103)

- **Byte encodings are out of scope** (Frank): "all byte encodings would simply be translation layers completely outside the pcrec compiler... the whole exercise of a byte encoding is out of scope for this project. perhaps some pcrec-encoding project can take it up." A translator rewrites a pattern in another byte encoding into pcrec's own (`\xNN` literals, caseless letters expanded to explicit classes, `\w` to explicit byte sets). Latin-1 is already `byte` plus the UCP byte tier's Latin-1 fold. A limit for that project, not pcrec: a non-self-synchronizing multi-byte encoding (Shift-JIS, GBK) cannot have its unanchored start alignment fixed by translation.
- **Other UTFs (UTF-16/32) are unscheduled.** Trigger: a concrete consumer, e.g. a UTF-16 runtime (Java-like) wanting a native matcher. The code-point data (UCD-derived) is already encoding-independent. The new work would be seam rows, plus, for a native 16-bit code-unit subject, an engine-level design event: every emitter assumes an `unsigned char *` subject with 256-entry class tables. The three sites that read code-point bitmaps as bytes (`encoding_data_layout.md` §2.3) are what such an effort revisits first. Hence NO "pcrec encodings are ASCII-compatible" declaration (that note's Q6): UTF-16 is not ASCII-compatible at the byte level.
- **[ENC-DATA] is CANCELLED** ("i don't see the use case as i had originally, dimly, percieved it"). `docs/design/encoding_data_layout.md` stays as the reference map a future UTF effort starts from. Its §7 questions dissolve: Q2's motive is gone (`latin1` can never be a registry encoding, so `encode-latin1` keeps its name); Q5 (authored vs generated shipped utf8 prior) moves to [U8-PICK], whose layout is settled either way (a `cpfreq ... when utf8 via encode-utf8` block in the default analysis). Not filed: the measured `core/findings.c -> enc/enc.h` layer back-edge, a hygiene item for whoever next touches that code.

**D147 addendum 15 (Frank, 2026-10-11, ruled directly to the kit on Q-RQ4-1, "Ok. I agree"; recorded by main at the end of the log for append order; kit notice in memfn/docs/responses.md 46499759).** KB (`vrun-kb`, the second ranked filter position) stays ON by default. RQ-4's tier-U reading (slot20, dev box zen4, MEASURED-UNOFFICIAL) showed KB winning large (to -92%) but losing small (+2..11%, +0.1..0.7 ns) in 179 of 1,396 comparisons, in the dense-hit and short-span regimes, so rankuse §6's "never loses past the floor" rule is not met. Those losses are NOT final. Each vrun hit is checked three times today: the filter; a full scalar run verify; and, on the DFA route, the DFA re-stepping the run from state 0. The kit trims the verify to the run positions the filter did not prove, then re-times the losing regimes (R-14). The "two positions" default is labelled MEASURED-UNOFFICIAL (zen4) until a bench verdict on the target hardware (addendum 4). Out of scope and logged in ideas.md: N >= 3 positions (a mask-is-verify run), and handing the DFA the post-run state (a pcrec-side change).

**D147 addendum 16 (Frank, 2026-10-11, ruled directly to the kit on Q-R14-1, "agree"; kit notice on lane/memfn-r15 a99e60e6).** KB (`vrun-kb`, the second filter position) is rendered at w32 ONLY; w16 filters on KA alone. Evidence (slot21, dev box zen4, MEASURED-UNOFFICIAL): with R-14's padded+trimmed verify, KB's value at w16 shrinks to throughput 133 W / 59 L, while w32 still wins. Kit-local, and SIMD-off byte-identical, so no pcrec abi event; the `vrun-kb` deny is unchanged. Supersedes addendum 15's "KB stays ON by default" for w16 only. Official verdict: the bench on the target hardware (addendum 4).

## D160 — The shipped utf8 byte-rate prior is AUTHORED and script-neutral (Frank, 2026-10-11, session 107)

**Decision.** The default analysis's utf8 prior (the `cpfreq ... when utf8 via encode-utf8` block in `src/findings/default.rxt`, used when no `--analysis` is given) is AUTHORED from UTF-8 STRUCTURE, not generated from an exemplar corpus. Frank: "the issue from generated to me is that it depends on the data. Chinese is different than Egyptian." A generated default would bake one corpus's script mix into every user's pick.

**Shape.** Rates follow the encoding's structure, never a script: ASCII keeps today's rates; continuation bytes 0x80-0xBF are rated common (present in every non-ASCII character of every script); lead bytes get structural shares by sequence length, not by script. Deployments with a known text mix generate a NAMED analysis from their own exemplars with `pcrec-analyze` (D83 independence applies there). The u8pick0 caution stands: the scratch structural prior made mixed-ascii x1.34 worse, so the authored shares are checked on mixed ASCII/non-ASCII cells before landing. An abi event when built.

**Revisit when.** A measured cell where the structural prior picks worse than the byte prior on text of the kind the default is meant for.

**D160 addendum 1 (manager, 2026-10-11, session 107; evidence lane lrmisc, docs/dev/optloop/lossreview/misc.md §3).** The prior's SHAPE decides it; measured by compiling all 76 utf8 cells under six scratch D160-shaped priors (stop counts, compile-side). An "equal share over a class's lead bytes" prior REGRESSES lit-cyr-run x24 (152k stops) and nfc-pair/1ch-2b/plus-2b x1.5 — D160's revisit trigger would fire on that shape. A prior ORDERED BY SEQUENCE LENGTH (2-byte lead > continuation > 4-byte lead, non-ASCII mass >= ~20%) fixes the six pick-defect cells (sharp-s, offset-at-head, 1ch-4b, qnt-bounded-4b, mixed-ascii, ci-ascii-control) with zero regressions on the other 62; at 5% non-ASCII mass the CJK 3-byte cells regress x2.5. Still structural and script-neutral (D160 holds). The build's acceptance floor is misc.md §3.1's stops table.

## D161 — memfn's remit is EVOLVING; its first defined category is "search for the window", fed by SPANS + a frequency table (Frank, 2026-10-11, session 108)

- **Ruling (Frank, on [PRIOR-COST-UNIFY] Q1).** Not option (i) (pcrec keeping prices of the kit's forms). The real question is the line between pcrec and memfn. memfn's remit is EVOLVING: it began as fixed routines ("search for a class span", memcmp++), then proved it can do bespoke work (testing inner bytes). It is not choosing among fixed routines; it BUILDS BESPOKE FUNCTIONS, and for that it needs DATA. Define its role per category, recognizing the role may change.
- **The category for this request: "search for the window".** pcrec provides:
  1. **A list of SPANS.** Each span is an ARRAY OF CLASSES (one byte set per position), with a **move-back** number: how far to move back from the span's beginning to the window's beginning (a prefix is 0; an inner span might be 7). And an **overshoot** number: how far that move-back might overshoot the match beginning.
  2. **A frequency table** (the byte-rate prior / findings data).
  The kit builds the window search from these. Which span, which positions, which form, and when a span is worth using are the kit's.
- **Not in this request:** whether the same operation also does the subsequent LOOK FORWARD (verifying the rest from the window). Frank is still deciding; if it happens, it is a separate request.
- **Consequences (manager):** D146/D157's facts-only line, generalized from one ranked array (RQ-2) to the whole window search. pcrec's side of [PRIOR-COST-UNIFY] becomes ONE producer of span facts (today's offset-set walk, the run window, the handoff landmark's K, set-leads and the req pick each derive a piece of this); the decisions that choose among spans move to the kit. [PRIOR-COST-UNIFY] rev 2 is PAUSED pending the re-scope.
- **Revisit when** the look-forward decision is made, or a window search needs a fact a span list cannot express (joint rates across spans; an unbounded move-back).

### D161 addendum 1 — variable gap between spans: forward search for the tight span's class (Frank, 2026-10-11, session 108; CORRECTED the same evening)

- **Ruling (Frank):** for `\d+.*#` — span 1 (`\d+`, the tight window) has no rare target, span 2 (`#`) is rare but the gap between them is UNBOUNDED, so span 2's hit cannot bound where span 1 lies — "the right choice is just a forward search for the class" (span 1's digit class). The anchor-then-refine policy (scan the rare span, then search a BOUNDED region for the tight span) applies only where the distance between the spans is fixed or bounded.
- **Correction:** the first version of this addendum attached Frank's sentence to R-17's Q-R17-1 (the dense `[a-z]`/`[0-9]` find-all case). That was the manager's misreading; it was relayed to the kit and is withdrawn there too. **Q-R17-1 and Q-R17-2 are both UNRULED.**

### D161 addendum 2 — R-17 Q-R17-1: ADAPTIVE, and a STATEFUL fast form (Frank, 2026-10-11, session 108)

- **Ruling (Frank):** "I like adaptive. But also, this depends on how the fast form is implemented. If it preserves its data between candidates it might be faster. Say we have the truth vector I mentioned and we save it. Or we have a circle queue of potential positions and we exhaust it before the next simd search."
- **Reading (manager):** the dense-regime loss (up to 24% at 300k ppm find-all) is the cost of RESTARTING the fast scan at every hit. A form that keeps what one vector pass computed — the block's match BITMASK (the "truth vector": pop the next set bit per candidate) or a RING of candidate positions drained before the next vector pass — pays roughly one bit-scan per dense hit instead of a restart, and may remove the dense loss rather than avoid it. Adaptivity (switching form on observed hit rate) covers what remains.
- **Contract consequence:** the FIND site needs STATE that persists across candidates within one search call (a per-site state slot in the caller's frame or at file scope — the kit's N2 family), and across calls in find-all the versioned caller struct ([FINDALL-NEXT]/[IFACE-PUSH]) is its home. Ties to [POS-PARALLEL]'s class-vector/bitstream idea.
- **Kit action:** r17r2 designs the stateful forms (mask-carry, candidate ring) and the adaptive switch, and its follow-up grid measures them at the dense controls. The static positive-evidence gate (the earlier option (a)) remains a fallback only if the stateful form still loses dense.
- **Q-R17-2 still unruled.**

### D161 addendum 3 — "search for the window" SUBSUMES the other kit search requests (Frank, 2026-10-11, session 108)

- **Ruling (Frank):** "Ideally the idea of having kit handle 'search for window' subsumes other kit requests. It's a more general form of simple search."
- **Reading (manager):** a plain FIND for a set S is the window search with ONE span of length 1, move-back 0, overshoot 0; the offset-set scan is one span at move-back k; the run pre-check / presence gate is a span whose window is "anywhere ahead"; the K82/L1 handoff is a span with move-back K. So R-15's ASSIGN gate, R-17's set FIND rows, the PF/OFS/PRE sites and the handoff re-entry are DEGENERATE CASES of one contract, not separate interfaces. Consequence for sequencing (docs/dev/chunks_2026-10-11.md chunk 3): R-17's interface and its one PF routing event are designed AS the degenerate case of the D161 contract, so the sites move once to the general interface; R-18 states the general category and supersedes the per-shape requests' interfaces (their forms and measurements carry over).

### D161 addendum 4 — site parameters are TRUE and REQUIRED; pcrec chooses WHICH sub-problem it sends (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "any facts provided as parameters should be considered true and are generally required. pcrec doesn't have to send everything if its trying to manipulate the answer for instance, the pattern a.*aaa.{2,5}zxq might be best chosen by the zxq span. pcrec could decide to just send aaa.{2,5}zxq spans knowing it will do a rev dfa for the header"
- **Reading (manager):**
  - The site description has no advisory tier. Every parameter pcrec sends (span classes, move-back, overshoot, minimum offset, ...) is a true fact the kit must honour; a kit row that cannot honour a parameter does not apply to that site (the K96 rule: applicability covers every parameter the row does not honour). The "unknown keys are ignored" property belongs to the analysis object (D162) only.
  - The span list describes the sub-problem pcrec HANDS the kit, not the whole pattern. pcrec is the organizer (D157, [POS-PARALLEL] framing): it may send only part of the pattern because it will handle the rest itself — for `a.*aaa.{2,5}zxq` it sends the spans `aaa.{2,5}zxq` and recovers the head `a.*` with a reverse DFA. The facts must be true of what is sent; they need not be complete about the pattern.
  - Consequence for the flexibility criterion (chunk 2): a NEW site parameter is a contract change both sides move together (the kit is in-tree, so this is one change, plus an abi event only if emitted bytes move); a NEW analysis kind appends without one.

### D161 addendum 5 — the window search is a CHAIN of simple searches over bounded spans; unbounded is automata and outside memfn (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "essentially we are asking memfn to come up with a chain of 1-2 simple searches. 1 for a good header span, 2 for a good second span which then searches for the poorer first span. we could do 3+ chains if we provided 'fallback/overshoot to previous span' not just start of function. its not doing automata. its picking the best tools for various components. unbounded is automata and outside its pervue"
- **Reading (manager):**
  - The kit's job is to pick a CHAIN of simple searches and the best tool for each link: length 1 = search the header span directly; length 2 = search a better (rarer) later span, then search back within the bounded gap for the poorer first span. Longer chains need one more contract fact: on a link's failure, fall back (overshoot) to the PREVIOUS link's resume point, not only to the start of the function. Filed as the chain's extension, not built until a pattern needs it.
  - Every span and every gap the kit sees is BOUNDED. Anything unbounded (a `.*` head, an unbounded gap, an unbounded tight span) is automata work and pcrec's: pcrec cuts the pattern and hands the kit only bounded sub-problems (addendum 4). For `\d+.*#` (addendum 1) the kit gets the digit class as a one-span chain; the run and the `.*#` tail stay with pcrec.
  - This answers window_search_game.md §7's "unbounded move-back in or out of the window category": OUT.

### D161 addendum 6 — CONSUMER PRICE is DROPPED from the contract; memfn owns choosing the best windows (Frank, 2026-10-12, session 110)

- **Ruling (Frank, to the manager's recommendation):** "agree, lets drop it. it removes levers. lets empower memfn to provide the best windows"
- **Reading (manager):** chunk 2's "consumer price per route as DATA" (per candidate / per window byte / per start / no-search per byte) is withdrawn: hard to gauge, fuzzy to use, box-specific, and stale after every engine change. The chain choice (addendum 5) rests on the kit's own tool costs and the candidate rates it derives from the frequency facts (D162 add. 2); the residual per-false-candidate cost is removed by verification at the chain's last link ([KIT-VERIFY]) rather than priced. pcrec sends true facts about the sub-problem (addendum 4); the kit picks the windows. A price returns only as a new filed row if a real cell shows the kit's choice wrong for want of it.

### D161 addendum 7 — the kit's finder STREAMS exact candidate starts (the start of the earliest span), not a range (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "the kit should produce a finder that gives an exact window start location- pcrec can do a match from that point or whatever, not a range. (the finder should stream these window starts but they should be to the start of the earliest span)"; agreed with the manager's obligations ("yes. agree with stream comment").
- **Reading (manager):** the reply is a stream (the stateful `next_candidate(&state, lo)` of D155 add. 4.1), each candidate the position of span 0 = the handed sub-problem's origin; pcrec matches from it (an anchored attempt, or its own recovery of a head it cut). It replaces window_contract.md's `[L,U]` reply and resume-at-U+1; the note's Q3 (`U`) dissolves. Three obligations: COMPLETE (every position where all spans hold appears), ASCENDING with no repeats (a back-search from a later span can imply several or overlapping span-0 positions), and each candidate is span 0's start. Context checks (e.g. `(?m)^`'s preceding `\n`) are not spans: pcrec tries the edge itself and the stream covers positions after it (resolves review r4 E1).

### D161 addendum 8 — PROVEN FACTS return: kept; a compile-time statement pcrec emits code for (Frank, 2026-10-12, session 110)

- **Ruling (Frank), rejecting review r4 R2:** "the simd on/off difference isn't true. memfn can still test spans. also, even if it returned different responses, its still at compile time- the pcrec side would then emit the code to handle it. for foobar memfn could return only "fo" proven or "foobar" proven. if the first one, then pcrec would ask for a span test from memfn for the whole span or simply launch into a dfa or whatever. if memfn returns "foobar" as proven, pcrec can know the pattern is matched and stop".
- **Reading (manager):** the kit returns, at compile time, which positions every candidate of the site has proven; pcrec's emitter reads it and emits accordingly (ask for a span test of the rest, start its engine past the proof, or report the match when the proof covers the whole sub-problem and nothing else remains to check). The floor rule (SIMD-on = SIMD-off + guarded text) is kept by making the proof the kit's statement for the SITE, the same in every layer (the kit can test the span in any form). pcrec-side consumption keeps review r4 E4's conjuncts (no proof-skip on seeded/context machines, no skipped assertion, no meter change).

### D161 addendum 9 — pcrec sends EVERY span bounded relative to the origin it chose; the kit picks how to reach the starts (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "I thought we were going to let the kit pick. 1. pcrec will go through pattern and create an array of all spans that have bounded to start distances. 2. Sends with analysis to memfn. 3. memfn then determines based on that data the best way to get at the match starts." Asked which start: "'Start' here being whatever pcrec sent".
- **Reading (manager):** pcrec chooses the ORIGIN of the sub-problem it hands over (addendum 4: segment 0's start, or an inner segment's start where pcrec recovers the head itself, e.g. a reverse walk under the rev-inner gates G1-G4). Given that origin, pcrec sends ALL spans whose distance to it is bounded — it never pre-selects among them — with the analysis object; the kit chooses which spans to search and how, and streams candidate origins (addendum 7). window_contract.md rev 2's Q1 is answered: pcrec's only choice is the origin; span selection is the kit's.

### D161 addendum 10 — verify and proofs only on spans whose BYTE FORM IS EXACT (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "i appreciate the encoding blindness of memfn. that would be an example of when it wouldn't make sense, or be possible, to request a "verify span" from memfn" — on the manager's explanation that under `-e utf8` a multi-byte class reaches the kit as per-position byte sets, a SUPERSET (`[α-ω]` = `CE B1..BF | CF 80..89` arrives as `{CE,CF}{80..BF}`, which also admits `CE 80` and `CF BF`).
- **Reading (manager):** a span's byte form is EXACT when its per-position byte sets accept exactly the span's language (literal bytes; single-byte classes; a multi-byte class whose byte sets' cross product is the class), else a SUPERSET. pcrec knows which — it did the lowering — and states it per span (a required fact, D161 add. 4). Only an EXACT span may carry a verify request ([KIT-VERIFY] direction 1) or receive a proof (direction 2, D161 add. 8); a SUPERSET span is a filter only (its candidates remain COMPLETE; pcrec re-checks). The kit stays encoding-blind (D147 add. 14). The offset-pinned union span (window_contract.md unlock (b)) is what turns a narrow multi-byte class into exact alternative byte sequences and re-opens verify for it; its trigger is the first losing utf8 cell with such a class.


### D161 addendum 11 — the kit is the CANDIDATE FINDER: one knowledge-filtered table over (stop, form); the regime table's rows are its seed (Frank, 2026-10-13, session 112)

- **Ruling (Frank):** "i agree with the reframing" — the window search (what to scan for: span, stop, order) and the search-form choice (how to scan: form, width, keep; docs/design/regime_tables.md) are ONE kit decision. The kit owns one declared first-match table over (stop, form) pairs, filtered by the KNOWLEDGE it has; the window-search rank, the form choice, width and keep are rows of it, not dispersed mechanisms (the family-unification lens, three members).
- **The contract is the knowledge record** (regime_tables.md §2's keys): P site facts (spans bounded to the origin, site kind, term count), E the analysis object (frequency + landings, D162), A the declared arch, and at run time N (call span), M (one-shot vs iterator) and H (history in the D165 iterator's state buffer). pcrec PRODUCES the knowledge and owns the origin, the engine/route, and the iterator/batch API; the kit owns every pick row, its constants per (form, site kind, arch), and its total-without-data default (LINER, Frank 2026-10-13; D162). The reply stays addendum 7's stream; pcrec's `next` drives the kit's `next_candidate` (D165).
- **Consumer cost (relates to addendum 6):** Frank: "perhaps there is a cost proxy like the number of tests in the pattern". Manager reading: no price model returns. The spans pcrec already sends ARE the verify's tests, so the kit can derive an EXPECTED VERIFY DEPTH per stop from spans x frequency itself; the only pcrec-side quantity is a MEASURED per-candidate fixed cost per route (armread_report.md: 3-8 ns DFA/hybrid/VM). FILED, not built: trigger = a TUG cell measured losing for want of it (regime data: the consumer is ~34% of TUG time, costmodel §0).

### D161 addendum 12 — an unmeasured arch reads a MEASURED generic class; decision-making measurements are VISIBLE data, not constants (Frank, 2026-10-13, session 112)

- **Ruling (Frank: "yes. agree"):** the collision between "unmeasured A -> WALK" (regime_tables.md rev 0.2) and "no data -> LINER" (D162) resolves as: each declared ISA has a GENERIC tuning class whose constants are MEASURED (the conservative envelope over the boxes actually measured; today Zen 4 only, widened by F5). The default pick stays LINER and reads the generic class. A specific tuning class with no measurements falls back to generic, never to WALK. The listing shows provenance ("generic x86-64-v3: measured on Zen 4 only"), so the transfer is visible rather than presumed. SIMD-off (the default build) is portable C and barely meets the question.
- **Direction (Frank):** "if we have a bunch of measurements that are going to make decisions, it is important that they are visible. these are different than constants, even most tuning constants. consider how they are organized (table under --list table?) and how they would be measured formally and remeasured." Measurements that decide are a distinct class from D149's constants and from limits: data with provenance, a formal method, and remeasurement. Organization proposal: in discussion with Frank (not yet ruled); relates to [LIST-TABLES].

### D161 addendum 13 — row edits are FREE until the table is locked down; FORMAL after (Frank, 2026-10-14, session 112)

- **Ruling (Frank, on regime_eval.md Q-REVAL-2):** "at this juncture, i have no relation to any one row. please edit as you see fit. once we lock it down reasonably, i'd like to be more formal in our edits."
- **Until lockdown:** the kit (row owner) and main (mirror, comments) add, delete, split or re-threshold rows as the evidence supports, with no per-row proposal to Frank; each edit is logged (the row, the evidence, the commit) in the kit's table history and mirrored in regime_tables.md.
- **Lockdown (manager reading, to confirm with Frank when reached):** the table that passes [REGIME-EVAL]'s judge (PASS or PROVISIONAL PASS) and ships with R17-b′'s routing commit. After it, a row edit is a FORMAL change: a ruled diff with its evidence, its replay delta and its mover census (the D103 pinned-contract shape for rows; D166 still moves VALUES automatically within a set).

### D161 addendum 14 — single-byte search sites move into the KIT's purview; the kit decides whether to scan at all, and libc is one optional row (Frank, 2026-10-14, session 112)

- **Ruling (Frank):** the single-byte find (today pcrec's direct `memchr` path, 92 of the 177 blinded questions) moves into the kit's general purview: "1. its a memory search function even if it simply calls memchr. 2. i'm not convinced its needed as often as we use it. 3. the kit can decide to include it or not as part of the 'find window' contract. 4. we may wish to suppress libc or other libraries entirely and this would directly provide the fallback by using some other memfn row."
- **Reading (manager):** pcrec stops emitting a direct `memchr` scan; it states the site (one span of length 1, D161 add. 3) and the kit's candidate-finder table (add. 11) decides the form, including NOT pre-scanning at all (Frank's point 2: the pre-scan may be used more often than it pays). libc `memchr` is one row among the kit's forms, never a dependency: every site has a libc-free row, so suppressing libc (or any external library) is a deny the table already covers. The libc row's constants carry a `libc:<name>@<version>` dependency in their measurement-set provenance (D166).
- **Extended by the manager (flagged, Frank to confirm):** the `(?m)^` line-start scan is the same case (a single `\n` stop plus a context check, 24 of the 177) and moves with it.
- **Consequence:** the table's validation reaches ~80% of the blinded questions instead of 31%; the kit folds it into R17-b′'s revision.
- **Clarification (Frank, same day): the pre-scan and the candidate search are ONE request.** "if pcrec needs a window, the scan was always a separate thing done before the candidate search. i'm saying it would be the same request." The presence pre-checks (`REQ_BYTE`/`REQ_RUN`, the set-leads gate) and the candidate find (start-set scans, the K82 handoff) are not separate pcrec trips: pcrec states the window, and a presence condition is a necessary span with no position constraint. The kit returns one stream: EMPTY = no match (the pre-check's "absent" answer); otherwise the candidate starts. Whether it pre-scans, scans, fuses both or neither is the kit's choice. Obligation: where a pre-check today turns an engine give-up into NOMATCH (K65), an empty complete stream does the same. Supersedes R-18's "presence sites carry no window (their own table)".
- **Correction (kit, sbscope, 2026-10-14):** the population figures above ("92 of the 177", "24 of the 177", "~80%" vs "31%") came from a no-compile estimate and are WRONG. Compiled on main: 172 of 177 compile, 170 have a start-search site; R-17's set-FIND scope reaches ~42 (~24%); one-byte FIND 74; presence/handoff RUN-PRE 76, RUN-HANDOFF 50, NEXT-HANDOFF 25; OFS 46 (sites overlap). The direction holds: with this addendum and its clarification nearly every compiled question is under one window request.

### D161 addendum 15 — the window request's open rulings Q-WR-1/2/3/6/9 (Frank, 2026-10-14, session 112: "agree with 1-5"; source docs/dev/lanes/winreq_report.md §5, R-21)

- **Q-WR-1 (default rows):** the first step reproduces TODAY's count rule (one member → the libc row; else the set form) at zero movers, labelled UNMEASURED-DEFAULT (D149); the R7 LINER default governs covers of 2+ terms, and replaces the one-member rule only when a measured libc row exists (a later censused mover).
- **Q-WR-2 (MLINE):** `(?m)^` is in add. 14's scope (confirming the manager's extension): D161 add. 7's context predicate, window_contract §2.5; the edge stays pcrec's. No NONE row for MLINE until measured.
- **Q-WR-3 (give-up direction, the D148 Q6 vs K82 Q10 conflict):** D158 is the single rule: an answer never becomes a give-up; a give-up may become an answer, direction-checked by GIVEUP1. The zero-mover steps (through ST3) hold the stricter no-move posture; it relaxes at ST4 per measured cell.
- **Q-WR-6 (per-candidate cut-off):** a PERMISSION the kit exercises: in find-all the stream may end after the last occurrence minus `omin` (removes walk_survey's K5 quadratic), sequenced after the D165 build; S is raised ONCE (to 40 B with R17-b″'s 32), one abi event.
- **Q-WR-9 (pricing the pre-scan):** default KEEP unless the span's `need` is OPTIONAL and E is `measured`; pricing waits for add. 11's trigger (a TUG cell measured losing for want of it). If it fires, the consumer's cost enters as a per-route MEASURED constant in the D166 set, never a pcrec price model, and add. 6 gets a dated addendum.

## D162 — workload data reaches the kit as ONE read-only, versioned ANALYSIS OBJECT per compile; every kit selection is TOTAL without it (Frank, 2026-10-12, ruled to the kit session; filed by main from the kit's relay, lane/memfn-r17 0132c5d2 + bb862bad, memfn/docs/responses.md)

- **Ruling 1 (Frank):** "i agree option 1 with options to add more data. pcrec should send what it has."
  - ONE `mf_analysis` per compile (defined in memfn.h; the kit links nothing from src/), reached from each site as `mf_site.analysis`, NULL = none.
  - It carries EVERY compile-wide distribution pcrec has from the resolved [FINDINGS] bundle (byte rates, cpfreq, bigram/run-rarity, later kinds) as a VERSIONED LIST OF TAGGED KINDS, each present or explicitly absent (no presumed values, memory pcrec-no-silent-defaults). The kit ignores unknown kinds; a new kind appends without a site-contract change.
  - Distributions only: the kit derives per-site answers (a set's rate, a ranking). A per-site slot is RESERVED, filled only when a measured case needs a fact the kit cannot derive (match density the likely first).
  - It is the ONE density carrier: `mf_term.ppm_*`, `mf_site.cand_ppm_*`, `mf_pred.rank_ppm` are derivable from it. Folding `rank_ppm` revisits D157's carried array — OPEN, main's to rule in chunk 2's contract note.
  - Data regeneration that moves an emitted byte is an abi event. It replaces setfind.md's `mf_site.freq` (W6/N1).
- **Ruling 2 (Frank, same day):** "that said, be ready to make decisions without data." Every kit selection is TOTAL when the object, or any kind in it, is absent; the no-data path is a stated decision (for R-17: the adaptive switch learning at run time). Data refines a choice, never gates it.
- **Consequences (manager):** this is the keyed/append-only shape chunk 2's FLEXIBILITY criterion asks for (docs/dev/chunks_2026-10-11.md), on the data side; the chunk-2 note adopts it rather than re-deriving it, and still owes the SITE side (span facts, consumer price) the same treatment. No request yet: main files one when a consumer needs the object (R-17 only if its stateful forms lose dense). N1 in chunk 2 is re-read as "fill mf_analysis", conditional.

### D161 addendum 16 — [KIT-VERIFY]'s proof: per-offset proven SETS from the origin, `consumable_len`, and context as spans before the origin (Frank, 2026-10-18, session 117; review r2 kitverify-proof)

- **Ruling (Frank), after the r2 panel (`docs/dev/reviews/2026-10-18-r2-kitverify-proof.md`):** the manager's "EXACT span 0 always REQUIRED" (P1) and "one integer `proven_len` as the proof" (P2) are WITHDRAWN. Frank's alternative holds, restated as facts. Then, extending it: "if pcrec knows the sent span can precede the pattern span, then any fixed lookbehind can be added. Then a rewrite of \b automatically gets added to the sent span and an actual start is added to the candidate sent by the kit code".
- **Reading (manager):**
  - **Need stays per term** (built, `mf_term.need`): REQUIRED only where give-up safety (K64-K66, D158) or a non-skipping consumer demands it. It is a filter floor, not a proof request; C-14 stands ("need is the effort fact"). P1's forced verification would make NONE illegal (add. 14) and was measured null on DFA consumers (review r2 §6 M1).
  - **The proof is per ORIGIN OFFSET, not per span.** The kit commits, layer-invariantly, to the byte set proven at each offset d of the sub-problem (generalising the built `proven0` d = 0 and `proven_prev` d = −1), with proven ⊇ need and proven ⊆ exact. pcrec's span cut drops out (Frank's C4).
  - **Exactness is a property of a PREFIX**, stated by pcrec (it did the lowering); it replaces add. 10's per-span `byte_form` (design-only; nothing built). No proof is usable past the first inexact prefix position (Frank's SUPERSET point).
  - **The request is one number, `consumable_len` N**: "if you prove offsets [lo, N), I will not re-test them" — a statement about pcrec's emitted consumer, not an order and not a price; N ≤ the exact prefix. The kit decides from its own costs whether proving pays (equal test cost in the kit and in pcrec; NONE stays legal). This answers r2 Q1; the `mf_ask` two-pass alternative is rejected (it forces REQUIRED and needs a price).
  - **pcrec derives** the usable prefix, whole-cover and suffix in ONE helper read by T-PROOF.
  - **Context becomes spans BEFORE the origin** (revising add. 7's "context checks are not spans" where expressible): a fixed lookbehind, and `\b` rewritten by position (before a word character `\b` ≡ `(?<!\w)`), joins the sent sub-problem at negative offsets; the kit's candidate stays the match START (the origin). Expressible only as per-position sets: positive fixed-BYTE-width lookbehinds and negative width-1 ones (the complement set); `(?<!ab)` is a disjunction and stays pcrec's. A span before the origin needs a stated "absent byte satisfies it" bit (`(?<!\w)` holds at offset 0, `(?<=\W)` does not); the kit may read before `search_from`, never before the subject start. The mirror case (a trailing `\b` or fixed lookahead) is a span after the end. Payoff: a context-seeded DFA's entry becomes a compile-time constant, and `\bword\b`-shaped sub-problems become fully covered (report without an engine).
  - **Home:** [MATCH-KNOWN] (its trigger, [KIT-VERIFY]'s build, is this); nothing is built until the census (r2 P3) measures consumable proven positions, whole-cover sites and context-span sites.
  - **Layer invariance (C-PROOF)** becomes layer-invariant, deny-VARIANT (r2 §5 M3).
  - **Kit finding:** `kit_class` intersects every offset-0 term into `proven0` regardless of `need` (`memfn/src/compose.c:310-323`); correct today only because every FIND site sends one REQUIRED term. Filed as R-25.

### D162 addendum 1 — R-17's stateful forms ADMIT when density is absent; the bench relay gates the routing event (Frank, 2026-10-12, session 109)

- **Question (kit, from its follow-up timing, docs/design/memfn/probes/r17/reading_slot2.md on lane/memfn-r17; kit tier, Zen 4, unofficial):** mask8_swar / mask64_sse2 / mask64_avx2 keep 2-17x sparse wins and beat the table walk at dense when state carries within a call (0.86-0.90), but lose 1.65-1.81x when every hit is a new call (find-all under today's API). Default when density is absent?
- **Ruling (Frank: "Yes agree", to the manager's lean):** ADMIT by default (D162 ruling 2: decide without data); decline only on positive evidence of density >= 300k with a state-losing call pattern. The bench relay on real subjects is the gate before the routing event lands: a real cell losing beyond the regression floor returns to the kit before merge (D144 addendum 4: official verdict on the targeted hardware). The state-lost dense residual is [FINDALL-NEXT]'s (chunk 5), not fixed in R-17.

### D162 addendum 2 — the FREQUENCY kind always arrives (pcrec's prior when no measured table); other analysis kinds stay absent rather than defaulted (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "the facts that might not appear are the subject analysis facts. pcrec should provide the default freq for example if it doesn't have actual numbers but some of the other stuff probably won't be available most of the time. providing defaults there might give false confidence."
- **Reading (manager):** byte frequency is the one analysis kind pcrec always sends: the measured table when the [FINDINGS] bundle has one, otherwise pcrec's own prior (the rank prior already used by start selection, D160's family). Every other analysis kind (density, bigram/run rarity, later kinds) is present only when measured and is otherwise EXPLICITLY ABSENT, never filled with a guess. This refines D162 ruling 1's "present or explicitly absent" for one kind; it is consistent with the no-silent-defaults rule because the prior is pcrec's stated value, not a presumption made by the kit. Open for the chunk-2 note (manager's lean, not ruled): the frequency kind records whether it is the prior or a measured table, so a kit row that wants evidence of density (D162 add. 1's decline-on-positive-evidence) cannot mistake the prior for it.

### D162 addendum 3 — `rank_ppm` FOLDS into the analysis object; every analysis fact carries its PROVENANCE (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "i do agree to to include in analysis object. and do mark facts with how it was derived".
- **Reading (manager):**
  - `mf_pred.rank_n`/`rank_pos`/`rank_ppm` (RQ-2, MF_SITE_ABI 9) is a per-site ranking pcrec precomputes from the byte-rate table: the RUN term's positions ordered rarest first, each with its rate in ppm. It is derived data. Under the fold the kit derives the ranking itself from the analysis object's frequency kind plus the site's own byte sets, and the per-site fields retire. Today's reader is the kit's `vrun` KB position (`vrun-kb`); retiring the fields is a kit change and, if any byte moves, a pcrec abi event in the same commit. Its timing is the chunk-2 note's to schedule.
  - **Refinement (Frank, same day):** "if you do send rank_ppm, you should always send it otherwise memfn has to have a parallel generator for it. however, if you don't use it other that to send it to memfn, then let memfn generate it as it simplifies the interface." Checked on main dd49d1e35: pcrec's only use of `pcrec_find_run_rank` (src/core/findings.c) is filling the kit's fields (src/gen/emit_dfa.c:1185) plus a debug dump (src/gen/memfn_sites.c:344); no pcrec decision reads the ranking. So the KIT GENERATES it: the fields AND `pcrec_find_run_rank` retire, with no parallel generator on either side. Order: the analysis object's frequency kind (always sent, D162 add. 2) lands first, then the kit's own ranking, then the retirement. General rule: a derived fact pcrec computes only to hand over is the kit's to derive; a derived fact pcrec also uses is sent ALWAYS (never sometimes), so the kit never needs a fallback generator.
  - Every analysis fact records how it was derived: a provenance tag on each kind (at least: pcrec's prior vs measured from a [FINDINGS] bundle, and the bundle's identity when measured). A kit row that needs EVIDENCE (D162 add. 1's decline on positive evidence of density) reads only measured provenance. Site parameters need no tag: they are true by D161 add. 4.

### D162 addendum 4 — the kit builds and KEEPS its own derived data across the calls of one compile (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "if you are going to be calling the memfn multiple times, then it should be able to construct its own data that it preserves between calls".
- **Reading (manager):** pcrec calls the kit once per search site, several times per compile. Data the kit derives from the analysis object (the run ranking of addendum 3's refinement, rarity tables, anything later) is built by the KIT, once, and kept in kit-owned per-compile state: the per-artifact state `mf_art` (`mf_art_begin` .. `mf_art_end`) is its natural home, and pcrec neither builds nor manages it. One constraint keeps output reproducible: the kept data is a MEMO, a pure function of the analysis object (and the kit's own options), so a site's emitted text never depends on which sites were rendered before it. Freed at `mf_art_end`; nothing persists across compiles.

### D161 addendum 17 — the move-back may be UNBOUNDED; the general family is start recovery by a reverse walk (Frank, 2026-10-29, session 128)

- **Ruling (Frank, on window_search_game.md §7 "the unbounded move-back").** Reading (b): "Yes, unbounded." A span's move-back may be "back over class C, to the first byte outside C" (a reverse span), not only a fixed number. Trigger that fired: lane subtri's case 5b mask-email (`[%+\-.0-9A-Za-z_]+@...`): driving from `@` and moving back over the class run cut find instructions x75 (5.48G -> 0.07G), spans identical (docs/dev/lanes/subtri_report.md). Exactness condition carried as a fact by pcrec: the class excludes every byte the landmark can match, so no start before one landmark pairs with a later one.
- **Frank's concern (same day), the scope of the design:** "it's one part of some larger piece that's in between a reverse span and a full reverse DFA". The reverse span is NOT built as a lone special case: the design names the family first (start recovery by a reverse walk from a known point: the match end, today's reverse-pass DFA; or a landmark) and its tiers by prefix shape (fixed k; one class run; a chain of runs; general reverse DFA), with the reverse span as one row of that table. Memory: pcrec-general-mechanisms-not-special-cases, pcrec-forest-for-trees.
- **Owner of the walk (Frank, same day):** "The memfn would be the one to implement perhaps both directions." The walk is the kit's (D146), backward and forward; pcrec hands facts (D157). Today the kit already owns the one-run case both ways (DELEG_SITE EDGE/STAY/VMSPAN, PcrecAdvance `reverse`); the chain tier widens that ADVANCE contract to a sequence of sets with counts.
- **Structure (Frank, same day, on lane revwalk's question 1):** the REVERSE DFA seeded at the landmark is the SCAFFOLDING, the one general mechanism; SCAN EDGES are the optimization inside it (a state that loops on a class runs as the kit's scan). Frank: "with this in place, we could widen the reverse dfa scope incrementally as needed. Plus, the scan edge optimizations benefit forward dfa." Consequences (manager): revwalk's tiers T1-T3 are an ADMISSION table (when a landmark-seeded walk is exact: exclusion, forced boundaries, D151's strong arm), not mechanisms; a superset segment is the reverse DFA of a relaxed prefix; the one-state scan-edge relaxation (primed P4+P8) is what makes T3's inner runs fast, forward machines included; the kit's sequence-scan widening is WITHDRAWN until a measurement asks for fused runs. Today's cases where a specialised method REPLACES the reverse DFA are candidates to fold under it.
- **Not decided here:** a build go; [ENG-TACTICS] rev-inner stays HELD for prefixes outside the admitted tiers.

## D163 — [MATCH-SPLIT] is built as a COMPOSITE ARTIFACT: a controller over private sub-artifacts (Frank, 2026-10-12, session 109)

- **Context.** The 4a pin-only note (docs/design/match_split_pinonly.md) spliced pin-specific machinery into P's attempt route: a factored end walk, a tie special case, and a fact-chosen racing hat. Its D6 panel (docs/dev/reviews/2026-10-12-r1-match-split-pinonly.md) found a miscompile in that splice (sem B-1), a false cost claim, and a 4b rebuild ahead (arch unlock 1: Q as a sub-search).
- **Ruling (Frank: "I think we should go with the idea", on the manager's framing).** The split is ONE public interface (a controller) over sub-artifacts the unchanged compiler produces:
  - `P` in anchored-only form (one attempt at a given start);
  - `Q` = P with its floor anchors (`^`/`\A`, `\G`) neutralized at NFA level, capture numbering preserved, compiled as an ordinary full search that picks its own locator.
  - Controller: if the floor can be live (from == 0, or `\G`), try P at the floor; on a hit return it (the floor is the minimal start, and P's own priority decides among arms there). Otherwise return Q's search from `from`. Past the floor, the floor arms are dead, so P agrees with Q there.
  - It is exact by that argument, and the semantics critic's libpcre2 simulation of exactly this construction agreed with PCRE on 54.2M cells, 0 diffs.
  - Q's ties and locator are Q's own (no tie special case, no custom walk). START+FREE ([OPT-ATTEMPT-SPLIT], concat-sqli) and START+END+FREE fall out as the same build. The two-seed cost fix belongs to rev-end itself.
- **Frank's additions (same ruling):**
  1. "When we track state between calls the function could omit calls it knows it's tried." The controller is where cross-call state lives ([FINDALL-NEXT]'s caller struct, chunk 5). For example, a Q result found at q >= from stays valid while from <= q, and the floor attempt is skipped once its position has passed. Design the hook now; build it with [FINDALL-NEXT].
  2. "If we implement the emit control item then we can skip subartifact fns that are not used as well as extra rxinfo structs." [EMIT-ENTRIES]'s dependency-closure rule (an entry not named is emitted `static` when a named one depends on it, omitted when nothing does) is the LINKAGE mechanism: the composite exports only the controller's entries and one rx_info; the sub-artifacts' entries are static or absent. This is one general mechanism, not a composite-only "static artifact" mode.
- **D88 reading (manager):** a composite is ONE artifact (one pattern, one prefix, one `.c` + `.h`) whose internals hold more than one compiled machine. The VM hybrid's embedded prefilter engine is the precedent. D88's "no multi-pattern TU" stands: the sub-artifacts are parts, not artifacts.
- **Addendum 1 (Frank, same day): the composite wrapper is a GENERAL TOOL, not split-specific.** "The composite wrapper form should be a tool then and not specific to split." Clients named so far, each its own row and trigger, with split the first built:
  1. [MATCH-SPLIT] (floor attempt of P, else Q.search);
  2. captures by DFA LOCATE + VM FINISH (`P_dfa.search` then `P_vm.match_at(start)`; check first whether this is new or a variant of the VM hybrid);
  3. per-branch locators / 4c (leftmost over several sub-searches, P finishes);
  4. [ADAPTIVE-ARM] run-time choice between compiled forms (it shares the cross-call state);
  5. ARCH-SPECIFIC VERSIONS (Frank): one interface over SIMD-width/ISA variants with a run-time selector (a cpuid / ifunc-style dispatch), meeting the kit's per-width primitives (D155 add. 4) and D144 add. 4's targeted-hardware verdicts.
  The VM hybrid's embedded prefilter engine is the informal precedent. Design the tool (sub-artifact set + controller policy + linkage via [EMIT-ENTRIES]' three categories + one rx_info per D88 add. 1) with split as its first client.
- **Addendum 2 (Frank, 2026-10-12, after the tool's D6 panel r1, docs/dev/reviews/2026-10-12-r2-composite.md):**
  1. **NAME: "compound", everywhere.** Frank: "call it that everywhere so I'm not translating all the time." The artifact kind, the plan row ([COMPOUND]), the design note, the stamp (`<PREFIX>_COMPOUND`), the route value, the table (`compound_rows[]`), the code identifiers and the docs all use it. "Composite" stays only as the existing cand_rows[] LOCATE row's name (arch M1) and in historical text.
  2. **ALWAYS ON, no public deny axis** (Frank: "we may have to break the rule and have this always on: it's complicated to have two paths"). This is a deliberate exception to the per-optimization deny-axis rule: no flags bit (bit 55 stays free), no `-fno-...`, no `--list-axes` or spec row. Manager's condition, kept because the plain artifact is compiled anyway as the fallback: ONE internal, harness-only force-decline lever for the whole compound family. It is outside the caller contract and outside the flags word, and test-axes' answer-identity sweep and bisects use it.
  3. **Accepted with the panel (Frank: "I like this thinking"):**
     - the first build is PIN-ONLY (Q end-pinned); START+FREE waits for a bench reading of concat-sqli on its own subjects plus a derived match-density cost conjunct (chk B1);
     - B3 (rev-end's one-pass two-seed walk + a finish skip when the end is decided and no captures are asked) is designed first, with its own panel;
     - DFA-only parts first;
     - the controller searches Q from next_pos(aligned floor), and at the floor P's answer is final (the atomic/possessive correction);
     - CAPTURES ON DEMAND (caps==NULL goes to a no-captures part, otherwise to the VM, in one artifact) is a named client.
- **Addendum 3 (Frank, 2026-10-12): ONE CAPTURES ARRAY across a compound's parts.** Frank: "could we instruct sub patterns split off to use the same ctx structure e.g. the same capture array but renumbering the capture groups? so AB would use the same set and B could refer to capture groups in A."
  - Rule: every part works on the compound's single captures array, in the PARENT pattern's group numbering, through the same `rx_ctx` the outer call received. Each part DECLARES the groups it writes and the groups it reads.
  - A part derived from the parent (split's Q) keeps the parent's numbers by construction. A part compiled from a standalone sub-pattern gets a renumbering map (offset or table) into the parent's array.
  - Precedent: D38's composability (`rx_ctx` already carries captures-so-far to a compiled matcher linked as a callout).
  - Limits, recorded: a DFA part produces no group spans, so A's groups are fillable only by a VM part or where their spans are derivable (fixed-width A, start_landing's U1 "fixed-margin captures"). Backtracking across a cut (B failing so A retries a different end) is not addressed by sharing; the unique-end condition stays.
  - compound.md's tool section (§A) carries this rule; no client is built with a private captures array.
- **Client 7 FILED (Frank, same day): CONCATENATION SPLIT** — P = A·B with A DFA-able and B needing the VM; the DFA part runs A, the VM part runs only B from A's end (a locate-then-finish controller). Admission, conservative first: (1) A has a UNIQUE end from a given start (possessify's unique-iteration test), or B's success does not depend on which end; (2) B's references into A only through addendum 3's shared array AND only where A's group spans are produced (VM part or derivable); otherwise B must not refer into A; (3) A capture-free unless (2) applies. Shares a controller combinator with captures-on-demand and DFA-locate/VM-finish. PARKED (chunks rule); TRIGGER: a VM-routed bench cell whose VM time is mostly spent matching a DFA-able, unique-ended prefix (a census of VM-routed patterns with such a prefix is the cheap first step).
- **Supersedes** match_split_pinonly.md as the 4a design. The panel's accepted findings that still apply (sabotage/witness repairs, grep-derived re-pin list, \G floor from the machine, Q's state cap, Q exactness, K109) carry over to the rewrite.

### D163 addendum 4 — the compound builds NOW, ahead of B3; three decisions become tables (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "I agree it should be built now." (after the manager's explanation that compound.md §F ordered B4 behind B3 only so gate G3's two final-newline cells, `\s+$`/`\s*?$`, would land green — their 3.00x is Q's own rev-end double walk, which B3 removes and the compound does not add.)
- **Consequences (manager):** B0-B2 then B4 proceed without B3. G3's two final-newline cells are gated at TODAY's rev-end cost (the compound no worse than the plain artifact's rev-end on those subjects) and tighten to B3's bound in B3's own commit, a named obligation of that commit. The B4 brief builds as first-match tables: (a) the in-Job-row vs compound-part rule (§A.2's two bullets) beside the start table, (b) each row's admission as listed conjuncts the listing can show (not opaque predicates). The run-time selectors (`select-by-arg`, `dispatch`) become emitted run-time first-match row lists when their first client is built. Frank's observation ("I see decision table opportunities in there") prompted (a)-(b).

### D163 addendum 5 — the compound and CALLOUTS are cousins and must ALIGN, even if callouts change (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "compound builds cousin is callouts. Let's make sure they align even if it means changing callouts."
- **Reading (manager):** both compose separately compiled matchers: a compound's controller calls its parts; a callout site calls a caller-bound function, which may itself be a pcrec artifact (`rx_matchfn`/`rx_ctx`, design_callout_abi.md, match_api.md). Every seam they share has ONE design: the calling convention and context (`rx_ctx`), the captures array (D163 add. 3's one array vs a callout's captures-so-far), budgets and give-up codes across a call, linkage and naming ([EMIT-ENTRIES], `<prefix>__<role>`), cross-call state (the one `rx_ctx` pointer of the [IFACE-PUSH] direction), stamps and `rx_info`. Where they differ, the compound's needs and the callout ABI are reconciled before the compound's B4 (the driver) is briefed; the callout side may change (pre-1.0, a deliberate abi event). B0-B2 (internal, zero movers) proceed.

### D163 addendum 6 — compound/callout alignment rulings Q1-Q3 (Frank, 2026-10-12, session 110; docs/design/compound_callout_alignment.md §11)

- **Q1 (agreed):** one budget meter per EXPORTED call — every compound part and every pcrec-matcher callee charges the caller's meter; decided before B6.
- **Q2 (agreed "for now"):** the callout PURITY contract — a callout's return depends only on what `rx_ctx` carries for that call; side effects see an unspecified fire sequence (PCRE2's own latitude under start optimizations). Written into the callouts spec when module `callouts` builds; the compound's A3 decline stays until then (population 0).
- **Q3 (agreed):** `PCREC_ERR_INTERNAL` from a callee PROPAGATES instead of trapping.
- **Frank's use case the contract does not serve:** "output pieces as they're matched like a rx pattern that matches json. A callout placed after a piece gets matched is effectively a callback for the pieces of the json." Under backtracking and start optimizations a callout fires on tentative paths and at an unspecified set of positions, so it cannot be a reliable per-piece callback (PCRE2 has the same property). Filed as [MATCH-EVENTS]: events recorded on the match path and delivered for the FINAL match only.

### D163 addendum 7 — every exported entry is a COMPOUND CONTROLLER over shared parts; the dial decides part layout (Frank, 2026-10-14, session 112; docs/design/compound_entries.md)

- **The model (Frank's framing, assessed by lane cmpentry):** every exported entry is a controller composing shared parts: LOCATE (the kit's window request), FINISH (the engines at a position), STATE (`rx_iter`); `_search` = locate-then-finish, `_match` = finish-at, the iterator = an iterate combinator (its empty-match retry is compound's `first-nonzero`). One declared `entry_rows[]` table, the controller a column, the call edges derived. Frank: "i like the idea of compound functions composing various pieces rather than a hierarchy of calls".
- **Q1 (Frank: "make an assessment and rule"; manager's ruling):** the part LAYOUT POLICY is a PINNED dial cell per position (D103); only the threshold inside `hot-inline` (how hot is hot) is read from the active measurement set (D166) with its mover census. Assessment: the policy is a user-facing speed/size contract and must be predictable (D103's reason); the threshold is hardware-dependent (call cost differs on Zen 4 / Zen 1 / M1) and is exactly the kind of number D166 exists for. A D103 clarification, not a reversal.
- **Q2 (agree, + "we have 5 positions. lets use them"):** `0` stays AS EMITTED (byte-identical to no flag; no every-artifact mover without a measured gain). The five positions get FIVE DISTINCT layouts (the lane had -2/-1 both "shared"): the revision defines them, e.g. -2 all shared, -1 shared except the per-candidate hot loop, 0 as emitted, +1 hot-inline (threshold from the set), +2 all inline. Hard constraints (a static label table cannot be copied; a computed goto cannot be inlined; a single-caller part is never shared) are rows no position overrides.
- **Q3 (agree):** the iterator's parity gate binds at 0, +1, +2; at -1/-2 the measured gap is the cell's stated cost.
- **Q4 (agree):** E0 (the zero-mover `entry_rows[]` table) builds BEFORE the iterator's I1 (remodel-first, D153); then a short revision of findall_iter.md (the retry as `first-nonzero`, the find body's layout from the row, internal batching in `_in` memory), its D6 panel, then I1.
- **Q5 (agree; Frank asked how much it matters):** no exported entry calls an exported sibling; such calls go through static twins. Cost per call ~4.8 instructions (~1-2 ns) through the PLT, material on dinghy calls and per match in dense find-all; the larger cost is that an interposable exported callee cannot be inlined or specialized under -fPIC. Applied where a change already moves those bytes (I1 for the residual twins incl. F-1's `_next_pos`/`_valid_upto`; a wrapper step for the rest), never as its own every-artifact event.

## D164 — the MATCH-END MARK: an internal AST node setting where group 0 ends (\K's mirror); trailing lookaheads lower to "mark, then consume" (Frank, 2026-10-12, session 109)

- **Context.** B3, the [OPT-REVEND] fix for `$`'s two possible ends (n, or n-1 before a final \n), was being designed as a tagged two-seed reverse walk with a tie finish (lane revb3). Frank: "I dislike these little quirky fixes. I'd rather a cleaner solution or more general. Perhaps a new secret ast node or creative non capturing group that defined group 0."
- **Direction (Frank, on the manager's framing):** an INTERNAL node `END_MARK` records group 0's end, as `\K` records its start. A lookahead that ends its path lowers to the mark followed by ordinary consumption of the lookahead's content: `X$` -> `X END_MARK \n? \z` (non-multiline, last on its path); `X\Z` the same; `X(?=Y)` -> `X END_MARK Y`; `X\z` -> `X END_MARK \z`. This is exact (`$` = `(?=\n?\z)`), and the pattern's own priority still decides where the mark lands. lex's trailing-context operator `r/s` is the precedent.
- **Consequences:** the VM records the end at the mark. The reverse DFA walks once from n (`\z`, optional `\n`, mark, X reversed): no two seeds, no tags, no tie special case, so this IS B3. The forward DFA treats $-ends as ordinary ends under its existing priority handling; with bounded trailing context it knows the offset back to the mark from its state, and with unbounded context it declines to the VM. It UNLOCKS DFA routing for trailing lookaheads (`foo(?=bar)`, `\d+(?=px)`); a census is owed. Only lookaheads at a path's END lower; mid-path lookaheads stay assertions.
- **No user syntax (Frank suggested `\k`; manager: keep internal).** `\k` is PCRE's named back-reference; a user-placed mark adds no power over `X(?=Y)`; D26 keeps PCRE2 the syntax authority. If it is ever visible, it is visible in pcrec's own output (explain view / --emit-facts), not in the pattern language.
- **Supersedes** revb3's tagged two-walk design (stopped before delivery). A design lane follows mscomp2's delivery.


### D164 addendum 1 — rulings on endmark.md §7 Q1-Q2 (Frank, 2026-10-12, session 109; design note docs/design/endmark.md, lane endmark)

- **Q1 — `$` everywhere, conditionally (Frank: "if it simplifies and doesn't cost then include it everywhere").** The mark is built once for the whole family: `$`, `\Z`, `(?m)$` and path-final positive lookaheads. It is applied first where it pays: rev-end (B3), the VM, and the forward DFA for trailing lookaheads (2 bench / 22 corpus VM->DFA). Forward `$` switches to the mark ONLY if the census shows (a) no (or negligible) forward state growth and (b) the `$`-specific machinery (next-byte views for `$`/`\Z`/`(?m)$`, `nl_last`, rev-end's two-seed + tie code) actually deletes, in the same change. Otherwise forward `$` keeps its views and the reason is recorded. Captures inside a trailing lookahead are allowed and lower naturally (`foo(?=(bar))` -> `foo END_MARK (bar)`); a capture enclosing the mark closes at the mark (endmark.md's report-time rule); negative lookaheads never lower.
- **Q2 — CORRECTION of D164's consequence sentence (the manager's over-claim).** Replace "the reverse DFA walks once from n ... no two seeds, no tags, no tie special case" with: **one reverse walk from n, no second seed; accepting states carry the mark distance, and a tie between distances is decided by the static `mark_prio` fact where it is constant (greedy `\s+$`, lazy `\s*?$`: 3.00x -> 1.00x), else by the existing forward finish (state-dependent shapes: 3.00x -> 2.00x).**

### D164 addendum 2 — Q3: bounded vs unbounded trailing context; the lookahead-as-check compound client (Frank, 2026-10-12, session 109)

- **Bounded tail** (fixed or bounded-max Y: `$`, `\Z`, `(?m)$`, `(?= done)`, `(?=\d{1,3})`): LOWER into the one DFA; the accept carries the mark distance, ties by `mark_prio` (addendum 1).
- **Unbounded tail** (`foo(?=.*bar)`): a single DFA cannot report group 0's end (an unbounded distance back to the mark is not a finite fact). NOT lowered into one machine. Instead a COMPOUND client 8, **lookahead-as-check** (D163 tool): part 1 = a DFA for X giving candidate end e; part 2 = the lookahead's condition asked as a yes/no ANCHORED DFA question "does Y match from e" (no captures, no position); controller reports [s, e) on yes. Admission shares client 7's rule: X has a UNIQUE end from a given start (else the VM, as today, or later a VM part trying X's ends in priority order).
- **Cost guard (Frank's example: `foo(?=.*bar)` on "foo foo foo foo foo baz" — five candidates, every check fails):** naive per-candidate checks are quadratic (as today's VM and PCRE2 are). Admit only where Y has the MONOTONE form `Σ*·Z` (failing at e implies failing at every e' > e), so the controller records the first failure and rejects later candidates without scanning: one scan per call. The find-all SUCCESS side (Z present; every candidate matches; each call re-checks) stays quadratic until [FINDALL-NEXT]'s caller struct can carry "Z found at q". A general (non-monotone) Y is served later by one reverse pass marking where Y can start (linear, O(n) bits). PARKED (chunks rule); TRIGGER: a bench cell held on the VM by an unbounded trailing lookahead.
- **Q4 (Frank: "agree, its internal bookkeeping"):** the mark is internal. No new stamp, no `rx_info` field. It is visible only in pcrec's own `--emit-facts` and `--emit-ir` listings (where a lookahead lowered; whether a tie is settled by `mark_prio` or the forward finish). Route stamps already change wherever the mark moves a pattern VM -> DFA.

### D164 addendum 3 — forward `$` KEEPS its view: the census fails Frank's Q1 rule (manager, applying D164 addendum 1, 2026-10-12, session 109; docs/dev/lanes/emcensus_report.md)

- **Cost:** lowering forward `$` grows machines (proxy `X()\n?\z`, a lower bound since untagged): corpus states +27% (3,887 -> 4,954), bench 114 -> 155, median +3 states per artifact (1.38x, p90 1.75x, max 4.50x), table bytes +6% corpus / +13% bench, `(?m)$` +24%; endmark.md's E3 gate fails on 271 of 360 table-bearing artifacts. The growth is intrinsic: a zero-state end-of-line accept becomes a consumed-`\n` state plus its `\z` view.
- **Simplification:** only partial. The end-of-line (`eol_ok`/eolvar) view machinery would delete (~8 files), but the `\z` view (endvar) stays and every lowered `$` then depends on it; rev-end's second seed, tie code and `nl_last` are REPLACED by the tag set plus `mark_prio`, not removed.
- **So, under Frank's rule ("if it simplifies and doesn't cost"), forward `$` keeps its view.** The mark applies where it pays: rev-end (B3), the VM, and the forward DFA for bounded trailing lookaheads (VM -> DFA). B3 is costed separately at the TAGGED reverse machine's size (endmark.md's twin: up to 2x reverse states), which is owed before B3's build.
### D164 addendum 4 — one lowering per artifact: where the mark is used by one machine, every machine of that artifact uses it (Frank, 2026-10-12, session 110)

- **Ruling (Frank):** "we didn't include the match end tag everywhere because of extra states. but if a pattern uses it twice, include it in both places. i don't think its slower."
- **Reading (manager):** the B3 panel's blocker (docs/dev/reviews/2026-10-12-r3-b3-endmark-revend.md S1) is a MIXED artifact: addendum 3 kept forward `$`'s view while B3 lowers the reverse machine, so the tie arm's relocate seeds the lowered reverse machine at the view-based forward machine's end. The rule is per ARTIFACT consistency: an artifact whose rev-end walk uses the mark lowers `$` in its forward (and anchored) machines too, so every machine answering "where does the match end" reads one lowering and endmark.md §2.2's argument holds as written. Addendum 3 stands for artifacts that never use the mark. Cost: the forward growth emcensus measured (+27% states corpus-wide) applies only to the rev-end population; on rev-end artifacts the forward machine runs only on the tie/relocate and composite paths, and per-byte DFA step cost does not depend on state count, so "not slower" is the expectation — to be confirmed by measurement on those artifacts (forward size and the relocate path's time), not assumed. S2-S4 (class-dependent distances, scan-edge merging on distance sets, overflow behaviour) are unaffected by this and still apply.

### D164 addendum 5 — B3 revision 2's questions ruled (Frank, 2026-10-12, session 110; docs/design/endmark.md §R.9)

- **Q1:** "give it the bit" — `-fno-rev-end-onewalk` takes PCREC_BIT(56) (bit 55 went to the kit's `-fno-kit-size-drop`, R17-b); 7 bits remain, above [IFACE-PUSH]'s <= 4 trigger.
- **Q2:** agreed — selective tagging deletes nothing; the two-seed walk stays as the F0/F3/F4 rows.
- **Q3:** agreed — the VM keeps `$` as an assertion. Addendum 4 is PER ARTIFACT over the machines that answer the end from an automaton (forward, reverse, anchored DFA); the VM computes the end by running and lowering would add a choice point (frames, steps, the give-up surface, D158) for no answer. Frank: "We are not going to be consistent for its own sake."
- **Q4:** [REVBLOCK-VIEW] filed (plan.md).
- B3 is BUILD-READY on endmark.md revision 2; sabotage S881-S890.


### D164 addendum 6 — E2 is a ROW of the graph form's one lowering table (Frank, 2026-12-01, e2-placement: "agree with lean")
- **Question** (docs/design/checkers/checkers_arch.md, owner question e2-placement; framed both sides in docs/design/checkers/checkers.md §6.4): is E2 (the forward trailing-lookahead lowering, ruled by addenda 1 and 3, designed as endmark.md §6 row E2, not built) a row of the one lowering table, or superseded by the lookaround product?
- **Ruling:** a ROW, chosen PER ARTIFACT (addenda 4 and 5) for path-final bounded positive lookaheads, ahead of the product row. Its DFA column is the product's path-final case (no second DFA mechanism); its VM column is E1's `A_ENDMARK` rewrite, whose pass ACTS on the row recorded on the node and never re-decides. What only this row gives VM artifacts: an exact prefilter, captures inside the lookahead reported directly, a longer required run. Built as graph_form.md's unit U4 when scheduled; independent of U3 except through the table.

## D165 — find-all state lives in a FIND-ALL ITERATOR: one fixed `rx_iter` with an inline aligned state buffer of DERIVED size S; one exported call per match (Frank, 2026-10-13, session 112)

**Context.** Frank ruled (session 111) that SIMD find forms must keep their find state (D155 add. 4.1's `next_candidate(&state, lo)`) across the calls of one find-all; today a find-all is the caller's loop over the one-shot `<prefix>_search` (match_api.md §3.1.3), so each call discards the block's remaining candidates. The mechanism was open. The manager's first leaning (an artifact-owned `<prefix>_find_all`) was WITHDRAWN: D41 item 5 had already ranked this exact problem (emitted loops; a cursor over a caller-declared carry struct as the designated additive extension; batch find-all rejected), and a callback form inverts control and pays an indirect call per match.

**Decision.**
1. **The mechanism is [FINDALL-NEXT]'s iterator** (`rx_iter it = RX_ITER_INIT; while (<prefix>_next(&it, s, n, caps)) ...`). The iterator binds `s, n` at init, its `lo` never decreases, one iterator belongs to one thread, and the subject is immutable while iterating: carried state is valid by construction. `<prefix>_search` stays one-shot and stateless (§5.3 untouched).
2. **One family, one struct.** Find state (this ruling), [OPT-HYB-RESEED-XCALL]'s cross-call density hint and the empty-match/NOTEMPTY_ATSTART retry are all "state carried across the calls of one find-all"; they live in the one iterator.
3. **`rx_iter` is ONE fixed, unprefixed ABI type** (rx_ctx's family), never a per-pattern `<prefix>_iter` (Frank: artifacts must converge on one composable interface, `rx = lookup(..); rx->search(..)`, the [V-E] item (1) / [ART-MGR] S1 `rx_entries` struct; `next` joins it as a prefix-independent entry).
4. **State storage is an inline, aligned buffer of size S, DERIVED, not picked** (Frank: "a union of all possible storage setups"): every storage user declares a row (each kit form per width, the reseed hint, the retry bit, ...); S = the max over artifacts of what one artifact holds AT ONCE (a union across alternatives, a SUM across a compound's parts that carry state simultaneously, D163). S is a public-header constant; each artifact statically asserts its need <= S; a row outgrowing S raises S = an abi event (ritual pre-1.0). A caller-supplied pointer+size buffer was declined (a pointer chase per call).
5. **Indirection budget (Frank: "lets be mindful"; no hard restriction):** one EXPORTED call per match, never a chain (`next` contains the search body, it does not wrap `_search`); `rx->entries->next` is the artifact's own function pointer, no trampoline; the advance rule, the kit's body and a compound's parts stay `static` (D88 add. 1); iterator init writes one validity word, never a memset of S. The build's acceptance carries a NAMED measurement: iterator vs today's `_search` loop on dense tiny matches (`a` over `aaaa...`, `\w+` over prose, a one-byte subject) — at parity or better; worse is a finding, not a tolerance.
6. **Kit boundary (D157, facts not methods):** pcrec provides S bytes at alignment A, fresh state per iterator, monotone `lo`, same unchanged subject, one thread. What the state holds is the kit's; its rows declare their state need as they declare `size`.

**Consequences.** [FINDALL-NEXT] moves off "decided at [IFACE-PUSH]" and becomes R17-b's prerequisite (Frank: API-bearing features before [IFACE-PUSH]). It is emitted scaffolding: an abi event + spec hunk (D76/D94/D80). The bench's find-all cells see the gain only once its driver uses the iterator (a relay after the build is designed). Not designed yet: the build waits on the kit's state-size facts and a discussion of the design.

### D165 addendum 1 — the kit's state facts (pcrecdev3, 2026-10-13; memfn/docs/responses.md on lane/memfn-r17 2ea4b1db5)

- **Size/alignment:** 24 B at 8-byte alignment at EVERY width (w8 SWAR, SSE2, AVX2; an unrequested AVX-512 W=64 the same): `base`, `top` (size_t) + a u64 position mask. No vector register is kept, so no 16/32/64 B alignment need; only a block wider than 64 positions would grow it (+8 B per 64), none planned. The spike's 40 B carried an (s,n) misuse guard D165's terms make redundant.
- **Simultaneous states:** one per stateful FIND site; every ALPHA artifact has exactly one per search entry. Whether pcrec ever emits two live FIND sites on one search path is an EMISSION fact owed by pcrec at design time (the sum rule of item 4 applies if so).
- **Validity:** zero-init + the same unchanged (s, n); no previous match end and no reset on `lo` jumps (a `lo` outside the cached block falls to a fresh scan; monotone `lo` is where the cache pays). Position-independent: copying an iterator is safe.
- **Reading (manager):** item 5's "init writes one validity word, never a memset of S" means NO memset of the whole buffer; zeroing a row's declared bytes (24 B here, three words) is within it. S's first measured row is therefore 24 B / align 8, so S need not be cache-line sized for the kit today.

### D165 addendum 2 — the iterator's four questions (Frank, 2026-10-14, session 112; docs/design/findall_iterator/findall_iter.md §10)

- **Q1 (agree):** the iterator matches PCRE2's GLOBAL iteration (the anchored NOTEMPTY_ATSTART retry after an empty match), gated on `reports_empty`; `_search` and the §3.1.3 loop are untouched.
- **Q2 (time it), REFRAMED by Frank:** "the batching was in my mind an internal thing ... a way to get rid of the per call overhead by caching the results internally (say at the compound function level) and then providing them with next calls." The target is INTERNAL batching: the controller finds several matches per internal pass, holds them in the iterator's state and hands them out one per `next`, so the API stays `next` and the per-call cost is amortized. A public `next_n` is an optional extra, not the mechanism. Both are timed in the parity slot before anything ships. Open for the revision: the buffer's size against S (spans only; captures per buffered match need K x slots or a capture-free rule), and in-order delivery of buffered matches before a later give-up.
- **Q3 (bind, for sure):** `rx_iter it = RX_ITER_INIT(s, n)` binds s and n once; `next(&it, caps)` takes no subject. A mismatch is impossible by construction.
- **Q4 (agree):** `PCREC_ERR_ITER` (-10), below `PCREC_ERR_FLOOR`, refuses a foreign, uninitialized or mis-bound iterator; never a silent rebind.
- **Where buffered results live (Frank: "_in versions provide memory. perhaps the buffered results live there?"):** yes. `rx_iter` keeps only the small state that must persist (binding, `lo`, `rc`, flags, the kit's slot, within S). The result batch (K spans, plus captures if wanted) lives in caller-provided `_in` memory (`rx_buffers`, match_api §10), bound at init (`RX_ITER_INIT_IN(s, n, &bufs)`) with `rx_buffers`' lifetime rule. The caller sizes K, so captures per buffered match are not constrained by S. Without `_in` memory the iterator batches nothing (correct, unamortized). The pointer chase is per batch, not per match, so D165 item 4's objection does not apply.
- **Error reporting (Frank asked how the iterator says there was an error; per findall_iter.md §2.1):** `next` returns 1 for a match and 0 otherwise; `it.rc` says why it stopped: 0 = done, a give-up code (§4, D158) or `PCREC_ERR_ITER` = it ended there. The state is sticky (later calls return 0 with no work). A three-valued return was rejected because `while (next(...))` would spin on a give-up read as a match.

## D166 — decision-making MEASUREMENTS are versioned, internally consistent SETS, loaded at compile time with a default in the binary (Frank, 2026-10-13, session 112)

**Context.** D161 addendum 12 made decision-making measurements a class distinct from limits and D149 constants (visible data with provenance, a formal method, remeasurement). Frank then ruled their organization.

**Decision (Frank).**
1. **Selections move automatically** when the measurements change, but the measurements come as a **SET**: one box, one run, one method version, never mixed across runs. Sets are versioned and committed; pcrec is compiled with the latest set by default and can be **rolled back** to an older one by name. A default-set change carries a mover census in the same commit.
2. **Measures are RELATIVE within a set.** Different machines give different absolute values; each set must be internally consistent. Decisions read ratios (every crossover is cost over cost, in bytes); a set stores costs in units of the scalar walk's per-byte cost plus the derived crossovers, with absolute ns kept only as provenance.
3. **Specified and loaded at COMPILE TIME, with a default in the binary** ("someone might set it up to do a measure on installing pcrec on their machine or for purposes of using pcrec on a particular machine"): a measurement set is the machine-side twin of the analysis object (D162: data-side knowledge, default bundle in the binary, user bundles loadable). The knowledge record's key A becomes "which measurement set"; ISA availability stays a separate fact.

**Manager reading (shape, not yet designed).** `--measures=FILE|NAME` + a config line (the `--analysis=` precedent); the artifact stamped with the set's id + hash (one scaffolding abi event); [ART-MGR]'s cache key includes it; `--list-measurements` lists every row with provenance and its reader rows ([LIST-TABLES]); the generic class (D161 add. 12) is a DERIVED envelope set, labelled composite; an install-time measurement tool measures only the crossovers the rows read, reports its noise floor and refuses a noisy run. Invariant: answers never depend on the set (every form is answer-identical); an artifact is a function of (pattern, options, analysis, measurements).

**Consequences.** Plan row [MEASURE-SET]. First customer: the kit's R17-b′ thresholds; build trigger: R17-b′'s build. Open for its design note: the relative unit, analysis-format vs sibling file, the install tool's home.

### D166 addendum 1 — perf counters are OPTIONAL diagnostics, never required (Frank, 2026-10-14, session 112)

- **Ruling (Frank):** "don't make the branch-miss pass required as not everyone has the paranoia set to 2." Hardware-counter passes (`perf stat`, F2-style branch-miss counts) need `kernel.perf_event_paranoid <= 2`, which is a per-box system setting.
- **Rule:** no measurement set, method, gate, acceptance bar or install-time tool may REQUIRE perf counters. A perf pass is an optional diagnostic: when counters are unavailable it skips loudly (stated in its output and in the set's provenance) and nothing downstream fails or changes a selection. Sets are producible from timing alone.
- **Addendum 1.1 (Frank, same day):** "have the script that does the measure suggest a paranoid setting for more data." When counters are unavailable, every measuring script and the install-time tool prints a SUGGESTION, never acts on it: the current `kernel.perf_event_paranoid` value, that 2 or lower enables the optional counter pass, what extra data it would add (branch misses, the predictability diagnosis), and the commands (one-off `sudo sysctl kernel.perf_event_paranoid=2`; persistent `/etc/sysctl.d/99-perf.conf` with `kernel.perf_event_paranoid = 2`). The tool never changes system settings itself.

### D166 addendum 2 — the default before a second official set, and stale defaults (Frank, 2026-10-14, session 112; panel docs/dev/reviews/2026-10-14-r1-measure-sets.md)

- **Q-MS-1 (Frank: agree):** until a SECOND OFFICIAL set exists (stage M2, the F5 Zen 1 run), a bare compile reads the LATEST set (D166's literal reading). The generic envelope becomes the default at M2. Reason: before M2 the envelope cannot be built from official members, and at n=1 it would drop the cost rows and move selections.
- **Stale default (Frank: agree):** when a measured form's (normalized) body changes after its set was measured, the default set is CARRIED STALE: the listing flags the stale rows and a manager reviews them; it is never a landing gate (a re-measure needs a quiet box or a bench window, and kit text changes must not wait on one).

## D167 — the build hold is LIFTED; zen4-grid2 GO (one streamed condition); R17-b′ build GO; Q-R17P-9..14 ruled (Frank, 2026-10-16, session 113)

**Context.** Session 112 closed under a build hold (designs + panels only). The kit delivered R17-b′ rev 2 (`docs/design/memfn/r17b_prime.md` on lane/memfn-r17 c90d65e53) with a grid2 GO REQUEST and six questions for main/Frank.

**Ruling (Frank):** "build hold lifted. full steam ahead. zen4-grid2 go per your rec. proceed to r17-b."
1. **Build hold lifted** for main and the kit: builds proceed on their designs (panels still precede or accompany them per D6).
2. **zen4-grid2 GO, Q-R17P-9 option (B):** ONE streamed condition gives both the set's constants and regime_eval's in-sample reference R_in (~96 min with the optional items; the grid1-extension harness build first). Cost accepted: regime_tables §3's S0 row is re-derived on grid2; grid1 prototype figures stop being directly comparable (nothing gated reads them after B4).
3. **R17-b′ build GO** (the step plan B0..B9 of r17b_prime.md §3, first delivery B0-B3b; LOCKDOWN at B4).

**Main's rulings on the kit's questions (manager, under Frank's "full steam ahead"; each was the stated recommendation):**
- **Q-R17P-10:** retire pcrec's 16 B K5 pair-hit row when presence becomes the kit's; S = 48 B, changed once at the iterator's own abi event. If a path the merge does not cover still needs it, S = 64 B (re-raise then).
- **Q-R17P-11:** the landmark admission (`req_landmark_admits`) stays pcrec's (a choice of ORIGIN, D161 add. 9); the kit computes it in the B3a shadow only, as evidence for framing (b).
- **Q-R17P-12:** the PF comment's text change rides B4's commit (its abi event), so B2 stays zero-mover on every arm incl. `-fcomments`.
- **Q-R17P-13:** Q-REVAL-11's "the routing commit waits for PASS" gates the first commit whose picks MOVE a byte (B4). B2/B3b route only rows that reproduce today, gated by byte identity + the shadow comparator, and may land while the judge runs. LOCKDOWN stays at B4. (Manager reading; Frank: "#3 agree", 2026-10-16.)
- **Q-R17P-14:** `libc:<name>@<version>` is provenance in a measured row's `deps` plus a SET-level `libc-mismatch` listing flag (as `compiler-mismatch`), never row staleness — the artifact runs against the caller's library. Main (measure_sets' owner) takes the third dependency owner on these terms.

**Consequences.** Main's own step in the plan, E-1 (window_contract S1: `mf_analysis` with the frequency kind always present), is now buildable and sits between the kit's B2 and B3a. E0 (zero-mover `entry_rows[]`, compound_entries.md) is buildable after the cmprev revision.

### D167 addendum 1 — three rulings re-read on the kit's R17-b′ rev-2 panel (manager, 2026-10-16, session 113)

- **A7, the reading of Q-WR-1 / D161 add. 15 ("R7 LINER governs covers of 2+ terms"):** MEMBERS, not cover terms. One-member covers follow D1, and the VM hat seek at |S| = 1 stays on WALK. The hat's |S| = 1 move to V1 leaves B4 and becomes a MEASURED B5 row, fed by grid2 item 3's one-byte arms (WALK vs V1 one-term at the one-byte hat consumers (DFA_HAT and VM_ATTEMPT)). This shrinks B4's mover set. Reason: the move then rests on a measurement, not on R17-b's precedent (D77). It is answer-identical either way. Flagged to Frank as a reading of his ruling. (Wording corrected 2026-10-16 per the kit's Q-R17P-20: the VM hat is a VM_ATTEMPT consumer; grid2 item 3 gains VM_ATTEMPT cells.)
- **A10, amending Q-R17P-10:** do NOT retire K5's 16 B pair-hit row on the merge alone. One 8 B `valid_until` does not keep find-all linear when there are 2+ REQUIRED spans or a two-stream form (K5's shape), because a far span is rescanned on each expiry; 67 corpus patterns sit on P0's no-DFA routes with 2+ required spans. The new rule: retire K5 when a kit form is proven single-pass over its spans. S is derived from the DECLARED carried positions (8 B per position per form, D165 item 6) and re-derived at the iterator's abi event. "S = 48 B" is withdrawn as a fixed number.
- **A11, refining Q-R17P-11:** the landmark admission stays pcrec's. Its input is restated as a FACT: the start set's prior mass, h and K, with no read-back of the kit's form or of "what the displaced scan skips" (`emit_dfa.c` ~7920-7934 priced a kit method, contrary to D157). The arithmetic is the same and nothing moves; only comments and names change. Until it is restated in code, it is recorded as a D157 exception.
- **A4 (noted, not ruled):** the kit's rev 3 will propose a define-time query (facts in, form CLASS out: exists / proven0 / libc-free, never the form) for readers that run during row selection, before any site is defined. It is a contract change, main reviews it at rev 3, and B2 depends on it.

### D167 addendum 2 — knowledge stamps mean CONSULTED (Frank, 2026-10-16, session 113; window_contract.md rev 3 Q3)

- **Ruling (Frank): "q3: consulted."** `<PREFIX>_FINDINGS` and its [KNOW-SRC] sibling `<PREFIX>_MEASURES` list a kind iff a pcrec reader asked it OR a kit row read it (the kit's per-kind, layer-invariant `consulted` bit at `mf_art_end`, from B3b). They never list what was merely OFFERED. Consequences: E-1 is zero-mover in every arm (no abi event, no D80 hunk); findings.md 5¶9 stays true; findings §6 #22 / S314 keep their `""` witness.

### D166 addendum 3 — a defined format may have several readers (Frank, 2026-10-16, session 113; measure_sets.md rev 3 OQ-1)

- **Ruling (Frank):** "we currently have 3? readers for rxt format. the value in have a defined format is that you can have different readers for data. insofar as the mechanism is parsing, i think this is ok."
- **Rule:** the evaluator-params kind has ONE format and digest spec (measure_sets.md §9, the [KNOW-SRC] home). pcrec's knowledge module owns storage, listing, digest and stamp; the kit keeps its own reader. Several readers of one DEFINED format is not a parallel mechanism when the shared thing is parsing. The format is the contract, and R5 cross-checks the readers. The scattered-data concern (the NEW-DATASET lens) is answered by the single home and spec, not by a single reader.

### D163 addendum 8 — part layout is SWITCHES first; the dial positions are presets over them (Frank, 2026-10-16, session 113; compound_entries.md rev 3 Q6)

- **Q6 (Frank: agree):** when the set has no `θ_hot`, `+1` falls back to the `0` layout, with two distinct stamped reasons (`threshold-unmeasured`, `no-material-rank`).
- **Plus (Frank):** "we need to have this be switches or a --X=y type parameter so that someone can set this directly. then the tuner simply dials in the switches. in practice, this is a huge impact on .o size and should have finer grain control."
- **Rule:** the part-layout policy is exposed as caller-settable controls, finer-grained than the five positions (a valued `--X=y` parameter and/or deny/force switches; the grain, e.g. per part class and/or per rank threshold, is the design revision's to propose). The dial's five positions become PRESETS, each a declared row of switch settings (first-match, D103's policy-table shape). An explicit switch overrides the dial's preset. This supersedes rev 2/3's filing of the override spelling to [IFACE-PUSH] as U10. The controls are designed now. Their final CLI spelling, and whether a control is a flag bit or a valued field, follow the interface rules ([FLAG-ACCESS], the ≤4-free-bits trigger); a valued parameter consumes no flag bits.
- **Consequences:** compound_entries.md revision 4. E0 (position 0, zero movers) is unaffected. E1 (the first live non-zero cell) builds on the switch form.

### D165 addendum 3 — no per-call misuse guard on the iterator (Frank, 2026-10-16, session 113; findall_iter.md rev 2 panel IT4)

- **Ruling (Frank):** "i a weary about too much hand holding ... if the user is using the wrong calls, thats on them."
- **Rule:** `<prefix>_next` does NOT check the iterator's owner. Passing an iterator bound by artifact A (or carrying A's buffers) to artifact B's `next` is UNDEFINED, stated in the spec hunk like the subject-immutability rule (IT5). The `owner` field, its per-call compare, its setter store (IT4's fix), S931 and the foreign-owner `B` arm are dropped. The header word stays: FRESH/BOUND/ENDED is the iterator's own state machine (stickiness, bind-on-first-call), not a guard. PCRE2 precedent: `pcre2_match` does not verify that match data belongs to the code. A debug build may add checks later; none ships in the hot path.

### D167 addendum 3 — a knowledge stamp is the UNION over compile attempts (manager, 2026-10-16, session 113; window_contract.md rev 3.1 Q6 / F-5)

- **Finding F-5 (lane wcfix's C-PERT prototype):** the stamp reports only the FINAL attempt's asks. On `(\p{Xwd})x` and `x(\p{Xwd})y` under `-e utf8 -fno-req-byte`, the stamp is `""` although attempt 0 asked and the emitted bytes move with the data.
- **Ruling (manager, a stamp-correctness fix):** `_FINDINGS`/`_MEASURES` list a kind iff ANY attempt of the compile consulted it (a pcrec reader asked or a kit row read it), rendered once at the single render point after `mf_art_end` (rev 3.1 §3.7.3a). It is its own small abi event, landing beside the render-point commit RP, with a mover census. C-PERT is its standing control.

### D162 addendum 4 — provenance is the answering BLOCK's own declaration, not its chain position (Frank, 2026-10-16, session 113; window_contract.md rev 3.1 Q5 / panel M2)

- **Ruling (Frank: "agree"):** a query's provenance (`measured` / `prior-authored` / `prior-none`) is read from the provenance stanza of the BLOCK that answered it (`source`, closed `fidelity`, `bytes`). `measured` requires `source measured` and a non-synthesized `fidelity`. The chain (findings.md §7: the named bundle, its `include`s, then the built-in `default` terminal) decides only WHICH block answers, first-match per query; the answering block's data decides how far it is trusted. Provenance is therefore per QUERY: a bundle may answer byte-rate as `measured` while run-rarity falls through to `default` as `prior-authored`. A byte-identical copy of `default.rxt` under another name stays `prior-authored`.

### D163 addendum 9 — the part rank is STATIC (Frank, 2026-10-16, session 113; compound_entries.md rev 4 Q7)

- **Ruling (Frank): "static and predictable."** The edge rank R0-R3 is a property of the call site, defined in tuning.md. A typed `--part-inline-rank=R1` means the same parts for the same pattern and controls on every box, under any analysis object. Profile-driven hotness, if ever wanted, arrives as a NEW threshold value (e.g. `profiled`), never as a redefinition of a rank (U9, re-shaped).
- **And (Frank): every such choice is visible on an opt-in DECISION CHANNEL** (plan row [DECISION-LOG]), not in one-off notes. This replaces the manager's proposed one-off stderr note for a demoted analysis bundle (D162 addendum 4's observability gap): that report is a member of the channel.

### D163 addendum 10 — pcrec, not gcc, decides part layout wherever a control or preset applies (Frank, 2026-10-16, session 113; compound_entries.md rev 4 Q8)

- **Ruling (Frank):** "if we have the switches/tuner then it should decide the outcome. predictability is important here. gcc deciding suggests it could change depending on the version/arch."
- **Rule:** at every non-zero dial position, and under any explicit control, every part's layout is PINNED by pcrec with explicit attributes (`always_inline`, or `static noinline noclone`, LK-3). No preset or control value leaves a part to gcc's heuristics. `auto` is withdrawn as a preset value. Q8 is answered: the `+1` preset is hot parts inline, the residual `shared`.
- **Position `0` (Frank, same day: "0 as [emitted] is fine"):** position `0` stays AS EMITTED, the zero-mover baseline. Its layout may follow gcc version and arch, as today. Only non-zero positions and explicit controls pin.

### D163 addendum 11 — part-layout checks are per ROW through flags (Frank, 2026-10-16, session 113; compound_entries.md rev 4 Q9)

- **Ruling (Frank: "agree"):** each layout row is checked by setting its control on corpus artifacts with a subject of its class. A synthetic witness, with a hand-written expected `nm` set, is used only where no corpus artifact has the subject. Preset populations are reported per position with a K35 floor, and adjacent presets are NOT required to differ on the corpus. Explicit controls go live at E1, independent of the pinned preset cells.

### D163 addendum 12 — parts are the units; every exported entry stays an independent thin controller, ready for selective emission (Frank, 2026-10-17, session 115, approving E1)

- **Direction (Frank):** each part function is a unit and the exported entries are built from those blocks. Under space saving, entries do not call each other; the layout choice is only whether a part edge is a shared call or inlined. Frank: "I'm ok with that."
- **What the design already holds:** compound_entries.md I3 (no exported-to-exported call, ever; static twins) and the W1/W2 wrapper table (`_search` and `_search_in` forward to one static body). E1 must keep both, and must not add an edge from one exported entry to another under any control or preset.
- **For [EMIT-ENTRIES] (design consideration, not built at E1):** Frank wants finer emit control, where not every export is emitted (e.g. no separate `_search` and `_search_in`). E1's design states the emission-unit view: the unit graph IS the part graph plus the entry rows, so an unnamed entry is simply not emitted and a part with no remaining caller is dropped, with no re-layout. The formal `--emit` language (entries, `main`, comments, `rx_info`, value-add units) stays [EMIT-ENTRIES]' implementation.

### D165 addendum 4 — the iterator meters per LOGICAL SEARCH (manager, 2026-10-16, session 113; findall_iter.md rev 3 Q-I1)

- **Ruling (manager; Frank: "this was your call", then concurred: "each logical search should have its own"):** the give-up budget is one meter per LOGICAL search: what one `_search` call or one `pcre2_match` call would be. Inside the iterator, the NOTEMPTY retry, the following search and each search of a batch fill each get their own meter. D163 add. 6 Q1 ("one meter per exported call") stays true WITHIN a logical search: a compound's parts (split's F and Q) serve one `_search` and share one meter. The combinator row carries the difference as its `meter` column: `shared` (split) or `per-search` (iterate).
- **Reasoning, recorded so a future contention weighs it rather than the label:** (1) A give-up is an observable answer (D158): it must not move when an internal choice changes. Under one meter per `next`, batching or the retry would let earlier searches' work exhaust a later search's budget, so the same subject would give up at different matches with batching on and off. (2) PCRE2's own global loop gives the retry its own `pcre2_match` call and limits, which pcrec's iteration semantics follow (D165 add. 2 Q1). (3) Q1's intent was "the caller's one operation is metered once", and for the iterator that one operation is one search.

## D168 — context around a search span is ONE `span_facts` producer of per-offset sets; `\b` reaches it through the fold, fixed lookbehind directly (Frank, 2026-10-18, session 118)

- **Decision:** the facts the kit's find-window contract can use about the subject BEFORE a span's offset 0 (and, mirrored, after its end) come from ONE producer in `span_facts` (`src/facts/spans.c`, the slice kit_proof U1 already carries as UL-0): the per-offset `S_d` list extended to negative offsets. Each context record carries {set, includes-absent, exact}. Members: `\b`/`\B` enter through the previous-set × next-set FOLD (only once the next side is known does the two-offset relation become one set at −1, with the absent bit, since start-of-subject reads as not-`\w`); a FIXED-WIDTH POSITIVE lookbehind enters directly (one set per offset, no absent bit); a WIDTH-1 negative lookbehind enters as the complement set. A negative lookbehind wider than one character (a disjunction, not a product) DECLINES. An alternation inside a lookbehind gives per-offset unions, marked NOT exact: usable as a necessary condition by a search filter, never by a proof (`cover` reads exact sets only, the C8 test applied to context).
- **What it is NOT:** a tree rewrite. The producer READS A_CTX nodes and lookbehind bodies; no engine's bytes move (kit_proof §3.2's cost of a rewrite). Extending A_CTX itself (the "next character exists" test) stays [DD-11.5]'s own question, for engines that benefit (`(?m)^`).
- **Why:** Frank: the fold's long-run purpose is search spans for the find-window contract, and `\b` before offset 0 and a fixed positive lookbehind are the same fact in span form; handling them separately would be two mechanisms for one fact (memory: general mechanisms, not special cases).
- **Consequence:** dd11_family_2026-10-18.md §1.6 item 6 is answered (the fold is this producer's `\b` arm, designed with [DD-11.5] as one thing, not its own row and not a tree fold); the [DD-11.5] design review carries it as the shared target. Items 1-3 still need Frank's rulings.
- **Revisit when:** a consumer needs a context fact that is not a per-offset set (e.g. an unfolded `\b` as a two-offset relation).

### D168 addendum 1 — the text-substitution route is RETIRED; the definitions table is documentation and oracle, never a compile input (Frank, 2026-10-18, session 118: "if CTX eliminates the need to rewrite, say so; we don't need to keep its ghost")

- **Ruling:** [DD-11.5]'s original charter (splice the table's core-syntax TEXT into compilation and re-recognize it) is withdrawn. Every entry reaches the compiler as a NODE built by the parser: the sets since [UCP] U1, `\b`/`\B` and single-character lookarounds as A_CTX since U2 (UD-2 "normalize to a node, not to text"), `$`/`(?m)$`/`^`/`(?m)^`/`\Z` as their existing kinds.
- **Option-dependence needs no table:** the `predicate` column's job (e.g. `DEF_UCP_W`, a `(?m)` scope) is done by the parser, which resolves modifier state onto the node at parse time (D62) and picks the set or kind accordingly, as `\d` under UCP already does.
- **The table stays,** as what it already is: the `--list-definitions` contract surface and the oracle's reference. Any spec wording that says an entry "substitutes" at compile time is a doc finding, filed, not a reason to keep the route.
- **What survives of [DD-11.5]:** (a) D168's context producer; (b) the open question whether `A_BOL`/`A_EOL` (multiline field) retire into A_CTX with an absent-aware truth function. That is a node-to-node normalization; Frank (same day): "I do like items that simplify even if there is no other benefit", so SIMPLIFICATION ALONE qualifies it, measured as the special cases it deletes (the survey counts 38 `A_EOL` references under `src/opt/` and `N_BOT_M`/`N_EOL_M` in nfa/dfa/emit_dfa), and is an abi event with its identity gate. Filed as an idea FOR THE REVIEW, which states the deletion count and the cost; nothing is built ahead of it.

### D168 addendum 2 — [DD-11.6] retired; D66's dependency corrected; "classes normalize to their definitions" confirmed met (Frank, 2026-10-18, session 118)

- **[DD-11.6] RETIRED.** Its customers no longer wait on the definitions-table reduction (which add. 1 withdrew): the reverse start-of-line item closed 2026-09-22 and its remainder is [ENG-ABS-CARET], covered by the shipped end-anchored search (Frank: "we have an end anchored search already; the rest is retired"); D63's second prefilter instance has no live row. **D66's stated dependency ("tranche C waits on the reduction") is stale and void.**
- **"Normalize `\d`-style classes into their class definitions" is MET.** The ruling's intent (Frank: no special nodes for `\d`/`\w` etc., so every class is handled one way) holds in the tree: the escape doorway's set port (`src/parse/ext.c`, PORT_SET) resolves the row's definition for the active options and builds a plain `A_CLASS` (`pcrec_ast_class_from_bits`, or `pcrec_setdef_class` under UCP); `AKind` has no per-escape class kind. How the bitmaps are stored (generated from libpcre2, tied to the definition strings by the self-oracle) is an implementation detail outside the ruling; the dd11_family survey's `cls_bits.inc` item is CLOSED.
- The survey's small closers (the `\N{U+}` UTF-mode oracle probe if the options pin allows, status lines on [ENG-LOOK] and [UCP]) are filed by the manager, not ruled.

### D168 addendum 3 — `\A`/`\z` fold at both layers, staged; the AST fold carries a derived CLASS column (Frank, 2026-10-19, session 118; ctx_span.md Q7)

- **Ruling:** P2d folds `\A`/`\z` at the NFA layer (`N_BOT`/`N_END` and their 12 engine sites delete; zero movers predicted). P2e then lifts the fold into the AST: `\A`/`\z` become `A_CTX` rows of the 9-cell table, and the table gains a CLASS column (`CTX_CONTEXT`, `CTX_PIN_START`, `CTX_PIN_END`) DERIVED from each row's grid, checked against it. Every analysis that needs "anchored at start / pinned at end" switches on the class with no `default:`, so a new class or a forgotten case is a compile error exactly as a node kind is today.
- **Why:** Frank asked whether the full fold could state the type clearly with specific predicates or flags; a derived, exhaustively switched class does, and removes the one cost the full fold had (data recognizers the compiler cannot see). The pin facts get one definition. `$`/`\Z` and `\G` stay kinds.
- **Cost:** P2e is a second abi event with its own mover census (the end-mark lowering's tagged form reads `A_END`, ctx_span N-3). No build without Frank's go.

### D168 addendum 3 note — P2d built (lane ctxp2d, 2026-10-20)

P2d folded `\A`/`\z` at the NFA layer: `N_BOT`/`N_END` and their engine arms are deleted and both lower to `N_CTX` rows (`SUBJECT_START`/`SUBJECT_END`), with `ctxfn_reads_membership` in `cr_ctx_reads`. Zero emitted-byte movers against 39457a796 (the start-arm sweep, byte and utf8 bases, and the recursion-identity gate), so it is NOT an abi event: abi stays 81 (D76/D94 key the abi on emitted text). P2e (the AST fold, the second abi event) is next and still needs Frank's build go. Report: docs/dev/lanes/ctxp2d_report.md (F-1 corrected in ctx_span.md §4.6; F-6 filed as K112).

### D168 addendum 3 note — P2e built (lane ctxp2e, 2026-10-21)

P2e built: `\A`/`\z` are `A_CTX` rows of the 9-cell table and the table's CLASS column (`CTX_CONTEXT`, `CTX_PIN_START`, `CTX_PIN_END`) is derived by grid equality, with the written column checked against it. The 8 sites that stayed special-cased on `A_BOL`/`A_END` now switch on the class with no `default:`; `A_BOL`/`A_END` and `pcrec_anchor_ctxfn` are deleted. The heavy chain measured ZERO emitted-byte movers against 73c2bb655 (plain and `--arms start`, every variant), so there is no abi event per D76/D94: abi stays 81, and D168 add. 3's "own abi event" was conditional on movers (N-3), which measured zero. Report: docs/dev/lanes/ctxp2e_report.md (validation verdicts in 7a).

### D168 addendum 4 — the context producer is the lookaround ITEM (positive one-sided lookarounds); `\b`/`\B` and the negative complement move to [CTX-FACTS-NEG] (filed at the lookaround L1 landing, 2026-11-19)

Filed by the manager at the landing of span_arms unit L1 (main merge d68a1294c), as span_arms.md §12 "D168 addendum, rev 3" states it (rev 3.3: what L1 BUILT, per review r55 TABLE-3). Text, without its inline revision markers:

"The context producer of D168 is ONE producer of per-offset sets at signed offsets: the lookaround
ITEM, assembled by the run walk (`src/facts/req.c`, its own statics) at each positive one-sided context node
from the fixed-width description's readers (`src/facts/desc.c`: the head column, the description read reversed);
the assembly moves into `desc.c` when a second reader of the item exists (D77). An `A_CTX` NEXT/PREV gives its set at 0/−1; a
positive lookahead gives the head column of its body (the positions every match consumes FIRST, at offsets
0..h−1); a positive lookbehind gives its body's description placed right-aligned at the cursor, united per
offset across width groups (offsets −h..−1). Each term is an EXACT byte set, a set of members (D187
addendum 1), never a hull; a term the run's domain does not admit ends the item there. The item has no form and no
absent cell: a SUPERSET form and an absent cell are not built until a reader needs them (D77; L3's bounded
variable-width lookbehind is the first). D168's named home, the span slice (`span_facts`), was deleted by
[COVER-CAP] stage 1; the cover's own edge context (the byte before and after its span) is the anchored
machine's walk (`src/gen/known.c`), which answers a different question (two-sided, per thread) and is not a
second producer of these sets. Every reader places an item in its own coordinates and reads it from this one
producer: the run (as pending guards), the kit's presence run span (the run uncut, `foobar` at −3 for
`(?<=foo)bar`: the owner's span, 2026-11-18; that this makes ONE producer is the manager's reading of his
ruling, checked against D168, D172 and D191.3 ), D172's window site,
[LOOK-LOCATE], [CTX-SIDES-PRODUCER]. A reader
that narrows the sets (the run's meet by set membership within `pos_set`) does so locally and never writes back.
[CTX-FACTS-NEG] keeps only what the item cannot state: `\b`/`\B` folded at an offset, the width-1 negative
lookbehind's complement, sets past the subject's end, and thread context. The `\b`/`\B` fold, the negated
one-sided rows and every negative lookaround are NOT item members: in the run walk they are CAT's width-0
unit (the EMPTY/E2 arm). Not stored as a fact until a second reader exists (D77). THIS ADDENDUM AMENDS D168: its title and member list. D168 named one `span_facts` producer with three
members (`\b`/`\B` through the fold, the fixed positive lookbehind, the width-1 negative lookbehind's
complement); from this addendum the ITEM is the one producer of POSITIVE one-sided lookaround sets, and `\b`/`\B`
and the negative complement move to [CTX-FACTS-NEG]. This is not D168's "two mechanisms for one fact": the
item states the sets a positive context REQUIRES on one side of the cursor; `\b`'s fold needs both sides (the
byte before AND the byte after, a relation the item cannot state) and the negative complement states what is
EXCLUDED, a different fact; neither is an item member, so each fact still has one producer. [CTX-FACTS-NEG]'s
scope here (`\b`/`\B` folded at an offset, the width-1 negative lookbehind's complement, sets past the subject's
end, thread context) adds the negative complement to the plan row's NOTE (`\b`, past the end, thread context);
the manager aligns that NOTE when filing."

[CTX-FACTS-NEG]'s NOTE is aligned in the same change (it now names the width-1 negative lookbehind's complement besides `\b`, past the end and thread context).

### D168 addendum 5 — the item's "second reader" move fires only for a reader of the WALK'S item (Frank, 2026-12-18, ruling `item-home`)

Asked when [FLIP-LOSSES] unit 2d (lane flipref2) stopped: the lookaround item is an OUTPUT of the run walk (it reads the walk's run state, depends on the walk's parameters, and is absent when the walk is denied), so add. 4's move into `desc.c` as a pattern fact would need a second walk. Owner, verbatim: "item-home: is this something that needs an adjustment to policy? i'm ok with that if its clear. if the walk produces data that is valid only for that walk then it doesn't need to be shared". RULING (manager's reading, stated to the owner the same turn): option (b). Add. 4's move fires only when a second reader needs the item AS THE WALK BUILDS IT; a reader that needs only DESCRIPTION facts (here the per-width-group byte sets of a lookbehind body, for the landmark-context filter LC) reads a `desc.c` producer of those facts, and the item stays the walk's private data. flipcand_design.md's unit 2d (arch RM-7) is revised to that shape before build.


## D169 — R17-b′ B4's default under unknown landing predictability is V1 (Frank, 2026-10-20, session 120)

- **Decision:** grid2 showed that neither search length (M9: V1 beats the walk at every N >= 8) nor candidate gap (M15) decides V1 versus the walk: landing predictability does, and it is a property of the data, unknown at compile time. Short candidate gaps tend to come with short subjects, whose total search time and absolute losses are small; large gaps come with large subjects, where throughput matters. So presume large gaps and large subjects, and all else being equal, default to V1. The walk stays the default only where a measured row keeps it (the VM hat, D1w, until F2); one-byte sites keep LIBC (D1); a measured or caller-stated regular regime may select the walk (R5's MEASURED-E path).
- **Effect:** `docs/design/memfn/r17b_prime.md` (rev 4) states this as B4's default; B4's own measurement names its regular-landing bench cells as EXPECTED losses up front. Nothing builds from this alone. B4 still waits on D163 add. 8's layout controls, E8 PASS and M0. The ruling notice is the last entry of `memfn/docs/responses.md`.
- **Revisit when:** a real (non-synthetic) workload shows dense regular landings over a large subject.

- **Addendum (Frank, 2026-10-21, relayed by the kit; REVERSES the default above):** "use the walk when the subject is not known". On real held-out text, B4's kit-tier E8 refuted the V1 default: under the minimal-E8 plan (D170), V1 lost 2-41% on 35 of 94 cells (dense, predictable stops in English logs, code and prose). The two later twins found no form safe everywhere: flattening the mask costs more (kit lane flat); a per-stretch adaptive producer does not pay, and its walk mode is not the walk (kit lane adatwin); M64 is the best single form at −7.1% for 2.1x the walk's .text and still loses on dense English. **Ruling:** when the subject is not known, a set-FIND site uses the WALK; V1 or a wider mask form is chosen only where a measured or caller-stated regime says the stops are sparse or irregular (R5's MEASURED path, or a future subject analysis). **Effect:** B4's V1 movers disappear; the kit re-scopes B4 to route the existing rows with no default byte move expected. [MEMFN-POSCOST]'s counts stand, but its triggers now need a non-walk default to matter. **Revisit when:** bench or user evidence shows the gain without the dense losses (plan row [MEMFN-SKIPSWITCH]). Source: memfn/docs/responses.md on lane/memfn-r27 (cf5909eb1). Closed record (evidence, sizes, the ruling, what not to retry, when to re-open): docs/design/memfn/walk_vs_v1_record.md (kit, lane/memfn-r27 e19ad26a4; on main when the kit branch merges).
- **Note (Frank, 2026-10-21, Q-R17P-27 re-answered after the walk reversal):** F2 (the VM hat's one-byte-set attempt search -> V1 at B5) is NOT built; V1 on the VM hat waits for [MEMFN-REGIME] with the DFA side ("it'll have its day"). Supersedes the earlier same-day YES, which predated the reversal. Source: memfn/docs/responses.md on lane/memfn-b4scope (a7d6dea65).
## D170 — B4's kit-tier timing bar is the minimal E8 (manager, 2026-10-21)

**Decision.** For R17-b′ B4, the kit-tier timing bar in `docs/design/memfn/r17b_prime.md` §9.2 items 1 and 3 and §3.1a's E8 row changes from "G0-G4 per layer and filter" to: G0 counts, G1 against always-walk, G3, §9.4's per-cell rule against the pre-registered expected-loss (EL) and short-subject (SS) list, and §9.2 item 2's term-count check. E4b and E14 leave B4's gate list. Every dropped piece keeps its revival trigger in `r17b_prime/e8min/plan.md` §3 (a third interacting row, more than two forms at one site, a second box, or a constant fitted after reading J1).

**Why.** Frank, 2026-10-21, on the E8 go: "Build what is needed and not theoretical needs. These things have a way of ballooning." And: "This is a testing harness so it's valuable but I don't want to spend too much time here unless that time adds value. Spend more time engineering on the core product." B4 has one moving row (R7), fits nothing from J1, and keeps its official verdict on the bench run on targeted hardware. The dropped machinery (replay, cross-fit, sealing, regime caps, dispatch timing, a second box) answers questions B4 does not ask.

**Condition.** This bar is TIMING only. B4's correctness gates are unchanged: zero answer movers, the identity sweeps, mech rows for every new or moved anchor, and make test.

**Revisit when** any trigger in plan.md §3 fires. Then the dropped piece returns for the step that needs it.

## D171 — the find-all iterator's fixed setup cost is accepted (Frank, 2026-10-21)

**Decision.** The parity slot's FINDING cells (c2 whole iteration on a 1-byte or empty subject, c5 one match on a 1-byte subject, c6 R1 the shared static-label body, c7 the caller stopping after 3 matches) show `I` about 1.8-3.9 ns slower than today's `_search` loop. Frank, 2026-10-21: "those are pretty degenerate cases ... I'm ok with the ~2ns overhead." These are STATED costs of the interface, not findings that block I1. I1 builds with `<prefix>_next` as the primary entry. The batch cell is `off` (B64 lost to `I` on every dense cell).

**What still holds.** D165's parity gate still binds the dense cells (c1, c3, c4), and the post-build gate re-times the built artifacts. A dense-cell loss there is still a finding.

**Why.** The losses are fixed costs on cells that finish in a few nanoseconds. On dense subjects the iterator is already faster (c1 -4..-6%). Part of the gap is the twin re-running `_search`'s entry checks on every call, which the built I1 hoists into bind.

**Noted for I2 (not decided here).** The public `next_n` (k = 64) arm measured 0.58x of today's loop on prose through the PLT (c3-4k R2) and 0.94x on c1. It also measured 26x on c7, where it filled 64 matches for a caller who wanted 3. B64's internal cache kept one exported call per match and lost, so the gain comes from removing calls, not from caching. Frank's idea of a caller-side macro over a local buffer is that shape; see the journal for 2026-10-21.

**Gloss (lane i2build, 2026-10-21).** "Noted for I2" above means the stage `findall_iter.md` revision 3 numbers I4 (`docs/design/findall_iterator/findall_iter_i2.md` rev 2, fam-3): I2 stays the kit's `st` stage. The decision text is unchanged.

## D172 — ONE unified window site replaces the REPORT-specific path (Frank, 2026-10-21, given to the kit; filed by main)

- **Decision:** pcrec states FACTS, not a layout ("don't overspecify representation"): spans, each with a start offset (negative allowed), a set per position, a required core, and a per-span verify-exactly flag, plus the subject facts. An off-subject position outside the core passes; inside the core it fails (absence only at the edges). Find-window and REPORT are the SAME request (REPORT = verify everything; the kit fast-finds a stop, then verifies). The stop choice moves to the kit as tables (M5, whose first row reproduces prefix_k: zero movers). Fixed lookbehinds and post-span lookaheads longer than 1 come with it, sourced from main's D168 producer; the UL-8 cap lift dissolves. Retiring, staged at zero movers: `ctx[]` and its caps, the REPORT kind, RPT's separate check, `plan_hint` (after the reproduction).
- **Why:** R-27 is a bug fix for an optimization (cover's REPORT row lacked the default build's skip); it should not adapt the old handoff. R-27's first design rewrote pcrec's stated site (panel r1-memfn-r27 blocker M1).
- **Effect:** R-27 has no build until kit design lane uwin's `docs/design/memfn/window_site.md` passes a D6 panel and the kit files a request for pcrec's builder restatement. That request includes Z2's cover-site statement (merged aeb381c25, harness-only, zero default movers) and the sabotage re-aims of S1130-S1141, S1144, S1148 and S1149 (the cover rows on disk; the S1257-S1290 range allocated to Z2 holds no files — corrected 2026-10-22 on the kit's notice), derived. B1 (cover on by default) waits on it and on B4'.
- **Revisit when:** the window_site design panel reports.

- **Addendum (build go, Frank 2026-10-21, given to the kit):** "if the critics and main like the plan then i approve. please proceed and test. for hex, make the judgement call. we need this regardless of where hex lands." The go is conditional on window_site.md rev 2 passing its D6 panel and on main's agreement, which is still owed. The hex8-bounded choice is the kit's judgement call; REPORT routing (B1) does not wait on hex8.

## D173 — compiled substitution is an independent element over an rx SHAPE, driven by the find-all iterators (Frank, 2026-10-21)

- **Decision:** Frank: "for substitution: it would be another entry item or a wrapper for a specific rx? i'd try to make it an independent element that can use an rx of the right shape but not a specific rx. i suspect that the rx/substituion relationship is either 1:N or even M:N. also, it might be good to allow glue between rx and sub. i guess what i am saying is to not presume interdependency if modularity is cheap. i think the best bet is an almost independent piece that turns a substitution spec into a function that runs like { while (next(...)) compiled_subst(subject, offsets, target). ...} (for discussion, not specifying). consider its interface with the iterators you just wrote."
- **Effect:** supersedes [M4-SUBST]'s "pattern AND replacement template compiled together into one emitted C function". Lane subst (worktrees/subst, off lane/i2build) revises the design (phase A, design only), then a D6 panel and Frank's discussion before any build.
- **Revisit when:** the revision shows modularity has a measured cost.


## D174 — caller-facing names describe behaviour, never architecture (2026-10-22)

- **Decision:** Frank, relayed by the kit session: "Outside the developers of pcrec, compiler architecture names have no meaning. I don't want to cause a disruption for memfn but use the guide moving forwards." A caller-facing name (a flag, an `rx_info` field or value, a CLI option, a stamp, spec prose a caller reads) names the BEHAVIOUR a caller sees or turns off, never an internal module or mechanism ("kit", "memfn", "proof", family letters, lane or row ids).
- **Scope:** not retroactive. The existing `--memfn=` namespace and the spellings already shipped stay. It binds new names and new spec sentences from 2026-10-22; the [IFACE-PUSH] review may apply it to old ones.
- **First applications:** the [IFACE-PUSH] candidate flag bit 57 is filed by behaviour (working name `PCREC_NO_WINDOW_REPORT`, not `PCREC_NO_KIT_PROOF`); the kit's S3 "cover" spec prose (its new match_api and tuning paragraphs) is reworded by behaviour before delivery; S3's two deny rows stay under `--memfn=`.
- **Revisit when:** [IFACE-PUSH] opens (decide whether to rename the legacy spellings there).


## D176 — stop-ranking study rulings: one priced stop choice, one decider for presence and stop (Frank, 2026-10-23)

- **Decision:** Frank's rulings Q1-Q6 on the kit's stop-ranking study (lane/memfn-stopstudy 0567def22, stop_ranking_study.md §10), given to the kit and filed by main.
  - **Q1 ("I agree"):** "which stop, found how" is ONE priced choice in the kit's Table A over (alternative x stop position x find method); Table B quotes each method's price for a set at an offset. Costs are VISIBLE in ONE table, the measurement set, shown through the existing `--list-measurements` (no new listing); each artifact stamps the set and revision it priced with. A cost changes under an option only through a visible key column or a different row, never a hidden adjustment (the SIMD layer changes which methods are available, not their cost; the target box or ISA selects the set; encoding is a fact about rates). A check asserts every cost an artifact used is a declared row of its stamped set. Costs are RELATIVE to the scalar walk's per-byte cost on the same box, raw readings kept as provenance, at a resolution fine enough that near-ties are decided by rates, not rounding.
  - **Q2 ("Yes. It sounds simpler as well"):** the Horspool skip becomes one METHOD in Table A's priced choice, priced (probe + rate x verify) / E[sh]. HORS_MIN and the separate admission rule are DELETED.
  - **Q3 ("Yes but make it a formal thing and build it as a library of values"):** the kit measures this box (zen4) far enough to fill Q1's cost table (memchr, two-stream pair and Horspool-probe cards plus verify per hit) as a new revision of the box's set, in a night window cleared with Frank, gated on the step-0 census. The library (a canned self-contained pcrec measuring script, closest-match selection over declared fallback rows, targeting another machine, the generic envelope) is [MEASURE-SET], already filed; `plan_cost.def` rows migrate into the sets.
  - **Q4 ("Yes let's go with these ideas"):** presence and stop stay two QUESTIONS with different prices but ONE decider, the kit's window family, from ONE statement. The window's span array also carries spans whose offset is UNBOUNDED (required bytes with no known distance, e.g. `b` in `a.*b`): a bounded-offset span is a stop candidate, an unbounded one is presence-only, the use read off the range. pcrec states req_set and req_whole_run as such spans. One general fold: when the chosen stop's first find, scanned from the subject start, covers the presence byte, the presence pass is dropped. An MF_SITE_ABI event.
  - **Q5 ("Use the higher precision integers ... The solution should [not] depend on compiler options"):** prices are higher-resolution fixed-point integers, deterministic on every host and compiler; rates are never collapsed (`\d\dxyz`: 997 vs 498 ppm no longer tie); prices within the measurement-noise band tie, decided by the existing declared tie rows.
  - **Q6 ("Yes file it. Nice generalization"):** the two-stream find's row contract widens from a one-bit case pair inside a literal stretch to ANY two-byte set at ANY window position (a Table B row-contract edit, not a new mechanism). Filed, not built.
  - **Standing rule (Frank):** "going forwards, update measurement scripts when new methods appear." Any new find/scan/skip/verify method adds its measurement card in the same change; until a box is re-measured the row reads UNMEASURED visibly.
  - **Q5 amended (manager, 2026-11-03, span_pick review 2026-11-03-r2 R19; answer-free until row 1):** "the existing declared tie rows" covers position and alternative ties (offset by span kind; T_MARGIN's PARKED). A tie between qualifiers that differ in METHOD (e.g. smp20's {X,x} pair @0 vs '/' memchr @1) is decided by the new method-level tie row span_pick's row 1 declares, not by an existing row.
- **Effect:** agreeing the target shape is not a build go: the build waits for the step-0 census and the method measurements. Rows: [MEMFN-UNBOUNDED-SPANS] (Q4, pcrec side), [MEMFN-PAIRSTOP] (Q6), [MEMFN-PAIRSIMD] (Q6 kernel); [MEASURE-SET] carries Q1/Q3. The standing rule is in docs/dev/guide/addenda/kit.md.
- **Revisit when:** step 0's census or the method cards show the single priced choice mispicking where the separate rules did not.


## D177 — the full suite runs on a declared schedule, verdicts retained (Frank, 2026-10-23)

- **Decision:** Frank's schedule, verbatim: "Full Suite schedule: 1. run it tonight. 2. run it before any major version shift. 3. schedule it after any major code refactor 4. schedule it after 2-3 major changes. 5. schedule after 4-6 minor changes. Schedule means next window, not right away. Try and combine." The full suite is `scripts/battery.sh` (test, strict, axes, san, alloc, lint, mech, recidentity). Cause: the gate census (gate_census_2026-10-23.md, [GATE-RUNS]) found every check outside `make test` depending on a hand-launched battery that kept no verdict (full mech last ran about 10-08; recursion-identity went red unseen).
- **Triggers, first match decides WHEN** (the table is the rule; a run covers all of them):

  | row | trigger | when |
  |---|---|---|
  | 1 | tonight (the one-off, 2026-10-23) | now: the first window, after the iterator landing |
  | 2 | a major version shift | before: the run reads green first |
  | 3 | a major code refactor lands | next window |
  | 4 | 2-3 major changes landed since the last green run | next window |
  | 5 | 4-6 minor changes landed since the last green run | next window |

- **Major vs minor** (the manager classifies at each landing, in docs/dev/full_suite_ledger.md): major = a new capability, an abi event, a refactor of a shared mechanism, a new engine path; minor = a fix, a re-pin, a check-only change. A landing that touches no code, check, script or data store (docs, design notes, studies) is listed as `none` and does not count.
- **Combine:** one run covers every pending trigger. A queued run is not duplicated by a later trigger. The counters reset when a run reads green (every stage's verdict from make's `*** [...] Error` lines or the stage rc, not "sections ran"); a red run resets nothing.
- **Window:** (NOTE 2026-12-25: the suite runs in the cloud, `scripts/cloudrun --suite`, and needs NO window, as the owner has reminded main more than once; this bullet holds only for the fallback on the box.) A bench/box night window cleared with Frank (the box is shared). "Schedule" never means start now. The run takes the box lock and is not a timing run, so it needs no quiet gate, only a free lock and no running queue job.
- **Retained verdicts:** each run's logs are kept at `build/full_suite/<date>_<sha>/` (gitignored) with a one-line `summary.txt`; the manager copies it into the ledger's Runs table. Mechanics: `scripts/fullsuite_job.sh` (a box-queue job; runs at a frozen commit in its own detached worktree so merges cannot enter mid-run).
- **Revisit when:** a red battery is found that a trigger should have caught earlier.

## D181 — a pinned PCRE2 source copy behind a clean-room wall: readers write prose, writers never see the source (Frank, 2026-10-29)

- **Decision:** Frank: "I'm ok with a pinned copy. But! ... make sure not to copy. Can we put a Chinese wall between reading and writing?" A copy of PCRE2 tag pcre2-10.46 lives at `$PCREC_TMPDIR/ref/pcre2-10.46` (default `/var/tmp/pcrec-<user>/ref/`), read-only, never built or run, never in the repo. Only a `pcre2-reader` subagent (`.claude/agents/pcre2-reader.md`) may read it; it answers ONE named question per run in prose (no code, no internal identifiers, file:line citations at the tag) into `$PCREC_TMPDIR/scratch/pcre2notes/<slug>.md`. `scripts/check_pcre2_note.sh` gates a note; the manager then commits it to `docs/dev/pcre2_notes/`. Writers (the main session included, and every lane) read notes only and cite them, never the copy.
- **Enforcement:** `scripts/hooks/pcre2_ref_guard.sh` (PreToolUse, all tools) blocks any call naming the ref root unless agent_type is pcre2-reader, blocks every write under the root for everyone, and fails closed on an unparseable call that names it. The manager's one-time clone uses a manager-written setup window file (`worktrees/.mgr/pcre2_ref_setup_ok`, Bash only, removed after chmod). The checker is the least that catches an accidental paste, not proof of cleanliness; the reader's brief and the manager's read are the rest.
- **Citation (Frank, same day: "If we lean heavily on another source even through this mechanism, provide a citation in source."):** pcrec code designed substantially from a note carries a citation comment at the site, `/* Approach after [PCRE2src] (<what>), see docs/dev/pcre2_notes/<slug>.md */` (`[PCRE2src]` is the REFERENCES.md key), and the note lists the pcrec sites that cite it. Notes have stable slugs. "Leaned on heavily" means the algorithm or structure came from the source; matching PCRE2's behaviour is D26 and needs no citation. Same for any other outside source.
- **Why:** pcrec stays an independent implementation; PCRE2 remains the semantic source of truth (D26) but its code is never transcribed. License is not the reason (pcrec MIT, PCRE2 BSD-3; nothing is copied either way).
- **Revisit when:** the pinned tag moves, or a note shape the checker keeps rejecting wrongly shows the rules need a tier.
- **Pinned (2026-10-29, manager):** tag pcre2-10.46 = commit b2bd4254b379b9d7dc9a3dda060a7e27009ccdff, shallow clone (no submodules: the JIT's sljit dependency is absent), made read-only (chmod -R a-w); cloned through the setup window, which was closed right after.

## D180 — case changes follow Unicode now; a PCRE2-compatible mapping is a later data set (Frank, 2026-10-24)

- **Decision:** the substitution case table (`\U`, `\L`, `\u`, `\l`) is Unicode 16.0.0's simple case mappings for every code point, including the 150 where libpcre2 10.46 differs (review 2026-10-24-r1-subst-code, EMIT-5; lane substr1fix's breakdown: 60 results not in the requested case, ß -> ẞ, four non-ASCII <-> ASCII mappings PCRE2 refuses, and the non-letters PCRE2's category gate skips). Frank, asked whether to follow Unicode everywhere or only where PCRE2's result is plainly wrong: "Can we have both? ... The folding choice is simply another set of data. We follow Unicode for now then have a pcre2 compatibility version later."
- **Why:** a case mapping is a per-code-point table, the same shape [SEQ-FOLD]'s general mechanism selects among; choosing PCRE2's choices is choosing a different data set, not a different rule. One source (UCD) now, no two-source exception rule.
- **Consequences:** the 150 code points are documented differences (subst_api.md §9, upstream_issues.md for the 60 plainly-wrong ones, the rest as PCRE2 design choices pcrec does not take by default); their `same` cells become pcrec-only. [CASE-COMPAT] (child of [SEQ-FOLD]) files the PCRE2-compatible mapping as a selectable data set. This is narrower than and consistent with the D26 addendum: where Unicode defines the mapping, the default is Unicode's.
- **Revisit when:** [SEQ-FOLD]'s design note picks the selection mechanism, or a user asks for PCRE2's mapping.

## D179 — data plan rulings: smaller by a fair effort, simple formats read in place (Frank, 2026-10-24)

- **Decision:** Frank on docs/design/data_plan.md's four questions, verbatim where short: (1) the small form for big Unicode classes is used on request (the size setting) now; "eventually test measurement and dial choices are considered" (the default and any tuning dial are decided from a measurement, not now); (2) size target: "ever heard the term 'college try'? We should try and be smaller but don't go down some rabbit hole of compression"; (3) pcrec's own tables: "simple. Ideally usable in compressed format even if slower": delta-varint ranges, read IN PLACE by the compiler (no decompress-to-full-table step, no compression library); (4) sharing across matchers: "decide when needed".
- **Consequences:** problem A gets one lane (delta-varint + string-blob names, read in place, generated artifacts byte-identical) after [UPROP-MORE] lands; problem B's first step is the speed measurement of the small form for wide classes, then the size-setting route. No zlib, no per-property bitmaps, no sharing mechanism until a large shared table exists.
- **Revisit when:** the compact-form measurement is in (question 1's default), or a shared table arrives (question 4).

## D178 — more Unicode properties: official data vendored, Block and Age included, no invented categories (Frank, 2026-10-24)

- **Decision:** [UPROP-MORE] builds as designed in docs/design/uprop_more.md. Frank, on its four questions: (1) "yessss" to vendoring five more official Unicode 16.0.0 files (PropList, DerivedCoreProperties, emoji-data, DerivedBidiClass, PropertyAliases) beside the existing ones; (2) Block and Age "ship them if they are same basic setup and it's easy" (they are: ranged UCD files, Blocks.txt and DerivedAge.txt, behind --features as pcrec extensions beyond PCRE2); (3) ship the large properties at their present size; (4) "my concern was creating some new utf category that wasn't defined. If we conform to a standard then that's ok."
- **Rule (with the data rule of 2026-10-24):** every property pcrec accepts is one DEFINED by Unicode's data files at the vendored version; pcrec never defines a category of its own under a Unicode name. Wording: "properties as defined by the Unicode 16.0.0 data files"; a conformance level is claimed only where an official test proves it.
- **Size:** Frank raised binary size for (1) and (3). Measured 2026-10-24: the compiler carries the property tables (today's mod_uprops.o is 110 KB of a 5.9 MB build/pcrec); a generated matcher carries ONLY the properties its pattern uses (\p{L} under utf8: 586 KB of C, 185 KB of .o text; \p{Greek}: 15 KB; a plain literal: 4 KB). The general answer (load only what is needed, share what several matchers need) is filed as [DATA-PLAN].
- **Revisit when:** [DATA-PLAN] lands a shared or compact form for large classes.
- **Addendum (manager, 2026-10-24, lane upropb):** (a) Block and Age ride the existing module unicode-props (implied by -e utf8) instead of a new --features module, because a new module changes PCREC_FEATURE_MODULES on `all` artifacts (an abi event); the spec names them as pcrec extensions beyond PCRE2. (b) Bidi_Mirrored: libpcre2 10.46 matches 428 code points, Unicode's UnicodeData.txt field 9 (and python unicodedata 16.0.0) 554; pcrec ships the Unicode definition under this decision's data rule, with upstream issue U22 recording the 126 code points PCRE2 lacks. This is the first place the data rule and D26 (PCRE2 is the semantic source of truth) disagree; the data rule wins for properties Unicode defines. Frank told 2026-10-24.

## D175 — RX_FOREACH dropped; `_next` is the default find-all, `_next_n` the batch form (Frank, 2026-10-23)

`<prefix>_next` and `<prefix>_next_n` (and `rx_info.next` / `rx_info.next_n`) stay. The `RX_FOREACH` macro family (`RX_FOREACH`, `RX_FOREACH_PAIRS`, `rx_foreach`, `rx_foreach_begin`, `rx_foreach_pull`) is dropped before landing, with the abi 83 -> 84 event amended (still 84; the branch had not landed).

Evidence (find-all timing, job 599): RX_FOREACH was 4-11% slower than `_next` on cheap dense matches and 32-78% slower on tiny subjects and early stops; it won only on costly matches, where `_next_n` wins as much. A plain loop over `rx_info.next` costs 0.3-0.4% over a direct `_next`, and `rx_info.next_n` gives generic code the batching.

Generic-loop rule: a caller that serves any artifact loops over `info->next` (one match per call) or `info->next_n` (a batch); the spec shows both (match_api.md §3.8.2). No macro stands between the caller and the entry. Supersedes the RX_FOREACH parts of `docs/design/findall_iterator/findall_iter_i2.md` (D171).

## D183 — the VM trail compacts at checkpoints on loops and returns, never at the trail write (lane trailgc2, 2026-10-29; Frank's go 2026-10-29; amended by lane trailgc3 after review 2026-10-29-r2)

- **Goals, ranked:** (1) no answer and no capture changes, and nothing gives up that the plain trail answered; (2) the flat cscan subjects K134 names answer on the default arm, and recursion reaches at least what option 1 reached; (3) the never-full path costs about 3 % instructions or less (Frank's bar); (4) the work a compaction does is bounded by the trail writes that pay for it.
- **Decision rule (the brief's, restated):** take option 4 if it covers everything option 1 covers (all flat cscan subjects answer, the specimen reaches option 1's n, nest-brace no worse) at no more than about 3 % instructions on the never-full path; otherwise option 1.
- **Decision:** K134's TRAIL-SEG compaction (keep the oldest entry per slot between live resume frames) runs at `<PREFIX>_TRAIL_CHECK()` checkpoints the emitter writes on every backward jump that closes a trail-writing cycle (`vm_goto`, and `vm_jump` for a conditional back-jump) and on every region return; the trail write keeps its plain give-up. A checkpoint compacts when the trail is past a FLOOR, the capacity less the artifact's count of trail-write sites (at most half the capacity); a compaction that cannot leave a quarter of the capacity free below the floor stops compacting for the attempt. A compaction visits the segments of at most `cap` live frames, the topmost (review r2 F1). The un-suffixed entries' page-sized FAST TIER never compacts: its floor is never, because its `PCREC_ERR_FRAMES` escalates to the deep tier, which re-runs the match (review r2 F5). Under the rule: all flat cscan subjects answer; `^(a(?1)?b)$` reaches n = 763 against option 1's 512; nest-brace 85 levels against 80; option 1 cost +5.3-12.8 %.
- **Cost, measured (lane trailgc3, gcc 15 -O2, `instructions:u`, BASE b05ccfc0b against the fixed branch, both the tiered default entry and `_in` with large buffers):** cscan 19- to 327-byte segments +0.7-0.9 % on both entries (D183's +1.1-2.1 % on the long cscan subjects stands); `^(a(?1)?b)$` n = 100 +3.7 % / +3.8 %; `(\((?:[^()]++|(?1))*\))` find-all +3.6 % / +4.0 %; `(\w+)(?:,(\w+))*;` find-all +1.6 % / +1.7 % (at -O3: +3.7-3.8 %, +3.4-3.9 %, +4.2-4.3 %). The non-cscan shapes are above the ~3 % bar; whether that is acceptable is Frank's ruling, open (lane trailgc3 report). Mechanism (review r2 F3): the cold call's rejoin at a short loop's latch evicts the trail depth from its register.
- **Why:** a compaction that can rejoin the hot path at every trail write makes every write a merge point, and gcc reloads the depth at each (lane trailgc's measurement). Every cycle of the emitted program passes a backward jump or a return, and between two checkpoints each write site runs at most once, so the site count bounds the growth there; the floor is that bound. THE WORK BOUND names both arrays a compaction visits: it reads at most `cap` entries, clears its byte map through at most `cap` kept ones and moves at most `cap` frame marks; the first compaction of an attempt runs past the floor (more than `cap / 2` writes made), each later one more than `cap / 4` writes after the last, so for a capacity of at least 4 it is at most 12 visits per trail write plus `4 * NSLOTS / cap` map bytes. (The first text of this entry said "four entry visits per trail write", which counted the trail and not the live frames: with frames >> trail it was quadratic, 3.3 s on review r2's witness against 0.00 s now.)
- **Constants, labelled:** the floor's `cap / 2` clamp is DERIVED (it pays for the first compaction's `cap` frame visits); the quarter is a CHOICE (any constant share is O(1) per write; a quarter keeps at least option 1's reach); `<prefix>_trail_gc_start` is `noinline` by MEASUREMENT (started from a plain load, the cscan matcher's allocation moved: +4.1 % against +0.9 % on a 19-byte segment); `cold` on the compaction is ARGUED, not measured.
- **Consequences:** abi 91 -> 93 (provisional); docs/spec/limits.md §4 states the specimen's `4n + 17`, the work bound and that reach in the trail capacity is not monotone in general (review r2 F2: the stop is one sample of a depth that rises and falls; a re-arming trigger left holes too and moved the specimen off `4n + 17`, so the rule stays and the mechanism is a plan row). The run state of an artifact with a checkpoint gains `trail_gc_floor`, which moves the specimen's entry frame 3,184 -> 3,200 B and its deep path 134,400 -> 134,432 B (limits.md §5). Checks: tests/vm/run_trail_compact.sh (the emitted-C cycle check on the witnesses and the whole corpus, answers at every capacity on exact-size trails, the boundary, every witness's one fast-tier escalation, the bounded-work run), S1790-S1799.
- **Revisit when:** a checkpoint site appears that the emitted-C check cannot see (a write inside a C `for`/`while`, which it refuses today); candidate B (frameless-region write coalescing) lands and changes what the trail holds; Frank rules the non-cscan cost above the bar (then the plan rows for checkpoint-free never-compacting loops and the per-path margin are the levers).
- **Addendum 1 (2026-11-12, manager; lane sizebis measurement):** the checkpoints cost about +1860 B per artifact that carries one (recursion and linked-call; `(a|b(?1)c)+d` 29433 -> 31293 B at the merge ebcc10aa1), enough to push those artifacts over emit_sweep's 30000 B size-capped variants (byte over-cap 70 -> 112, utf8 122 -> 228), so the sweep's lowsize/lowboth TAG floors went stale unnoticed until the kit re-pinned R-13a. The growth is WANTED (the trail-checkpoint cost Frank accepted on 2026-11-10); the floors are re-pinned (byte and utf8 cells, kit lane kclose), not the cap raised. Evidence: lane sizebis report (scratch).

## D182 — the VM body is written only by typed records; the record is the source (lane vmrec, 2026-10-31)

- **Decision:** every byte of the VM matcher body comes from a typed record's renderer in `src/gen/vm_stmt.c` (29 kinds, one row and one renderer per kind in `vm_kind_rows[]`; a kind not in the table cannot be built). `emit_vm.c` builds records (the `pcrec_vm_b_*` builders) and holds no body buffer. Tiling is strict: every builder checks that the body's uncut length is where the previous record ended, so a write outside a renderer (a raw print, a comment-tier print, a helper handed the buffer, a truncation) is an internal error at the next record. The one declared post-render rewrite is the class-table respell (`pcrec_vm_stmt_respell`), which closes the body. The kind is the discriminator, never the text. Design: docs/dev/lanes/vmcons3_report.md (rev 3, 3.1); review 2026-10-29-r9-vmcons3.md (manager rulings 2026-10-29).
- **Step (a), landed (3bc599c92 merge), is byte-identical, no abi bump.** Evidence: 744-vmrecm-ident, 68 arms x 548 comparisons, movers=0; 744-vmrecf-sect green; 745-vmrecf-test green (the full `make test`); mech 746-vmrecf 9/10 and 748-vmrecg 7/7 DETECTED (S1840-S1849 planted; S1845 re-planted). Reports: vmrec, vmrecm, vmrecf, vmrecg under docs/dev/lanes/.
- **Shared-renderer note (vmrecf):** VMRUN, VMSPAN and VMSTRIDE reach the kit through one piece renderer, `vm_piece_render`, listed as a manifest companion of the three rows. Rule 2's reach clause (a delegated row nothing renders) is therefore shared by the three; rules 1 and 3 and C12 still key on the function a vocabulary-matching literal sits in and so still distinguish a respelling (vmrecg).
- **What (b) and (c) carry (r9 rulings):** (b) the analysis-free R stage on the records; (c) the analysis build, stage 2a first: the lexer, the helper registry, FL and CEN (moved out of (a) by FIX-6, where V0 is their only reader). RULINGS FOR (c), so its design does not lex again: (1) kit windows are OPAQUE WITH DECLARED EFFECTS: the kit states as facts with each delivered window what it reads and writes (slots, cursor, groups) and whether it can transfer control (D157: facts, never the method); an undeclared window is a may-write-everything barrier, nothing deleted across it; no denylist lexing of kit text; (2) post-render rewrites (respell, comment cuts) become record transforms or run before the record is frozen; analysis reads the record, never final text; (3) every analysed operand is printed by its renderer or carried as a record field the renderer reads (SOUND-1). A soundness round on (c)'s lexer section and a D27 spec-first author precede its go.
- **Revisit when:** (c)'s design opens, or a kind is wanted whose text cannot be a record plus a value fragment.

## D184 — the landmark walk: a LOCATE row that seeds a reverse machine at each landmark hit; RECOVER's asker is derived (lane p1build, 2026-10-29; Frank's build go; landed 2026-11-02 by lane p1land, abi 95)

- **Decision:** one DFA-route LOCATE row, `landmark-walk` (order `empty, rev-end, cover, landmark-walk, composite`), searches a one-branch pattern P·L·R from each occurrence of a byte class L that P can never consume. Each hit walks the reverse machine of P·L back to its leftmost accepting start s* (floored at `search_from`), and one inline anchored run of the finisher decides the match there. A hit the last run already read past relocates to `composite` from s* (the reach guard, linear). Admission is a declared first-match conjunct table (`lmwalk_conj[]`, ten rows). Rarity is priced against NEXT's counterfactual start set (the `NEXT_cf` memo) with an UNMEASURED `k_hit` default. The row is a public deny, `-fno-landmark-walk` (bit 57), because the walk CAN be slower on a caller's input (dense landmarks, N1, a ruled non-goal). It is also a size-cap rung (`drop-landmark-walk`, before `drop-anchored`).
- **Why it would surprise a reader:** (1) the walk's code runs no RECOVER block, yet RECOVER is asked on its path. RECOVER's ASKER is a derivation (`cand_recover_asker`): the LOCATE row whose walk runs the RECOVER block, the relocate target where FINISH relocates. The walk row carries no `.recover` field, because that field would be a declaration false of its row (review r7 FIX-1). An admitted selection with a NULL slot is refused at compile time. (2) The walk declares `whole`, so PRESENCE reads `dominated` and drops the whole-window pre-check. That costs a no-match subject carrying L often and the required run rarely ([LANDWALK-PRES], x0.77 instructions / x0.83 cycles on `[a-z]+@x`, acc-small). It was landed with the loss recorded (manager ruling 2026-11-01: it does not gate); the fix is a separate small lane, the pricing bake-off being deferred (2026-11-02). (3) A's availability is admission row 2's alone. The predicate's own re-read of `anchored_ok` was removed as a second mechanism for one fact (p1mech, S1824). Row 1 (`finisher-dfa`) is implied by row 2 today; S1822 is retired UNREACHED and the [cand-ma-dfa-only] tripwire re-arms it.
- **Measured:** 5b email x68.8 instructions / x45 cycles on acc-main; qnt-plus `a+b` x5.1 / x3.2; N1 (fz-me) +3.9 % instructions, inside its ruled bound; answers identical (a libpcre2 differential of 1.3M subject-answers, 0 wrong; the libpcre2-generated answer net, 181 cases under four configurations and 207 at default after p1kind's blocks).
- **Consequences:** abi 94 -> 95 (built as 92 -> 95 provisional, numbered at landing over main's R-30 94); every artifact the walk does not take moves in the abi digits only. Recursion-identity (B) re-pinned to the landing merge f5de088bf; its known [RECID-A] (A) list moves to 168 / 383 / 168 / 111 by POPULATION: two NEW landwalk.rxt patterns (`(?i)[a-z]+@X` on vm, `[a-z]+@x(?:(y|\G)+){0}` on default/noprefilter) whose emitted program equals main's byte for byte and differs from the August pin for reasons main's red already carries (p1prep_report.md MOVER). No existing pattern moves.
- **Refs:** docs/dev/lanes/p1dsg3_report.md, p1build_report.md, p1tri/p1pin/p1kind/p1mech/p1prep/p1land reports; review docs/dev/reviews/2026-10-29-r7-landwalk3.md; `docs/spec/tuning.md` §2.54, `docs/spec/match_api.md` §6.3.4, `docs/spec/limits.md` §8.4; plan [LANDWALK], [LANDWALK-PRES], [LANDWALK-EDGEPRICE], [SEL-WORLD].
- **Revisit when:** [LANDWALK-PRES]'s fix lands (G1's identity/run conjuncts on the walk's landmark scan instead of the blanket `whole`); `k_hit` is measured; stage 2 ([LANDWALK-VM], the VM side) opens.

## D185 — APPROACH.md's "two engines" becomes "one stream, with dfa/vm as derived stamps" (lane stream4, 2026-11-01)

- **Status:** ACCEPTED by the owner, 2026-11-01 ("agree"), with the manifesto's priority order F1 over F2 over F3, F4 a constraint; APPROACH.md §2 and §10 carry the direction note (same day). Number note: D184 is reserved for the P1 landing (docs/dev/wake.md), so this entry takes D185; the manager renumbers at merge if that reservation moved. APPROACH.md is NOT edited by this entry; the edit follows the approval, as its own change.
- **Decision (proposed):** APPROACH.md §2 "Two Engines, One IR" stops being the organising partition. The end state is ONE instruction stream per artifact: a sequence of typed records (choice, automaton, kit and barrier families) chosen per stretch of the pattern by one admission table, rendered by one renderer per kind, with a two-way seam (a run-time hand and a plan-time card) between parts. "dfa" and "vm" become DERIVED stamps: `RX_ENGINE "dfa"` iff no choice-family record other than `ACCEPT` and no barrier record is reachable in the stream; `"vm"` otherwise. Every pattern's stamp value is unchanged in the change that lands the derivation; a later value change is a D80 event. The DFA islands and the prefilter hybrid of APPROACH.md §2 become admission rows of that table rather than glue between two engines.
- **How it is reached:** incrementally, never big bang (docs/design/stream/manifesto.md, the agreed end state; docs/design/stream/roadmap.md, the living migration plan). Each step is byte-identical where it can be (one comparator), a RATCHET applies (the inventory of parallel mechanisms and undeclared crossings must fall with every step; a step adding one without deleting one is rejected), migration RIDES ALONG with the optimization or kit work that opens an area, and every step that changes code needs the owner's go. HELD until measured: the per-stretch planner with new admission rows, backtracking across seams, the held kinds.
- **Why:** the owner's handoff criteria F1-F4 (focus, flexibility, division of labour, no blindness) and his direction of 2026-11-01: "This project is more than simply its stated goal. It's an effort to produce a viable long term project that can grow." Crossings between parts stay expected ("deliberate and negotiated", the kit as the precedent) and go through declared seams. Speed is a no-regression gate, not the case. Evidence: docs/design/stream/approach.md (rev 3) and its three review rounds (docs/dev/reviews/2026-11-01-r1-stream1.md, -r2-stream2.md, -r3-stream3.md).
- **Relation to D182:** extends D182's record discipline ("the record is the source") from the VM body to the whole artifact; [VMREC] steps (b) and (c) are designed toward the stream (reversing approach.md §11.3's decline of that timing note, by the owner's direction) and stay D182's own steps under its gates.
- **Revisit when:** the P-b proof (the DFA artifact's top level as stream records) needs a kind-specific escape hatch (the approach's falsifier), or a measured step shows the seam cost cannot meet the no-regression gate.
- **Addendum 2026-11-04 (owner ruling):** the kit is no longer its own part: its planning face joins the planner and its emitting face the back end, so another target language is another back end (manifesto section 2).
- Principle 9 added, "every seam is a document" (a seam must survive a write-to-text, read-back-by-another-process round trip, built or not); principle 7 clarified (measured data with provenance is a fact, not a trusted cost).
- Recorded in manifesto.md's change record; the pcrec-critic lens table gained a seam round trip lens.
- **Addendum 2026-11-17 (owner ruling, scopes principle 7 and F4):** from his review of the architecture goals ([ARCH-STEP]): "there are two kinds of seams. Module seams like between pcrec and kit _planner_ are a defined api and data can travel back and forth as needed but each tries to keep its own concern. Layer seams should if possible be one data direction. Pcrec hands off data to the emitter. If there needs to be data back and forth between layers, that suggests a module split like between the kit planner and kit emitter. The purpose of this goal is to isolate responsibility to better organize change. Each module has its api and contract." Asked whether that scopes "facts both ways" to module seams and one way across layers: "agree". The manifesto's principle 7 gained a SCOPE sentence and F4's row a parenthesis (amended by the manager on main, 587ca6b1e; its change record carries the 2026-11-17 line). Consequence: docs/dev/guide/architecture.md goal 3 (seams, module and layer) and its rules. Record: docs/design/plan_row_bodies/ARCH-STEP.md.

## D186 — optimizations are UNIT changes or CHOICE changes, each with its own bar (owner, 2026-11-02; TRIAL)

- **Status:** TRIAL direction, the owner's "Let's try this direction" (2026-11-02). Its rules are written into the kit's basic-units inventory (survey lane kitunits) when that lands; revisit after the first few changes have been judged under it.
- **Problem:** early optimizations removed waste (no pattern got slower). Most remaining wins choose between methods, each best in some regime, so a change shipped as a global switch and judged on its MEAN moves cells both ways. Extrapolated, the moves become a random walk (the owner's concern). Witness: kit S3's `cover` move was accepted on a mostly-faster mean; job 588 (2026-11-02) then found `(?i)x/1234` up to 4.0x slower and, with the allowance re-derived, 11 more losing cells.
- **Decision:** every optimization declares one of two kinds.
  1. **Unit change:** a better implementation of one basic unit (a "find the span" method, a set-membership test) inside the cases it already handles. Bar: no regime slower beyond noise.
  2. **Choice change:** which unit is used where. It is a ROW in the declared choice table: a condition on stated facts, plus per-regime evidence. Bar: no regime loses beyond noise; a losing regime narrows the row's condition. A trade that cannot be made loss-free is an explicit EXCEPTION the owner approves (like EMIT-4), never a side effect of a mean.
- **Why it stops the drift:** every accepted change improves a unit (none worse) or refines a row (some better, none worse), so the system only moves toward the best method per case. The gauge is the rule-list pilot's distance from the per-site ideal (0.981 on 2026-11-02); drift shows as that number wobbling.
- **Relations:** the owner's same-day direction to the kit, one shared set of "find the span" choices with scenarios composed from basic units (memory pcrec-kit-basic-units); D172 S3's two stop rules are the first unification target. The choice table is the kit's PLANNING face (docs/design/stream/roadmap.md §0a, A-PLAN). Pricing ([PRICE-BAKEOFF], deferred) returns only if hand-written rows start conflicting. Builds on the first-match-table memory and on general mechanisms over special cases.
- **Cost:** each change states its kind and reports per regime rather than one mean (588 and the bench strata already do the second).
- **Revisit when:** a change fits neither kind; or the row table grows past what hand-written rows can keep loss-free (pricing's trigger).
- **Addendum 1 (owner, 2026-11-02, from the span_pick critic round 2026-11-02-r1-memfn-spanpick):**
  - **A1:** costs priced INSIDE a site (measured per-method cards per CPU class, by target) are the end state, confirming the owner's same-day "costs within the kit". No cost-based departure ships until the cards are measured. Until then every change of pick is a hand-written choice row with its own per-regime evidence.
  - **A2 (corrected by the owner the same evening, relayed by the kit):** NO special rule for `(?i)x/1234`, interim or hand-written. S3's `cover` row is not narrowed, and no hand row is written for its class. The loss is resolved by DATA through the general mechanism: the first PRICED departure once stage 2's cards are measured, with job 588 as its evidence. Owner: "it becomes our poster child for the finished refactor"; "I didn't intend that (?i)x/1234 needed a special rule. My thinking was that the issue would be resolved by data in the later stage." Consequence: stage 2 follows stage 1 directly. Stated risk: the cards alone may not flip it (the authored byte-rate prior inverts x vs '/', and a departure must win under prior AND flat). No backup is planned (owner, refined the same evening): "keep an eye on that rx as we move through the process. If we get to the last planned step and it's still not choosing correctly then we can evaluate options then." smp20's pick is a WATCHED WITNESS at every stage; options (e.g. a real-text rate sample) are evaluated only at the last planned step if it still mispicks.
  - **A6:** span_pick stage 1 IS the kit's first A-PLAN step (roadmap §0a), with the roadmap's ratchet accounting. Its build go follows rev 2 and its re-check.
- **Addendum 2 (owner, 2026-11-02, span_pick rev 3 questions):**
  - ~~**The blind pick is MINIMAX**~~ SUPERSEDED 2026-11-03 by the "Blind compiles use the default" line below. (Was: the least worst-case loss across subject kinds incl. the shipped bundles, beside prior and flat.)
  - **D186 over D144 item 3, for choice rows.** D144 still governs WHEN and HOW: a batch-gate regression is not reverted, it becomes an issue row, and the deny flag is the interim kill switch (a disaster is still denied or reverted at once). D186 governs WHAT the issue row's fix must be for a CHOICE row: narrow the row's condition, or an owner-approved exception; never an open-ended accepted loss. Unit changes stay under D144 alone.
  - **Blind compiles use the default (owner, 2026-11-03, relayed by the kit; supersedes the minimax line):** "I'm not sure I'd even want to be using all available analysis if none is provided. The problem is that say the pcrec compiler is upgraded in some project. It now includes additional built in analysis. Because of this approach, the choices may change unpredictably. I'd say if no analysis is provided, use the default." And: "The default is by encoding as well." The rate source is one first-match table, resolved by PCREC (owner: "kit wouldn't know anything about default analysis as pcrec would simply send the default as the analysis"; the kit receives byte rates with their digest, or none, as a fact, D157): (1) `--analysis` carries byte rates for this compile's encoding -> that bundle; (2) else the default prior for this compile's encoding; (3) else NONE = rules only (as M2's unknown target). Before row 1, row 0 (span_pick rev 5.1 R12): an `--analysis` chain that answers `byte-rate` for the encoding but cannot derive it REFUSES the compile iff the kind is consulted (window_contract.md §3.3 rule 9); unconsulted, the kit is handed none (present, no payload). Shipped bundles count only when a caller passes them, so adding a bundle never moves a blind compile; changing a default prior is a deliberate, logged data event with its census (its log is filed with the first such change: DEFAULTS.log records measurement-set defaults only, D77). pcrec's stamp and trace name the source and its digest; the kit's trace names only the digest it was handed. With NO rates handed, the kit's rules rank sets by MEMBER COUNT (a uniform mass), declared as the rules' own tie-break, not a rate model (manager, 2026-11-03). The provenance fields (`mf_prov.source`, the bundle "default" label, memfn.h) leave the seam in span_pick stage 1: the kit never sees the source. The flat-rate guard is DROPPED from the pick, on condition that every choice row's D186 evidence includes a random-like regime (robustness is measured per row, not modelled in the pick). Consequences: the pairwise-minimax line applies only within one rate source; smp20 blind is "consistent with the default" (today {x,X}; a FORECAST the measured cards may change, span_pick R14d); a wrong default is a data question at the last planned step; [BENCH-WITHDATA]'s standard testee is default-only, so its numbers stay stable as bundles are added.
  - **C9 (owner to the kit directly, relayed):** YES, a SIMD build may pick its own search position, as its own choice row with SIMD-on evidence; the scalar layer remains the bar. Witness: `[\xc2-\xdf](?![\x80-\xbf])` (utf8-lead-no-cont, the two-byte vector window), NOT smp20 (on '/' the SIMD build calls memchr, the same as scalar). SIMD-form cards join stage 2.
  - **One plan, with the trace (owner to the kit directly, relayed):** the span pick returns ONE plan per site; prices and the alternatives considered appear only in the trace. This amends A-PLAN's open point 1 ("a BOUNDED set", docs/design/stream/roadmap.md).
  - **The plan face is a PURE FUNCTION** (owner, 2026-11-02: "if the kit planner was functional, it could ask multiple scenarios and compare"): one plan per (site facts, frame: engine/target/layer, measure set, bundle); same inputs give the same plan; no hidden state; cheap enough to call once per scenario. Revisit trigger: when whole-artifact pricing is un-deferred, the chosen plan's PRICE becomes a readable output beside the plan (still one plan, never a list).
  - **The pairwise comparison against the incumbent** (2026-11-03-r1 A1, REDUCED by 2026-11-03-r2 R14e): within one rate source it IS span_pick's qualifier test (§The pick 3): a challenger is compared with today's pick only, so a never-picked candidate cannot flip a pick. (The minimax framing it qualified is superseded above.)
  - **The watched witness passes** on any one-member stop the bundle rates rarer than {x,X} ('/' or '4'), not '/' alone (span_pick rev 3.1 wording).
  - **O3 = WAIT** (owner to the kit, relayed): the `[a[:b]` set-test unit change (smp04) and the look-ahead width measurement wait for span_pick stage 1 (D153, remodel first).
  - **Stage 2's measurement set takes a FRESH id, `zen4-grid3`** (manager, answer-free): `zen4-grid2` is D167's 2026-10-16 timing slot (read by docs/dev/lanes/grid2read_report.md and r17b_prime), never committed to measure_store but named in its readers; the id is not reused.
- **D186 addendum 3 (Frank 2026-12-20, ruling `spans-rate-source`; narrows addendum 2's "Blind compiles use the default" FOR REGIME ROWS).** Asked from the kit's spans design (docs/design/memfn/spans_design.md, its Q-1; reviews r259-r262): on a compile with no `--analysis`, may a kit REGIME row (a form chosen because its stop bytes are rare: `PAIR-r`, `V1-r`, the `SF_STOP_SPARSE` fact) read the shipped default byte-rate prior (A), or only a caller-named analysis bundle (B)? Run example (the kit's, Mac, form held fixed): `(["'])(?:(?!\1)[^\\]|\\.)*\1` the prior says 1 in 219, x0.542; `"[^"\n]*"` the prior says 1 in 75 but real runs are ~9 bytes, x1.079 (slower). The manager and the kit leaned (B). The owner's words, verbatim: "spans-rate-source: agree B". RULING: only a caller-named `--analysis` bundle states a regime; a blind compile (and a NONE compile) sets no `SF_STOP_SPARSE`, keeps the walk (D169 add.), and the known loss cells stay reported (D210). Addendum 2's default prior still governs every other choice row.

## D187 — positions travel as sets; a cube is derived from the set, never stated beside it (owner, 2026-11-04; END STATE)

- **Status:** END STATE, not a build order (manifesto principle 8: each step still needs the owner's go). Given by the owner directly to the kit, relayed in memfn/docs/responses.md (notice of 2026-11-04); filed by the manager.
- **Ruling (owner, verbatim):** "If possible, in the end, I'd like all positions to come through the normal general set form and be converted (back) into cubes for optimization."
- **Meaning:** every position (a run byte, a class position, a mass or verify position) crosses a seam in the general set form (256-bit). A cube (t, mask) is DERIVED from the set where an optimization wants it, never carried beside it, so two shapes of one position cannot disagree.
- **Why it came up:** span_pick unit 1b found that a non-normal cube (t has bits outside mask) gets a different mass from the same position as a set: `t | b` double-counts in mass while `(b & mask) == t` matches nothing. The behaviour is inherited from `cube_mass`; 1b keeps it (byte-identical).
- **First step (kit):** 1b's fix lane counts the non-normal cubes that reach `kit_mass`. Zero: `kit_mass` goes set-only, byte-identical. Above zero: a defect, fixed as its own unit change (D186) with a deny.
- **Later:** the derivation reuses ONE detector, `pcrec_cube_of` (src/core/cpset.c), not a kit copy, once the kit split (manifesto, 2026-11-04) puts both on pcrec's side. Related: D157 (facts not methods), D186, manifesto principles 6 and 9.
- **Addendum 1 (owner, 2026-11-06; "ok, that sounds good"): lossy cubes are a reader's method, never a second shape.** A COVERING cube (one that admits bytes outside the set, e.g. `(?i)k`'s first UTF-8 position {0x4B, 0x6B, 0xE2}: about 6 bits as a set, about 4 as its cover) is legitimate as the READER's private spelling of a test, rebuilt from the set each time; it never crosses a seam. Admission is a soundness rule over two existing facts, one each way: DOWN, D172's per-span verify-exactly flag (pcrec states whether a later exact check on its side follows the kit's test); UP, the kit's reply saying whether its answer is exact (which lets pcrec skip its finish). A lossy cube may be the last word only where the flag is off (and the kit then replies "not exact"); where the flag is on, or to earn a skip, the kit may use it as a first pass followed by its own exact check (D172's "fast-find, then verify"). Whether to use it is the kit's priced choice (cube speed and false-positive rate vs the exact test or the verify it triggers). pcrec never asks for a lossy cube (D157). pcrec's own cube pre-check follows the same rule (lossy only where pcrec's finish runs after it) until it joins the kit's shared "find the span" choice set. Consequence: alt_normal_form stage 3's open question (A covering cube as a named lossy shape vs B cube-only readers skip) is replaced by this rule. Gap noted, not scheduled: the "earn a skip" trade needs pcrec's finish cost as a stated fact (F4, no blindness); it is stated when kit pricing opens (pricing deferred, memory pcrec-pilot-is-pricing-baseline).

## D188 — measured SIMD facts: a measurement set PRICES the SIMD levels a target's macros allow; it never grants one (owner, 2026-11-06)

**Decision (Frank, directly to the kit, 2026-11-06; relayed in memfn/docs/responses.md's 2026-11-06 notice; filed by main):**
- Per SIMD level (memfn's levels.def), a measurement set records three facts:
  - (a) whether the CPU has it (cpuid), else "absent (CPU)", never timed;
  - (b) whether the build compiled it, read off the artifact's MEMFN_FORMS stamp. Levels fall through under `#if __AVX2__`/`__SSE2__`, so a fixture built without a level times the lower level's code. A level missing from the stamp is recorded absent and never timed;
  - (c) its measured cost, only when (a) and (b) both hold.
- Availability on a target stays with the compiler's predefined macros for that target. A measured set never switches a level on; it prices what the target's macros allow. Letting measured cards enable SIMD per level remains the C9 row plus the separately ruled SIMD-default event (D147, D144 addendum 4).
- Home: span_cards.md rev 1 (span_pick stage 2's SIMD job; R-35).

**Why:** a timed level that the build fell through from is a lie about its cost. A set that grants levels would make one artifact's behaviour depend on the box it was measured on, not the box it targets.

**Revisit-when:** the multi-arch builds discussion ([XARCH-DEV]) settles how one artifact meets several targets' prices.
- **Addendum 1 (owner, 2026-11-06, same day; [XARCH-DEV] end state):** availability no longer comes from `#if` arms over the target's compiler macros. The kit's ALGORITHM choice depends on SIMD, so an `#if` fall-through would run a plan chosen for another target. A code path is a per-target VARIANT, planned and priced for its declared target. One artifact may hold several variants (generic plus SIMD) as target-attributed functions behind a once-per-process CPU dispatch. The artifact's target set is an explicit caller-given LIST, with a declared, stamped default when none is given, never assumed. The pricing half of D188 (cpu-has / build-compiled / cost; timed only when both hold) stands, read per variant's target. The build of this end state waits for [XARCH-DEV]'s go.
- **Addendum 2 (owner, 2026-11-07; target seam, docs/design/memfn/target_seam.md Q1):** a CPU FAMILY is the largest scope of an artifact. The user asks for SIMD without naming CPU features ("the rx and 'use simd'"); the artifact is built for ONE family, by default the family pcrec runs on, and the kit never emits variants for other families. Owner: "If they provided the rx and 'use simd' then compiled on a cpu family, it should build for that family. The kit doesn't have to spit out all possible cpu families. The demarcation is a 'cpu family' is the largest scope of an artifact." Manager's reading (not ruled detail): the variants inside the family are that family's declared, stamped default list (Addendum 1), chosen at the entries by the once-per-process dispatch; a cross-compile names the family as one word; the file carries one family guard that refuses compilation under another family (a loud refusal, not an `#if` code arm). The one thing denied (owner, same day): a single multi-family file for a user who distributes generated C without depending on pcrec. The workaround, agreed: generate one artifact per family (the cross-compile family word) and select among them by conditional compilation in the user's own build; the family guard makes a wrong pick loud.

## D189 — [VLOOKBEHIND] stage 1: bounded variable-width lookbehind, superseding [DD-14.LB]'s ruled refusal (lane vlbbuild, 2026-11-06; the manager acknowledges at landing)

**Decision (design `docs/design/vlookbehind.md` rev 4 + erratum r3-1106, build go by Frank 2026-11-06; renumber at landing if D189 is taken):**
- A lookbehind alternative may match a bounded number of characters: at most 65,535, and at most 255 once any alternative varies (`LA_LOOKBEHIND_BRANCH_MAX`, `LA_LOOKBEHIND_VAR_MAX`; `limits.md` §3.11). An unbounded alternative stays refused, as libpcre2 refuses it. A backreference inside a lookbehind stays refused until stage 2.
- The loop is the CURSOR RUNG (rev 3): one trailed bound slot `LO_i` per varying alternative, one artifact-wide untrailed local `<p>_lb_count`, the trail term `2 + range alternatives`; candidates are tried farthest first (`pattern_language.md` §7.4¶5b).
- **Supersession.** [DD-14.LB]'s amendment (2026-08-24, `sr_d27_extract.md` §3.4(d)) refused a call that is a lookbehind's one top-level branch to a callee of different fixed widths, which PCRE2 accepts. That refusal was a consequence of the missing candidate loop. With the loop, `^(?(DEFINE)(?<g>a|ab))ab(?<=(?&g))$` compiles and answers as libpcre2 10.46 does (ACCEPT, lb 2). The D27 cells are flipped in the same landing under manager ruling R1 (expectations from libpcre2 only).
- **Accept-set divergence (D26 addendum).** An alternative containing an unbounded repeat of something that matches no characters (`(?:)*`, `(?:\b)*`) counts as zero characters, so `(?<=(?:)*a)x` is accepted where PCRE2 refuses it (its error 125). Accepting more than PCRE2 is not a defect (`pattern_language.md` §9).
- **Seam additions.** A fifth residual entry, `fwd_step` (`PCREC_ENCE_FWD_STEP`), one character forward bounded by the cursor, in each backend, a member of `PCREC_ENC_BOUNDARY_ENTRIES` with `next_pos`; and `PcrecEnc.advance_doc`, the advance text's prose half emitted through the comment gate (K137's fix, abi 95 → 96).

**Why:** PCRE2 10.43+ accepts bounded variable-width lookbehind; pcrec refused it as a capability limit for want of the loop, which was the last capability refusal of accepted lookbehind syntax short of backreferences.

**Revisit-when:** stage 2 (backreferences in a lookbehind) or the 255 cap's setting at [IFACE-PUSH].

## D190 — candidate search and candidate validation are separate primitive pieces, composed: the (search, stream, check) triple (owner, 2026-11-07)

**Decision (Frank, directly to the kit, 2026-11-07 ~23:00; kit ledger `memfn/docs/responses.md` notice at 067aca4df, "proposed decision entry"; filed by main, lane kitfile):**
- Frank's words: "Candidate search and candidate validation are two different primitive pieces that are composed." Asked "Adopt search, stream, check as composed pieces?" he answered "Yes" (kit journal 11-07 ~23:00).
- Kit reading, as stated in the notice: a site's find-then-verify plan is a triple, (search, candidate stream, check):
  - search: T-FIND's method (block mask or position);
  - stream: how the code moves past a rejected candidate: one-shot restart at c + 1, continue through the current mask, or the skip-table shift;
  - check: T-VERIFY's plan.
- Each piece is a table; the renderer composes them inline (no call boundary).
- libc memchr supplies only one-shot. vrun becomes one composition; vany plus the caller's verify is the one-shot composition (kit journal).
- A comparison between two plans names which pieces differ (Frank's apples-to-apples lesson, same day).
- Also ruled (Q6, "Yes"): span_pick row 1 waits for an inline one-member finder and its card, so row 1's first priced comparison is like-for-like (controlled).

**Consequences (as stated in the notice):** `docs/design/memfn/plan_frame.md` (unit 3.0) rev 1 shapes the reply as the triple; the kit's reply already carried method + renderer and a two-valued resume, which the triple reshapes. The reply is facts only (D157).

**Why (Frank, same day):** the smp20 comparison was not apples to apples (an inline pair against a libc call); the missing candidate was an inline one-member finder at pair speed.

**Related:** D186, D187 (the kit's span_pick decisions; the notice offered "a D-entry, or an addendum to D186/D187, your call": filed as its own entry because the ruling names a new primitive-piece structure rather than amending either); D188; plan rows [RUNG-LIST], [PIECE-ACCEPT-RULE], [PIECE-COVERAGE].

**Revisit-when:** a site needs a fourth piece beyond (search, stream, check).

## D191 — span arms: BUILD GO, and the owner's rulings on the open questions (Frank, 2026-11-08/09)

1. **BUILD GO** (Frank 2026-11-09, "Go on build") for the units of docs/design/span_arms.md rev 2.2 §8: E1, R1, E2, L1 and L3; L2 after the kit's delivery of R-38 plus one readiness critic on its changed text. The proposed decision of §12 (the REP, EMPTY and positive-LOOKAROUND arms of the one fixed-width description, a run's reach its signed interval) is adopted, as amended by 2 and 3 below. Each unit's census still runs as its measurement record, not as a build gate (owner, Q2 below); a unit whose census finds NO mover anywhere stops and reports.
2. **Rulings 2026-11-08 (span_arms §12a):** the scan byte may come from ANY run position; the kit picks the scan position and the verify extent; the run crosses as ONE uncut span with byte sets at signed offsets from the attempt start; nothing about consumption crosses the seam; `<PREFIX>_REQ_BYTE` keeps its meaning (a byte every match consumes), chosen by pcrec; the pcrec/kit agreement check retires.
3. **Rulings 2026-11-09 (span_arms §12b):** repeats count as their copies (`X{2}` as `XX`; `X{2,5}` contributes its two fixed copies); zero-width items (`\b`, `$`, `\K`, lookarounds) stop cutting the run, all in unit E2 ("cracking open a piece of code comes with overhead"); a run outside the match is ONE run value, every reader raised together, never a second wider fact; the lookbehind step back is capped at the declared lookbehind length; L3 builds now, ahead of A-POSDOM, its two sites in that table's shape (§8.1); [REWRITE-ADJ]'s design starts now.
4. The prefix skip after a proved run (`abc(ab){3,5}xxx`) stays [MATCH-KNOWN]'s member on its own trigger; R-38 asks the kit to report how far it verified, the fact that member would read.

5. **Addendum 1 (owner, 2026-11-18 evening, answer to census-stop): the census is a FAIL-FAST check run BEFORE the build.** His words, verbatim: "i think the idea is to test if a change is going to be worth it in any direction. a mover here could also be a change in performance. so, before we launch into some obscure idea expecting it to speed up the performance, or building a feature, we should do a quicker census and see if it actually might. fail fast. then if the optimization doesn't work or the change doesn't work the way we expect we can reassess. the issue is that 3 months ago we could turn an idea into a built system in a few hours. now, it takes a week or two. so spending an hour testing the idea out first can save us a week or maybe even provide some insight into the idea". RECORD: (a) "NO mover" in item 1 is read BEFORE building: a quick census (about an hour) of whether the unit would move anything, a fact OR performance, in any direction; none -> the unit stops and reports, and the idea is reassessed. (b) After the build, a result that differs from the census's expectation is a reason to reassess, not to push on. (c) His words cover any feature or optimization, not only these units. MANAGER'S DERIVED CONSEQUENCES (mine, to be checked by the owner, not his words): every build brief carries a fail-fast census step before its first code commit; a performance mover is read quickly without a timing window (instruction counts or the existing model over the bench cells) and timed later; span_arms.md goal G5's two-sided model check stays the landing check.
6. **Addendum 2 (owner, 2026-11-18 evening, answer to remodel-go): small refactors ride the build go.** His words, verbatim: "remodel-go: small refactors are expected and part of the process and hoped for. i wish to be informed as part of the pre-go briefing but they do not require individual go's". RECORD: the answer-identical refactors a design lands first (span_arms.md L1-L3's remodel commits included) need no go of their own; every request for a build go LISTS them in its briefing. For L1-L3, whose go predates them, the list was given to him on 2026-11-18 with this question. Order per unit: the fail-fast census (addendum 1), then the remodel commits, then the feature; a unit stopped at its census lands none.
7. **Addendum 3 (manager, 2026-11-21, the L3 pick rule's record; review r66 TRADE-4): BACK's run does not displace the landmark a forward re-entry keeps.** At span_arms L3 a forward scan declines its re-entry at K < 0 (R-1 of lane l3feat, span_arms §14.4 L3's REV 3.3 addendum), so TOP's BACK row carries a declared `displaces` column (src/facts/req.c `rb_top_back_displaces`): on a compile that may re-enter a forward scan (`ReqWalkParams.fwd_reentry`: not `-fno-req-handoff`, and not `--engine=vm` unless `-fprefilter`), BACK displaces only an EMPTY consumed run whose necessary set has no member at a static bound, or a consumed run at no static bound by a candidate with a consumed position. This is an L3 NARROWING: it gives up BACK's run wherever the consumed part states a bounded landmark (a run, or a byte), for no loss against the merge base. Made by the manager under addendum 1's RECORD (b) ("a result that differs from the census's expectation is a reason to reassess, not to push on"), at review r65's rulings (2026-11-20 19:25, the run case) and review r66's rulings (2026-11-21 01:40, the byte-landmark case and the `-fprefilter` route); the owner's words are not quoted because none were given on it. Un-do trigger: [L3-CONS-REENTRY] (a sound re-entry on the run's consumed extent) or [L3-BYTE-LANDMARK-WIN] (the given-up qz/English win), each re-measured against the base it then has. Record: span_arms §14.4 L3, REV 3.4 and REV 3.5 addenda.

## D192 — [DOC-INDEX] the index + details format for ruling and tracker files: the owner's six answers (Frank, 2026-11-10)

Answered against docs/design/doc_index_format.md rev 0 §7 (six open questions, each with a leaning); applied in rev 1 and kept in rev 2 (its §7). The critic round on rev 1 (docs/dev/reviews/2026-11-10-r1-docfmt.md) was ruled by the manager with every proposed disposition accepted; none of its findings re-opens an answer below.

1. **Statements: OPUS writers, a fresh OPUS critic, no owner read-through.** Each one-sentence index statement is written by an opus session that reads the whole details entry, and checked by a fresh opus critic against the details (no ruling added or dropped, `(+n more)` right). The owner does not read the finished index.
2. **One details file per index or one file per entry: the manager's call**, since every read goes through the accessor. Ruled: one details file per index (`<name>_details.md`).
3. **A LEVELED accessor.** `scripts/entry` serves different levels of an entry (index line; working fields; the whole entry) and greps by ITEM, plus a work-choosing view; a not-started plan row's trigger or next step stays out of the index and comes from the accessor.
4. **Soft caps now, revisit later.** A file over its size cap is reported, never refused; `scripts/gestalt` prints one line per index over its cap and nothing otherwise. Whether the per-LINE limits are also soft is an open question (doc §7).
5. **Kit ledgers: yes, as a proposal.** Send the kit the format (doc §8) for feedback once the design is vetted; the kit decides its own files.
6. **Known issues third**, right after decisions and plan; upstream issues after it.
7. **Which index is read when (Frank, 2026-11-10, at the re-check round r2-docfmt2):** "Decision should be read at wake but plan index can be read at first look for existing plans." The decisions index is read whole at wake; the plan index is read on first need, the first time a session looks for existing plans (through `scripts/entry`); the post-compact hook inlines neither (it prints a re-read line for the decisions index only). Supersedes the manager's earlier choice of reading the plan index at wake.

Revisit-when: a unit's stop point (doc §5.4) shows the index unused, or the soft caps fire every heartbeat.

## D193 — [COND-FAMILY]: the owner's six answers to the conditions-family survey, the ordering answer, and the group-0 rule (Frank, 2026-11-10)

Answered against docs/design/cond_family.md rev 0 §7 (six questions, each with a leaning); recorded in its §7 as "Owner's answers (2026-11-10, D193)".

1. **Speed leads.** Asked "speed but is this just an ordering question?", the owner chose speed. The shared checker-product piece comes first, for capture-free lookarounds ([ENG-LOOK]), after the lookaround censuses are re-counted (they predate [UCP] U2). The manager's answer to the owner's question: YES, it is an ordering question. The checker product (DFA side) and the condition node (VM side) are separate machinery, so neither order causes rework; the only shared piece both need is the label/name table, which whichever comes first builds. The cost of speed-first is only that the syntax members (conditionals, branch reset) stay refused longer.
2. **The family's named core is one checker product with (start, read) rows** ("yes"). The condition node stays the VM's and the analyses' shape.
3. **Script runs `(*sr:...)` are a member** ("agree"): a different SPELLING of predicates (the same evaluation as a where-clause), built on the predicate machinery, with no row of their own until a use appears.
4. **`(*scan_substring:...)` is re-marked planned, a member of the family** ("agree"); no work until a use appears.
5. **Honour-on-close**: the backtracking engine checks label predicates at a group's close when captures are present ("agree"), built with the first predicate build; the mix is not refused.
6. **[COND-FAMILY] owns the order of the shared pieces** (node, name table, product) ("agree"); member rows keep their own triggers for their own front ends.

**The group-0 rule (owner discussion, 2026-11-10; the survey's row X9):** no path through the pattern may pass a group 0 more than once (alternation: max over branches; sequence: sum; repeat: multiply; a count above 1 is refused at the second occurrence's offset). Each alternative may carry its own group 0; a path with none reports the whole match. Engine forms: the VM treats it as a capture whose span replaces the match (cheap). On the DFA, the fixed-context form (one occurrence, outside parts fixed per pattern) reduces to lookaround context, i.e. the checker product; inside an alternation it needs one capture's tracking (VM today). Its [ENGINE-WHY] reason text: "group 0 inside an alternation needs capture tracking; use one top-level group 0 to keep the DFA". It CONSUMES its outside context (find-all resumes after the whole match, as with `\K`), unlike lookaround.

**Related:** D77 and D153 still gate the first build (a measured count; the remodel-overlap column is not empty); D26; plan rows [COND-FAMILY], [ENG-LOOK], [POSTFACT], [CONDITIONALS], [BRANCH-RESET], [ENGINE-WHY].

**Revisit-when:** the lookaround re-count finds no mover (the speed-first leaning loses its measured population), or a caller asks for a refused syntax member.

**D193 addendum 1 (Frank, 2026-11-10): `(*scan_substring:...)` is a spelling of `&`.** It is `&` aimed at a labelled or captured span instead of the span just matched: written right after the group it names, with an inner pattern anchored at both ends, it IS `&` (DFA-able on the checker product); a scan of a non-adjacent group needs that capture's span (one capture's tracking: VM today; [ENGINE-WHY] reason "the scanned group is not adjacent; put the scan right after the group to keep the DFA"); a list of groups uses the first one set. No machinery of its own, like script runs (answer 3). PCRE2's exact anchoring of the inner match (whole span or a prefix) is confirmed by a pcre2-reader note before any build.

**D193 addendum 2 (manager, 2026-11-10, from docs/dev/pcre2_notes/scan-substring-anchoring.md): scan_substring's exact mapping onto `&`.** PCRE2 anchors the inner match at the captured span's START but not its end (a prefix suffices; `$`/`\z` match at the span's end; `^` and lookbehind still see the real subject outside the span), uses the first set group of its list, FAILS when none is set, is atomic, and leaves inner captures visible. So the adjacent form is `X & (?:Y)[\s\S]*` with end-of-subject assertions in Y meaning end-of-span, not plain `X & Y`; whole-span equality needs an explicit `\z` in Y. This refines addendum 1's "anchored at both ends" case; nothing else changes.

**D193 addendum 3 (Frank, 2026-11-10): `=~` in a predicate is a Perl-style SEARCH.** `a =~ /Y/` matches Y anywhere in label a's string (unanchored); inside the slashes `^` and `$` are the LABEL's start and end (the label is the whole subject there), so `a =~ /^Y$/` is the whole-label test. scan_substring's anchoring (addendum 2) is PCRE2's rule for that construct only and does not carry over to our own syntax. The map, each on the one checker product (start at the span's start, read at its end; search costs nothing extra on the DFA): `a & Y` = Y; `a =~ /Y/` = any Y any; `a =~ /^Y$/` = Y; `(*scan_substring:(a)Y)` = Y any. The spec states what `^` means beside each spelling.

**D193 addendum 4 (Frank, 2026-11-10): syntax is not settled.** The spellings in this entry and its addenda (`=~`, `&`, labels, `let`, `? :`) are placeholders from the owner's examples; D193 rules MEANINGS only (e.g. addendum 3: a predicate's regex test is an unanchored search with `^`/`$` bound to the label, whatever it ends up spelled). PCRE2's own constructs (`(*scan_substring:...)`, `(*sr:...)`) keep PCRE2's syntax. Our predicate/label syntax is a later design step of its own.

**D193 addendum 5 (Frank, 2026-11-10): group 0's find-all resume, corrected and left OPEN.** The group-0 rule's sentence "it CONSUMES its outside context (find-all resumes after the whole match, as with `\K`), unlike lookaround" is WRONG on the trailing side: find-all resumes at the reported match's end, i.e. group 0's end, so the trailing part is read but not consumed, exactly like a lookahead (libpcre2: `b(?=b)` on `bbb` finds (0,1),(1,2)). The only real difference from lookaround is the LEADING part: may the next match's leading context reach back before the resume point? `\K`-style NO (`b\Kb` on `bbb` finds (1,2) only: forward-only reading, no reverse DFA for a variable leading part, no overlap) or lookbehind-style YES (`(?<=b)b` finds (1,2),(2,3): group 0 becomes pure lookaround sugar). OPEN: Frank wants it decided by what is most USEFUL; the manager's leaning (`\K`-style leading, lookahead-style trailing) "works", but this is uncharted territory, so no corpus can be grepped for usage. Decide when group 0 is designed for a build.

**D193 addendum 6 (Frank, 2026-11-30, record "2026-11-30 OWNER RULING — who-orders-shared" in docs/design/plan_row_bodies/COND-FAMILY.md; relayed as P-54): item 6 AMENDED: MAIN orders the shared pieces.** His words: "who-orders-shared: confirm. i want main to integrate with existing as it goes." The shared blocks (builder = main in docs/dev/pred/building_blocks.md) are ordered by main; the core's phases there are dependency order only; the predicate side delivers needs and tests, never a schedule. Each shared block is integrated into pcrec's existing code as it lands (widening today's AST, NFA/DFA and VM sites), never built beside them ([GRAPH-FORM]; docs/design/checkers/checkers_arch.md). Member rows keep their own triggers for their own front ends, as before.

**D193 addendum 7 (Frank, 2026-12-24, `group-zero-reach`): the leading part does NOT reach back.** This closes what addendum 5 left open. Asked: "Should the next match use only fresh text, so that `\d(?<0>\d)` on `123` reports just `2`?" His words: "group zero reach: no". So a find-all over `A(?<0>B)C` resumes at the REPORTED end, `A` is matched only in text from there on (as with `\K`: `\d\K\d` on `123456` gives 2, 4, 6), and `C` was read but not consumed, so it may be used again. Told besides: the two rules differ only where `A` could match the end of the text just reported; whoever wants the overlap writes a lookbehind. Consequence, not a new choice: `"(?<0>[^"]*)"` on `"a" "b"` reports `a`, the space, `b`. Still to state, by the unit that builds it: the advance rule for an empty reported match with an empty leading part (`(?<0>)b`). The spec sentence lands with that unit; nothing is built and no go was given.

## D194 — CLOSE BEFORE START, and WORK IN SETS (Frank, 2026-11-10/11)

1. **Close before start (2026-11-10).** No new feature or optimization is STARTED until the completable open items are closed. Ongoing umbrellas ([OPTLOOP], the kit umbrellas) are excluded; work already in flight continues. Anything waiting on the owner (a charter, a go, an answer) is surfaced in `docs/dev/owner.md` the day it starts waiting, and a plan row records it as `waits: owner — ...`. Plan states `ongoing` and `ready` (a designed stage that needs only a go) carry the rest.
2. **Work in sets (2026-11-11).** Work is organized into tight SETS, each a related cluster or a batch of small items, walked to completion before the next opens, with the kit kept busy on its coordinated piece in each set. The sets are ordered S0..S4 and each plan row names its set: S0 = the close-out in flight on 2026-11-11 (module families, the prefilter-window fix, the cloud suite's mech/recidentity/CI moves, this paperwork, the queue and Unicode-properties narrow items; kit: K38-2a, its close-out batch, K38-2); S1 = small items ([NEVER-MATCH], [FIND-MINW], [REQ-PAST-LAST], [LOWERENC-SEAL], with [ORACLE-UPGRADE]/[PCRE2-DEFLB] as filler; kit: K38-3 and 3.0b); S2 = [RUN-POS-SET] stage 3 with the kit's K38-2 and R-38 Part D; S3 = [COVER-CAP]; S4 = [VLOOKBEHIND] stage 2, then lookaround-as-run ([REQ-LOOKAROUND], [LOOK-LOCATE]), and [FEAT-FAMILIES]' finish ([EARNED-SKIP] with R-38 Part C and [MATCH-KNOWN] are PARKED, see the 2026-11-11 evening addendum). Pairing: one pcrec-heavy set beside one kit-coordinated set (S1 beside S2, then S4 beside S3).

**Addendum (2026-11-11 evening, Frank): sets 3 and 4.** Frank asked whether a PARTIAL kit proof could start the engine past the proven part (pattern abcd: kit proves ab, engine runs cd; kit proves abcd, nothing left, report the match), recalled the [MATCH-KNOWN] concept, and ruled: "that's a bigger piece than what we intended for now so while I want to see it eventually, I like the easier win of raising the caps and parking the idea (with notes)". So: S3 = [COVER-CAP] (raise the caps, the easier win) is confirmed; [EARNED-SKIP] (with R-38 Part C) and [MATCH-KNOWN] are PARKED with notes, NOT in S4; S4 = [VLOOKBEHIND] stage 2, then lookaround-as-run ([REQ-LOOKAROUND], [LOOK-LOCATE]), and [FEAT-FAMILIES]' finish. Parking notes (manager, agreed): (a) the walk computes the entry state (DFA state; VM position + captures) by running the real program, so nothing is hand-built; (b) the walk stops at a test on an unproven byte, or at a choice point where more than one branch fits the facts (e.g. `(ab|abc)d` over proven `ab`); stopping there is the easy 90%, and carrying pending alternatives as the engine's starting backtrack state is a later step only if counts show it matters; (c) order matters (`\d{10}$`: all producers' facts before the walk); (d) earned skip's Part C becomes one PRODUCER feeding that walk, not its own mechanism, and the full-proof case is the walk reaching the match instruction (outcome "report"); (e) the measured case: the long literals l31/l40 still run the engine because the cover proof stops at 24 positions (l40 28.6M -> 3.5M instructions with the finish stubbed).

**Related:** D77 (measured need), D153 (remodel first), D192; memory notes pcrec-close-before-start and pcrec-surface-owner-waits.

**Addendum (2026-11-12, Frank): the lookaround/predicate family and DFA captures are ONE future body of work.** After the current sets (S1's remainder, S2, S3, S4, and [FLAG-DEMOTE]), the manager writes one plan for [COND-FAMILY] (lookaround as intersection, the checker product) together with captures in the DFA ([ENG-TDFA]), chained so the checker product's state identity carries tags. Evidence: the research memo docs/design/dfa_engine/dfa_captures_research.md and the capture spike studies/dfacap_spike/ (PCRE2-exact on 70 hard cases and 730 census patterns; copy-free after fixed offsets). Frank: "Let's chain that to the look around/predicate set of work ... That would be cutting edge stuff."

## D195 — public option bits follow caller effect: 20 deny flags become test-only levers (Frank, 2026-11-12)

- **Context:** 58 of the 64 bits of the public flags word were used (6 free; [IFACE-PUSH] opens at <= 4). Frank asked for an audit of every -f option against the 2026-10-29 rule (a public deny flag only for a mechanism that can be SLOWER on real input; a work-removing change whose risk is a wrong answer gets a test-only lever; refactors and bug fixes get none). Audit: docs/dev/flag_audit_2026-11-12.md (read-only lane flagaudit): 21 keep, 20 demote (confident), 3 demote (medium), 6 unsure, 1 drop.
- **Decision:** the 20 confident demotions move to `--harness=` test levers and the retired `-fno-req-set-lead` alias is dropped (Frank: "Let's do the 20 plus drop. Agree with plan"). The 3 medium and 6 unsure flags stay public until a measurement says otherwise. The size-cap ladder and the tune dial get an internal deny word first, so a demoted mechanism can still be denied internally without a public bit.
- **Consequences:** about 21 bits freed (about 27 free afterwards); a caller-visible contract change (pre-1.0, deliberate, spec hunks); an abi event where rx_info's kept-flag set changes; the bench is told through its inbox. Built as its own set ([FLAG-DEMOTE]) after S1 and K38-2.
- **Revisit when:** a demoted mechanism is measured slower on some real input (it returns as a public flag), or an unsure flag's settling measurement is run.

**D195 addendum 1 (manager, 2026-12-16, [FLAG-DEMOTE] landing; design docs/design/flag_demote_map.md rev 2, reviews r241, r243, r245).** As built: 20 deny flags demoted to internal keys (`PcrecXKey`/`PcrecXSet`, reached only through the `--harness=no-X` lever of build/pcrec-harness), the alias `-fno-req-set-lead` dropped: 21 macros leave lib/pcrec.h; 26 public bits free, bit 55 stays the kit's reservation (r241 F16). **The Consequences sentence "an abi event where rx_info's kept-flag set changes" is RETRACTED** on D207's ground (Frank 2026-12-09, "abi-interface: yes"): abi marks the interface (entries, rx_info layout and members, stamp names and value sets, scaffolding), not the `.flags` VALUE an artifact built under a test lever prints; abi stays 116. A default artifact's `.flags` never carries a demoted bit (emit_info_def masks to `kept`); only a lever-built artifact loses bits 12/50 (atomic-discharge, poss-ctx-follow, the two kept-bit keys). Caller-visible changes, all in docs/spec in the same landing: the 21 spellings are refused by the shipped CLI; a freed or undefined bit passed in `pcrec_options.flags` is ignored and never echoed in `rx_info.flags` (the intake mask, `PCREC_FLAGS_KNOWN`; BASE echoed undefined bits). **Freed-bit rule (r245 F7, manager):** a freed bit position is reassigned only with an abi step and a CHANGELOG line; the positions freed by demotion (12, 50) are reassigned last, after every never-used position. No new listing column: the listing's `cli_flag` cell carries the lever. R2-R5 dispositions: as re-checked in the map's section 5. Sibling family: [KIT-DENY-CLASS] (BOONIES). Bench told by inbox item at landing.


## D196 — intersection semantics: the left operand chooses, the right filters; it binds tighter than alternation (Frank, 2026-11-12)

Context: [COND-FAMILY]; spike studies/andspike (lane andspike, report F7): under "leftmost start, then X's
preference order among the ends Y also accepts", `X & Y` and `Y & X` always agree on the start but report a
different end in 10.2% of generated pairs.

Decision (Frank: "I was thinking it was option 1. RX is a practical tool more than academic and I think the
filter understanding makes intuitive sense"):
1. **Asymmetric.** The left operand keeps PCRE's priority order (first alternative wins, greedy prefers
   longer, lazy shorter); the right operand only FILTERS which of its ends are admitted. The match reported is
   the leftmost start, then the left operand's first-preferred end the right operand accepts exactly. Order of
   operands is meaningful and documented; the span SET is commutative.
2. **Precedence: intersection binds tighter than alternation**: `C|A&B` is `C|(A&B)` (and `A&B|C` is
   `(A&B)|C`). Concatenation binds tighter than intersection (`ab&cd` is `(ab)&(cd)`), as in other
   Boolean-regex designs (Frank, same day: "I agree about position relative to concatenation"). Order,
   tightest first: concatenation, intersection, alternation.
3. The `&` spelling is a placeholder (D193 add. 4: owner examples are not syntax); the semantics above are
   what is ruled. The remaining F7 recommendations (in-context lookaround, \K refused, verbs, cross-operand
   backrefs, recursion) go to the [COND-FAMILY] spec section for review.

D196 addendum (2026-11-12, Frank): the SPELLING is decided for the whole operator family at once, not `&` alone: "understand the whole spelling before deciding. Symmetry suggests |! ... whether to do so is a choice." Family under study: `&` (and), `&!` (and-not, X & ~Y), `|` (or), `|!` (or-not, X | ~Y; low practical value, a footgun under leftmost search), and whether a general unary complement `~` is the underlying form with the others as sugar. Constraint: `&` and `!` are literal characters in PCRE today and `(?&name)` is PCRE's named call, so the spelling needs an opt-in or syntax PCRE leaves free.

D196 addendum 2 (2026-11-12, Frank): MECHANISM AND SYNTAX ARE UNTETHERED. "The & for instance, mechanism should be present so that we can optimize lookarounds even if the syntax isn't used. EOR should be available similarly so that it can be used as a tool if not a syntax (might have some option)." The Boolean operators (intersection, difference `&!`, symmetric difference/XOR) are INTERNAL IR operators with the semantics above, the callout oracle (studies/andspike) and the fact checks ([FACT-READS]); their first clients need no syntax: (1) regular lookarounds lowered to intersection-family nodes so they leave the VM (declared variants of ONE mechanism: exact span, lookahead's prefix form, lookbehind's backward form, each oracle-tested); (2) XOR as the pattern-EQUIVALENCE tool (a CLI option, e.g. `--compare X Y`: X^Y never matches iff equivalent, via the never-match fact), also usable to prove an optimizer rewrite. Surface syntax is a separate, optional front-end unit, decided later (addendum 1), possibly behind an opt-in, possibly never.

## D197 — the kit's fused inline one-member finder row is an UNPICKED MEASURING INSTRUMENT ONLY (Frank, 2026-11-15)

- **Context:** on 2026-11-07 the ruled shape for the one-member finder was a T-FIND row, a search renderer row with its card, the first mask-stream renderer row and a RESTART variant. The kit's lane/memfn-mfind built ONE fused row (search, mask stream and verify in one renderer) without asking.
- **Decision (Frank: "agree with instrument only"):** the fused row is a measuring instrument only. It is never a pick and never "stage 1" of the ruled shape.
- **Consequences:** the booked timing run is a ONE-SIDED test: the fused per-hit cost is a lower bound for the split shape. A fused LOSS to libc memchr settles span_pick row 1 against the finder; a fused WIN triggers building the ruled split shape, under its own owner go, then a re-measure.
- **Where recorded kit-side:** memfn/docs/responses.md (the kit's notice) and the mfind lane's round file (lane/memfn-mfind).
- **Revisit when:** the timing run reports (loss or win, as above).

## D198 — [COVER-CAP] the owner's criteria for exact spans, hull positions and bounds (Frank, 2026-11-15)

- **Context:** [COVER-CAP] rev 0/1 kept a bounded subset-exploring walk as the proof of an exact span (a 512-subset budget, a 24-position exact loop, a 48-deep horizon). The owner stated his model in four messages on 2026-11-15. Before this row their only record was `dev_journal.md` (2026-11-15 03:05, 10:45 and 11:40 entries) and the design note itself; round covcap-r2 (`docs/dev/reviews/2026-11-15-r5-covcap-r2.md`) asked for a decision record (its FREEZE NOTE).
- **Decision (Frank's words, verbatim):**
  - (a) the span model (10:45 entry): "there are two kinds of spans. exact spans that can prove each position is exactly as the rx requires and the engine does not need to retest, and hull positions that show the position is possibly matching but not proven. the purpose of the hull positions is to get better candidates but the work is thrown out. how far to go to get these is a judgement call. i would say that if the span exceeds N positions, the hull is not needed. the hull positions can be used to extend a short span and get something to filter candidates."
  - (b) recorded by the manager from the 02:58 discussion (not a verbatim quote): a span is an array of byte classes; a branch ends it; the kit can loop over repeated positions and detect them by scanning the span it is passed (pcrec does not need to inform it); hull positions only for UTF-8, later.
  - (c) on bounds: "why any bound at all? why the artificial constraint?" ... "agree. avoid arbitrary tuning constants like that."
  - (d) the general form (11:40 entry, answering rev 2's questions): "1.yes. 2. cover is yes which is the purpose of the cover initiative. but the general form i wanted was given an rx, kit proves the quick stretch out some distance. if its the whole rx, then great, done. if its some fraction, then the proven parts are considered done and the rest is an engine. the hull idea is used to suppliment spans where there is insufficient exact matches. this particularly shows up in utf matches. 3. kit knows nothing about utf or encoding just bytes. utf as variable width characters which create scenarios where exact match spans are rarer. therefore it is likely that hull supplements to filter candidates are more likely with utf8 because otherwise there is little or no span to search for. 4. i agree but leave that ordering step to you. i am primarily interested in the end result."
  - (e) on the kit request: "does pcrec need to tell kit to 'compact' its code?" (answer agreed: no; the request carries the capability ask and the population fact only).
  - (f) on measurement: "if the inline form causes the artifact to bust the L1/L2 cache then they might turn out slower".
  - (g) amending (c), later the same day: "Practically, we might need a max span length then. I don't want edge cases to ruin the concept. Something sufficiently high that it's rarely seen but that doesn't become a memory problem."
- **Consequences:** the exact stretch has no budget and no tuning constant; per (g) it carries ONE safety limit on its length (a `limits.def` row with its derivation, reached by no population pattern, the number confirmed by the owner), shared by the walk, the cover and the seam, with no cliff: past it the first positions up to the limit are still stated. The hull and its N stay off the cover path until a reader offers the kit exact plus hull positions. The cover is the whole-pattern case of the general form; a fraction (the proven part done, the engine runs the rest) is [EARNED-SKIP]/[MATCH-KNOWN], PARKED. The kit is told facts (D157), never asked to compact. The re-timing reads hit-dense, near-miss and cold-artifact regimes with emitted size beside each timing. Applied in `docs/design/kit_notes/cover_cap.md` rev 3.
- **Revisit when:** the owner restates any of (a)-(f), or a reader of exact-plus-hull positions is proposed (N's trigger).
- **Addendum 1 (owner, 2026-11-15, stage 2; `route-or-stretch: agree`): the width limit bounds the cover ROUTE, with a cliff.** His stage-2 words, verbatim (journal, session 132): 14:10 "1. reading dfa for the span is fine. In my goal of partial span proofs that means either rebuilding the dfa on the remainder or editing out the proven span states. 2. set in limits. If it's a user setting it could be shorter then adjusted by the user per artifact. 3. explain."; 14:35 "2. stage 2 is fine. 3. we have a performance dial for pcrec. it could include some options for the kit. Also, I would default to sub span loops (excepting the measured head inline ) then measure if inline was faster than the other way around. Measure three: all inline, all loops, header inline then loops. Then the speed dial option can be always inline should it prove that is faster"; 15:00 "I predict most all rx will only have a short span and will inline due to being under the inline head portion of the prover. Therefore, this issue is mostly moot". Asked on 2026-11-15 evening (session 133) whether the limit bounds the cover ROUTE (a pattern whose exact width is over the limit runs as today: a cliff) or the proven STRETCH (the first N positions proven, the engine finishes the rest: no cliff, but it needs the parked partial-proof work), with the manager's lean "route, cliff stated", his words: "route-or-stretch: agree". RECORD: (1) the machine reading is accepted; the partial-proof routes are recorded on [EARNED-SKIP]. (2) Consequences' (g) sentence is REPLACED: the stretch's only bound is the existing anchored-state ceiling (rev 3's separate stretch limit could never bind and was deleted by rev 4); at stage 2 his "set in limits" is ONE `limits.def` row with a per-compile option and a MEASURED default (`docs/design/kit_notes/cover_cap.md` rev 5.1, §11.2), and it bounds the cover ROUTE: the walk, the record and the listing still state the stretch to the ceiling, and a pattern over the limit runs as today (limit 32: `[0-9a-f]{32}` covers, `[0-9a-f]{33}` runs the engine for all 33 positions). The no-cliff form is [EARNED-SKIP]'s (PARKED). (3) (e) is AMENDED by the owner for the stage-2 kit request only: his rendering direction is carried to the kit verbatim as HIS; D157 still binds pcrec (facts only). (4) (f) stands. The manager's ruling the same evening (review r13 F21, told to the owner): the per-compile option is added with stage 2, not at [IFACE-PUSH].

## D199 — [COVER-CAP] the build go for stages 1 and 2, and the other-sites-at-32 ruling (Frank 2026-11-15; manager 2026-11-16)

- **Context:** round r32 (`docs/dev/reviews/2026-11-16-r32-covs2code.md`, FREEZE NOTES and SEAM-5) found two rulings the [COVER-CAP] build rests on whose only records were the journal, a ledger line and a code comment. This row records both; nothing is decided here that was not already ruled.
- **Decision (1, the owner's build go, verbatim, `dev_journal.md` 2026-11-15 14:50):** "Go on all stages" ([COVER-CAP] stage 1 and stage 2, design rev 4.1). Stage 1 build lane covs1 was launched on that go.
- **Decision (2, the manager's ruling, 2026-11-16, recorded in `memfn/docs/requests.md` "RULINGS ON THE REPLY" on the kit's span-4095 ask):** "other-sites-at-32 YES": the existing 32-position / 64-reach bounds stay for every window site other than the cover's own (the ask's question (1)); the assert that enforces it (r27 READ-2) is on lane/covs2b (commit 8eca79baf), not yet on main. The ruling is the manager's, not the owner's; the same entry's owner words ("agree with your leans on all three", 2026-11-16) cover the three forms/short-spans/near-miss questions only, not this one.
- **Consequences:** the build go and the seam bound now have a decisions record; no code or spec changes.
- **Revisit when:** the owner restates the go, or a non-cover window site is proposed to carry spans past 32 positions.

## D200 — [ARCH-STEP] the architecture step is kept; the size trigger stays (Frank 2026-11-18, after the A6 pilot)

- **Context:** the A6 pilot ran the step on two features (reviews r49, r50; the lookaround design r51); write-up in docs/design/plan_row_bodies/ARCH-STEP.md, "A6 pilot result". The size trigger was ruled provisional until the pilot (2026-11-17).
- **Decision (owner, verbatim):** "pilot-verdict: it seems successful to me. the 20 minutes spent is days not refactoring later. i say keep it. also, keep it at the current size trigger. its easier to back that off then wonder later if we missed something"
- **Consequences:** a feature above the size trigger gets an accepted architecture note before its design (manager skill trigger table, pcrec-architect skill section 2, no longer marked provisional). The A6 retro test is still owed. Step costs are recorded per lane from now so a later revisit has numbers.
- **Revisit when:** the step's recorded cost or a run of notes that find nothing argues for raising the trigger (the owner's "easier to back that off").

## D201 — [MEMFN] block-build: build the block span at the SIMD layer by job 710's table (Frank 2026-11-21, to the kit)

- **Context:** kit job 710 (block-confirm, GREEN 2026-11-20 23:23, 6,827 s) ran a table the kit declared before any data (rule 6351bff3901e3955): 0 repeated LOSS over 722 readable cells at SIMD-on; 127 of the 144 new busy cells it routes to blocks WIN (median 3.5x, max 111x); A/A noise 6/448. Decision file: the kit's scratch `memfn/blockconfirm/run-20261120T212920/decision.md`; kit journal 914b46e45. Asked as **block-span-design** (main) / **block-build** (kit).
- **Decision (owner, verbatim, to the kit; the words are recorded in the kit journal, commit 923ea33d2; the kit's notice to main is memfn/docs/responses.md, commit 29e893818, which does not quote them):** "build with simd layer".
- **Read as:** the build go for the 710 table at the SIMD-on layer: window site 16<=k<=1000 or scan site 24<=k<=64 -> the avx2-loop block span; else today's H64. The scalar layer stays H64 (untested). Steps: kit design note + critic round, then the build under the same-commit abi ritual with its deny row and measurement card. Request R-47.
- **Consequences:** a kit build; pcrec sees a kit byte move as its own abi event in the same commit (D146/D147). Off by default rides on -fmemfn-simd (OFF) as today.
- **Revisit when:** the scalar layer is measured, or a post-build bench run shows a loss the table did not predict.
- **Addendum 1 (Frank 2026-11-21, to main, on the span census question):** "We're here and there's no downside so let's build it. I want to start the simd optimizations and I suspect that, outside of window finding, most simd optimizations will be niche covering a small set of rx". RULING: the build does not wait on the span census (kit lane spancensus); the census is information for the record, not a gate on scope. OBSERVATION (his expectation, not a ruling): beyond window finding, SIMD forms will mostly serve a small set of patterns; a future SIMD row reports its population count beside its timing.
- **Addendum 2 (scalar-wrap, Frank 2026-11-21, to the kit):** asked whether the block span may use option A (vany's selector shape at every layer, which moves SIMD-off text on eligible sites) or B (a new seam shape needing an architecture note), the owner said, verbatim: "the function goes inline so it's just code organization? If that's true I don't have a problem with that." The kit answered that it is true in source, but gcc's machine code differs on 2 of 10 probes (`\w{20}`, `\w{32}`). READING (the kit's and main's, not his words; he may narrow it): option A, with the SIMD-off machine-code changes checked for no loss: a non-timing census of the corpus and bench sites whose scalar machine code changes, then a short timing of only those in a window he clears; any loser keeps today's text through a selector row. B is not taken. Population (kit lane spancensus2, own options applied; CORRECTED by the kit's review r68 memfn-bspan): 0 corpus sites (the one counted, counterk.rxt:1919, is a libc site the census's text proxy miscounted) and 3 bench sites (`[0-9a-f]{32}`, `\b[0-9a-f]{32}\b`, `\d{32}`, all k = 31); at the default width (32) only window k 16-31 / scan k 24-31 is eligible.
- **Addendum 3 (manager, 2026-11-21; records only, from the kit's review r69 relays R-23 and R-24; on lane/memfn-k1108 at 7b0ac8bae, docs/dev/reviews/2026-11-21-r69-memfn-bspan3.md):** (a) AMENDS two lines of main's own records that conflict with addendum 2's option A. R-47's GO line read "No go for the scalar layer: it stays H64"; AS AMENDED: under option A the selector wrapper is LIVE in the default (SIMD-off) build; the scalar layer's machine-code changes are checked for no loss (a non-timing census, then a short timing in a window Frank clears), and a loser keeps today's text through a selector row. This Consequences line read "Off by default rides on -fmemfn-simd (OFF) as today"; AS AMENDED: the span FORM (the avx2-loop block span) is off by default and rides on -fmemfn-simd (OFF) as today, but the wrapper around it is live at SIMD-off. The Read-as sentence "The scalar layer stays H64" is main's reading, not Frank's words, and addendum 2's READING supersedes it. (b) RECORDS, each marked by WHO decided it. KIT MANAGER, 2026-11-21: scan scope = the WALK only; the wrap's deny is live at both layers. KIT, bspan ruling R-4 (main asked for it, 2026-11-21): the smallest form that serves job 710's table, no generality beyond it. OBSERVATION (Frank's recollection as quoted in the kit's record; a recollection, NOT a ruling): "We talked about that being the way we'd organize simd stuff anyway back when you used ifdef macro code". The kit records the substance (the selector shape agreed under D155 add. 1 Q-R9-10, one call per arm, no `#if` in a function body) in docs/design/memfn/block_span.md rev 3 (lane/bspan3 0187ffda9, F-23 paragraph); the verbatim words are the manager's relay and were not found by grep in the kit's journal or responses at the commits checked (see the bsrec report).
  - **Cite (manager, 2026-11-21, later the same day):** the owner's words were first written down VERBATIM in the kit journal memfn/docs/journal.md on lane/memfn-k1108, commit 8cba91029 (Frank to the kit, about 00:45, an OBSERVATION); before that the kit held only a paraphrase (commit 03ce1ee3b). Recorded after the fact from the kit's session, not at the time.
- **Addendum 4 (Frank, 2026-11-21, to the kit; relayed VERBATIM by the kit manager and journaled in memfn/docs/journal.md on lane/memfn-k1108): "scalar-check-cut: yes".** Answers owner question scalar-check-cut as asked (accept the census in place of the scalar timing). AMENDS add. 3 (a): the sentence "the scalar layer's machine-code changes are checked for no loss (a non-timing census, then a short timing in a window Frank clears), and a loser keeps today's text through a selector row" now reads: the scalar layer's machine-code changes are checked by U2b's built-text machine-code census only: the real bench sites' SIMD-off code must be identical or the build stops, a grid shape that DIFFERS is reported, and \w{20} is the census's floor witness. The short timing and the keep-a-loser selector row (T-keep) are dropped. Cost accepted: a user pattern of a changed shape (\w{17}, \w{20}, \w{32}) ships changed, unmeasured SIMD-off code; filed as the known risk [BSPAN-SCALAR-RISK] (trigger: a bench or user pattern of that shape -> measure it).
- **Addendum 5 (Frank, 2026-11-21, to the kit; relayed VERBATIM by the kit manager, journaled in the kit journal): "wrap-clang: a. Policy is inline wrappers where possible so this is a move towards that. The wrapper is a separate fix to an out of policy coding not related to the simd change / That said, do track the clang issue with an item for follow-up to make sure no surprises".** Answers the kit's owner question wrap-clang: the 3 real bench sites' SIMD-off code is identical only under gcc -O1..-O3; it DIFFERS under clang -O2/-O3 and gcc -Os, and the gcc -O2 census also differs on [aeiou]-like and [A-Za-z0-9_-]-like sets and utf8 hex/digit at some k. Read as: U2 ships as built (option a); the inline wrapper is a separate fix to out-of-policy code, not part of the SIMD change; the clang difference is tracked by plan row [BSPAN-CLANG-DIFF].

## D202 — [COVER-CAP] the cover width is the KIT's decision; pcrec supplies an engine cost unit (Frank 2026-11-21)

- **Context.** The cover route's width limit (PCREC_DEFAULT_WINDOW_SEARCH_WIDTH, 32, UNMEASURED; D198 addendum 1 "route-or-stretch: agree" made it a pcrec route limit) judges the cost of the kit's span check, a kit method; under SIMD that cost changes (the kit's block span: 11 ns/byte plain C vs 2.8 AVX2 on 500-wide hex), so pcrec could only decide it by presuming the kit's method (D157).
- **The owner's words (answering cover-width-night and width-owner as asked):** "cover-width-night: we need a cost unit that pcrec provides to kit for engine usage. Even if inexact. Run the test but it needs simd for reference _eventually_ or it's not actionable"; "Width owner: this is kits but it needs input from pcrec eventually. Can be fixed assumption now."
- **Decision.** (1) WHO: the cover width (take or decline a fixed span on the cover route) is the KIT's decision, per layer. pcrec keeps only hard ceilings that are not cost judgements (the walk's state ceiling, the emitted-size cap). AMENDS D198 addendum 1's reading that the width is a pcrec route limit. (2) INPUT: pcrec supplies the kit an ENGINE COST UNIT, a fact for what the engine route would cost, inexact allowed ([ENGINE-COST-UNIT]); until it exists the kit's decision may use a FIXED assumption about the engine's cost. (3) THE NIGHT: cover_cap.md §11.4 part B runs as planned (scalar layer, the default build), and its results are RECORDED; they are not ACTED on (no default move) until the SIMD layer's reference exists ([COVER-WIDTH-SIMD]): "it needs simd for reference eventually or it's not actionable".
- **MANAGER'S READINGS (for the owner to check):** "not actionable" read as: the night's numbers do not move the shipped default 32 on their own; the run is still worth doing now because its cells, harness and the engine side of the comparison carry over to the SIMD run. "Can be fixed assumption now" read as: no build go for moving the decision yet; the move is filed ([COVER-WIDTH-KIT]) and built on a later go.
- **Consequences.** Plan rows [COVER-WIDTH-KIT], [ENGINE-COST-UNIT], [COVER-WIDTH-SIMD]; the kit is told by message (facts only; its method is its own). A contract change when [COVER-WIDTH-KIT] is built (docs/spec: who decides the cover) and an abi event if emitted text moves.
- **Addendum 1 (Frank 2026-11-22, answering width-night-bench as asked, in the kit session; relayed by the kit verbatim):**
  "width-night-bench: 1. so this shouldn't be a single number then but a table of numbers depending on what is being scanned
  including mixed types. 2. pcrec needs to specifically tell kit that it wants the cover and not a candidate which can be fewer.
  That might be in the form of a start/end into the span for the coverage range. If the kit knows it needs to recheck, anything
  beyond a candidate is a waste". Decision: (1) the cover width is a declared TABLE, one entry per kind of scanned content (digit,
  hex, word, literal run, mixed), per layer; part B and the SIMD reference night measure per kind, mixed spans included. (2) pcrec
  STATES, per site, the strength of answer it needs: a proven range [start, end) of the span (the cover, or a proven part an engine
  resumes from), or a candidate pcrec rechecks; a fact, not a method (D157); where pcrec rechecks, the kit renders the cheapest
  candidate form. Supporting facts (night 11-22, job 310, B-lite, records only): the cover's cost differs by kind at one width
  (digit runs on near-miss text x3.1/x4.6 instructions at 24/32; literal hits x0.17-0.30; hex24 wall x1.5-1.8 while instructions
  win), so one number cannot serve. KIT'S READINGS for the owner to check: "mixed types" = a span whose class kind changes along
  its length (e.g. `[0-9a-f]{8}-[0-9]{4}`), keyed by composition; (2) is ONE site fact with R-40 (minimum useful bytes after a
  candidate) and R-46 (the weaker question at a presence site), "what the site's answer must prove". Not ruled: WHEN part B runs;
  the manager's lean stands (after the SIMD reference exists, with the bench session up, cells per kind). No build go; it rides
  [COVER-WIDTH-KIT] / [ENGINE-COST-UNIT] when built.
  - **Add. 1 follow-up (Frank 2026-11-22, in the kit session, relayed verbatim):** "width-night-bench: but this leaves kit options
    like the candidate check might be disjoint from the coverage or the cover check goes into the non coverage because the simd
    form checks 32 bytes anyway". His words are only that sentence. KIT'S READING AND PROPOSAL, for the owner to check (derived,
    not his words): the stated range is an OBLIGATION (what the site's answer must prove), not a fence, so the kit may test
    positions outside it; the kit may test
    outside the range only if (a) every reject uses only sets pcrec states as NECESSARY at that position, and (b) every read stays
    inside the subject; so the fact also carries per-position sets past the range (exact inside, hull outside); and extra positions
    are TESTED, never PROVEN (they can only reject, never extend what the answer proves).
- **Addendum 2 (Frank 2026-11-22, in the kit session, relayed verbatim; his words are only the quoted text):** "As far as the
  width, that is your call within the above. I'm not sure the variables that determine the answer. We could use a table. An/or
  there could be a mathematical idea of sufficiently checked where a match score keeps going up with each test until it passes
  some threshold (that pcrec might provide). So rare bytes provide more, ranges less. 1. is this a width of check or coverage?
  2. another variable is simd. If simd can prove 32 bytes cheap then that's different than scalar 3. simd is the reason the choice
  is yours." Decision (his first sentence ONLY): the width is the KIT's call, within addendum 1. The table and the "sufficiently
  checked" score (each test adds to a score until a threshold; rare bytes add more, ranges less) are IDEAS TO CONSIDER, not a decided
  form; his other comments (the numbered points) are FRAMING (Frank 2026-11-22, correcting the first filing: "The score or threshold
  were ideas to consider. Other comments were framing"). KIT'S READINGS,
  for the owner to check (not his words): the threshold pcrec "might provide" is the engine cost unit (D202 (2)); his point 1
  names two widths, COVERAGE (pcrec's fact: the range that must be proven) and CHECK (the kit's candidate test depth); the cost
  per position is per layer (SIMD vs scalar, his point 2); order: the table first, fitted at the SIMD reference night, the score
  only if the table cannot fit (mixed spans the likely trigger). No build go asked or implied.

## D203 — [BUG-CLASS] bugs are not plan items: handled at the class level, and the close-out doctrines do not apply (Frank 2026-11-24)

- **Context.** K155 (a 32 KB leak on an OOM refusal in the stamp writer) was offered to the owner as a one-buffer "free it on the error path" fix. That shape was inherited unchecked from the filing lane's K entry. It was mechanically wrong: every error longjmps to the tree's one setjmp (src/core/CLAUDE.md), so there is no local error path. It also missed the house rule in the same file, "builders that can be interrupted by `pcrec_ctx_fail` must be arena-backed (no malloc builders: they leak on every diagnosed pattern)". A census then found about 29 such builders. Four causes: an instance-level "Fix shape" inherited unchecked; no read-first row for PROPOSING a fix; a fix's mechanism not checked; triage briefs that ask about the instance, never the class.
- **The owner's words (verbatim, 2026-11-24, agreeing with five skill/doc edits):** "Agree with five skill/doc edits. Bugs should be handled differently than normal plan items. A bug is sometimes the tip of the iceberg to larger problems. So the 'let's close it out' directives don't apply". Earlier, on K155: "My concern is less why we are exiting but whether this is a bit of a hack in that it's special case for this allocation."
- **Decision.** (1) A bug (a wrong answer, a leak, a crash, a red, or a rule breach found in code) is handled at the CLASS level: the defect class, the house rule or mechanism it breaks (the owning dir's CLAUDE.md, or "none"), a sibling-site count with the grep that produced it, and a class-level fix shape. (2) A fix shape proposed to the owner, in a brief or in a K entry is checked against the mechanism it relies on before it is stated (does that error path, that owner, that table exist on THIS path). (3) Triage lanes (still no-fix) report those four items. (4) The five edits: root CLAUDE.md situation-index row, the triage brief fields (BRIEF_TEMPLATE.md, monitoring.md), a manager SKILL always-on bullet, a pcrec-critic "general form" lens for bug fixes, and the known_issues.md field "Fix shape (class level)" with every open entry re-checked.
- **Overrides.** The close-before-start, ninety-percent ("do the easy 90%, leave the hard tail") and one-pass loss-chasing doctrines do NOT apply to bugs: a bug is never closed out at the instance, sized down to its easy part, or accepted after one bounded effort. They still govern plan items. Performance residue near noise is still one-pass (a loss slightly above noise is not a bug in this sense; a large or reproducible loss was already always fixed).
- **Consequences.** known_issues.md entries are re-checked for instance-level shapes (lane bugclass, 2026-11-24; K155 left to its own fix lane). No spec or abi effect. No build go asked or implied.
- **D203 addendum 1 (Frank 2026-12-09, ruling `bug-rows`).** Verbatim: "Bug rows: agree within reason", answering the manager's proposal that every pattern a bug investigation finds wrong goes into the standard test corpus. Rule: the patterns a bug's investigation shows WRONG (its class sweep, a critic round's drills, a model's counterexamples) land as `.rxt` rows IN THE FIX'S CHANGE, deduplicated by shape, expectations from the corpus's own generator against libpcre2 (tests/lib/p2gen.py), with the generator that found them committed beside them (a scratch generator is evidence lost at the next cleanup). "Within reason" (manager's reading, recorded as such): rows are the WRONG patterns only, never the whole sweep; one row per distinct shape; a class sweep that yields thousands of wrong patterns lands a stratified sample of at most about 100 rows and its generator, whose full run is a named opt-in check; the make-test cost stays small (seconds). Context: K182 (62 of 280 generated patterns wrong) landed with 7 hand witnesses while its generator, r200's drills and the restart theory's counterexamples stayed in scratch.

## D204 — [KIT-WINSPLIT] window.c splits once at its trigger; one file per table and its search functions (Frank 2026-11-24, to the kit)

- **Context.** The kit's architecture review (memfn/docs/arch_review_2026-11.md rev 4, accepted 2026-11-24) asked the owner one question in two parts (§9, `window-file-split`): (1) when a feature next adds a planner or renderer table to window.c (4,672 lines), does the kit first split it along its plan record (ARV-9), or does it stay one file until the planning face moves; (2) may the position primitives leave window.c (ARV-16, with ARV-5) on their own trigger, or do they wait for the kit split, as [SP1D-KITSPLIT-SEAMS] does. The 2026-11-06 words recorded under [IR-FORM] member (4) were "design seams in split terms, do not split now, write new SIMD forms emitter-shaped".
- **The owner's words (verbatim, 2026-11-24, given to the kit session via /q; the kit relayed them in memfn/docs/responses.md, notice "OWNER RULING window-file-split").** In two messages. (1) "Split: how do you plan to split? If you anticipate this file growing, splitting out once rather then multiple times would be best. I'd rather have many small concisely defined files than larger sprawling ones". (2) "Split: yes on trigger but once you do split, make it count. Consider where reasonable the interface of the file. If there is a table and functions that search it specifically, they belong together in that file. Then the public names are just those functions."
- **Decision (the readings main ACCEPTED).** (1) Part 1 is (A) at its trigger. The trigger is NEON V (R-48), so the split lands BEFORE NEON V, as its own answer-identical unit (no-mover: byte identity over the corpus, G2 as control). The cut is fine-grained and made once. (2) Part 2 is folded in: the position primitives (ARV-5 and ARV-16) move ONCE, in the split, to their final file. That file takes `kit_mass`, so the presence<->window call cycle goes. They do not move twice (not now to presence.c and again at the kit split). The three suggestions ARV-5, ARV-9 and ARV-16 are ONE unit, plan row [KIT-WINSPLIT]. (3) THE FILE INTERFACE RULE, general (the owner's qualifier "where reasonable" stays in): a table and the functions that search it live in one file; the table is file-static; the file's public names are only those functions. It binds the kit's split design and is the stated shape for any later split of a kit or pcrec file; whether it also joins docs/dev/guide/architecture.md's tier 2 rules is a separate step (a rule added there goes through the guide's own process), not decided here.
- **Overtakes.** [IR-FORM] member (4)'s "do not split now" (2026-11-06), for window.c AT THIS TRIGGER ONLY; it stays in force for every other split and for the kit split itself (planning face to the planner, emitting face to the back end), whose triggers this unit does not fire. [SP1D-KITSPLIT-SEAMS]'s primitives half ("move the position primitives to one home", trigger "the kit split") is overtaken by [KIT-WINSPLIT]; its seam-facts half stays. The register's row 9 precedent ("a standalone move is churn") is met by the trigger being a feature, never "now".
- **Direction, not a go.** "Yes on trigger" is the DIRECTION. The BUILD GO comes at design delivery, after the design round: the kit writes docs/design/memfn/window_split.md (the per-file interfaces, the private header, the test re-points; H1/H2/H3/H8 of the arch note), main launches the design critic round (r95, topic memfn-winsplit), and the kit asks the owner for the build go when the design is delivered. NEON V's design waits for the split. No build go asked or implied here.
- **Consequences.** Plan: [KIT-WINSPLIT] filed under [KIT-ARCH-STEP]; [SP1D-KITSPLIT-SEAMS] rewritten to its seam facts. Register: one row for the unit (architecture.md part 3). No spec or abi effect by this entry (the split is answer-identical; a kit byte moving would be a pcrec abi event in its own change).

- **Addendum 1 (2026-12-10, IFACE-1 of review r206; the owner to the kit, the usage CHOSEN BY THE KIT under his delegation, filed by main).** The owner's words, verbatim: "The spirit of the rule is modularity and encapsulation. If various code sections can touch a table/ representation then changes to that table require fixes all over. That said, I don't want a blind rule that causes more trouble than it's worth. Please choose a going forward usage of this spirit but don't refactor just to save theoretical work later". The usage (the kit's, memfn/docs/responses.md at c77ae84b5 on lane/memfn-r51): (1) D204 protects REPRESENTATIONS, not names: a table's or struct's layout is read or written only in its owning file, other files go through its functions; (2) cross-file function names need no reason (the private family header window.h's 76 names conform); (3) it applies ON TOUCH (D77): a new or edited direct read of another file's table is a review finding; existing sites are fixed when next touched for a reason, never by a stand-alone refactor; (4) the measure is the table census, not a name count. The window split conforms (census 2, whole row objects only): no refactor. Scope: wherever D204 applies, i.e. any later split of a kit OR pcrec file (D204's own "stated shape for any later split of a kit or pcrec file"; his words state the spirit generally). The pcrec half is MAIN'S READING (2026-12-10), not his words, and goes to the owner if a pcrec split ever turns on it; architecture.md's "Decisions are declared tables" / "One table per slot" rules are unchanged.
## D205 — [DOCS-SUBDIR] a new doc goes into its family subdirectory (Frank 2026-12-06)

- **Context.** docs/design/ and docs/dev/ had grown to hundreds of top-level files (docs/dev ~100 memos, docs/design ~160 entries) beside family directories (`*_measurements/`, `*_impl/`, `predicates/`, `stream/`, ...); the manager proposed that new docs join their family (design-dirs / design-map work, [DESIGN-DIRS]).
- **The owner's words (verbatim, 2026-12-06, ruling `docs-subdir-rule`).** "agree and agree with exceptions".
- **Decision.** Going forward a NEW doc under docs/design/ or a new memo under docs/dev/ goes into the subdirectory of its related family. EXCEPTIONS, each with its reason: `docs/spec/` (the contract, cited by bare filename ~9,250 times); `docs/measurements/` (tool-written by scripts/measure.sh); the docs/dev TRACKERS and hand-off files named by a hook, skill, scripts/entry profile or script by their docs/dev/ path (plan, plan_completed, dev_journal, decisions(+_details), known_issues(+_details), upstream_issues(+_details), upstream_tracked.tsv, learnings, wake, owner, full_suite_ledger, release_checklist, doc_format, ttune_ledger.tsv, artifact_size_log.tsv; the list is `scripts/docs_subdir_allow.txt`, one reason per entry); CLAUDE.md and NOTES.md (every directory has them); a FAMILY OF ONE (a new doc with no existing family stays top level until a second related doc arrives; then both move into a family dir with scripts/design_move or by hand to the same bar). `docs/guide/` joins the rule when its top-level file count passes ~15 (12 today).
- **Enforcement.** `scripts/check_docs_subdir.sh --staged`, called by scripts/hooks/pre-commit: refuses a commit ADDING (status A/C, or a rename INTO the top level) a file directly under docs/design/ or docs/dev/ unless allowlisted or named in the env var `PCREC_FAMILY_OF_ONE` (exact paths, space/comma separated). The escape is an env var because pre-commit runs before the commit message exists (a trailer would need a second hook) and because `--no-verify` would also skip the spec and CLAUDE.md-size checks; it is per path and echoed when used. Existing top-level files are grandfathered (additions only). Self-test: scripts/tests/docs_subdir.test (planted refusals and accepts, an empty-allowlist control, a neutered-check mutant). Like all hooks it is opt-in (`make hooks`, D2).
- **Consequences.** One line each in docs/CLAUDE.md, docs/design/CLAUDE.md, docs/dev/CLAUDE.md and lanes/BOILERPLATE.md. No spec or abi effect.
- **D205 addendum 1 (main, 2026-12-24; K241).** Admitted by form: `docs/design/<topic>_arch.md`, the ruled home of an architecture note, and `docs/design/<topic>_design.md` when that note is in the index. The check first ran on this date; the three documents it missed stay where they are.

## D206 — [CHECKERS] U3's four owner rulings: size policy, deny, dial, island wording (Frank 2026-12-08)

- **Context.** U3 (the lookaround DFA default flip) design REVISION 11.1, READY after r190-r194, put four questions (docs/design/checkers/checkers.md "The owner's questions").
- **The owner's words (verbatim, 2026-12-08 ~10:30).** "Size policy: I plus A. / Island wording: b / Deny tier: a public. Also put in size dial. Also, there are plenty of option bits now. / Deny spelling: -fno-long-lookaround-dfa"
- **Decision.** (1) The default lookaround DFA is bounded by the lower bound read off `nfa->chks[]` plus ONE cells budget (16,384), every overflow exit declining to today's artifact; the four growers under budget are ADMITTED as a named exception to D119 item 4 (the flip shrinks its population overall). (2) The deny is PUBLIC (a new option bit) and spelled `-fno-long-lookaround-dfa`, covering §2.32 row 2 only (row 1, the one-character context node, is untouched). (3) The cells budget gets a PUBLIC size dial now (supersedes the manager's `cells-lever` deferral to [IFACE-PUSH]). (4) The Unicode-`\b` island refusal becomes one node-free string, its offset moving 7 -> 0 at the flip (declared).
- **Consequences.** Build steps 2 (deny, `-fprefilter` yield, re-aims), 3 (size policy + the dial), 3c (wording) proceed; each its own spec hunk (D80); the step-0 re-count runs at the step-3c tip.
- **D206 addendum (Frank 2026-12-08, ruling `size-dial-direction`).** Verbatim: "size-dial-direction:raise only". The size dial (`--max-lookaround-dfa-cells=N`, `pcrec_options.max_lookaround_dfa_cells`, lane u3s3 04f84a1df) is RAISE-ONLY like its sibling limits (cli/main.c raise_only_limits[]); a caller who wants none of the long-lookaround DFA uses `-fno-long-lookaround-dfa`.
- **D206 addendum 2 (Frank 2026-12-08, ruling `dial-position-when`).** Verbatim: "dial-position-when: decide after bench". Neither the deny (§2.57, "Dial: no cell") nor the lookaround cells budget (its limits section, 3.3.4a on lane/u3s3) gets a `--tune` cell now; after the bench window I-181 reports, the manager brings a dial-table proposal (deny at the size end and/or the budget moved per rung) scored by §5.4's own gates, or states that the data shows no trade.
- **D206 addendum 3 (Frank 2026-12-08, ruling `ucp-budget`).** Verbatim: "ucp-budget: (a) for now but we need a followup item to review for ucp. also, just like we have an escape for spans, perhaps we need one for \w and similar large classes". The single 16,384 budget holds in every encoding (lane u3enc: it lies in each arm's gap); under `--ucp` lookaround patterns with large Unicode classes decline to today's artifact. Follow-up: plan [UCP-LOOKBUDGET] (the owner's escape idea = the one-character island of [CLS-TREE] (ii-b) / [UCP] U4). Manager's derived consequence (mine, checked at step 3's landing): the D27 promises P9 / P11-ok / W3.6 / W3.7 that expect `dfa` above the budget are re-pinned to the decline; D206 supersedes the goal text they were written from.
- **D206 addendum 4 (Frank 2026-12-09, ruling `parity-naming`).** Verbatim: "parity-naming: b". The question as asked: "(a) keep the rule (some parity cells get named; naming is harmless, it only lists them under the public deny); (b) add a noise floor: SLOWER also needs the ratio above the bench's measured same-program noise (p95, about 1.04)." RECORD (frozen 2026-12-09, BEFORE [CHECKERS] U3 step 3d's re-bench): the bench verdict rule's row 2 (docs/design/checkers/checkers.md, U3 "The bench" section) reads: SLOWER iff MOVED median > TWIN median + TWIN IQR AND MOVED/TWIN > the bench's measured same-program cross-window noise p95. It governs step 3d's acceptance re-bench and step 5's pinned re-read. The floor's source, as facts (pcrec-bench ledger `docs/dev/ledgers/2026-12-09-b154-6a59f8296.md`): Part C, 684 program-identical cells between consecutive pins, p95 |d| 1.1-4.4 % per set and regime (widest x1.044); Part B, 18 program-identical lines 6-7 weeks apart, median x1.017, p95 8.4 %. They disagree; floor source: manager to confirm (the design does not pick). Lane u3fixd2's report carries the derivation. FLOOR CONFIRMED (manager R-2, 2026-12-09, recorded here by lane u3fixd3 per review r201 M-3, BEFORE the re-bench data and its inbox request), verbatim: "floor-source: x1.044, Part C's program-identical p95 against the immediately previous window (the closest population to the re-bench's own comparison, and the figure the owner's question named, \"about 1.04\"); Part B's months-apart figure is not the floor." So row 2's floor is x1.044. The readings fixed with it (r201 Manager rulings, M-3): b154's cells are re-read under the AMENDED row 2; "exceeds b154's by more than the floor" is a ratio of ratios; for the 7 scratch cells the larger of b154's two role-swapped passes; row 3's re-run passes through the same floor conjunct; a regression the design PREDICTED and LISTED before the data (today `grow-lb-alnum36` short, x1.14 under 3d-A) is named under the public deny and does not stop step 4, an unpredicted 3d-caused one stops step 4 for a triage lane and its outcome goes to the owner. Known limit, not reopened: Part C has no utf8 cell (the acceptance times two utf8 cells against x1.044; the ledger's utf8 null p95 is 9.2-11.3 %). Text: docs/design/checkers/checkers.md, U3 step 3d, THE ACCEPTANCE.
- **D206 addendum 5 (Frank 2026-12-13, ruling `u3-flip-five-cells`).** Verbatim: "I say we accept the flip. Then separately, we file the utf fix as an item concerning the need for utf tables with the census. I suspect it will move other patterns so it might need some minibench to test. Separately, let's have bench add the other changed LA patterns to the next bench". Context: bench O-127 (I-185, pin 8ebbb8813) found five UNPREDICTED slower cells (outcome ii-u under addendum 4's rule): `asr-lb-fixed` throughput x4.116, `lka-verb` throughput x1.164, `lkb-pos` throughput x1.151 and match x1.280, `-fno-rev-end` `end-alt-z-lb` large x1.079 (triage docs/dev/lanes/u3untri_report.md). RECORD: U3 step 4 (the flip) PROCEEDS; the five cells are named under the public deny's spec section with the four predicted/named ones; `asr-lb-fixed` is K189 and its fix is [UTF8-RATE] (a utf8 byte-rate table, census first, minibench likely), not a flip precondition; the next bench takes every lookaround pattern whose emitted code moves between arms (24 at 8ebbb8813, 4 of them never in the acceptance: `lka-verb`, `lkb-pos`, `asr-lb-class`, `asr-lb-fixed`) — inbox I-188.

## D207 — the `abi` number marks the INTERFACE, not the program (Frank 2026-12-09)

- **Context.** pcrec-bench's O-123 finding (a): K177, K179 and [REQ-LOOKAROUND] L2 moved the matcher programs of many patterns with no `abi` step. Under the older wording (match_api.md §6¶19, D76's "within an abi number the emitted output is byte-exact whole-file") that read as a miss. The owner's own words: "i think the abi should reflect the interface more than simply a code change but i understand the abi is used for more than that ie bench".
- **The owner's words (verbatim, 2026-12-09, ruling `abi-interface`, answer "abi-interface: yes").** The question: "abi marks the interface (entries, rx_info, stamp names/values, scaffolding: D76 unchanged); a landing that only changes which/what matcher code a pattern gets does not step it; match_api 6.19 loosened to 'byte-identical for one pcrec build'; bench keys program changes on its own per-program hash." Answer: "abi-interface: yes".
- **Decision.** `abi` steps for a change to the INTERFACE: entries, symbols, `rx_info` layout and members, stamp macro names and their value sets, and the file's scaffolding (declarations, comment blocks, layout). It does NOT step for a change that only alters which matcher program, or what program text, a pattern gets (selection, a fix, an optimization). Byte-exactness of the whole file is promised for one pcrec build (one commit); across builds at one `abi` the interface is the same and the program may differ. match_api.md §6¶18-¶19 state it. pcrec-bench keys program changes on its own per-program hash, not on `abi`.
- **Supersedes.** Every wording that implies any emitted-byte change steps `abi` (D76's "within an abi number the emitted output is byte-exact", match_api §6¶19's "fixed within one `abi`", the guide/CLAUDE.md lines listed in docs/dev/lanes/abiif_report.md). The history records (`abi_changelog.md` entries, older journal and review text) are not rewritten.
- **D76 unchanged.** A scaffolding change still IS an abi bump with a (B) re-pin in the same change. What moves: a program-only change that moves a (B)-pinned file is a RE-PIN of (B) to that change's last `src` commit at the SAME `abi` (the gate's structural abi-agreement check still holds, both stamps read the same number), with NO abi step and no abi_changelog entry. (B) therefore pins "the last commit that moved any byte of the call-free corpus", no longer "the commit that introduced the current abi". Comparison (A) is unaffected.
- **D94.** The ritual's rule (every reader of the number found by grep, then the suites that count) applies unchanged to a real bump. A program-only landing has no bump readers to find; it still re-pins what its bytes move (rxt pins, census, size rungs).
- **Consequences.** Kit byte moves (D146/D147, "a kit byte move is a pcrec abi event") are an abi event only when the moved bytes are interface or scaffolding; a kit change that only alters search code is program-only. The memfn files are the kit session's to reword (listed in abiif_report.md).

## D208 — [GROUP-DEMAND] per-group capture demand; label-only groups spelled `(?<:name>...)`; backreferences on the DFA where pcrec can prove them (Frank 2026-12-10)

- **Context.** The predicate language's label-only group (core/labels/label-only-group: a group that exists for backreferences or subroutine calls only, never read by the caller). Main asked `group-demand` (owner.md, 2026-12-10): should pcrec take a per-group "the caller reads this capture" input, generalising the whole-pattern `--no-captures` (mod_backrefs.c `br_strip_caps`, which already keeps a capture only where a backreference or call names it). RUN at main a5beb9922 (`--features recursion,backrefs`): `(a|b)c(?1)` VM with captures, DFA with `--no-captures`; `(a|b)c\1` VM either way; `(a|b)c` VM with captures, DFA without.
- **The owner's words (verbatim, 2026-12-10).** "group-demand: yes. But I'm ok with additional syntax that is a pcre2 error. We were using (?<:x>...) and similar (the colon is the key difference). The other big element is the backreference via dfa. If pcrec can prove it, then it doesn't have to be just in predicate."
- **Decision.** (1) pcrec gains per-group caller demand: a group the caller does not read keeps its capture only where a backreference needs its text and the backreference is not otherwise compiled; `--no-captures` becomes the all-unread case. (2) The label-only group is spelled in pcrec's pattern language as `(?<:name>...)` "and similar" (the predicate's spellings). RUN against libpcre2 10.46: `(?<:x>ab)c`, `(?':x'ab)c` and `(?P<:x>ab)c` are each ERROR 162 "subpattern name expected", so no pattern PCRE2 accepts changes meaning; under D26 such a spelling is an EXTENSION on a PCRE2 error, never a divergence. (3) Backreferences compiled on the DFA ([BACKREF-FINITE], [BREF-SPAN]) are pcrec features wherever pcrec can prove the expansion, for every caller, not only predicate programs.
- **Readings (main's, to be checked, not his words).** (a) "additional syntax that is a pcre2 error" is read as THE RULE for this spelling family (label-only groups); whether it is a general licence for other extensions is not ruled. (b) The interface for the per-group input (an option listing read groups, or only the syntax) joins [IFACE-PUSH] (one options push).
- **Consequences.** Plan row [GROUP-DEMAND] filed; [BACKREF-FINITE] status cites this entry. Not scheduled: built when the predicate front end needs labels or a measured caller does (D77); the block order (memory: predicate blocks are main's guiding light) places it on the NAME track (label-tags-runtime, pcre-literal-parse). Relayed to the predicate manager as M-16's answer.
- **Addendum 1 (2026-12-10, the owner's clarification, verbatim).** "So for dfa captures, that wouldn't include backreferences unless the same could be proved? It's a slightly different take. It's declared a capture, but because it's able to be described in dfa states, it doesn't cause a drop to vm". Main's reading (answered to him the same turn): two independent facts. (i) REPORTING a declared capture is tagged-dfa-registers' job (start/end tags in the DFA); a group being a capture is then no reason to leave the DFA. (ii) MATCHING a backreference on the DFA needs its own proof ([BACKREF-FINITE]: the group's language finite and small, substituted; [BREF-SPAN]: a superset DFA plus a span-equality check). A read capture that is also backreferenced stays on the DFA when both hold: hand-worked, not run (nothing is built): `([ab])c\1` expands to `(a)ca|(b)cb` with group 1 tagged in each branch. Per-group demand (this entry's (1)) only decides whether an UNREAD group pays for (i).
- **Addendum 2 (2026-12-12, owner CONFIRM `dfa-reports-captures`).** Asked as a confirmation from the accepted [ENG-TDFA] architecture note (docs/design/dfa_engine/tdfa_arch.md rev 3, open question 1): a pattern whose only reason for the VM is its capture groups gets a DFA artifact that reports the captures; `RX_ENGINE` stays "dfa" (no new engine value), `RX_NCAPS` > 1, and `--engine=dfa` compiles it where tags are admitted and still refuses it cleanly where they are not. The owner's answer, verbatim: "dfa-reports-captures: confirm". Consequences: D1's "VM for captures" and D42 item 2 ("dfa" implies no live captures) are crossed for admitted patterns (D75 already moved D42.2 for dead groups); D44 item 6's refusal moves for admitted patterns, its never-silently-downgrade half stays; the spec rewrite list is the note's site 20 (match_api §3.3 and §5, lib/pcrec.h's NCAPS comment, D163 addenda 2-3), landing with the feature (D80).
- **Addendum 3 (2026-12-12, owner `tag-default`).** Asked: when a capture-bearing pattern qualifies for the tagged DFA, does it get it by default (gated by a class-pure timing check against today's capturing VM hybrid, D119 add.) or only on opt-in? The owner's answer, verbatim: "tag-default: start with default on. We can see if there are classes of patterns that we can adjust latter" ("latter" read as "later"). Recorded as: the tagged DFA is the DEFAULT for admitted patterns; pattern classes found slower are adjusted afterwards by narrowing the admission row's condition (D186's mechanism). Main's reading, not his words: whether a measured loss BLOCKS the landing or is adjusted after it is the companion question `tag-loss-bar`, asked next.
- **Addendum 4 (2026-12-12, owner `tag-loss-bar`).** Asked: which speed bar the tagged DFA's class-pure timing check (against today's capturing VM hybrid) applies before landing: (a) D186's "no regime loses beyond noise; a losing regime narrows the row's condition", with D206 addendum 4's frozen same-program noise floor (p95, about 1.04) and the verdict rule frozen before the data, a loss that cannot be narrowed coming to the owner as an explicit EXCEPTION; or (b) the 2026-11-17 speed gate's "a few percentage on rare forms was ok". The owner's answer, verbatim: "A". So the check GATES the landing under D186 + D206 add. 4; with addendum 3, classes found later are narrowed the same way. Main's theory given with the question (hand-reasoned, not measured): under the note's stage-1 route (untagged scan, tagged finish over the matched span) the likeliest losing class is long matched spans inside a capturing loop (a register write per iteration breaks a pure stay; register row 52), so the design's fail-fast census (D191 add. 1) carries a pre-registered probe on that class (manager's call).
- **Addendum 5 (2026-12-12, owner `tag-cap-dial`, and an observation).** Asked: does the tagged DFA's size cap get a PUBLIC raise-only dial (as D206 (3) and its addendum 1 gave the lookaround cells budget), no dial, or decide after the bench; the manager's lean was the middle path: yes in principle, raise-only, the design choosing the cap's unit, no dial if the cap is structural rather than a size a caller can usefully raise; the field ships in [IFACE-PUSH]. The owner's answer, verbatim: "tag-cap-dial: agree (a) with lean." The question had no option lettered (a); main read it as agreement with the lean (recorded as such, to be confirmed at the design round). In the same message, an OBSERVATION (not a ruling; his words: "Can be established later"): "would it ever be ok to use the capture dfa as the only matcher stage. Like the capture is at the end or some other set?" Main's reply (hand-reasoned): yes for classes where tags cost the scan nothing or the scan is the finish: anchored patterns; patterns whose every tag is a fixed offset from the match start or end (`foo(bar)`: group 1 = end-3..end); tags written only outside loops. RUN at main 25a77da65: `foo(bar)`, `^(a|b)c`, `x+(yz)` each compile to `RX_ENGINE "vm"` with the hybrid prefilter. Carried to the design step as a single-stage admission question, not scheduled.
- **Addendum 6 (2026-12-12, owner DIRECTION after the tdfaeval evaluation).** The evaluation (docs/design/dfa_engine/tdfa_eval.md, merge 460206df2) split the 739 measured captures-only patterns into 409 whose every group is a fixed offset of the match span (no extra pass of any kind), 217 needing an operation-free finish pass, and 113 needing the tagged finish (the shared-sentinel form, answer-exact in its prototype). The owner's words, verbatim: "My concern is the overlap of ideas. Perhaps the best first course is the capture optimization that doesn't require an extra pass of any kind. That puts the rest on even footing. From there we can see what is worth it timed against that". Recorded as: stage 1 is ONLY the no-extra-pass capture optimization (the engine-neutral fixed-offset fact and its consumers); the finish pass (operation-free and tagged) is designed and timed LATER against the post-stage-1 tree as its baseline; the `finish-loop-shape` question is deferred with them.
- **Addendum 7 (2026-12-24, owner BUILD GO, `captures-build-go`).** Verbatim: "start on the first step as designed. i assumed we didn't want it on the first pass as it has more starts and therefore more possible capture points and therefore more bookkeeping." Recorded as the go for docs/design/dfa_engine/fixcap_design.md's U4a to U4d (fixed-place captures filled from the match span). MAIN'S READING, told to him: "as designed" includes the six patterns of `class-string-search` (they land with the rest only if the timing run confirms them, with the flag that restores today's code; the search choice is mended later for both kinds); the merge of U4d stays gated by the design's section 6. His second sentence agrees with tdfa_eval.md §1 (no tags in the unanchored forward scan). Not ruled: recording groups in the REVERSE walk where only one split is possible, his idea of the same evening, to be counted over the 374 patterns whose groups are not all at a fixed place.
- **Addendum 8 (2026-12-25, owner RULING, `tag-edges-next`): MEASURE FIRST.** Asked: may main count and sort the at most 374 captures-only patterns with a group at no fixed place, and time them on the box in the night of 12-25 to 12-26 after 01:00, before any design of tag edges and tag registers. Verbatim: "tag-edges-next: yes measure". A go to MEASURE only: no design go and no build go. Told to him: the 374 is a reach, not a speed; no bench cell on record has a VM capture share of 10% or more; the block alone moves nothing. The pass mark is written before any figure is seen (main's promise in the question). If the gain is small he decides whether the predicate language alone is reason enough.
- **Addendum 9 (2026-12-25, owner RULING, `class-loss-wider`): BUILD STEP 4 SWITCHED OFF, AND FIND WHY THE SLOWER LOOP IS PICKED.** Asked: "May I build step 4 switched off, and look into the search choice with a timing run tonight after 01:00?" Verbatim: "class-loss-wider: yes." with the general rule that is D233. What led to it: he asked whether step 4 is not simply today's search without the VM. It is not: the hybrid's DFA walk (a skip loop over bytes that cannot start a match) goes too, and the pattern gets the search its `--no-captures` form has today; `([^a-z ])` x1.66 and `\b(\d{4})\b` x1.42 in instructions on 4 KB of prose without a match, captures against `--no-captures` on main. So the loss is a selection fault that exists today, not a price of captures. Order: U4d-ii and U4d-iii (dark); the search choice studied and mended for every pattern, with or without groups; only then the question of switching on (U4d-iv). U4d-i still waits for `late-match-floor`. The mend itself has no build go yet.
- **Addendum 10 (2026-12-25, owner BUILD GO, `late-match-floor`): THE BACKWARD PASS STOPS WHERE THE FORWARD SEARCH JUMPED TO.** Asked, with the read-only list of D234: "May I start the read-only list of these ties, and also build the backward-search fix with the critic's corrections?" Verbatim: "Yes do both". The go for unit U-F of docs/design/caret_scan_design.md (lane/caretdesign2 e2c59108b) with r368 part A's A1 (the character walk keeps the caller's start) and A2 (the condition is the position itself, not which body runs); it is also U4d-i of docs/design/dfa_engine/fixcap_design.md, which becomes a pointer. Told to him: 13 of 236 patterns cost more than 5% on their worst text, worst 16% (up to 20% in another spelling), by how gcc assigns registers; code review and a full test suite before landing. The rest of the `^` design has NO build go.

## D209 — Directory guides name files, nothing more; no code-move tool (Frank 2026-12-11)

- **Context.** Ten directory guides (CLAUDE.md) sat within ~150 bytes of their 12 KB cap. The owner started a directory refactor (2026-12-11, "include kit"); five guides were de-bulked the same day; a code-tree mode for scripts/design_move failed two design reviews (r221, r223), each finding new ways a moved file drops silently out of a check.
- **The owner's words (verbatim, 2026-12-11).** Question `move-tool-scope`, answer: "move-tool-scope: (b). Set up rules for new files to organize into subdirectories although idk how useful that will be for pcrec work. I know we have predicate work coming so that should have a short hierarchy. Perhaps the split of the directory file into a notes or whatever you're calling it will suffice. Idk what you're putting into directory files but it should be just enough that you know what the files are about without reading them. Everything else should be in the secondary file or the source file itself (header?)". On the manager's plan (guide shape, `guide-rules`: a directory-wide rule moves to NOTES.md with one pointer line in the guide; conversion lane; exact count pins; the kit applies the same shape): "Agree with plan."
- **Decision.** (1) No code-move tool: a directory still over its cap after (2) is split by hand in small lane commits, each verified by make test, the identity sweep and exact count pins; the design docs/dev/design_dirs/design_move_code.md stays as reference, unbuilt. (2) A directory guide holds: the directory's purpose (one or two lines), ONE LINE PER FILE saying what it is, and a pointer to its NOTES.md; when edits there are bound by directory-wide rules, one line "editing here: read NOTES.md first". History, rationale and lessons go to NOTES.md; a rule about ONE file goes into that file's header comment; a rule about the whole directory goes to NOTES.md. (3) New files: a new feature area of several files gets its own subdirectory from its first file (the predicate work starts in a short hierarchy); a single new file joins its directory. D205's docs rule is unchanged. (4) Every check that walks a directory pins an EXACT population count, not a floor, so a lost file reds.
- **Consequences.** The CLAUDE.md convention (root CLAUDE.md Conventions; docs/dev/guide) and scripts/check_claudemd_size.sh grow the shape rule; guides are converted directory by directory (near-cap first, the rest when next touched), text moved verbatim; the kit converts memfn/. [DESIGN-DIRS] status cites this entry.

## D210 — SIMD stays off by default: scalar speed is the measure, SIMD is the last lever (Frank, 2026-12-14)

- **Context.** The lossread review (2026-12-13) found the largest loss class to competitors (a literal or literal-set search restarting on a frequent landmark byte; 11 cells, up to x25) is fixed best by a SIMD multi-position byte filter, while `-fmemfn-simd` is off by default (cli.md §1.16¶5), so a SIMD-only gain never reaches the default artifact the bench measures. Question `simd-default` asked whether a default-on SIMD layer should be on the table.
- **The owner's words (verbatim, 2026-12-14).** "Simd default is a philosophical question. My concern with simd as default is that it hides the scalar performance and becomes a crutch over bad algorithms. Right now we're faster than most competitors on most patterns using scalar. We've sped things up algorithmically because we've examined where we are behind. But we never would have done a bunch of those if they were hidden by simd optimizations. I view simd as the \"I'm not left handed\" optimization level we pull out at the end when our competition is ourselves."
- **Decision.** SIMD stays OFF in the default artifact. The default (scalar) artifact is what the bench compares against competitors and what loss analysis reads; a loss is answered first by a better ALGORITHM in scalar form. SIMD forms remain opt-in (`-fmemfn-simd`) and are the end-stage lever, used when the competition is pcrec's own scalar best, not to close a gap to a competitor.
- **Consequences.** [SIMD-DEFAULT] closes as decided (no default-on layer). Kit request R-53 (multi-position byte-set find) is built scalar FIRST and measured against the losses in scalar; its SIMD form is secondary and does not count toward closing a competitor loss. Loss reports and lane briefs frame a SIMD-only fix as "not a default answer". A SIMD row's gain is reported against pcrec's own scalar artifact.

## D211 — The class-run STAY seam: main's rulings on DIS-1..DIS-6 (manager, 2026-12-15)

- **Context.** The kit's spans_arch.md rev 3 (kit branch lane/memfn-spans, d4bf8bb0a; reviews r238, r239 there) and main's docs/design/dfa_engine/flipcand_design.md rev 0 disagree on six seam items, DIS-1..DIS-6, listed OPEN for main. All six are answer-free seam choices (the manager's call); DIS-1 carries the owner CONFIRM `exit-set-form`. Lenses: D146/D157 (facts down, methods are the kit's), D187 (one general set form), D77 (a fact rides with its first reader), handoff architecture (manifesto principle 9), one mechanism per question.
- **DIS-1 (form of the STAY fact): reading B.** pcrec states the STAY set ONCE (today's `pcrec_memfn_term_set`); EXIT, its count and any short list are the kit's derivations (its complement in one kit place, kit_pos.c). R-54's and R-53's "table AND/OR short list" wording is amended by main. Owner CONFIRM `exit-set-form` asked with this ruling.
- **DIS-2 (the reply on the STAY seam): reading C.** A PER-STATE skip-or-step verdict through the existing PURE `mf_ask`; no new call. The kit owns the per-state method choice (the 192-of-256 rule leaves pcrec, landing kit-side measured, derived or labelled, D149). Facts down: ELIGIBLE-ONLY (pcrec applies its soundness declines, accept-varies, scan-edge carrier, prefilter-owned `s0`, before stating; the trace names each declined state with its reason, K35); NO order key (pcrec orders, so the kit's verdict never depends on order). Why not B: per-state defines break `mf_art_end` on every decline for no gain; why not D: a new call and a list reply ahead of a measured need (D77): D is the shape if the cap is ever shown to bind (DIS-3 trigger).
- **DIS-3 (the 4-state cap): pcrec's, as its own dispatch cost.** Each chosen state is a compare arm in pcrec's emitted loop (`emit_scan_loop`, `dir_fwd_skip`): the cap prices pcrec's frame, not the search method. `pick_skip_states` survives as eligibility + order + cap (today's greedy by stay count, lowest index on a tie, kept byte-identical) over the states the kit answered "skip"; its 192 threshold leaves. The 4 becomes ONE named constant, labelled UNMEASURED, with a cited allowlist entry (not a caller-listed `limits.def` row, whose reason [OPT-EDGE] SP-1 may delete). TRIGGER to revisit (reading D, or a measured cost): a census showing a machine with more than 4 kit-accepted states.
- **DIS-4 (the frame).** The round-trip COLUMN is AGREED (facts yes, frame no) and closed. The frame change is reading (c): it waits on A-PLAN's own step (the plan call); this unit states facts only. The STAY site is listed among A-PLAN's one-call-door callers whose principle-9 check still fails (no new deviation: the frame is pre-existing).
- **DIS-5 (walker kind and bound).** (i) WHICH UNIT: reading B, booked per builder at its first reader (FU-1), D77. The walker kind IS the scoping fact RM-1 needs (it has a reader at RM-1), so it rides RM-1; the bound rides with its first reader. (ii) WHICH CARRIER: reading B, their own fields on the ADVANCE site, stated by every ADVANCE builder (STAY, EDGE, VMSPAN/VMSTRIDE): one carrier for one fact across builders (a kit SEAM event, `MF_SITE_ABI`, at RM-1).
- **DIS-6 (a per-site `reads_table` reply): reading A for now.** pcrec emits `stay<K>` for every chosen state; every form admitted today reads it. TRIGGER: the first kit form that does not read `stay<K>` (an EXIT-byte search, [OPT-NEG]) brings the reply, as reading C (the verdict carries it) unless that form's design shows a reason for B.
- **Register row 52.** Read literally: its "else" clause fires at RM-1, so main's RM-5 (the one pure-stay primitive) lands FIRST, then RM-1.
- **Consequences.** flipcand_design.md is revised to these rulings (its (A) row's "none new" framing corrected per the kit's note; DIS-5 split into unit and carrier). Kit requests KR-1 (context span on the PRE entry) and KR-2 (R-54 amendment: set-only STAY, per-state verdict via `mf_ask`, walker kind on the ADVANCE site at RM-1) are filed after this entry. The kit's R-53/R-54 design reads these as REQ-RULED.
- **D211 addendum 1 (Frank 2026-12-15, ruling `exit-set-form`).** Verbatim: "exit-set-form: confirm. Sending only the exit bytes presumes an implementation". DIS-1 reading B CONFIRMED by the owner: pcrec sends the STAY set once (the general set form, D187); the exit-byte list, its count and any short form are the kit's derivations. His reason: a fact shaped for one method presumes the implementation (D157, facts not methods). KR-2 is filed in that form.

## D212 — [FLIP-LOSSES]: the owner's 2026-12-15 rulings as addenda to D186 and D161 add. 16 (Frank, 2026-12-15)

- **Context.** Three owner rulings of 2026-12-15 shape [FLIP-LOSSES] but lived only as plan-row lines; review r242 (RULING-13) asked for a decision record before the build go.
- **The owner's words (verbatim).** "flip-recovery-bar: confirm but discuss the narrowing when or if it occurs first". "flip-verify-home: agree with lean" (the lean: build (b) now as a [FLIP-LOSSES] filter unit; the proof half parked under [MATCH-KNOWN]). "flip-flag-budget: agree with lean. In particular we should do the flag cleanup next session" (the lean: no public bit at design time; [FLAG-DEMOTE] first if ever).
- **Decision (D186 addendum).** D186's per-regime bar governs [FLIP-LOSSES] (b) and (E). Before any narrowing of a mechanism's condition for a losing regime, the case is DISCUSSED with the owner; a narrowing is never applied first and reported after.
- **Decision (D161 add. 16 addendum).** (b) is built now as a FILTER unit (reject only: no proof, no search-is-over, no verify request); D161 add. 16's proof home is kept for [MATCH-KNOWN], parked. A union (hull) position (b) states crosses marked NOT exact (D168), so a later proof reader cannot misread it.
- **Decision (bits).** No public flag bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first.
- **D212 addendum 1 (Frank 2026-12-15, ruling `flip-build-go`).** Asked after the owner's question whether predicate patterns are likelier to be helped (the census reads today's corpus; predicate lowering will change the patterns). Verbatim: "flip-build-go: let's do this: 1. proceed with the census and perhaps you'll find enough to justify and move forward. 2. if you do not, let's revisit the predicate source idea and see if that changes anything. 3. lets proceed to intersection and perhaps conditions before we continue more optimizations so that we can build some representative patterns". RULING: (1) the fail-fast census (C-b1, C-E1, C-E2) runs now on today's population; a mechanism it justifies proceeds to its build units. (2) A census STOP is not final: it is revisited with the predicate source (the manager's proposal: the predicate manager's predicate-needs review of the design, and the predicate drafts' worked-example patterns as a third census population) before it is recorded. (3) PRIORITY: [CHECKERS] toward intersection (U7, the consuming kind written `&`), and perhaps the conditions, come before further optimization work, so representative predicate-shaped patterns exist to measure against. MANAGER'S READING, asked of the owner: the flip build units a census justifies still proceed (item 1's "move forward"); item 3 holds optimization work BEYOND them ([CLASS-RUN-SKIP]'s own units past RM-5, new opt rounds). CONFIRMED by the owner the same evening, verbatim: "Your interpretation is correct. We should hold off on certain new optimizations (most) until we understand how predicate impacts it". So MOST new optimization work is held until predicate-shaped patterns show its effect; the manager names any exception to the owner. Scope ruled the same evening (answering `kit-design-under-hold`), verbatim: "The kit work is not held by optimization hold as its stuff is not structural in that way". The kit's work (memfn: search/scan/skip forms, their designs and builds, e.g. R-53, R-54) is OUTSIDE the hold; the hold binds pcrec's pattern-structural optimizations.
- **D212 addendum 2 (Frank 2026-12-18, ruling `image-form-wait`).** Asked when census C-E2 (lane flipcen) found 5 of 12 walk-stuck machines still stuck under the per-state seed skip (4 nullable patterns, where no skip form exists; 1 bench `layered-k4`). Verbatim: "image form wait: i frame this as \"build a complicated one off for a small set of patterns or wait until the general form comes to build the general tool\". wait". RULING: the IMAGE FORM (flipcand_design.md arch general form 1(ii)) is NOT designed or built as a one-off; it waits for the general regex/graph manipulation layer of the predicate work ([COND-FAMILY]; the 2026-11-20 lean, now ruled). E's per-state units proceed unchanged. Revisit when that layer exists, or when predicate-shaped patterns show stuck machines.
- **D212 addendum 3 (Frank 2026-12-19, ruling `flip-deny-public`).** Asked when the kit's R-55 design (docs/design/memfn/landctx_design.md rev 3.1, Q-4; reviews r251-r254) needed an off switch for the landmark-context check, offered as (A) a caller-facing kit options row `--memfn=no-pres-ctx` (no bit of the flags word; D147 add. 9's kit namespace) or (B) a test-only lever, which needs the kit's [ARV-10-ONE-DENY] lever channel first. The owner's words, verbatim: "flip-deny-public: A". **Read as:** `flip-flag-budget`'s "no public flag bit at design time ... every other lever is test-only (D195)" governs bits of the public flags word; a kit `--memfn=` options row is outside it and follows D195's caller-effect rule (a mechanism that can be slower gets a public deny). Consequences: the deny lands at LC-1b as an `MF_OPT_DENY` row with its spec hunks (cli.md, the kit's options spelling); landctx Q-2 is answered for (A) ([ARV-10-ONE-DENY]'s trigger fires at LC-1a, considered, NOT bundled, trigger kept) and Q-3 for (A) (LC-1b classifies its own row as caller-facing; the other 15 rows stay with [KIT-DENY-CLASS]).
- **D212 addendum 4 (Frank 2026-12-20, ruling `spans-hold-exception`).** Asked after the kit's spans design (docs/design/memfn/spans_design.md rev 2, reviews r259/r260/r262) found that its steps U3 (the VM span skip) and U5 (the DFA stay skip, e.g. the `c+` of `(?<!x{300})c+`) cannot land without small pcrec hunks (the ADVANCE builders state their bound; U5 also makes the `stay<K>` table loop conditional), which addendum 1's hold covers (r260 F52; the design's Q-6). The manager leaned yes for U3 and asking again for U5. The owner's words, verbatim: "spans-hold-exception: approved through u5." **Read as** (the manager's reading, said to the owner): the hold is lifted for the pcrec hunks of every spans step up to and including U5; it is an exception to the hold, NOT a build go: each step still builds only on a design that passed its re-check and on its own go, with its own deny/OFF arm and code round. Steps past U5 (U6c's pcrec bound statement, U7) and the held pcrec rows Q-2/Q-4 are NOT covered.
- **D212 addendum 5 (Frank 2026-12-21, ruling `filter-loss`).** The `flip-recovery-bar` discussion for [FLIP-LOSSES] unit 4 (the lookbehind filter): its timing found one LOSE pattern, `(?<=é)x` under `-e utf8` (instructions x25 on synthetic subjects half made of `x` with no `é`, x1.30 sparse, x0.057 the other way round; on the bench's utf8 subjects x0.21 to x1.11; docs/dev/lanes/u4verdict_report.md, dev_journal.md 2026-12-21). The owner first asked, verbatim: "i thought we were moving towards a scheme where we would send "abx" to the kit and it would look for the least common byte. for (?<=é)x wouldn't it look for "éx" which may mean looking for some byte of é?" The manager answered that this is [LOOK-LOCATE], not started, that it also needs the UTF-8 byte table ([UTF8-RATE]) since `-e utf8` has no byte rates, and leaned: land unit 4 with the loss recorded as temporary, if the reach-dense cells timed on 2026-12-22 show nothing new. The owner's words, verbatim: "yes, go with your last leaning which is accept oss for unit for then do the followup kit choice and freq table". RULING: unit 4 lands with this loss ACCEPTED as temporary, on that condition; no narrowing is built; the follow-up is [LOOK-LOCATE] (the kit chooses from the whole span, lookbehind bytes included) together with the [UTF8-RATE] table, with `(?<=é)x` as its test case. **Read as** (the manager's reading): the follow-up is an exception to addendum 1's optimization hold; its order is after unit 4; it goes through the architecture and design steps, and its build go is asked on the reviewed design.
- **D212 addendum 6 (Frank 2026-12-21, ruling `loss-stays`).** Addendum 5 accepted unit 4's loss on `(?<=é)x` under `-e utf8` as TEMPORARY, on the manager's statement that [LOOK-LOCATE] plus the [UTF8-RATE] table would remove it. That statement was false (architecture note look_locate_arch.md, re-run by the manager): in the 30% table `x` is rarer than either byte of `é`, so the rarest byte of the whole span is still `x`. Asked again, with the correction: "Shall I land unit 4 with the `(?<=é)x` loss accepted as permanent, if tonight's timing cells show nothing new?" The owner's words, verbatim: "land unit 4. the test case is pretty specific and esoteric. someone wanting to search something as degenerate as a subject full of x's has to provide some assistence like an analysis". RULING: unit 4 lands and the loss is ACCEPTED as permanent; the cure for such a subject is the user's own `--analysis`. **Read as** (the manager's reading): the question's condition stands (the reach-dense cells timed 2026-12-22 show no new loss); the follow-up of addendum 5 still goes ahead for its other gains, its build go asked on the reviewed design; and the stated reason is general: a loss that needs a degenerate subject, and that `--analysis` cures, is acceptable to him, which is brought to a later flip-recovery-bar discussion as precedent and does not replace that discussion.

## D213 — `span-size-limit`: `&` gets a higher cell limit for now; the lasting number comes from a study of where a table DFA slows down (Frank, 2026-12-21)

**Context.** Review r266 F11: the lookaround cells budget (16,384, D206) applied to `A & B` / `A & ~B` refuses ordinary programs (the E-JSONL example at 4 rows 26,724 cells; a four-rule password check 46,370), and `&` has no other engine to fall back to. The owner set `\p{L}+` aside as evidence the same day ([DFA-TABLE-DIAL]).

**Ruling, verbatim.** "span size limit: i'd like to make a data driven decision here. can we study at which point a dfa starts to stutter due to cache problems or other problems? also, i'd like to look at the various options we talked about for optimizing away some of these issues. this might be a spike or similar study. in the meantime, i'm going to assume the use of this features simply comes with a higher cell cost. i think we should increase the cell sizes in terms of evaluating this one for dfa. this may be the mid position if we do not currently support dfa over 16k cells in which case the very short term position is to limit to 16k"

**Reading (the manager's).** The condition is settled by the tree: a table DFA over 16,384 cells IS supported today (limits.def: 2,000,000 entries, 32,000 states; `\p{L}+` under `-e utf8` builds one), so the 16k position does not apply and the middle one does. He named no number; until the study reports, `&` uses the limits every pattern has (those two, plus the emitted-size cap), which is the manager's choice and provisional. The lookaround budget of D206 is unchanged: it has a fallback.

**Consequences.** The U7 design's Size section is written to this (rev 1). [DFA-WIDE-STATES] opens as the study: where a table DFA slows down and why, then the size-reducing options already discussed. Its result returns to the owner for the lasting limit.

## D214 — `first-writer`: intersection syntax is an optional package of `&`, `~` and their family (Frank, 2026-12-21)

**Context.** The question asked: a test-only way to write `A & B` first with the pattern syntax last, the syntax early, or an experimental option in between ([CHECKERS] U7, span_row.md "The first writer").

**The owner's words, verbatim.**

> A & ~B: my read is "A intersect (complement B)" which might effectively be the same thing.
>
> first-writer: 1. the syntax comes as an optional package of & ~ and whatever else is part of
> It. 2. I'm almost certain that those are the operators. 3. the predicate language has conditions which I'd like to add to pcrec standard but that syntax is unknown. 4. whether this intersection syntax is decided early, test only, or tentative is less important to me. I think that's where we'll end up

**What each part is.**
1. RULING: the syntax is an OPTIONAL package holding `&`, `~` and the rest of the family. This answers D196 addendum 1's "needs an opt-in or syntax PCRE leaves free": an opt-in.
2. STRONG LEAN ("almost certain"): the operators are `&` and `~`. `~` is the general complement, so and-not is `A & ~B`, not a separate `&!`. Final when the package is made public.
3. DIRECTION: he wants the predicate language's conditions in standard pcrec too; no syntax, no schedule. Passed to the predicate manager (M-24); [CONDITIONALS] and [COND-FAMILY] are its rows.
4. The order and the label (early, test only, tentative) are left to the manager.
- His reading of `A & ~B` as A intersected with the complement of B is the design's meaning (D196 item 1 adds which match is reported: the left side's first choice that passes).

**The manager's choice under 4.** ONE writer, not two: the optional package itself is the first writer, built with U7's second unit, off by default and marked provisional until U7's last unit documents it. No separate test-only notation is built. Two conditions for the design to meet: with the package off, `&` and `~` stay literal and every artifact is byte-identical; and `--features all` must NOT turn it on, since `a&b` and `a~b` are literals in existing patterns.

### D214 addendum 1 — `amp-tilde-final`: `&` and `~` are the final spelling (Frank, 2026-12-23, session 163)

- **His words.** > amp-tilde-final: yes
- **The question he answered.** Are `&` and `~` the final spelling, so that the public pages of module `bool-ops` land without the word "provisional"? He was told that with the module on, a literal `&` or `~` is escaped, and that a later change would break users' patterns.
- **RULING.** Yes. It closes what item 2 of D214 left as "almost certain".
- **Not in it.** Wider uses of `~` alone (D218), and the syntax of the predicate language's conditions, stay open. The module stays off by default and outside `all`.

## D215 — Language byte-rate tables come from public-domain text stored in the repository, counted deterministically (Frank, 2026-12-21)

**Context.** One general UTF-8 rate table cannot fit every language ([UTF8-LANG-TABLES]; the bench's six-table run: `日本語` x1.71, `Москва` x1.46 under the ruled general table).

**Decision.** Frank: "go ahead and get them. i'd like the final choices to be part of the repo so the sources should be effectively public domain. the analysis should be run determinately".

1. The chosen text is committed under `third_party/`, and only text that carries CC0 or is in the public domain qualifies. A source that needs attribution or share-alike is not stored, whatever its size.
2. Counting is deterministic: the same committed text gives the same table, byte for byte, on any box, and a check holds it so.
3. The general default stays a separate question ([UTF8-RATE], `table-order`): a language table reaches only a compile that names it.

**Measured at the start (2026-12-21).** Tatoeba's CC0 export has 62 languages but no usable Chinese, Japanese, Korean, Thai, Greek or Arabic text; Common Voice's sentence text (tree 7a8ddd6eb, CC0 1.0 in `server/data/LICENSE`) has 100 KB to 6 MB for each of about 25 languages.

**D215 addendum 1 — `cc0-claim`: a contributor-asserted CC0 is enough (Frank, 2026-12-21).** Frank: "cc0-claim: yes. we are not releasing the text per se but using it as an analysis subject so the bar is lower". Read as: Common Voice's reviewed sentence files (`sentence-collector.txt`) qualify under item 1. The exclusions stand (`wiki.*`, `setimes*`, `europarl*`, bulk imports), and PROVENANCE.md states the residual risk.

**D215 addendum 2 — `table-order`: one rate for all continuation bytes (Frank, 2026-12-21).** Frank: "lets go with b". The general `-e utf8` table keeps the ruled 30% and its lead-byte and ASCII rows; the 64 continuation bytes 0x80-0xBF share one rate (table (b) of docs/design/memfn/look_locate.md rev 2, digest `6811cc0157aee659`). Ties among them are settled by the kit's TIE table (`memfn/src/kit_pick.c`), so the build adds a check that `ตลาด`, `日本語` and `Москва` still search for their last byte. This is no build go: review r277 is running, and `dense-in-new-byte` is open.

**D215 addendum 3 — `known-works`: the sentences are not stored; the sources are named by durable address (Frank, 2026-12-21).** Frank: "can we get at the sources using canonical urls with some sense of durability? then we don't need to store them as such." This replaces item 1's committed text. The repository holds the byte counts per language, the SHA-256 of each source and sample, the drop list as hashes, and the recipe. Tested the same day: Common Voice by commit (`bc5d2c4cc31f`, `server/data/`), with a second copy in the Software Heritage archive under the file's own checksum; Tatoeba's weekly CC0 file by an Internet Archive snapshot (2026-09-19). Open: whether the Spanish, Ukrainian and Persian tables ship.

**D186 addendum 4 — `dense-in-new-byte`: a default byte choice may lose on text full of the byte it picks (Frank, 2026-12-21).** Frank: "absolutely. We are only providing defaults. Users have the tools to analyze their subjects." Asked for both halves of docs/design/memfn/look_locate.md rev 2: the lookbehind change (SPAN) and the UTF-8 table (b) (TABLE). He was shown: 25 of 255 pattern-and-file pairs and 27 of 1,280 word searches slower, x12 on indented JSON, about x400 at worst, growth still linear, answers unmoved, an off switch for each. The exception covers a loss explained by the density of the newly chosen byte in the subject. It does not cover superlinear growth, a loss with another cause, or a moved answer. It is no build go.

## D216 — No ad-hoc `rm` on paths built from variables or globs (Frank, 2026-12-21, session 163)

- **Ruling.** Frank: "I'm getting flags for rm commands using variables. Please create. Policy to not use these and share the idea."
- **Why.** Each one stops him with a danger prompt, and an empty variable deletes the wrong files (r115 deleted the main tree's root CLAUDE.md).
- **The policy**, for every session, lane, critic and helper agent:
  1. No `rm` typed into a command on a path that holds a variable, a glob or a command substitution.
  2. Write to a fresh directory (`mktemp -d` under the temp root), or overwrite with `>`.
  3. If something must go: one literal absolute path, alone in its command, after listing it.
  4. Otherwise leave it and name it in the report. A leftover scratch file does no harm.
  5. A denied command is not run again in another form without the owner's yes.
- **Scope.** Commands an agent types. Committed scripts that clean up a directory they made themselves (`mktemp` and a trap) are not changed by it. Worktrees go through `scripts/wtprune` as before.
- **Shared with** the kit (memfn/docs/requests.md), the predicate language (docs/dev/pred/from_main.md M-25) and the bench (inbox I-196).

## D217 — `flag-around`: the first `&` build refuses an inline flag around an `&`; the meaning stays open (Frank, 2026-12-22, session 163)

- **His words.**
> flag-around: half our troubles are because of case insensitivity. i'm ok with the "first version" making whichever choice insofar as we are not locked into it. i think there is a larger discussion on this, and i've had quite a few with predicate and gone back and forth on what each means. ultimately, i tend to side with what follows the simplist and clearist rules while allowing in some version to do the function of either interpretation. for instance, if its clearist that the first example means that all those values are case insensitive but you could get the second being case sensitive by (?i:[ab]{2}))&~ab then everyone can get what they want. the predicate example was more about _when_ the the case sensitivity flag took effect /(?i)${A&B}/ in this case the A&B were not part of the surrounding literal until after the intersection had been resolved and then the result was placed into the literal pattern with the case insensitivity option
- **RULING (the first version).** Either choice is fine if it does not lock us in. The manager takes the refusal of design row 2 (docs/design/checkers/span_row.md): a refusal can be lifted later without changing what any accepted pattern matches. The condition on U7a (M-23 answered, or row 2 accepted as refused) is MET by this. It is not the build go.
- **LEAN (the later meaning; not a ruling).** The simplest and clearest rule, with some spelling for either interpretation. He expects a larger discussion.
- **OBSERVATION (his account of the predicate rule).** `/(?i)${A & B}/` is about WHEN the flag acts: the intersection is resolved first and its result is then placed in the literal. `A` and `B` were never part of that literal.
- **Manager's reading, not ruled:** so the two languages need not conflict. Operands written directly inside `(?i)(?:A&B)` ARE part of the surrounding text, and the flag would reach each letter as written.
- **Correction.** The question's example `(?i)(?:[ab]{2}&~ab)` does not separate the two meanings: both reject `ab` (run over all 16 two-letter words). `(?i)(?:[abAB]{2}&~ab)` does: resolve-first accepts `ab`, each-side rejects it. His spelling `(?i:[ab]{2})&~ab` is a third result: only lower-case `ab` is left out.

## D218 — `package-members`: the first `&` package has only `A & B` and `A & ~B` (Frank, 2026-12-22, session 163)

- **His words.**
> package-members: yes, start with those forms. if we can clearly define the meaning outside them then we can expand ~ usage. low value usage: perhaps turning a positive lookaround into a negative.
- **RULING.** The first version has `A&B` and `A&~B`. `~` covers its whole operand, up to the next `&`, `|` or the end of the group. A lone `~` (nothing to its left) stays refused, which also answers `bare-complement`. Left out: `&!`, or-not, exclusive or. It is not the build go.
- **RULING (later).** `~` may be used more widely once its meaning there is clearly defined.
- **What a wider `~` would have to define** (manager). A lone `~B` would be `(?s:.*)&~B`. It is useful where something bounds it (`/\*~(?s:.*\*/.*)\*/`; whole value `~(?:http:.*)|.*\.com`) and misleads in a bare search (`~foo` on `foo` finds `fo`). The refusal message should show the longer spelling.
- **IDEA, his, low value: `~(?=B)` for `(?!B)`.** It does not follow from the meaning above: "any text that is not a match of `(?=B)`" also takes every non-empty text. The meaning that gives `(?!B)` is `(?:)&~(?=B)`, the empty text only. So it would be a rule of its own for zero-width operands. Hand-worked, not run.

## D219 — `span-size-limit`, the lasting answer: `A & B` has no size limit of its own (Frank, 2026-12-22, session 163)

- **His words.** > A&B should have no specific limit.
- **The question he answered.** "Should `A & B` use only the general size limits, with no limit of its own?", asked after the study's figures (docs/design/checkers/span_limit_question.md; reviewed as r279).
- **RULING.** `A & B` and `A & ~B` meet only the limits every pattern has: 32,000 states, 2,000,000 table entries, the emitted-size cap. No cell limit is added for them. This settles D213, whose general limits were provisional.
- **What he was shown.** Worst measured cost within those limits: about 2 times slower on ordinary text, 3 times on text built to hurt. Those limits refuse 11 of the 33 example filters. The speeds come from the study's copy of pcrec's loop and leave out the reverse pass.
- **Unchanged.** The lookaround budget of D206, which has a fallback engine.
- **The manager's, not ruled.** A refusal names the limit that was hit and the option that raises it, where one does.
- **Consequence.** The census's STOP (span_row.md) held until [DFA-WIDE-STATES] reported; it has. U7 now waits only for the build go, which this is not.

## D220 — `pair-and-longer-compare`: three more kinds of search may get slower (Frank, 2026-12-22, session 163)

- **His words.** > pair-and-longer-compare: yes all three
- **The question he answered.** docs/design/memfn/look_locate.md, "`pair-and-longer-compare`", put to him in shorter words with the same figures, plus the lookbehind change's cost on a file of `key=value` lines (x1.04 on average, x37 at worst). All figures are counted work, not times.
- **RULING.** Accepted as costs of the [LOOK-LOCATE] and [UTF8-RATE] units:
  1. searching for a letter in both cases where one byte was searched before; such a pair is counted double in the choice (PAIR);
  2. finding the same byte as today and then making a different or longer comparison (SPAN, TABLE);
  3. one extra look for a needed byte before a search (KEEP). x1.023 on one JSON file against the x1.02 set beforehand is accepted with it.
- **What it carries.** The third is also KEEP's exception to D186. A caller can switch each change off or supply their own rates.
- **Not in it.** A build go, or the exception to D212 addendum 1's hold on new optimizations: question `search-choice-go`.

## D221 — `search-choice-go`: build KEEP, PAIR, SPAN and TABLE, in that order (Frank, 2026-12-22, session 163)

- **His words.** > search-choice-go: yes to all four. One could use a json freq table
- **The question he answered.** Build the four search-choice changes of docs/design/memfn/look_locate.md in order, JSON losses included, or hold the lookbehind change? Put to him with an account of KEEP and of the JSON losses.
- **RULING.** Build go for KEEP, PAIR, SPAN and TABLE, in that order, and the exception to D212 addendum 1's hold for these four. One at a time: recount on main's tip, full tests, a code round and timing before the next starts. A timing loss of a kind he has not accepted stops the work and goes back to him.
- **JSON.** The losses of SPAN on JSON are accepted as shown: of eight JSON lookbehinds six are slower, x47 at worst (`(?<="engine": ")vm`), two about twice as fast. This extends D186 addendum 4, which was given on x12.
- **OBSERVATION: a JSON frequency table.** A caller with JSON could name one, as `log` and `weblog` are named today with `--analysis`. Filed as [JSON-RATE-TABLE]; not a go for it.

### D221 addendum 1 — `tiny-loss`: KEEP lands with its one named loss (Frank, 2026-12-23, session 163)

- **His words.** > Tiny loss: yes land it
- **The question he answered.** May the first search change land although `(?m:^a)$` on the 1 MB web log goes from 3 to 5 billionths of a second a search (x1.72, the bar for a named cell x1.65)?
- **RULING.** Yes. The other three changes keep the x1.65 bar: a named cell above it goes to him before landing.

### D221 addendum 2 — `pair-losses`: PAIR lands with its two named losses (Frank, 2026-12-23, session 163)

- **His words.** > pair-losses: yes. I'm inclined to accept loses that can be fixed with subject analysis
- **The question he answered.** May PAIR land with `a[\18]b` on C source at x2.45 and `(ab|cd)e` on a made-up text of only `e~` at about x106 (counted work, bar x1.65), once r313's fixes are in and the timings show nothing new over his limit? He first asked why these two lose: the built-in table's rates do not fit those texts (`8` is 0.75% there, 0.035% in C source).
- **RULING.** Yes, on those terms. A new named cell above the bar still goes to him. SPAN and TABLE keep the bar.
- **LEAN, his, not a rule yet:** a loss that a subject analysis repairs is acceptable. The kin of D186 addendum 4 ("We are only providing defaults"). When a cell above the bar is put to him, say whether an analysis of its text repairs it, by a run.
- **Checked:** both do. With `pcrec-analyze --scan freq` of the text and `--analysis`, both patterns are searched at the position they have today (`@1`, `@0`).

### D221 addendum 3 — `pair-stop`: PAIR lands with the old test order and a price in cycles (Frank, 2026-12-24, session 163)

- **The question he answered.** "May the two-byte search land, with the old check order restored and the better cost estimate added?"
- **His words.** > Pair stop: yes
- **RULING.** Yes, on those two repairs. (1) After a hit the text is tested before the byte in front, as before PAIR. (2) The choice is priced in cycles, 0.041 x searches + hits a byte x 19.9 (one byte) or 24.8 (a pair), in place of "a pair counts double".
- **What he was told.** Over 261 timed searches: 6 % faster on average with the built-in table (131 faster, 97 slower); about 23 % with the text's own shares and the new price, which avoids 95 of the 97 and gives up 2 of the 131; with the built-in table the price barely helps. A Turkish phrase at x1.10 is chance (an early false hit); `(?:(?<=b)|(?<=x))cd` at x1.05 is repaired by the old order. The worst: a Vietnamese word at x5.8, `(?i)ab(?-i:c)` at x2.2 on English and x2.7 on C source.
- **RULING, what follows from it:** those named cells are accepted as they stand. A loss of a kind he has not accepted still stops the work and goes back to him.
- **Not proposed as work:** letting the first search resume after a false hit (it would cure the Turkish phrase). An idea for [ANCHOR-FIND-SPEED]'s follow-ups.
- **Evidence.** docs/dev/lanes/pairwhy_report.md on lane/pairfix (72f0b8601).

### D221 addendum 4 — `common-letter-losses`: PAIR may land with two more named patterns above the bar (Frank, 2026-12-24, session 164)

- **The question he answered.** May the two-byte search land with two more patterns over the x1.65 limit, whose new search letter is rare in the built-in table and common in those texts?
- **His words.** > common letter losses: yes
- **RULING.** Yes. Accepted as shown to him: `(?:x(?<=ax)|y)cd` on a log (x6.4), key-value lines (x3.7), C source (x2.7) and JSON (x1.9); `(?:(?<=xw)a|(?<=yw)b)cd` on key-value lines with the backtracking engine (x3.3). A new named cell above the bar still goes to him.
- **Checked by a run, before he was asked:** naming an analysis of the text (`pcrec-analyze --scan freq`, `--analysis`) gives x0.85 to x1.02 on all seven cells, answers equal. This is the third loss of the kind he leans to accept (addendum 2); still a lean, not a rule.
- **Not answered here:** `text-first`, the test order; the landing waits for it.

### D221 addendum 5 — `text-first`: the text is tested first in every pattern, as an interim step (Frank, 2026-12-24, session 164)

- **The question he answered.** After the search finds a candidate, may the rest of the fixed word be tested before the character in front of it in every pattern (28 byte patterns move, 27 to an order they never had; 5 % less processor time on average, up to 16 to 18 % more on a few)?
- **His words.** > text-first: is this an always check the text first? can it be based on rarity? i approve as an interrim step
- **RULING.** Yes, as an INTERIM step. The order cells' losses as shown to him are accepted (`.{3}cat` and `[ab]/user` on a web log, `[ab]foo|[cd]foo` on a log, `(?<!x)ab(?<!xb)` on key-value lines). `--memfn=no-text-first` restores today's order.
- **What it is interim to:** an order decided by rarity, filed as [TEST-ORDER-RATE]. Not a go for it.

### D221 addendum 6 — `dense-match-loss`: PAIR may land with a loss on texts packed with matches (Frank, 2026-12-24, session 164)

- **The question he answered.** "Shall I land both parts of the two-byte search on main, with pricing on by default, once tonight's timing and the last cloud test pass?"
- **His words.** > dense-match-loss: yes
- **RULING.** Yes. Accepted as shown to him: the price can move a pattern from the window search to the table scan, which costs more at each true match: `(?<=[gG])[jkq]t` on `gjt ` repeated x5.0, on `gjt abcdefgh ` repeated x1.9; `(?:(?<=q)|(?<=v))[QXZ]on[dD]` on `vXond ` repeated x6.8 (the worst found, not a bound). No corpus pattern does it.
- **What he asked first.** "whats the win?" (32 of 6,477 byte patterns change, mean x0.87) and "is there a turn off for this or at least the portion with the loss?" (yes: `--memfn=no-pair-price` alone brings the three cells back to today's cycles, run 2026-12-24; it denies the price for the whole pattern).
- **An analysis of the text** wins most of it back, not all: x1.7, x0.9 and x1.5.
- **Conditions he was told:** timing job 297 and the last cloud run (mech). A loss of a kind he has not accepted still goes to him.
- **Evidence.** docs/dev/reviews/2026-12-24-r360-pair-code.md F2.

## D222 — `intersection-go`: build `A & B` and `A & ~B` (Frank, 2026-12-22, session 163)

- **His words.** > intersection-go: go
- **The question he answered.** "Shall I start building `A & B` and `A & ~B`, all five steps in order, once the wide-alternation fix lands?" Put to him with the counts: 23 of 38 example programs work, 15 are refused; too big to build are 3 of 20 programs with three filters and 8 of 13 with more.
- **RULING.** Build go for U7a to U7e of docs/design/checkers/span_row.md, in that order, each with its code round before landing. The package is optional and off by default, and with it off today's patterns keep their C exactly (goal 2).
- **Start.** U7a after lane subsetwide's fix lands (both change the DFA builder).

## D223 — `three-tables`: of the tables with doubtful text, only Persian is built in (Frank, 2026-12-22, session 163)

- **His words.** > three-tables: include only Persian.
- **The question he answered.** "Shall I include the Persian table, and leave Spanish, German and Burmese out for now?" Asked with each table's gain over the coming general table (Persian about half the work, Burmese about 40%, Spanish 83%) and what is doubtful in its text.
- **RULING.** `persian` is built in. `spanish`, `german` and `burmese` are not, for now; their counts stay on file.
- **Reading, the manager's.** It settles the four he was asked about. The other tables that lane langtext2 found ready (`korean`, `russian`, `greek`, `tamil`, `thai`, `czech`) stand as before.
- **When.** After TABLE, the general `-e utf8` table, which every language table is judged against.

## D224 — `filter-positions`: the check before a jump keeps up to 8 positions, approximate ones included (Frank, 2026-12-22, session 163)

- **His words.** > filter-positions: agree
- **The question he answered.** "Shall I keep the check at up to 8 bytes, approximate ones included?" It is Q-8 of docs/design/memfn/landctx_design.md: does his N of D198 (a) ("if the span exceeds N positions, the hull is not needed") apply to the landmark context check?
- **RULING.** No. The check reads every stated position up to `MF_MAX_BACK` (8), exact and hull alike. D198 (a) stands for choosing what to search for; this is a filter after a hit.
- **What he was shown.** The check stops at the first position that fails; a skipped position lets through more false starts; 10 census entries reach past 8; no measurement points at a lower number.
- **Revisit when:** a timing shows the check costing more than it saves.

## D225 — `dfa-as-code`: small DFAs are not turned into jump code (Frank, 2026-12-23, session 163)

- **His words.** > No, don't pursue encoding dfa. Betting on cpu branch prediction is not a safe bet.
- **What he answered.** Main's remark, after measuring that a byte-indexed table gains nothing (dev_journal.md, 2026-12-23), that a very small DFA could make each state its own piece of code, so that the state is the place in the program. It removes the loop's wait on the table load and rests on the processor guessing each jump.
- **RULING.** Not pursued: no measurement, no plan row. The reason is general: a form whose speed rests on correct branch prediction is not a basis for a choice, since the text decides how well the jumps are guessed.
- **Not in it.** The attempt engine, which already dispatches by label, stays as it is.

## D226 — `scratchprune`: scratch of finished work is removed by a standing tool that cannot delete too much (Frank, 2026-12-23, session 163)

- **His words.** > can we formalize this move? i dislike one-offs / scratchprune changes: first estimate what the changes would do / proceed on the scratchprune but important: paranoid deletion validation. nightmare is accidently deleting too much. no variable only rm's. no rm -r.
- **The question he answered.** "Shall I build `scratchprune` that way and show you its first list before it deletes anything?", with the estimate of the day: 340 GB of 372 GB would go (48 filed reviews, 90 merged lanes).
- **RULING.** Build it. Folders under the scratch root go when their WORK IS FINISHED (review filed; lane merged or dropped), not when they are old; the 3-day age rule stays behind it. Deleting too much is the one failure that must not be possible; keeping too much is always allowed.
- **For every clean-up tool of ours.** No recursive remove command, and no remove command whose target is only a variable. Files go one at a time from a written list, directories only when empty. scripts/tmpdir.sh's age prune and `scripts/wtprune --dir` have the forbidden form today and move to the same remover.
- **First list.** Shown to him before the first deletion; later runs follow the rules without asking.
- **The manager's additions.** A day's holding area with an undo before anything is really deleted; files a committed document cites stay.
- **Home.** docs/dev/cleanup/scratchprune.md (written by the lane); plan row [TMP-PRUNE-AGE] is absorbed when it lands.

### D226 addendum 1 — `first-cleanup`: the first run is approved, both lists (Frank, 2026-12-23, session 163)

- **The question he answered.** "May I mark `/var/tmp/pcrec-pcrec` as the area the tool may clean, move everything on both lists into the holding area, and have it permanently deleted once it has been held for 24 hours?"
- **His words.** > first-cleanup: yes to both
- **RULING.** The lists of 2026-12-23 22:51 (90 folders of finished work, 144.6 GB; 307 entries unchanged for 3 days, 10.6 GB). They are made again before the run, and an entry he has not seen is shown to him before it moves. Later runs follow the rules without asking (D226).

## D227 — `wide-class-form`: `\p{L}` is matched by the character-stepped form; the byte DFA for it only at the fastest dial setting (Frank, 2026-12-23, session 163)

- **His words.** > I pre approve a slowdown for \p{L}. If it is slower, then have it only use the dfa form at the fastest speed dial setting
- **What he was answering.** The manager's account of `\p{L}` in utf8 today (a byte DFA of about 300 states a copy; `\p{L}{2,30}@` 1.7 s and 233 KB, ending as a VM with a DFA pre-check) beside the character-stepped DFA, D134's island form (14 ms and 23 KB with a UCP `\b` in front), with its known cost: 1.2 to 1.65 times slower than the byte DFA on Latin and mixed text, and 1.35 to 2.8 times slower than the VM with its pre-check on mixed and CJK text.
- **RULING.** The character-stepped form becomes the choice for `\p{L}`, and matching slower than today does not stop it. Where it is slower, the byte DFA is kept for `--tune=2` (`max-speed`) only. This lifts D134 item 1 (the form only where no byte DFA exists) for these patterns.
- **In line with** his earlier remark on `\p{L}+` (journal, session 163): a DFA only on the highest speed dial.
- **The manager's reading, not ruled:** it covers every class with a large non-ASCII part (`\p{Lu}`, `\w` under `--ucp`), not `\p{L}` alone, and no ASCII class. The design states the line between them. A pattern the form cannot take (more than 8 sets or 32 character atoms, or a construct it lacks) keeps today's form.
- **Still owed.** The timing of 2026-12-24, which says where it is slower and by how much; an architecture note and a design, each reviewed, before a build go. No loss figure was given as a ceiling: an extreme one goes back to him.
- **Falls away.** `wide-class-cure` (one compact unit for a wide class inside the byte DFA) as a default-path need; what is left of it serves `--tune=2`.
- **Plan row:** [WIDE-CLASS-STEP].

### D227 addendum 1 — `which-classes`: a rule decides, on the class as compiled, with thresholds by dial position (Frank, 2026-12-23, session 163)

- **The question he answered.** Should the `\p{L}` rule cover every class with a large non-ASCII part, including Unicode `\w`?
- **His words.** > which-classes: I'm ok with the concept but I'd like you to generate a rule that is used to determine which classes are handled that way. 2. the rule would be for the class as compiled. If several medium classes were combined into a large class it might apply. 3.  there might be thresholds where smaller classes are applied at lower than max speed settings.
- **RULING.** Yes in concept. No list of class names: a rule decides; it reads the class as compiled, after combination, negation, folding and `--ucp`. Different dial positions may have different thresholds.
- **RULING, the direction of the thresholds** (same evening; asked "Is that how you meant the thresholds, with medium classes keeping the big table at "fast" and switching to the small form at the default setting?"). > "Is that how you meant the thresholds" yes
  The threshold rises with the dial: `max-speed` steps no class; `speed` only the huge ones (like `\p{L}`, Unicode `\w`); `balanced` the large ones too (like `\p{Lu}`, `\p{P}`); the size positions the medium ones too. The numbers are not ruled.
- **The manager's proposal for the measure, not ruled:** the number of states ONE character of the class costs as UTF-8 bytes (its minimal byte automaton), never the number of characters. Counted by hand (python's Unicode tables, session 163): four accented letters 2, not-`a` 8 (1.1 M characters), Cyrillic 13, Greek 18, Han 20 (97,668 characters), digits 25, `\p{Lu}` 74, `\p{Ll}` 84, `\p{P}` 128 (855 characters), `\p{M}` 173, `\p{L}` 298, Unicode `\w` about 349. No common class measured lies between 25 and 74.
- **Owed.** The thresholds come from a timing over classes of different cost, not from that gap (memory pcrec-suspect-tuning-constants). A loss over 4 times still goes to him first.

## D228 — `repeat-scan`: `^` in a branch joins the ordinary scan; the scan memory is parked, to be pursued later (Frank, 2026-12-23, session 163)

- **The question he answered.** "Shall I start the architecture note and design for moving `^` onto the normal search, with no build until you've seen it, and park the scan memory?"
- **His concerns first.** > the first one sounds like a very specific bespoke optimization. The second sounds like very different new functionality for a very small case. What are the general forms of these? / I want to make sure it's well considered and not a hack. Right now it sounds like a hack.
- **His words.** > ^ yes start on this one. Park the memory idea for later under the opt loop item. I do want to pursue it at some point
- **RULING 1.** An architecture note, then a design, for `^` on the ordinary scan ([ENG-ABS-CARET]); no build before he has seen it. It is excepted from the optimization hold (D212 addendum 1) as far as the design.
- **RULING 2.** The scan memory is a parked row under [OPTLOOP], [SCAN-MEMORY]: wanted, not declined. K195, K201 and K202 stay open and point there.
- **What he was told, and the note must hold to.** The general form: `^` is a one-character lookbehind like `\b` and `(?<!x)`, a row of the same table, and stops being a special case. The patterns that lose by it (some `(?m)^`) keep today's route by a general rule, not a list.
- **Study.** docs/design/search_reread.md.

## D229 — `worst-text`: patterns with `^` on only some branches move to the one-pass search by default, with an off switch (Frank, 2026-12-23, session 163)

- **The question he answered.** "May patterns with `^` on only some branches use the new search by default, with a switch to turn it off and today's search kept for patterns that jump to a fixed text?"
- **His words.** > worst-text: yes do it.
- **RULING.** On by default; a public per-pattern option keeps today's search; a pattern that today skips by a fixed text keeps today's search, by a general rule (D228).
- **What he was told first.** The gains (typically 62 % less work on ordinary text, a square turned into a line) and the losses: the median pattern 1.27 times on its worst text, up to 3.0 in the corpus, 4.8 outside it; a match is read twice when long and costs a fixed amount more when short. These are instruction counts.
- **The manager's reading:** D228 ruling 1 stands: he sees the design before a build. A timing that includes a CSV text comes before the landing.
- **Asked for beside it.** He asked how a user would know to use the switch. The design answers it: the artifact names the search taken, and the tuning guide says when to try the switch.
- **Follow-up, an idea and not ruled:** choose by running the pattern on the user's sample and measuring how much of it lies inside matches. Today's analysis counts bytes only.
- **Evidence.** docs/dev/reviews/2026-12-23-r332-caretarch-rev2-arch.md. **Plan row:** [ENG-ABS-CARET].
- **D229 addendum 1 (`jump-rule`, Frank, 2026-12-24).** As worded above, the exception for a pattern that skips by a fixed text covered 20 of the 54 patterns; one of them needs it. He asked "what's the rule to decide this?", and was asked: "is it all right for all 20 patterns to move to the new search if the limit on the backward read proves correct, and otherwise to keep today's search only for the patterns that first rule picks out?" His words: > jump-rule: yes
  RULING, in this order: (1) if the backward read can be limited to the place the jump gave, no pattern is an exception; (2) else today's search is kept only where the backward read can go past the fixed text and carry on without limit, a fact read from the pattern's machine, never a list. It replaces the exception in the RULING above.
  He was told that both are reasoned on paper only. The design lane (caretdesign) tests (1) first.

## D230 — `borrow a tree`: a command makes the source copies our tests need and removes each when its test ends (Frank, 2026-12-24, session 163)

- **What he asked for.** > Also, process wise, can we have our usage remove their own tmp files as they are finished with them so not as much needs to be cleaned up?
- **The question he answered.** "Shall I build that command, which deletes its own source copies as soon as each test ends, and make it the rule for all our agents?"
- **His words.** > borrow a tree: yes
- **RULING.** (1) A command makes a copy of the source at a commit, runs the test in it, and removes the copy when the test ends. (2) It removes only a copy it made itself in that same run, through `scripts/saferemove.py`'s checked list, one file at a time; anything unexpected keeps the copy and says so (D226, D216). (3) A copy is kept only when asked for by name. (4) It is the rule for all our agents, with a check at delivery that lists copies left behind.
- **Why.** Measured the same day: of the ten largest scratch folders (61 GB) 56 GB, 91 %, was 169 built copies of the source tree.
- **To be measured, not ruled:** smaller copies that share unchanged build files.
- **Beside it.** `scripts/scratchprune` (D226) stays as the net under it, unchanged.

## D231 — `early-test-price`: the early test for a needed byte lands at its price (Frank, 2026-12-24, session 163)

- **The question he answered.** "May the early check land at this price, including the doubling on that one rare shape?"
- **His words.** > early-test-price: yes.
- **RULING.** Yes, the code as it stands (review r348). K249's repair: the landmark walk tests whether a byte the match needs is still ahead, once the walk has spent about as much as the test costs.
- **What he was told** (counted instructions against today): text with false starts and no needed byte, typically 10 to 50 times fewer, one case about 200; text full of matches 1.04, at worst 1.09; under 100 bytes at worst 1.57, about 60 instructions; one rare shape at worst 2.0 (2 of 402 generated patterns, none in the corpus), linear and on a cheap search. No answer moved in 28 million compared calls.
- **Beside it, his OBSERVATION and not a ruling,** on `(?<=x)q[^;]*;`: > If xq were found, then search for ;  but that's the match, not just a predicate that's its possible
  He is right, by a run (instructions a search, 16 KiB of `q`): once `xq` is found the first `;` ahead ends the match, and if there is none the whole search is over, since no later start can have one. Today the attempt steps to it byte by byte: 114,847 for a match, 7 a byte, where a jump to one byte costs about 0.1 a byte. The separate test is still needed where no attempt gets that far: with no `x` in the text 1,016,469 today, 20,142 with the test. Two parts for [CLASS-RUN-SKIP]: the jump over `[^;]*`, and "an attempt that ran to the end without the needed byte ends the search". No build go was asked or given (D212 addendum 1).

## D232 — `unicode-word-price`: the character walk keeps the whole-word test and starts at the word it found (Frank, 2026-12-24, session 163)

- **The question he answered.** "Shall I add that to the needed-byte change before it lands, accepting about 2.3 times today's cost on the text full of `o`s?" ("That": make the search start at the found word, for `(*UCP)\bfoo\b` and its kin.)
- **What led to it.** He asked how this differs from the search for rare bytes, why words are not searched for everywhere, and whether it is kit work. The answer: `\bfoo\b` without `(*UCP)` does search for the word and then checks its edges; the character walk was given the test only, and the place found was thrown away.
- **His words.** > unicode-word-price: yes proceed. I this is part of existing stuff. This looks just like kits find candidate window with proven spans.
- **RULING.** Yes to both. The start moves by the hand-off the other searches have, where the word lies at a known distance from the start of the match; no new mechanism.
- **What he was told** (scratch copy, one pattern, instructions, 64 KB; today / as built / from the found word): prose without the word 1,085,180 / 107,365 / 107,364; the word at the end 1,085,440 / 1,127,633 / 107,633; every 500 bytes 1,119,275 / 1,172,464 / 148,366; `foo ` repeated 3,981,354 / 5,424,353 / 5,145,825; `o` repeated, then ` foo` 1,048,862 / 3,410,629 / 2,427,565.
- **OBSERVATION, his.** > Also, \b is two different checks in my mind for the different directions it can take. Because we know the foo is to the right of the first one, we know what the first one searches for. Admittedly tricky with utf.
  So next to a known word character `\b` is `(?<!\w)` before it and `(?!\w)` after it: one character each, read at the found word, and no walk. The search named `cover` does this where the edges are bytes; a UTF-8 character before the word is 1 to 4 bytes, which its fixed window does not take. Filed as [WORD-EDGE-AT-HIT]; the lane measures it.

### D232 addendum 1 — `unicode-word-worst`: it lands with the higher worst case (Frank, 2026-12-24, session 163)

- **The question he answered.** "May this land with a worst case of about 3.7 times today's cost on texts of one repeated letter, instead of the 2.3 I told you?"
- **His words.** > land it
- **RULING.** Yes. The worst is 3.72 where the word is at no fixed distance from the start of the match (`(*UCP)(?m)\bx*fo{2,3}(?:é|x)?\b`), 2.93 where it is, both on one repeated letter, and linear. A loss of another kind still goes back to him.
- **What he was told** (171 patterns, texts of 1 KB and up, instructions against main): ordinary prose, 1,002 readings, 896 at least 10 % cheaper, 8 dearer, worst 1.20; the word back to back, 334 readings, worst 1.59; one repeated letter, 948 readings, 300 cheaper, 456 dearer. Not taken: the test only where the distance is fixed.

### D232 addendum 2 — `unicode-word-higher`: it lands with the worst cases review r357 found (Frank, 2026-12-24, session 164)

- **The question he answered.** May the faster Unicode word search land, although its worst cases are worse than those of addendum 1?
- **His words.** > unicode-word-higher: yes
- **RULING.** Yes. Worst found, instructions against main, all linear: one letter repeated 4.31 (was 3.72; 3.53 at a fixed distance, was 2.93); the word back to back 2.53 (was 1.59); other text dense in the word's letters 1.58 (was 1.20). A loss of another kind still goes back to him.
- **What he was told besides:** the figures are the worst FOUND, not a proved bound; ordinary prose runs at about 2 to 16 % of main's work (medians).

## D233 — a loss is explained from the artifact before it is reported (Frank, 2026-12-25, session 164)

- **Context.** Main asked him to accept a loss of captures step 4 on patterns made of classes (`class-loss-wider`). His question about its cause sent main to the two artifacts: the captures were free, and the slower part was a search loop that the same patterns already have today under `--no-captures`.
- **His words.** > When timings show a loss for some method, study the artifact to learn exactly why the loss occurs.
- **RULING.** Every loss in a timing or a count is delivered with its cause: the emitted loop or instructions that cost more, the selection row that chose them, a check that changes ONE thing and moves the figure, and whether the same loss exists today on another route. A loss without a cause is unfinished work and is not put to him as a price to accept.
- **Where it binds.** docs/dev/lanes/BOILERPLATE.md (every measuring lane), every owner page that names a loss, the critics who read one.

## D234 — [CHOICE-TIES] each choice is examined on its own, not tied to a path: first a read-only list (Frank, 2026-12-25, session 164)

- **Context.** `class-loss-wider`: removing the VM from a pattern changes how its match is FOUND, because the LOCATE row `cover` asks who finishes and is taken wherever it is eligible, with no price (D208 addendum 9).
- **His words, an OBSERVATION.** > Also, my concern with your description suggests deeper paths in the logic: A follows B follows C. So changing C means losing A. Many of these components should be individually examined and not tied to some path.
- **What he then approved.** Asked: "May I start the read-only list of these ties, and also build the backward-search fix with the critic's corrections?" Verbatim: "Yes do both".
- **RULING.** A list, by reading only: for every component of a search, each other choice it depends on, and whether that tie is needed for right answers, rests on a measured speed reason, or on neither. The untying itself has no go: main proposed to him "neither" ties a few at a time, those that cost speed first, not all at once, and brings him the list.

### D234 addendum 1 — the direction for the ties: an architectural fix, a choice depends on data and not on the method that made it (Frank, 2026-12-25, session 164)

- **His words.** > For the tie work, I'd like to look for an architectural fix. I suspect a bunch of these are structured in procedural code. I don't want to specify method, but a data driven method might be better. Even the ones that are ok today might not be good tomorrow. Also, the ones that depend on others should depend on that data, not that method. Dfa captures show it's not the method that produces the data (captured in this case)
- **DIRECTION, his.** (1) An architectural fix is looked for, not three separate cuts. (2) All 88 ties are its subject, the 47 "needed" ones too. (3) What depends on an earlier step depends on the DATA it produced, never on which method produced it. (4) The method is NOT specified; a data-driven one "might be better".
- **What main does.** An architecture note (reading only), then a critic round, then his question. No build go. The question `first-tie` is withdrawn.
- **Main's reading, to be tested by the note.** `cand_rows[]` is a table already, and each row states what it hands on (`.hands`) and which machines it runs (`.needs`); what is not data is WHO MAY BE TAKEN: a hand-written function per row and a `.routes` mask, which names the engine inside the table. So a table alone is not the cure: 37 of the 88 ties are such masks.
- **OPTION, his, same day** (for the note to compare, not a ruling). > An option is to maintain a method tie but change it to many-to-many so if a new method satisfies, it can be added.
- **Main's remark on it:** `.routes` is already many-to-many (a set of engines per row), and 15 of its 37 masks have no reason found: nothing says WHY a pair is allowed, so nobody revisits it. The form to weigh against it: two many-to-many relations joined by the data (method GIVES data, choice NEEDS data), the method pairs derived and listed, and an explicit pair kept only as an exception with its reason (a give-up contract, a price).

### D234 addendum 2 — `tie-form`: the join on data is the goal, reached in phases that each pay (Frank, 2026-12-25, session 164)

- **Before it, his question the same day.** > Tie form: with respect to pattern: could each option look at the pattern to then provide the sublist of what it could provide then those are used to make the decision?
- **His words.** > Tie form: I'd like to look at it. The join on data is the gold standard and the others are concessions to coding efficiency. But I don't want to spend a month refactoring before anything comes of it. Perhaps there is a plan where this comes in phases and each phase provides value. You mention "unknown yet". I think there is an algorithm for coming to a solution. One is a phase algorithm where there are N phases and a choice is made at each that reduces the set of possibilities until there is one path. A different approach is to find all possible paths and work them all to find the best one. This is a refactor so I want to approach it mindfully. These refactors are important however. Some of these bugs are revealing the cracks in our method.
- **RULING, his.** The goal is the join on data: each option says, for the pattern in hand, what it can provide. It comes in phases and each phase gives something of value by itself. He looks at the plan before any build: NO BUILD GO.
- **OPEN, his two shapes for the choice.** Phases that each reduce the possibilities to one path; or all possible paths listed and the best one taken. Main's leaning, told to him: both, in order: the phases strike only what is IMPOSSIBLE for the pattern, never what is merely slower; the paths left are compared whole; a fact learned late strikes a path and the next one is taken.
