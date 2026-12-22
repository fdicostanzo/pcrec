# r283: altbound-code: compile memory and time of large alternations (K197, K198)

**Subject.** 3367a25bc on lane/altbound, base 7c51a1388 (the lane's parent). `src/` is identical to fb598a0b1, on which the trees were built; the two differ in one line of S4793 and the lane's report.
**Date.** 2026-12-22. The round stopped at the usage limit and was resumed the same day. This draft replaces the partial record filed on main.
**Texts.** `review/` holds the three critics' texts and `proto_fix.diff`, the coordinator's tested repair.

## Verdict (proposed)

**Not ready to land as it is; ready after small fixes.** The rewrite is sound: old and new built the same trees in every run, and no emitted byte moved in the corpus. The memory fix (K197) stands. Two things need fixing first:

1. The new charge on merge sweeps makes some built patterns that compile today be refused (F1).
2. Three one-line slips in the new code would give wrong answers and no check would see them (F2).

A repair for F1, F3, F4 and F5 was built and tested; see "The tested repair".

## Lenses as run

| lens | model | question | why chosen | raised |
|---|---|---|---|---|
| complexity | opus | what bounds each loop, and does the work limit bind it | the change is about cost | 8 |
| identity | opus | are the trees the same; are the subject's statements true | an identity claim by a changed algorithm | 5 |
| checks | opus | what defect would the checks miss | 8 sabotage rows added or re-aimed | 8 |

The first identity critic was cut off by the usage limit and wrote nothing. A fresh one ran on resumption. The coordinator verified inline with its own runs.

## Findings

Dispositions are PROPOSED. "Verified" means the coordinator reproduced it. "Prototype" is the tested repair.

### F1. Patterns that compile today are refused. FIX-NOW; main rules the outcome change. (COMPLEXITY-2, COMPLEXITY-3) Verified

From a list's third sweep on, each pass charges every branch it reads against a limit of 1,000,000 units. One such read costs about 55 instructions (the critic's figure), so the whole limit is about 10 ms of work. Giving up then costs far more than finishing. Runs with `-e utf8`, default options:

| pattern | base | subject | prototype |
|---|---|---|---|
| 1,500 rectangles | compiles, 0.32 G instructions | compiles, 9.4 G, output 7% larger | same output as base, 0.25 G |
| 2,000 | compiles, 0.46 G | **refused**, 68 G | same output as base, 0.34 G |
| 4,000 | compiles, 1.3 G | **refused**, 168 G | same output as base, 0.83 G |
| 8,000 | compiles, 4.4 G | not run | **refused**, 121 G |
| 100 rectangles and two 12,000-letter branches | compiles, 274 G | compiles, merge lost, output 7% larger | same output as base, 36 G |
| 100 rectangles and 1,000 random 25-letter words | compiles | compiles, merge lost (1,017 branches left, 27 before) | same output as base |

A "rectangle" is `[a-b][c-d]`, each folding only after the one before it.

- **How likely:** no corpus pattern has a third sweep. Nor did the coordinator's lists of random postal codes, hex numbers, bit strings and digits. The refused patterns are built ones.
- **Cause:** the charge bills widths in which nothing can fold, and it bills a cheap read like an adjacency test.
- **Fix:** drop a width from later sweeps once a full sweep finds no two branches with equal keys; charge one unit per 16 branches read. The value 16 is a choice for main: it moves the first give-up from 1,416 rectangles to roughly 5,600 (extrapolated from the units at 4,000).
- **Still refused after the fix:** very large cascades such as 8,000. A worklist that re-reads only what a fold changed would remove that. It was not built, because the declared sweep order must be kept. Proposed as PLAN.
- **Follow-on:** section 1f's cascade of 1,500 then folds whole, so that arm and S4817 need a larger witness.

### F2. Three slips give wrong answers and no check sees them. FIX-NOW. (CHECKS-1) Verified

Each was compiled and run by the coordinator. Base, subject and python `re` agree on every text; the mutant differs. The critic found 0 differences on the corpus, on the altcls checks and on section 1f.

| slip in altnf.c | pattern | text | right | mutant |
|---|---|---|---|---|
| `anf_seq_part` drops what follows an opened front group | `a(?:bb)cab\|ab` | `abbcab` | 0-6 | 0-3 |
| | | `abb` | 0-2 | 0-3 |
| `anf_others` keeps another width's counts | `ab\|a\|ad\|c` | `ad` | 0-1 | 0-2 |
| `anf_seq_head` reads only the first element | `c\|ac?\|a` | `ac` | 0-2 | 0-1 |

Fix: these patterns and texts go into tests/altcls/altnf_rules.rxt, with one sabotage row for each slip.

### F3. The new key hash can be collided on purpose, and that work is not charged. FIX-NOW. (COMPLEXITY-1) Verified, with one correction

