# Critic fix, round r413 (tagdesign2)

## Findings

**FIX-1** CONFIRMED (witness and today's groups run; T2's test is text, so the slip is by reading) | answer | small text fix | T2 | line 256
QUOTE: "The first three are asked of the MACHINE, not of the text: it has obligations or tentative accepts, primes over more than one byte, or has the `\G` start."
`(?:(?<=ab{0})(b)|(b))` compiles with `--engine=dfa --no-captures` and its trace shows a lookbehind checker one byte wide (`DFACHK bmin=1 bmax=1`), because `ctxnode.c` makes a context set only of a single-set body. It primes over exactly ONE byte, so "more than one byte" admits it.
Its byte is in no context atom, so a start picked by atom cannot tell the two entries apart. Right groups (default artifact, by the VM): `ab` from 0: group 1 = 1..2, group 2 unset; `cb`: group 1 unset, group 2 = 1..2. One finish start gives one of them wrong.
The first clause does not save it: "obligations" is not defined, and a lookbehind has none pending (its state is in the entry). The machine's fact is `Dfa.nprime` > 0 / `nfa.prime`.
Say instead: "it has a tentative accept, has a priming table (`nfa.prime`, of any width), or has an `N_GSTART`."

**FIX-2** CONFIRMED by quote | size, maintenance | text | T2 | lines 165, 168, 264, 279
QUOTE: "It returns the registers." and "The existing per-group row writes every edge from its SOURCE: a constant from S, a constant from E, unset, or a register."
At E the source of ONE edge differs by the state the walk ends in and by the view that holds there (line 137): unset in one, `E-1` in the next, `r3+2` in a third. A row that writes one source a group cannot say that, and "the registers" (r0..rN, shared between
marks by the allocator) are not the values. The model that was counted does something else: its finish stores the groups itself, one list of stores per end state and view (`gen.py` `final`/`assign`, `tagmodel.py` `code`). A builder has to invent the step between.
Say instead: "At E the finish turns the reading of its end state and view into one OUT value for each edge of a moving group (unset, E-k, S+k or register+k). The writer's source `register` names that edge's out value, never an allocator register." And: "the counts of section 3 are for a finish that stores the groups itself; T2 re-counts."

**FIX-3** CONFIRMED (emitted C read) | size | text | T2 (and the sizes of sections 2 and 3) | lines 193-194, 218-219, 400
QUOTE: "the finish is a new callee of `_search`, `_match_caps` and `__retry`" against "the next measure is a finish out of line".
The page does not say whether the finish is one function or is copied into each success site. The sizes count ONE copy (`instr.py` appends one always_inline `tagged_finish` to one wrapper round `_search`; `_match_caps` and `__retry` in that object have none).
Sites where today's artifact writes a span or group 1, `--engine=dfa`: 1 for `^(.*),(.*)..$`, 2 for `(?:(a)|b)+`, 3 for `(\w+)=(\w+)` (two of them inside `_search`), 3 for `([a-z]*)` (`_search`, `_match_caps`, `__retry`). So inline text grows 2 to 3 times over the counted finish.
Say instead: "The finish is one `static` noinline function, called from every success site; it writes the out values through a pointer. T2 re-counts the 28 in that form." (or name the other form and count its copies)

**FIX-4** CONFIRMED by quote | maintenance | text | T1 | lines 159, 191-192, 265
QUOTE: "one row, `finish`" against "The finish takes the limit of the machine it is rooted beside: 10,000 ... for the 21 of 28 that the `attempt` machine searches, 4,096 ... for the 7".
`PcrecBuildSite.cap` is one constant column a row (internal.h, "THE BUILD-SITE TABLE"; `dfamemo.c` `build_limit(cx, site->cap)`), and `d->raisable` follows from it. One row cannot carry two limits. And a searched (not `attempt`) pattern can have NO match-here machine: it is optional, declines at 4,096,
and is dropped by the size ladder (`compile.c` `build_anchored_dfa`); the page gives that pattern no limit.
Say instead: "two rows, `finish-attempt` (`PCREC_MAX_DFA_STATES_GOTO`) and `finish-search` (`PCREC_ANCHORED_MAX_STATES`), picked by the scan choice (`Job.engine`), whether or not a match-here machine was built."

**FIX-5** CONFIRMED by quote | maintenance | text | T1 | lines 159-161
QUOTE: "its own build-site row (`pcrec_bs_finish`), outside the memo, minimized on its own."
A build-site row's only reader is `pcrec_build_min_dfa`, which minimizes in the same call (`dfamemo.c`: `pcrec_build_dfa(...)`, then `if (!d->island) pcrec_minimize_dfa(cx, d);`) and so drops the thread lists before the slot analysis can read them. The page says itself that the minimizer drops them, and does not say where the analysis goes.
Say instead: "`pcrec_build_min_dfa` returns the finish unminimized (as it does an island machine); the driver runs the analysis, then the minimizer with the operation labels."

