# checks

Method: R/checks/f1.sh runs section 1f verbatim (extracted from the script) on any binary. 44 single-edit mutants of altnf.c (R/checks/m/NAME.c, made by mut.py), each compared in one process with the subject's owner (trees and stamps) over all .rxt patterns that reach the owner (2,383 of 6,264 corpus patterns, byte and utf8; 8 slow ones left out), tests/altcls + altnf_lowering .rxt, patterns.txt, the run_altcls stamp patterns, and 7,500 random patterns. Control: the unedited owner gives 0 differences. "Unseen" = equal trees and stamps on every corpus pattern AND section 1f green (all rows below were run through 1f). Two suites outside this population (fuzz, bench) were not run.

## Findings

### CHECKS-1 CONFIRMED, answer, effort small: three one-line slips that give WRONG ANSWERS are seen by no check
Each mutant: 0 differences on the corpus, tests/altcls, patterns.txt, the stamps; section 1f all PASS. Compiled with gcc and run; python `re` agrees with the subject each time.
| mutant (src/opt/altnf.c) | pattern | text | subject | mutant |
|---|---|---|---|---|
| `part_cat_all`: `anf_seq_part` opens the front group and drops what follows it (`return in;` for every n, not only n == 1) | `a(?:bb)cab\|ab` | `abbcab` / `abb` | 0-6 / 0-2 | 0-3 / 0-3 |
| `counted_sticky`: `anf_others` keeps the counts of another width (`if (m->counted) return`) | `ab\|a\|ad\|c` | `ad` | 0-1 | 0-2 |
| `head_first_only`: `anf_seq_head` reads only the first element | `c\|ac?\|a` | `ac` | 0-2 | 0-1 |
All three sit in code this change adds (the opened window, the cached counts, the head over elements). The new `catgroup` case covers only a group that stays BEHIND another element, not one that comes to the FRONT.
General form: a new decision in the rewrite gets its own answer witness, not only a cost witness. Fix: add the three patterns with these texts to tests/altcls/altnf_rules.rxt and patterns.txt, and one sabotage row for each. A generated differential (R/dual/fuzz style) found all three in seconds; none is in the tree.

### CHECKS-2 CONFIRMED, maintenance, effort trivial: S4793's plant corrupts memory instead of planting only its defect
The row's edit is `anf_heads_init(cx, t, nm)`. `prev`/`key` are then sized `nm` (branches of one width) but indexed by `j`, a LIST index up to `n`. Both cascade arms of 1f die by SIGSEGV (rc 139, 5 of 5 runs), and any red there is for that reason. The stair and mstair arms do catch the named defect (memory kill at 609 and 626-654 MB). With `anf_heads_init(cx, t, m->n)` the cascades are clean and stair/mstair are still killed (609 / 639 MB). Fix: write `m->n` in the row's SAB_AFTER.