The new key is a 32-bit sum, so words can be built that all share it. 1,024 / 2,048 / 4,096 such words: 2.9 / 11.8 / 50.1 G instructions for the subject, 0.31 / 0.53 / 1.05 G for base. Output is the same.

**Correction:** the critic calls this new in the subject. It is not. The coordinator built words that collide base's hash the same way: 4,096 words, base 10.8 G, subject 0.57 G. The class is old; the change moved which words trigger it.

Fix: a 64-bit sum with a 64-bit mix, and one unit charged per false match. **The charge alone is the wrong fix:** it makes the merge give up on these words, and the compile then costs 185 G at 4,096 words. With both, 0.57 G and base's output. The class hash under it is still 32 bits, so the charge remains the real bound.

### F4. Per-width tables are allocated again for every list and round. FIX-NOW. (COMPLEXITY-4) Verified

200 forced rounds beside one 200,000-letter branch: 401 MB, 98 MB with one buffer kept for the whole call. This is the defect class of K194 and K197, added by this change.

### F5. S4817 describes a cost the current code no longer has. DOC, with the fix lane. (coordinator)

Its header says 150 s of CPU without the charge. On two witnesses of the coordinator's (500 rectangles beside about 300 KB of long branches that never merge), S4817's plant takes 0.5 and 0.7 s, against 0.15 and 0.21 s for the subject; base passes 120 s on both. The cost came from reading other widths, which the change removed. The lane's exact witness is not given in the entry, so it was not re-run. K198's text has the same confusion. Restate both after F1.

### F6. The memory ceiling lets part of K197 back in. FIX-NOW, trivial. (CHECKS-3) Verified

A mutant that copies the arrays at every split peaks at 464 MB on the stair witness, against 216 MB, and passes the 512 MB ceiling. Fix: a ceiling of its own for section 1f, about 320 MB.

### F7. Nothing guards "the first two sweeps are free". FIX-NOW, small. (CHECKS-4) Verified

Charging from the first sweep changes the output of the stair pattern at 300 (371,717 to 374,282 bytes) and no check sees it. Fix: an arm that reads the branch count or the stamps there, and a row that plants it. Set the witness after F1, since the charge changes.

### F8. "GIVES UP EARLIER" in K198 is not true as written. DOC. (IDENTITY-1, COMPLEXITY-7) Verified

It says only patterns whose late sweeps read over 1,000,000 branches. The reads share one counter with all other work. 2,800 random words and 40 rectangles (18,730 bytes): base finishes at 952,262 units, the subject stops at 1,005,966. The critic counted 438,984 late reads there. Base and subject both refuse that pattern later on emitted size. Rewrite after F1.

### F9. The K194 memory cell no longer guards its defect. FIX-NOW, trivial. (CHECKS-5) Verified

tests/thread/run_compile_stack.sh, 200 alternatives under a 192 MB cap: base 119 MB, subject 18, S4793 19, S4813 113. Nothing reaches the cap, and the comment still says 121 MB. Fix: lower that case's cap to about 64 MB and add the suite to S4813, or delete the case as covered by section 1f.

### F10. The head of an alternation joins a growing class, uncharged and cubic. PLAN, with K160. (COMPLEXITY-5) Partly verified

Old, and the same in base. The coordinator's whole compiles at 500 / 1,000 / 2,000 branches, forced to the VM, match base's instruction counts within 0.001%: 0.70 / 2.4 / 12.9 G. The cubic slope is the critic's measurement of the owner alone (x7.8 per doubling). It says the cause is `pcrec_cpset_add_set` scanning from the start for each interval. Add this second door to K160, so a fix placed only in the fold does not miss it.

### Small items

| id | what | from | disposition |
|---|---|---|---|
| F11 | comments: the NOT CHARGED list lacks false matches, head unions, the width loop and the per-round tables; "no rule changes anything" is not exact, since a run already found is still factored; design §3.3 defines the work bound without the late reads; one over-long line | COMPLEXITY-7, IDENTITY-3, -4, -5 | DOC |
| F12 | `anf_own` and `was` have no effect today: removing both gave 0 differences over 7,804 generated patterns. Remove them, or call the copy defensive | CHECKS-8, IDENTITY-2 | NOTED, main's choice |
| F13 | the header of section 1f says the stair costs 0.4 s (the critic reads 0.84 to 0.87); S1880's header names a function that is gone | CHECKS-6 | DOC |
| F14 | the stair's 4 s CPU budget may be thin on a slow loaded box; not tested there | CHECKS-7 | NOTED |
| F15 | span walks over branches passed without a comparison stay uncharged: linear per fold, old, and listed in the code | COMPLEXITY-6 | NOTED; its width-loop half is cured by F1's fix |
| F16 | the subset-element budget may leave work uncharged in the same way; confounded, not confirmed | COMPLEXITY-8 | PLAN, one measurement |
| F17 | S4793's plant corrupted memory | CHECKS-2 | DONE in 3367a25bc. The critic's build of the corrected plant is still caught by the stair (677 MB, verified) |