**FIX-6** CONFIRMED by quote | answer if followed, loud if not | text | T1 | line 395
QUOTE: "only the walks that see the finish's NFA: closure, step, trie, splice; the others assert they never meet a mark"
`build_dfa_body` runs `eps_cyclic` over every NFA it is given, through `eps_edge` (`dfa.c:2355`), which decides which loops keep an open context, that is K18's empty-pass rule. A builder who follows the list makes it assert on every finish, or answer "no edge" for a mark: a loop with a group inside then looks acyclic and the empty-pass redirect is lost.
Say instead: "closure, `eps_edge` (the epsilon-cycle test behind the empty-pass rule), the entry scan of `build_dfa_body`, trie, splice; the others assert".

**FIX-7** CONFIRMED by quote | doc | text | T2 | line 281 against 247
QUOTE: "`PcrecSuccess` gains the subject, its length and the search start: the finish needs them"
Nothing T2 builds needs the search start: `\G` is the only reader of it and `\G` is declined "until the start has to know where the search began". With the field in hand `\G` needs no decline: the machine already has that start family (`d->s1g[]`, one start an atom).
Say instead: "gains the subject and its length; the search start joins with the unit that admits `\G`."

**FIX-8** CONFIRMED by quote | doc | text | T1 | lines 88, 230
QUOTE: "the one chosen by the byte before S (none, newline, word byte, other)" and "four starts by the byte before S".
Neither pcrec nor the model has four. There is one for S = 0 and one for each context ATOM, up to `PCREC_MAX_CTX_ATOMS` = 16 (`dfa.c`: `d->s0`, `d->s1u[u]` for `u < natoms`), and every lookbehind set adds atoms: `(?:(?<=a)(b)|(b))`, the suite's own witness for this start, tells an `a` from another word byte. With the four as written its groups are wrong.
Say instead: "none, or the context atom of the byte before S (`s0`, `s1u[]`; at most 16)". And in 3a: "one start for S = 0 and one an atom".

**FIX-9** CONFIRMED by quote; compile run | speed | text | T2 | lines 245, 256
QUOTE: "a lookahead still undecided at the match's end" against "it has obligations or tentative accepts".
The ruling (r412 (a)) declines "a lookahead pending at the match's end". The machine test as worded declines every machine that ever carries an obligation: `^(?!foo)(\w+) (\w+)$` compiles as a DFA without groups (`DFACHK bmin=3`), and its lookahead is always decided before E.
In the 375 tracked patterns of tagcensus only 6 have a lookaround and 2 of those a checker, so our population cannot price this; "not this common shape" is my judgement, not a count.
Say instead: "a tentative accept (an `N_ACCEPT` thread with a pending obligation) in some view of the finish; an obligation always decided before E is no reason."

**FIX-10** CONFIRMED (run) | doc, owner's page | text | T2 | lines 15-16, section 4
QUOTE: "Everywhere, the backtracking engine stays for backreferences, recursion, `\K`, callouts, atomic groups, a group inside a lookaround, and three rarer shapes (section 4)."
A lookaround with an unbounded repeat or an assertion in it has no DFA at all, groups or not. `--engine=dfa --no-captures` refuses `^(?=.*\d)(\w+)$` ("(?=...) requires the VM engine") and `(?<=^|,)(\w+)`. Neither has a group inside the lookaround and section 4 has no row for them. The first is the everyday password check.
Say instead, a row in section 4: "a lookaround with an unbounded repeat or an assertion in its body: `^(?=.*\d)(\w+)$` | no DFA form, groups or not | [CHECKERS]"; on the owner's page: "..., a lookaround of unlimited length, ...".

**FIX-11** CONFIRMED (emitted C) | speed, owner's page | text | T2 | lines 45, 215-217
QUOTE: "On 21 of the 28 a \"no\" costs time in proportion to the text"
There is a second cost. Those 21 answer `rx_match` by calling `_search` with a real `capture_spans` array (`emit_comb.c` `emit_match_def`), so under T2 the finish also runs: on every yes, though `rx_match` returns only a length, and on a "no" whose first match lies further on. `miss.py` counts the `--no-captures` artifact, which has no finish. Read in the emitted C of `^(?!foo)(\w+)`: `rx__match` calls `rx__search(..., capture_spans)` with its own array and then compares the start.
Say instead (3): "... and, until then, `rx_match` also pays the finish for groups it does not return"; T2: `emit_match_def` must be able to ask for the span alone.

