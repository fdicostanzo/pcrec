# r289 subsetwide-code (code): each pre-set of a DFA build closed once; the element budgets also charge the work

SUBJECT lane/subsetwide 048d495ba (the tip e1e6ea240 adds a report edit only). BASE 3a55181cf, the merge base. Main at the freeze 8f256682d.
VERDICT: the memo is right; the CHARGE is not ready. At 32 units per element, default flags, it refuses patterns BASE compiles (F1). Do not land before F1 to F5.

## Lenses
| lens | model | question | why |
|---|---|---|---|
| key | opus | does the memo's key hold every input of the closure? | the identity claim; asked by the launcher |
| complexity | opus | what do memo and charge cost, what stays unbounded? | asked by the launcher; the claim "bounds time" |
| checks | opus | what wrong code do the new checks pass? | 8 new sabotage rows |
| budget | opus | which outcomes move, are the figures true? | contract, constant, spec text |
| house | sonnet | special case of a mechanism; house rules | a fifth user of a shared table |

Run by the coordinator before launch: a DUAL build (memo unlimited; on every hit the old closure run again; the skipped `$` view computed and compared; abort on a difference) over all 6,272 corpus patterns, at default, `-e utf8` and `--engine=dfa`: 22.2 M hits re-checked, 0.31 M on checker products, 24 M `$` views, 0 differences.

## Findings
**F1. Coverage lost at default flags** [BUDGET-0, BUDGET-2, BUDGET-3]. 640 alternatives `[5 bytes][5 bytes][x-z]` over 256 byte classes: BASE emits a 758,818-byte DFA; SUBJECT crosses the 30 M auto budget with 4.8 M elements stored, falls to the VM and is refused ("501445 bytes of emitted code (limit 500000)"). At 600 it silently becomes a VM artifact. `fan 1200 --engine=dfa` with raised size caps: compiled by BASE, refused. Cause: past about 32 byte classes, stepping alone outweighs what is stored, so the budget shrinks by classes/32, up to 8 times. The shape is constructed, not ordinary; no corpus or sampled bench pattern crosses. limits.h's reason for 32 ("refuses nothing the element count alone let compile") is false for these; only one compiling pattern, of 24 classes, tested it.
PROPOSED: FIX-NOW. Weight 64: keeps every one of these with BASE's bytes, changes nothing over the corpus in two encodings (run), refuses `fan 4000` in 2.9 s of CPU instead of 1.6 s. A larger weight charges less, so it can add no new crossing. 64 still shrinks the budget past 64 classes; by arithmetic a loss at the auto budget needs states averaging over 960 threads at 256 classes. State the weight as a time ceiling, and add `fan 1200` and the 640 pattern as compiling witnesses.

**F2. The memo's memory is misstated and unguarded** [COMPLEXITY-2, CHECKS-4, CHECKS-9, BUDGET-4]. limits.h says up to 16%. Measured: `a{0,8250}b` 155 to 188 MB (22%), a repeated lookahead product 88 to 120 MB (38%). The cap tests live ints, while the pool doubles and leaves old copies in the arena, and its denominator is the charge, not the memory. Its example `a{0,9700}` really peaks at 25 MB; `a{0,9700}b` was meant. With the cap removed every check passes, and `a{1,2}` 5,500 times takes 944 MB (463 with it, 399 BASE), past the suite's 512 MB ceiling.
PROPOSED: FIX-NOW. Test the capacity after growth, or correct the sentence with the worst shape; add the 5,500 row under 512 MB and a sabotage row on the cap.

**F3. Three of the eight answer blocks cannot fail as written** [CHECKS-1, CHECKS-2]. Dropping the byte context moves nothing in the newline block; dropping the pending tuple reds no lookbehind block. The headers of S4830 and S4831 credit those blocks; the reds are in others (lines 21, 40, 46; line 135). The stronger net is `core` (product_check: 7, 50 and 228 fails for S4830, S4831, S4832) and the rows do not name it.
PROPOSED: FIX-NOW. Replace the blocks (two working replacements are in checks.md), correct the headers, name `core` on the three rows.

**F4. The charge is checked on one machine per compile** [CHECKS-5, CHECKS-7, CHECKS-8]. Section 1f reads the first `search` line. Starting every machine's account at 0 passes all checks and leaves the later machines under-charged (`fan 300` reverse 13,342 to 1,659). An overcharge of a proportional build also passes.
PROPOSED: FIX-NOW. Apply the law to every built line, pin the three stored charges exactly, add the plant as a row, correct S4829's figure (258, not 60).

**F5. False or stale sentences.** PROPOSED: FIX-NOW (text only).
- "No machine moves" [KEY-1]: a checker product with no `$` is charged LESS, since BASE also charged growth of the `$` view's buffers. An eight-lookahead witness near the 30 M budget changes from VM (70,376 bytes) to DFA (40,304). An improvement, but the identity claim must say so.
- limits_check.sh calls STEP_MEMO_SHARE a cache size that never moves an outcome [HOUSE-1]: it sets the work, so the charge; `cls 3000` changes engine with the memo off. Declare it in limits.def, or reword.
- Spec 3.3.1 paragraph 3, "bounds the construction's time" [COMPLEXITY-1]: say "in proportion to", per attempt, with the worst measured time (see F6).
- "Closed twice"; "a checker-free build does not"; checkers.md line 584 and the STEP-CHARGE-ALL row; five texts that say the budget counts stored elements only [HOUSE-2, HOUSE-3, HOUSE-5, BUDGET-1].
- K200's "77 s ... refused after 1.1 s" credits the charge with the memo's gain: with the memo alone it is 5.0 s [BUDGET-4].

