# complexity

## Findings

Evidence: R/complexity: `gen.py` (patterns), `p/` (them), `mk.sh NAME ALTNF_SRC TREE` (builds `bin_NAME` with `wrap.c`: user instructions, work units and peak memory of each `pcrec_altnf` call), `r.sh BIN PAT [args]`. Prototype `alt_haw.c` (`haw.diff`, 57 diff lines) = parts h + a + w below. "Minstr" = the largest single owner call.

### COMPLEXITY-1 CONFIRMED (speed; NEW in SUBJECT; effort small) the additive key hash can be collided on purpose, and the chain walk it causes is not charged
altnf.c:379 (key = sum minus one term), :472-473 (`anf_drop_dups`), :525-526 (`anf_merge_pass`: a false key match `continue`s before any `anf_tick`). A branch's sum is a plain 32-bit sum of independent position terms, so two 4-letter blocks of equal sum exist at every offset (found by exhaustive search in gen.py), and k such blocks give 2^k lowercase words of ONE sum. All share one chain in `drop_dups`, and still collide in every pass: cost n^2 x w. BASE hashed the key in sequence and does not collide on these.

| `r.sh subj|base colK` (byte mode, defaults) | bytes | SUBJECT Minstr / process CPU | BASE Minstr / CPU | work units (both) |
|---|---|---|---|---|
| 1,024 words | 42 K | 2,652 / 0.18 s | not run | 126,697 |
| 2,048 | 92 K | 11,520 / 0.87 s | 257 / 0.05 s | 274,130 |
| 4,096 | 201 K | 49,722 / 4.4 s | 631 / 0.11 s | 589,499 |
| 8,192 | 434 K | 213,388 / 29.4 s | 1,356 / 3.4 s | 1,007,028 |

x4.3 per doubling; output identical to BASE. Control, 4,096 random words of the same width: SUBJECT 42, BASE 221. So the limit does not bind, and the change opens the class K198 closes.
Fix: charge 1 per false match in both loops (part h). 4,096 words: 49,722 to 416 Minstr. The charge alone then gives those lists up (n stays 4,096, BASE folds to 1), so also widen the sum to 64 bits, which makes collisions far dearer to build (NOT prototyped); the charge is the bound, the width is not. General form: a loop whose length depends on a hash charges its false hits.

### COMPLEXITY-2 CONFIRMED (size, answer unchanged; effort small) the third-sweep charge bills widths that can never fold, so a small cascade beside ordinary long branches loses its merge
altnf.c:586. The charge is live x w for every width in every sweep, whether or not that width has any two branches sharing a key. The K198 entry's "a cascade of 1,416 or more rectangles (about 22.6 KB)" is not the smallest case.

| pattern (`-e utf8`) | tree | list after | work | output |
|---|---|---|---|---|
| 100 rectangles + two 12,000-letter literals (25.6 KB) | SUBJECT | 102 to 15 | 1,000,031 | 117,563 |
| | BASE | 102 to 3 | 113 | 109,979, but 119,340 Minstr per call, 30 s CPU |
| | prototype | 102 to 3 | 4,913 | 109,979, BASE's hash, 3.7 Minstr |
| 100 rectangles + 1,000 random 25-letter words (27.6 KB) | SUBJECT | 1,100 to 1,017 | 1,002,757 | 396,548 |
| | BASE | 1,100 to 27 | 16,054 | 464,840 |
| | prototype | 1,100 to 27 | 20,854 | 464,840, BASE's hash |