**FIX-12** CONFIRMED (counted; instr.py's own machinery, MODE=long, gcc -O2, answers compared) | speed; owner's page | text | the question | lines 38-39, 211, 214
QUOTE: "and a line of nothing but commas (at both lengths) 22 % more: there every byte moves eleven saved positions." and "Losses, each opened. ... 1.22 and 1.23 (twelve comma fields, text of commas only)"
The bad case is worse than printed. The same patterns with `(.+)` for `(.*)`, 4,000 commas, instructions a byte (today, finish as code, ratio):
| fields `^(.+),...,(.+)$`, `m` | today | code | code/today |
|---|---|---|---|
| 2 | 23.1 | 18.1 | 0.78 |
| 4 | 24.1 | 23.0 | 0.96 |
| 8 | 22.2 | 29.0 | **1.31** |
| 12 | 22.3 | 44.9 | **2.02** |
| 12, text `a,a,a,...` | 22.5 | 37.5 | **1.67** |
The page's own row re-runs at 1.21 (27.0 against 22.3), and without `(?m)` at 1.20. So "22 % more" is one spelling of the shape and 2 times is another; a text of one-letter fields is no curiosity (a sparse CSV line).
The table's range "under 0.01, 0.66, 1.23" and the frozen regime "dense separators" (16 patterns of `long_rows()`) do not hold this spelling.
Say instead (owner's page): "and a line that is mostly separators can cost up to twice as much with twelve fields (1.2 to 2.0 counted); with four fields or fewer it costs no more than today." Section 6: add `^(.+),...,(.+)$` with 8 and 12 fields on `a,a,a,` to the pattern list before any data.

**FIX-14** CONFIRMED (counts compared; cause open) | doc | text | T2 | line 185
QUOTE: "| `^(?:(\w+)[,;]?){1,34}$` | 1,158, 1 | 185 KB | 7.8 G | 2.7 G |"
r412's `verify.md` has 432 KB and 99.6 G for the finish of the same pattern, and 2 registers. I re-ran the committed model: 1,158 states, 1 register, 185,245 bytes. The new number is right for the new model; the page does not say why 13 times less, and F18's PLAN rests on that number. The loop rule is not the cause (`loop` 0; `loops_only` gives the same bytes).
Say instead, one line under the table: "r412 counted 432 KB and 99.6 G here: <what changed in the emitter>."
The other changes are one state fewer throughout (56/206/1,159 are 55/205/1,158).

**FIX-13** CONFIRMED by quote | maintenance | text | T1 | line 328
QUOTE: "a listing of a finish as text. All only on request"
T1's whole gate reads this listing and the page names neither the request nor what the listing holds. A CLI option would be caller-facing (a spec hunk, against "who sees it: nobody").
Say instead: "on request: a lever of `src/core/harness_levers.def`; the listing holds, for each start, state and view, the step's target and operations and the final reading, enough for a replay with no other input."


**Is it a sibling of a family the tree has?** Yes, and the page treats it as one: the finish is `adfa`'s sibling (same root, same direction, a build-site row), its marks are A_CAP's two ends, its obligations are the checker product's. The one place it starts its own family is the start table: today's starts are `s0`, `s1u[]`, `s1g[]` and `seedcol[]`, and the page writes "four".
FIX-1, FIX-7 and FIX-8 are the same miss, and all three go away if the page says "the finish has the starts of the machine it is rooted beside, plus the retry's".

**General form and what it unlocks.** The general form is a walk from a known S to a known E that returns a VALUE read by (state, view), with the starts as they are. Three unlocks, each with its trigger: (1) taking the priming column as a start turns "a lookbehind before S" and `\G` from declines into rows; trigger: the first corpus or caller pattern declined for it.
(2) One out-value writer (FIX-2) carries a label's value and group 0 at a moving place; trigger: the first predicate block that asks for either. (3) A match-here entry on the `attempt` machine also removes FIX-11's cost; trigger: the `rx_match` row when T4 is judged. None is a reason to widen T1 or T2.

**T1: ready with listed text fixes** (FIX-4, 5, 6, 8, 13; no design hole: each has one right answer in the tree).
**T2: ready with listed text fixes** (FIX-1, 2, 3, 7, 9, 10, 11). FIX-1 to FIX-3 must be settled before its brief: FIX-1 is an answer, and FIX-2 and FIX-3 fix the interface every success site calls.

## By r412 id
F1 CLOSED: section 4 declines it and gives the witness; the test's wording is wider than the ruling (FIX-9).
F2 PARTLY: `(?<=fo)` is declined and the byte before S is said, but a one-byte priming lookbehind slips through (FIX-1) and "four starts" is not the tree's (FIX-8).
F3 CLOSED: views keep their own slots. pools aimed at this (4,000 patterns in all), 0 wrong (see PROBED-AND-HELD).
F4 CLOSED: the model has the assertions; my pools hold them in nearly every pattern, 0 wrong.
F5 CLOSED: the retry has its start; 3,099,071 of my retries, 0 wrong. The build needs both kinds of start in one machine, which `Dfa.notempty` (one flag a machine) does not give today: one line for T1's brief.
F6 CLOSED: every `CAPV_` hit in src/ and cli/ is in the table or a comment; none compares the order of the enum.
F7 PARTLY: "one row", "minimized on its own" and the walker list do not fit the code (FIX-4, 5, 6).
F14 PARTLY: the loop rule holds and `(.+)\W` is down to 1.07; the remaining loss is understated by the spelling chosen (FIX-12).
F15 CLOSED by reading: order and bound are stated and `visits.txt` re-ran identical (coordinator's STATUS).
F16 CLOSED: line 283 says 27 of 28 and why; `today.txt` agrees (`uri-rfc3986` prefilter none).
F17 CLOSED: `plants.txt` re-ran identical; `shift`, `label` and the view plants are red by NAMED patterns.
F18 CLOSED as ruled (PLAN): T2 records gcc's cost; the base number moved without a reason (FIX-14).
F19 CLOSED: line 189 has it; `cost.txt` re-ran identical and shows the refusal.
F21 CLOSED: section 10 withdraws both promises in terms.
F22 PARTLY: the table exists; the node-kind row names too few walkers (FIX-6).
F24 CLOSED: line 257 says they do not compile.
F25 PARTLY: one writer is adopted, but the interface it needs is not written (FIX-2, FIX-3).

## PROBED-AND-HELD
- **Model against libpcre2, five pools of my own, seeds 1 and 2** (`fix/newpop.py`, 400 patterns each run, 4,000 in all, none left out). Shapes: views with equal lists; retry with an empty accept that depends on the view; collapsed loops next to last-newline tails; starts by several lookbehind sets; a mix.
  Subjects: every string of length 0 to 5 over `a b space newline`, plus 1,200 random of 6 to 24. 47,578,151 matches, 0 wrong; 3,099,071 retries, 0 wrong; libpcre2 gave up on 3. Shortest subjects tried: the empty string.
  Reached in seed 1 matches: collapsed loop 2,794,854, shift 586,129, copy 2,730,532, reading by view 11,697,429, last-newline step 314,896.
- Seed 1 patterns with more than one start for the retry: 1,378 of 2,000.
- Section 4's rows, 25 patterns through `build/pcrec`: a backreference, `\K`, an atomic group and a group in a lookahead are refused under `--engine=dfa` with and without groups; `(\w++),(\w++)`, `(a+)b(?1)`, `\w+&~(a+)b`, `\G(\w+),(\w+)` and `(?:^|,)(\w+)$` compile without groups, so T2 has a machine for them. All as the page says.
- `(?<!\d)(\d+)(?!\d)`, `(?<![\w.])(\w+)` and `^(?!foo)(\w+)` are already served by the DFA today (fixed places), so section 4's declines do not touch them.
- Verdict readers (F6), the full move's `others` argument, the step memo, the minimizer dropping lists, limits 10,000 and 4,096, the trie's and the lowering's one gate (`ast_bare`), a spliced call without marks: read in the code, all as written.

## Patterns for the suite
Right answers by libpcre2 unless said; spans are (group: from..to).
- `(?:(?<=ab{0})(b)|(b))`: `ab` 1: 1..2; `cb` 2: 1..2; `b` 2: 0..1 (forced VM / default artifact, run). A one-byte priming lookbehind: T2 must DECLINE it.
- `^(?!foo)(\w+) (\w+)$`: an obligation always decided before E; T2 must ADMIT it if FIX-9 is taken.
- `^(?=.*\d)(\w+)$`, `(?<=^|,)(\w+)`: `--engine=dfa` refuses with and without `--no-captures`.
- `(?m)^(.+),(.+),(.+),(.+),(.+),(.+),(.+),(.+),(.+),(.+),(.+),(.+)$` on 4,000 commas and on `a,` 2,000 times: the dearest finish found; for the count set, groups compared with today's.
- `(a|)`, `([a-z]*)`: three success sites (`_search`, `_match_caps`, `__retry`), for the writer.

## End
Compiles: about 200 of pcrec, about 100 of gcc. One census script passed `-o /dev/null` to pcrec, which tried to make `/dev/null.h` and was refused by permissions; nothing was made. Its six return codes are therefore not used, only the checker traces.
Memory notes and commit subjects shown in my session were not used as evidence.
CRITIC COMPLETE
