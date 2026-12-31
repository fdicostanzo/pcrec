# r449: the shared mixed-feature pattern set and the fact proof suite (lane/featmix), code round

**Subject** 3c27a45cf on lane/featmix; **base** 08efc6f6a, its merge-base with main. Main at the freeze and at hand-back: no conflict on a trial merge, and nothing under src, lib, cli, tests, scripts moved on main since the base (one plan.md line did).
Tests and scripts only: the 94-row set (61 with `&`) and its check (`tests/mixed/`), the proof of stated facts (`tests/factproof/`), `scripts/emit_sweep.py` compiling a row with its own features, rows S6050 to S6057.

**Result (ruled by the manager, 2026-12-31):** the set is right and the proofs are real, but both suites can stay green in states they exist to catch. Land after the FIX-NOW items, all small. No compiler answer is involved.
The expected answers are independent of pcrec: a matcher the critic wrote from the spec, using neither libpcre2 nor the set's code, agrees on all 246 committed texts, groups and find-all counts.

## Lenses

| lens | model | question | why |
|---|---|---|---|
| `check` (check adequacy) | opus | what wrong state of compiler, set or reader stays green; are the answers independent? | two new suites, eight new sabotage rows, moved pins |
| `sweep` (emitted compile line, parallelism, simplicity) | opus | which compiles changed, is parallel = serial, what can be deleted? | a shared tool changed; the project wants the least harness that gives a trustworthy verdict |

Two critics, as the launch asked. The coordinator verified inline and ran a trial fix (2026-12-31-r449-featmix-code/trial_fix.patch, trial_verb.patch) of F1, F2, F3, F5, F6 and F7.

## Findings