**F6. A unit of work can hide a walk over all open loops** [COMPLEXITY-1]. `lctx_find` scans the open-loop chain at every loop state. A 2,801-character pattern of nested nullable loops compiles in 44 to 52 s inside both budgets. BASE is worse on the same family; the subject does not cause it. The invariant beside the call says a hit is always the top of the chain; asking only the top gives 134.8 to 43.4 G instructions with the same bytes here and over the corpus in two encodings.
PROPOSED: a new K entry with its own small fix; not a condition of landing.

**F7. Smaller items.**
| id | what | proposed |
|---|---|---|
| CHECKS-3 | no count shows that a witness still reaches a memo hit; a change of the share empties blocks silently | PLAN: print asked, hits and kept in the trace |
| CHECKS-6 | a count lost at one of `clo_walk`'s exits is seen at one exit of three | PLAN, with one exit for the count |
| CHECKS-10, KEY-2 | key cell K_GCHK never separates two pre-sets; K_NPRE is needed only in principle | DOC: one clause |
| CHECKS-11, HOUSE-6 | step, target and charge are written twice; the island copy has no net | PLAN: `step_target` counts and charges |
| HOUSE-4 | fifth `IdTab` user, by hand; the table's header does not cover it | PLAN: `idtab_find` |
| COMPLEXITY-3 | the default engine repeats a refused build on retry; the VM after it is unbounded | PLAN; older than the subject |
| BUDGET-5 | the refusal says "exceeds N state-set elements" when work crossed | PLAN: the text is also an artifact stamp |

## PROBED AND HELD
- The key is complete: every input of `make_state` classed (table in key.md). 2,800 generated patterns up to 160 bytes and 260 UCP ones through the dual, 0 differences; the same dual with a key part dropped fails on 26 to 61 of 120. 180 wide pairs BASE against SUBJECT equal.
- Few repeats: no instruction loss above 0.03% on 60 corpus patterns, counted repeats, optional chains, products or UTF-8 classes; most gain, because the `$` closure is gone.
- K193's main figures: 223 to 36 G at 4,000 alternatives.
- Heaviest bench patterns sampled (34 files, two engines): none crosses; the largest stores 24.9 M. The 8.8 M figure was not reproduced (no sweep).
- All pin moves come from the new corpus file and the new limit row. Rulings D203, D207, D212, D219 hold.

Not covered: answers (machines and bytes only), revend builds in the generated pools, `.rxt` composition sources in the dual, suites (not run).

## Completeness
KEY 1 F5, 2 F7. COMPLEXITY 1 F6/F5, 2 F2, 3 F7. CHECKS 1-2 F3, 3 F7, 4 F2, 5 F4, 6 F7, 7-8 F4, 9 F2, 10-11 F7. BUDGET 0 F1, 1 F5, 2-3 F1, 4 F2/F5, 5 F7. HOUSE 1-3 F5, 4 F7, 5 F5, 6 F7.
FREEZE DRIFT: see verify.md and process.md; no ruling or source change on main during the round.

## Lessons for the guide
- A constant that turns work into budget is tested on the shape with the largest ratio of the two that still COMPILES, not only on shapes that end refused.
- Skipping a computation also skips what it charged: an identity claim compares charges in both directions.
- A sabotage header names the red LINES; a count alone was credited to blocks that cannot fail.

## Rulings (main, 2026-12-22)

048d495ba does NOT land. One fix lane, subsetwide2, on the same branch.

- **F1: FIX-NOW, weight 64.** The lane's own weight of 32 was accepted by main subject to this round. The limit may not refuse what the element count alone lets compile cheaply; the 640-alternative pattern and `fan 1200` become compiling witnesses, and the sentence in limits.h states the weight as a ceiling on time. The arithmetic bound (256 classes, over 960 threads a state) is tried with a built pattern, not only stated.
- **F2: FIX-NOW:** the cap tests the capacity after growth, so memory follows the limit; then the sentence, the 5,500 row under 512 MB, a sabotage row.
- **F3, F4, F5: FIX-NOW** as proposed. STEP_MEMO_SHARE is declared in limits.def: it can change an outcome.
- **F6: K204**, its own small fix after this lands (same file).
- **F7:** the two-clause DOC item now; HOUSE-4 (`idtab_find`) and HOUSE-6 (`step_target` counts and charges) now if each is a few lines with 0 movers, else NOTED; the refusal's wording is NOTED until the next abi event; the rest PLAN under [SUBSET-WIDE].
- **From the cloud run (51090148465):** shard 14 is red because the new `step_memo.rxt` moves the population literals of tests/lookaround/run_expansion_diff.sh. FIX-NOW: re-derive ALL of `exp_pop` from a run and add the DELTA note. Shard 16's tests passed; only GitHub's upload failed.
- After the fix main reads the diff and re-runs F1 and the dual census; no further critic round.

Process changes accepted: a constant that turns one budget's unit into another is attacked on the compiling shape with the largest ratio; a sabotage header names the red lines; the dual ignores the size cap of a new cache.
- **F1, REPLACED 10:52 (`drop-the-charge`):** at weight 64 lane subsetwide2 found compiles of 2.3 to 4.4 s on main that are still refused or moved to the VM (`a{0,N}b` beside eight two-byte alternatives, 128 and 256 byte classes). The memo alone ends `fan 4000` in 5.0 s against 2.9 s with the charge. So the charge is REMOVED, not tuned a third time; F4 falls with it; K200 stays open with its measured remainder.