### CHECKS-3 CONFIRMED, size, effort trivial: the 512 MB ceiling lets half of K197 back in
Mutant `part_copies` (`anf_seq_part` copies the arrays at every split instead of a window, the class K197 names: "copy what they could share") peaks at 464 MB on stair and mstair (subject 216), PASSES 1f and the corpus. Fix: a ceiling of its own for 1f, about 320m (1.5x the subject; S4793's 609 MB is still well over). `K7_MEM` is Section 1's number and is not measured for this section.

### CHECKS-4 CONFIRMED, size/doc, effort small: no check guards "the first two sweeps stay free"
K198 records that charging from the first sweep "made an ordinary-looking 90 KB alternation give up its merge". Mutant `late1` (`sweep > 0`) does this again: stair 300 with --engine=vm emits another program (371,717 to 374,282 bytes, other hash), while the corpus shows 0 differences and 1f passes (cascade 1400 leaves 0, cascade 1500 leaves 510). Fix: an arm on stair 300 that reads the ALTCLS stamps or the branch count, with a row planting `sweep > 0`.
Not told apart by any check, and harmless on what I ran: `late2`, `late4` (cascade 1500 leaves 501 / 489 instead of 495; stair 300 unchanged), `others_free` (the count's own charge, 495).

### CHECKS-5 CONFIRMED, maintenance, effort small: the K194 MEMORY cell in run_compile_stack.sh guards no single defect any more
Cell m6 (200 alternatives) under a 192 MB cap, peak MB: subject 19; base (K197 not fixed) 120; S4793 19; S4813 113; S4815 18; S4816 18; `part_copies` 29. No row or single edit reaches 192, and no sabotage row names it. Its comment still says 121 MB. Fix: lower this cell's cap to about 64 MB, so it catches the base shape and S4813 (add compilestack to S4813's suites), or delete it as covered by 1f; correct the figure either way.

### CHECKS-6 CONFIRMED, doc, effort trivial: two stale figures/names
(a) Section 1f's header says stair costs 0.4 s; it reads 0.84 to 0.87 s in repeated runs (7,642 M instructions); mstair is the 0.3-0.4 s one (3,696 M). (b) S1880's header names `anf_in_key`, which no longer exists; the plant now edits `anf_key` and `anf_key_eq`, two places, and the header says "the one key predicate".

### CHECKS-7 SUSPECTED, speed, effort trivial: stair's CPU margin is thin on a slow loaded box
0.86 s of 4 s is 4.6x here. The script's own notes put ubuntubudu at 2.3-2.6x slower and CPU inflation under a loaded `make -j` above 2x, together about 4.4 to 4.5 s; the load guard excuses only load/nproc over 2.0. To confirm: 1f on ubuntubudu beside `make -j12`. Cheap relief: 6 s keeps S4815 (11.9 s here) and S4816 (8.3 s here) over the line, and S4816 is also caught by a count.

### CHECKS-8 CONFIRMED, maintenance, low: `anf_own` copies for nobody
Mutant `own_dropped` (no copy, `dirty` still set) gives equal trees and stamps on the whole corpus and on 210,000 owner calls of random patterns, and passes 1f. The windows of one branch taken by a split do not overlap the part read afterwards, so no shared array is read after a fold writes it. No row can be planted there today. Either say in the comment that the copy is a guard for later callers, or drop it (one copy of a branch's arrays per folded branch per list).

## PROBED-AND-HELD

Section 1f, each row on its plant (CPU is user time; dev box, load 6-14 on 16 cores). Budget 4 s, 512 MB.
| row | arm that sees it | plant | subject |
|---|---|---|---|
| S4813 | stair memory | 2,388 MB | 216 MB |
| S4814 | mstair memory | 2,392 MB | 216 MB |
| S4793 | stair, mstair memory | 678 MB (sampled 609-654, killed 4 of 4) | 216 MB |
| S4815 | stair, mstair CPU | 11.9 / 11.5 s | 0.9 / 0.4 s |
| S4816 | widths CPU, and both cascades by count (refused, `?`) | 8.3 s | 0.13 s |
| S4817 | cascade 1500 by count | 0 left | 495 left |
- Every row is seen by the check its header names, and no two are redundant: S4813 and S4814 each redden one arm only; S4793 and S4815 use stair for memory and for CPU separately. All refusals are the VM's node limit, as the section demands.
- S1880 still plants its defect and tests/utf8/altnf_lowering.rxt sees it: `(?i)β` on `cf 90` no match (expected 0-2), on `ce 90` match (expected none). It also breaks `aba` in `aaa|aab|aba|bba`.
- S1889 still plants its defect and altnf_rules.rxt sees it: `(?:a|ab)c|(?:a|ab)b` on `abc` gives 0-2 (expected 0-3); FACTORED 4 for 3.
- All 14 rows on altnf.c: SAB_BEFORE matches exactly once in the subject.
- cloud_mech_shards.tsv: the 8 rows once each; no duplicate; 1,844 rows for 1,844 sabotage files.
- Section 1f should NOT be pooled: five compiles, about 2.5 s of wall in all, in a suite of about 300 s; a pool would only add noise to its CPU budgets.
- Seen by the corpus or the altcls checks: wrong element window, stale node, `live < 3`, no duplicate drop, position order, first or last width skipped, span one short, width ignored in the counts, head read in reverse, EMPTY not mergeable, group front not opened (one corpus pattern only), prefix/suffix cut at one element (stamps).
- Seen by section 1f's cascades (the hash updates also by one corpus pattern's stamp, except the first): hash sum not re-added, sum or position hash not updated after a fold, one sweep only, charge halved, charged once per width, charged from sweep 51, work limit ignored, counts never cached, copies on every fold.
- Unseen but harmless: three only make the owner fold less or in another order: `part_ph_off` (hash window offset: fewer folds, 2 of 40,000 random patterns), `latest_head` (another fold order), `two_sweeps` (the rounds make up for it). Equal results: `span_long`, `others_dead`, `past_refusal`, `mix_noplace`, `tree_uncached`, `describe_rehash`, `clear_n_always`.

## End
CRITIC COMPLETE