(The second pair's output is larger when merged: the size cap picks another form. The point is the lost merge, not the size.)
Fix (part w, about 10 lines): a pass notes whether any two branches had equal keys; a width that ran a full sweep with none is dropped from later sweeps. Sound: keys of width w change only by a fold in w, and a fold needs an equal pair. The owner call also gets cheaper: 54 to 10 Minstr for the words, 77 to 3.7 for the literals.

### COMPLEXITY-3 CONFIRMED (speed and outcome; effort small, needs a ruling on the value) giving up a pure cascade costs far more than finishing it
| rectangles (`cascN -e utf8`) | BASE | SUBJECT | reads / 16 (`bin_hawz4`) |
|---|---|---|---|
| 1,500 | compiled, 176,798 B, 0.01 s, 7 MB | compiled, 188,589 B, 0.50 s, 30 MB | not run |
| 2,000 | compiled, 0.02 s, 8 MB | REFUSED after 3.6-3.8 s, 109 MB | compiled, BASE's hash, 0.02 s |
| 3,000 | compiled, 0.04 s | REFUSED after 8.1 s, 153 MB | not run |
| 4,000 | compiled, 0.07 s | REFUSED after 9.2 s, 166 MB | compiled, BASE's hash, 0.06 s |
| 8,000 | compiled, 0.37 s, 13 MB | not run | REFUSED after 10 s |

Is the unit fair? Per unit it is of the same order: a charged read costs about 55 instructions (54.0 M for 978,599 units), the adjacency tests of the `skip` family about 33. What is wrong is that 1,000,000 units is only about 55 M instructions, some 10 ms, and it now decides whether a pattern compiles. Dividing the read charge by 16 caps this loop near 900 M instructions (casc8000: 862). Better general form: a worklist that re-reads only what a fold changed (the widened head's keys at the other positions, and the spans the dead branch opened); NOT prototyped, because the declared sweep order must be kept.

### COMPLEXITY-4 CONFIRMED (memory; ADDED by SUBJECT over BASE; effort small) the per-width tables are allocated again for every list and every round
altnf.c:569-570: `at` and `cnt`, 8 bytes x the longest branch, from the arena at each `anf_merge`. BASE's `has` was 1 byte x the same. Rounds can be forced (`gen.py rounds R B`: each round's S result enables the next round's P), so memory is rounds x longest branch.
SUBJECT, R = 50 / 100 / 200 with one literal of 1,000 R letters (55 / 117 / 265 KB): the owner call raises peak memory 20 / 81 / 317 MB, x4 per doubling; without the literal at R = 200, 6 MB. Work 243,405 at R = 200, so the limit does not see it. BASE did not finish R = 100 in 25 s, so it is slower there and its memory was not measured.
Fix (part a): one buffer kept in `AnfRun`, cleared per merge. R = 200: whole-process peak 410 to 100 MB.

### COMPLEXITY-5 CONFIRMED (speed; pre-existing; NOT in the NOT CHARGED list; effort: with K160) the adjacency head of an alternation unions a growing class, cubic and uncharged
altnf.c:244-252 through `pcrec_ph_alt` (src/facts/desc.c:351) and `anf_cls_union`. `xa|(?:A1b|A2c|A3b|...)|xb`, Ai distinct characters, `-e utf8`: 500 / 1,000 / 2,000 inner branches (14 KB at 2,000): 177 / 1,373 / 10,823 Minstr, x7.8 per doubling, with 507 / 1,007 / 2,007 units charged. BASE the same at 1,000 (1,373). It is K160's cost (a plain character list: 178 / 1,377 / 10,836) reached through a second door, so a K160 fix placed only in the fold (:533) misses it. The cause is one level down: `pcrec_cpset_add_set` (src/core/cpset.c:165) inserts one interval at a time, each scanning from the start, so ONE union of k intervals costs k^2. Fix: a sorted merge in `pcrec_cpset_add_set` takes a whole power off both doors; then charge the intervals read. Not prototyped.

### COMPLEXITY-6 CONFIRMED (speed, small; pre-existing) two linear-per-step walks the limit does not see
- `anf_reach`'s span walk (:425) over branches passed on row 2 with no comparison (`p{2}`: head of height 0) is listed as not charged. 900 folds across 20,000 / 40,000 / 80,000 of them: 638 / 1,243 / 2,454 Minstr per call. BASE 1,282 at 40,000. Charging 1 when h = 0 (part z): 2,454 to 112 at 80,000, but the merge is then given up.
- The width loop (:580) steps over every width up to the longest branch in every sweep; NOT in the list. 1,400 rectangles + one literal of 100,000 / 200,000 / 400,000: 692 / 1,329 / 2,605 Minstr. Part w walks only widths with two branches: 2,605 to 83.

### COMPLEXITY-7 CONFIRMED (doc) the NOT CHARGED list (:62-66) is incomplete
Missing: false key matches (1), the unions a HEAD builds (5), the width loop and the 16-slot minimum map clear per pass (6), the per-width tables of every round (4). Known_issues K198's "GIVES UP EARLIER" needs finding 2's cases.

### COMPLEXITY-8 SUSPECTED (design) the K198 class in another limit: the subset-element budget
There is no other `PCREC_MAX_*_WORK`; the nearest are `PCREC_MAX_SUBSET_ELEMS` and `PCREC_MAX_AUTO_DFA_ELEMS`. They charge elements interned, while the step loop pays states x byte classes x list length. `--engine=dfa`, `^(?:zz(?:K two-letter tails, each led by its own byte)|(?s:.){0,N}y)`: at N = 1,000, K = 1 costs 167 M and K = 100 costs 2,204 M whole-process instructions; at N = 2,000, 550 and 4,250. CONFOUNDED: the emitted table also grows with K, and the charge's total was not printed. Read in the code: `intern` returns an existing state before it charges (src/ir/dfa.c:2942 is after the lookup), so a step that lands on a known state charges nothing there. To confirm the size of the effect: print `cx->subset_elems` for both and profile the step loop. The factor is at most 256 (byte classes), so it is a constant, not a growth rate. I did not survey the other limits' loops one by one.

### Bounds read from the code (n branches, L text, W longest branch, S sweeps, D = 64 depth)
| loop | bound | charged? |
|---|---|---|
| describe :345, first two sweeps | L per list per round | no |
| `drop_dups` :467 | n expected, n^2 x compare on collisions | no (finding 1) |
| pass :519, map clear :445 | live + 16 per (width, position) | live from sweep 3; clear never |
| `anf_key_eq` :387 | w per true match; at most about n log n (branch, position) pairs per sweep have a neighbour | no; by argument, not measured |
| `anf_others` :501 | n per width per sweep | from sweep 3 |
| sweeps :577 | about n / 2 in the cascade | through the reads |
| width loop :580 | W per sweep | no (6) |
| `anf_reach` :425 | n per attempted fold | only compared branches (6) |
| fold union :533 | k^2 per fold, k intervals | no (K160) |
| head :225 | union over the branch's alternations | no (5) |
| P / S compares :699, :707, :734, :741 | elements compared | yes |
| rounds :764 | one per P or S change | n per rule per round; not the re-describe or the tables (4) |

## PROBED-AND-HELD
- A plain cascade of 1,000 and 1,400 rectangles: SUBJECT folds whole, and at 1,000 its hash is BASE's at half the owner's instructions (28 against 58).
- P recursion on the kit's stair and mstair at 300: 52,715 and 104,390 units, no growth run made here.
- Rounds without a long literal: 1.0 / 3.4 / 12.4 Minstr at R = 50 / 100 / 200 (text itself is quadratic in R).
- The mixed-width `skip` family gives up on the limit in both trees at 1,000 / 2,000 / 4,000 (about 1,010,000 units), as designed.
- Prototype `haw` against SUBJECT on 15 kit patterns of about 300 branches (6 rand, 6 digits, stair, mstair, widths): same units, same output hash, 15 of 15. No corpus or fuzz run was made of it.

## End
CRITIC COMPLETE