### F1 (CHECK-5, SWEEP-1, SWEEP-7) A compiler that dies is counted as a refusal, and factproof stays green. FIX-NOW
`ask1` and `one` in fact_proof.py read every nonzero exit as a refusal. Listings that die by SIGSEGV on 47 corpus patterns (the critic's 92 counts its log lines): rc 0, 0 failed. The prover dying on 10 patterns: rc 0. A larger crash is red only through floors that say "pcrec states less".
Fix: judge the exit with `emit_sweep.compile_verdict`, as the tree does elsewhere (K187), and make a failure a FAIL line. Trial: the two crash plants give 47 and 10 lines naming the pattern and the code.

### F2 (CHECK-4) A claim pcrec refuses to parse is counted and never red. FIX-NOW, one line
Shortest length one too large on a pattern of one length states `[5,4]`; the filter `.{5,4}` is refused; no FAIL. So the width kind misses a wrong shortest length on the commonest shape; S6055 itself loses three patterns this way. Refused claims today: 0 in all kinds. Fix: each is a FAIL line.

### F3 (CHECK-9) Three claim filters can go half blind with no twin noticing. FIX-NOW, about 6 lines and new floors
A run filter without its first set, a length filter without its upper bound and a place filter without the group's end: whole suite green, 11,801 proved. From then on a wrong upper length, run head or group end would be "proved". The comment in the code claims the opposite.
Fix: a second false fact for those kinds, each side moved alone. Trial: clean stays all proved (twins reading `some`: run 904, width 2,001, group 437), 26 s against 25 s; the plant falls to 0, 743 and 169 and is red on three floors.

### F4 (CHECK-6) The sweep reader tests helper functions, not the sweep. FIX-NOW, small
With `main()` turning every row back to plain bytes and three streams on plain `all`, test-mixed says 12 passed and "94 rows, 61 with `&`" (re-run by the coordinator). That is the fault S6050 plants, one call later.
Fix: run the program once over the set and read its "rows compiled with their own features" line, and call the three stream functions `one()` leaves out. Not trialled.

### F5 (SWEEP-3) A crash in the sweep's own probe turns all 83 `&` rows into plain ones, with only a log line. FIX-NOW, one line
`with_known_features` reads any nonzero exit as "does not know the module". Fix, which also deletes a compile: ask `by_name_modules(b, timeout)`, which raises on a failure. Trial: with the crash stub the rows keep their features, so the crash meets the streams' own check; a reference without the module still falls back; the clean count stays 83.

### F6 (SWEEP-2) The catch-all reason hides a cause nobody was told of. FIX-NOW, about 3 lines
"A new refusal reason is red" cannot fire: every unknown refusal becomes "`&` refuses something else", itself a known line. Of its 141 patterns, 133 are one cause: a leading `(*UCP)` or its like ends up inside the `^(?:...)` wrapper. The method document already says it must stand before the question.
Fix: move leading verbs to the front of the question, and let an unmatched refusal keep its own text, so that it is red. Trial of the first half: catch-all 141 to 8, patterns answered 2,508 to 2,540, 91 more claims, two more rows of the shared set, 0 WRONG.

### F7 (CHECK-3) "This group can never be set" is provable and is only counted. FIX-NOW, about 4 lines
The marks the function already uses answer it: 10 claims proved in the trial (the critic, with `conditionals` in the feature list, had 14 of 16). A listing that called 569 moving groups dead gave no line naming a group; with the trial it gives over 500 WRONG lines. The two that need `conditionals` get that module in the question or a named reason.

### F8 (CHECK-8) A fact spelled in a new way is dropped quietly. FIX-NOW, small
Group places and runs respelled, and widths made unreadable, on one pattern in 60: green. An unread width leaves no count at all. The 2 % slack in the floors is 73 byte, 55 distance, 40 width, 40 first, 18 run and 8 group claims.
Fix: hold the names of the `cannot be said` reasons as the `not asked` ones are held (6 names today), and give an unread width the same "spelling not read".

### F9 (CHECK-7) The sweep's facts stream can lose every row of the set as "too large". FIX-NOW, one line
0 of 94 rows on that stream, all 12 checks green. Fix: a floor on the rows that reach it, or the two rows named (`password`, `ucp-short-and`).

### F10 (CHECK-2) `convert` gives three legal shapes a wrong expected answer instead of stopping. FIX-NOW, guards only
`^a+$&aa` on `xaay` and `~b&[ab]` on `ba` are the spec's own examples (7.13p2a: [1,3) and [1,2)); the oracle says no match. A grouped chain inside a filter goes the same way. No committed row has these shapes, so nothing is wrong today; the next editor's row would be, and would blame pcrec.
Fix: `SystemExit` for a first operand that begins with `~` or holds a bare `^ $ \A \z`, and for a filter holding a grouped `&`, as the back-reference guard does.

### F11 (CHECK-1) The matrix header names the wrong rows. FIX-NOW, one word
The two fact bugs are S6054 and S6055, not S6055 and S6056.

### F12 (SWEEP-5) Most scripts that walk the corpus still read the set's `&` as a character. DOC now, PLAN the rest
About 15 test and kit scripts take `enumerate_corpus` and pass `--features all` themselves (the memfn, compound, anchored and lookaround checks, `opt_werror_sweep`, the kit's cards). The base did the same with `pages.rxt`, so nothing got worse, but the owner's wish is not met there, and docs/testing.md does not say so.
Proposed: one sentence in docs/testing.md; a line under [FEATURE-MIX] listing the scripts. Each conversion is `es.features_of(p)` plus a re-pin.

### F13 (SWEEP-4) Two scripts with a second compiler lack the old-reference fallback. NOTED
`span_vector_identity.py` and `stamp_mover_census.py` would report the `&` rows (81 of 83 in the first, by run) as moved, only against a reference from before 2026-12-22. One line each if it is ever met.

### F14 (SWEEP-6) What can go
- `mixed_check.py:132`, `--list` compared with itself: FIX-NOW, delete; both sides are the same function of the same arguments.
- `groups()` beside `M.close_of`, about 6 lines: optional, at the fixer's choice.
- The `corpus` and `axis` columns of the kind floors: REJECTED. They are recomputed from pcrec's listing, not seen in the reader, but four kinds differ there and the cost is about 4 lines.
- `FACTS_PCREC`: REJECTED. No suite calls it, but it judges a planted compiler with a clean one, and this round used it.
- `ask`/`shortest` beside interuse's `ask.py`: DOC. Keep the copy in tests/ and point the method paper at it. The suspicion that a refusal bends the shortest-text search was not confirmed.

## Probed and held

- S6050 to S6057, run whole: all red, on the lines their headers name.
- Parallel equals serial: stdout and stderr identical at JOBS 4 and 1 for both suites, and for a failing factproof run; a failing mixed run differs in one line, the harness's worker count. A hang stops at 120 s with the command named.
- Cost: mixed 12 s at 4 jobs (28 s at 1), factproof 25 s (100 s at 1).
- The sweep, base against subject on 116 rows: same population in every stream, 0 movers, 0 one-sided. 83 rows carry their own features (61 of the set, 22 of pages.rxt); none also stands without them. `emit_sweep.py.test`: 49 passed.
- Moved pins: only the new rows. Two startset rows are the same pattern under a new key. Both suites are named in every list that must name them.
- Wrong facts on patterns with a lookaround or `\b` are not seen (several thousand planted; 7 lines, from two patterns where `\b` is a plain character). The suite's header says so and counts them.

## By id
CHECK-1 F11, 2 F10, 3 F7, 4 F2, 5 F1, 6 F4, 7 F9, 8 F8, 9 F3. SWEEP-1 F1, 2 F6, 3 F5, 4 F13, 5 F12, 6 F14, 7 F1.

## Limits
The trial covers F1, F2, F3, F5, the first half of F6 and F7; F4, F8, F9 and F10 are proposals. The sweep's `--extra`, arms and data-census paths were read, not run; no full-corpus sweep. After the fixes the floors need `--pin` again, and F1, F3 and F4 each deserve a sabotage row.

## Rulings (R-3 of the lane's rulings file) and where each landed

Commits on lane/featmix: **A** = bd41a6dbe (tests/mixed, emit_sweep.py, docs), **B** = 9cde5aa5f (tests/factproof, mech weights).

| finding | ruling | landed |
|---|---|---|
| F1 | accepted, FIX-NOW | B; the set's own listing (`mixed_set.listing`) in A; row S6058 |
| F2 | accepted, FIX-NOW | B |
| F3 | accepted, FIX-NOW | B; row S6059 |
| F4 | accepted, FIX-NOW | A; row S6070 |
| F5 | accepted, FIX-NOW | A |
| F6 | accepted, FIX-NOW, both halves | B |
| F7 | accepted, FIX-NOW | B; row S6071 |
| F8 | accepted, FIX-NOW | B |
| F9 | accepted, FIX-NOW (the two rows are named) | A |
| F10 | accepted, FIX-NOW | A |
| F11 | accepted, FIX-NOW | A |
| F12 | a sentence now, the list under [FEATURE-MIX] | A |
| F13 | NOTED | nothing changed |
| F14 | the `--list` check deleted; the rejections stand; the optional item not taken | A |

Also mended: `make test-gentimeout` refused the temporary directory of `mixed_check.py` (A).
The three process changes are accepted: the first two are lessons in `docs/dev/guide/critics.md`, the third is in the critic skill's BR-14.

## For the guide
- A runner that reads a compiler's exit asks the tree's one judge of exits. "Nonzero means refused" came back twice in this change.
- A false twin tests only the side it moves: one twin for each independent bound of a claim.
- A catch-all reason cancels a "new reason is red" rule.