## The tested repair

`review/proto_fix.diff` holds F1's two parts, F3's two parts and F4's buffer. It is a prototype: the comments are not updated and no suite was run.

- Growth: the tables above. The 200-round pattern falls from 401 to 98 MB; the stair at 600 stays at 216 MB.
- Trees against base: 8,000 patterns of the kit's fuzzer (46,493 owner calls) and 10,340 of the critic's generator, 0 mismatches. 167 of the latter were refused before the owner ran.
- Not run on it: the corpus, the test suites, pcrec-bench.

## PROBED-AND-HELD

- **Corpus identity.** 6,264 patterns in both encodings, 12,528 compiles each of base and subject at the default engine: exit code, C text and messages identical in all. The dual compiler (both algorithms in one process) saw 4,993 owner calls there, 0 mismatches.
- **Generated patterns.** The critic's generator covered staircases past the depth bound, kept groups at front, middle and back, long branches, many widths, denied rules and wide UTF-8 classes. 0 mismatches and no write to a published node. The same generator does see planted faults. Not reached: lists over 319 branches, except 12 files; nothing inside lookbehind bodies, which this pass does not enter.
- **Claims that hold.** 1,415 rectangles stay inside the limit and 1,416 do not. The stair at 600 falls from 2,506 to 216 MB with the same refusal.
- **Sabotage rows.** Each of the eight is seen by the check it names, and none is redundant (critic's runs).
- **Shard table** on the branch: every row once. **Section 1f** is about 2.5 s in all and needs no pool.
- **docs/spec** needs no change: §2.6 of tuning.md says only that the work is bounded and the rest stays as written.

## For the merge

- Against main 204ef508c, tests/ci/cloud_mech_shards.tsv and tests/resource/CLAUDE.md conflict. Regenerate the shard table.
- tests/resource/run_resource_tests.sh merges without a conflict but then has **two sections named 1f**. Rename the lane's, and every row header that cites it.

## Freeze drift

Main moved from 966242d7a to 204ef508c: r284, the walk fixes of r282, and ruling D219. None touches altnf.c or a ruling used here. lane/altbound is still at 3367a25bc.

## By-id completeness

COMPLEXITY 1 F3; 2, 3 F1; 4 F4; 5 F10; 6 F15; 7 F8 and F11; 8 F16. IDENTITY 1 F8; 2 F12; 3, 4, 5 F11. CHECKS 1 F2; 2 F17; 3 F6; 4 F7; 5 F9; 6 F13; 7 F14; 8 F12. F5 is the coordinator's.

## Lessons for the guide

1. A work limit's unit must be priced against the cost of giving up, not only against the cost of the loop.
2. "New in the subject" needs an attack built for the base as well: a witness crafted against the new hash says nothing about the old one.
3. An algorithm replaced under an identity claim needs answer witnesses for its new decisions; cost witnesses do not see a wrong tree.

## Rulings (manager, 2026-12-22)

**Not landed. A fix lane, altboundfix, starts from the tested repair; the subject lands after it, with its own checks.** All proposed dispositions are accepted except as said here.

| id | ruling |
|---|---|
| F1 | FIX-NOW, accepted as proposed in shape, not in its number. A pattern that base compiles cheaply must not be refused to save a tenth of a second. The divisor 16 is not taken as given: the lane measures what one late branch read costs against one unit of the work the limit was set for, and prices it by that ratio. Every row of F1's table must give base's output, **8,000 rectangles included**, unless that lets the late reads alone pass 2 s of CPU at some size; then the lane keeps the price that holds 2 s and names the first refused size. The bound of K198 (20,000 branches with 400 widths) must still hold. |
| F2 | FIX-NOW, first. Three patterns and three sabotage rows. |
| F3 | FIX-NOW: 64-bit key and the charge together, never the charge alone. |
| F4, F6, F7, F9 | FIX-NOW. F9: lower the cap; the suite is added to S4813's row. |
| F5, F8, F11, F13 | DOC, in the same lane, after F1's numbers are final. |
| F10 | PLAN: the second door is added to K160's entry (done with this record). |
| F12 | Remove `anf_own` and `was` if reading shows they can never protect a published node; otherwise keep them and say what they protect. Zero differences on a generator is not that proof. |
| F14, F15 | NOTED. |
| F16 | PLAN: one measurement, noted at K200. |
| F17 | Done. Its row is run again on the final code. |
| the worklist for F1's rest | Not opened unless a size stays refused after F1. |

**Process changes:** the three proposed are taken (CPLX-8, CPLX-9 and BR-23 of the critic skill).
