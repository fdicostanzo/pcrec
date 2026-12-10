# CRITIC simulate: r128 minfast

## Findings

### SIMULATE-1: the split rule's text omits the ALL-MARKED case; the natural reading overflows the caller's storage (CONFIRMED in the model; design)
- Where: R/subject/min_fast.md:97 (`pcrec_partition_split`: "marked part splits off; the SMALLER part takes the new index") and :94 (`pcrec_partition_words(n)`: "ints of storage for n elements").
- Text: says nothing about a touched block whose EVERY element is marked. Read literally, the marked part "splits off" and the (empty) unmarked part is the smaller, so it takes the new index: an EMPTY block. [Val12]'s `split` (and every correct implementation) tests `j == P[s]` and only clears the marks.
- Repro: `python3 -I /var/tmp/pcrec-pcrec/scratch/crit-minfast/simulate/model.py small` (variant `allm=False`, counted as naive_*). Exhaustive n=3, ncls=1, every EOL/END view, every initial partition: 1,310,720 machines; the naive split leaves an empty block on 1,310,720 of them and pushes the block count PAST n (states) or m (transitions) on 1,306,624 (n=2: 13,122 of 13,122). The final canonical partition is still right (canon skips empty blocks; 0 mismatches), so the defect is silent in an answer check and shows up as an out-of-bounds write into `first/past/nmark` sized for n blocks (the words function's natural bound), or as unbounded growth of the cord partition (every cord-processing round on a fully marked cord adds one).
- Every all-marked event is normal, not adversarial: the cord partition starts as one block per label and the very first label-l cord of a total column marks every state.
- Fix shape: one sentence in the split contract: "a block with every element marked does not split (its marks clear)", plus a B1 unit test (refine_by with the block's whole membership leaves `nb` unchanged) and the words function's bound stated as n blocks (needs the no-empty-block invariant). Effort: one line of text. Blast radius: the primitive's storage contract, both callers (B2 minimize, B3 refine_by: refine_by with a set that covers a whole byte class is the COMMON case).

### SIMULATE-2: the cord partition's storage bound also needs "empty labels make no cord", which the text does not say (CONFIRMED by arithmetic + model; design/size)
- Where: R/subject/min_fast.md:60 ("Cords start as 'all transitions with this label'"), :101-108 (`nlabel`, labels 0..nlabel-1), :94 (words for n elements).
- The prototype skips a label with no transitions (`if (lab_start[a] == lab_start[a + 1]) continue;`, vl_prototype_block.c) and sizes C's block arrays m+1. The text creates one cord per label 0..nlabel-1. A column no state defines (a byte class reached by no state; or an op-list label interned but unused, the op-list seam :126) gives an EMPTY cord, and the nonempty cords alone can reach m (all states distinct: every EOL self-loop ends in its own cord), so cords = m + (#empty labels) > m: an overflow of an m-sized array, same class as SIMULATE-1.
- Fix shape: state "a cord is a NONEMPTY label class; nb <= m" in the contract (or size C by m + nlabel). One line. Blast radius: `pcrec_refine_coarsest` only.

### SIMULATE-3: `pcrec_partition_mark`/`refine_by` must state (or guard) "each element at most once per split", and `PcrecRefineIn` "at most one transition per (tail, label)" should be CHECKED in B1 (CONFIRMED in the model; maintenance/answer-latent)
- Where: R/subject/min_fast.md:96-98, :101-103.
- [Val12]'s `mark` and the prototype's `RP_MARK` do NOT test "already marked": they rely on every cord holding at most one transition per tail, which holds only because the input is a FUNCTION. Repro (model): a 4-element partition, `mark(2); mark(2); split()` with the unguarded mark gives blocks `[0, 1, 1, 0]`: element 1, never marked, is split off with 2. Silent wrong partition, no crash.
- The text calls the input "the labelled partial function given as m transitions" (:102), but the API is four raw arrays meant to be fed from a literal (B1, :113) and by future callers (refine_by sets, the checker's fourth call kind :122, the op-list seam :126). A duplicate member in a `refine_by` set, or two same-label transitions from one tail (an NFA, or an op-list interning bug), corrupts the partition instead of failing. My design-text model and C transcription use the guarded form (`if (loc[e] < first+nmark) return;`, one compare), which costs nothing measurable.
- Fix shape: write the guarded mark into the contract (or state the precondition and have B1's literal test + a debug assert check it). Effort: one line. Blast radius: both callers and every later one.

### SIMULATE-4: text vs prototype divergences, all answer-neutral (CONFIRMED; doc)
Diffed after the model was written (model.py and simchk_funcs.c predate my read of vl_prototype_block.c):
1. **Tie** ("the SMALLER part takes the new index", :97): the prototype gives the new index to the MARKED part on a tie (`M[s] <= P[s]-j`). Either choice is a valid "smaller half" (Hopcroft's argument needs only "new index <= half"); both ties run in the model with 0 mismatches. Recommend the text say "on a tie, the marked part" so B1's literal test pins one numbering of intermediate blocks.
2. **All-marked block**: prototype clears marks without splitting; text silent: SIMULATE-1.
3. **Initial partition**: prototype counting-sorts Moore's first-occurrence KEY ids into blocks 0..k-1; the text refines one block by the accept-bit sets (:67). Different block 0, same set partition; processing from block 1 is right for either (model: k-block inits incl. singleton and all-in-one exhaustively; C: 510 real calls with > 2 initial blocks, 230 tagged, 3,025 with natoms > 1, all equal to Moore).
4. **END label**: prototype keeps `has_end`; text always includes END (:73). The END-always form is answer-identical on every model case and on all 15,045 real calls (READINGS T4 is thereby tested here, not only argued).
5. **Empty-label cords**: prototype skips; text silent: SIMULATE-2.
6. **Double-mark guard**: neither the prototype nor [Val12] guards; text silent: SIMULATE-3.
7. **Processing start**: both start cords at 0 and blocks at 1 (:67); a block start of 0 is also exact (model, variant bstart=0), only slower.
8. **Mark bookkeeping**: the prototype shares one `M[]` count array and one worklist between B and C (sized max(n,m)+1); the text gives each partition its own `nmark`/`touched`. Answer-neutral (each mark phase is closed by its split before the other partition is marked); the text's form is the safer one for a shared primitive.
9. **Canonical numbering**: prototype hands B's raw block ids to the kept rebuild, which ranks by lowest member (`seq`); the text ranks inside the primitive (`pcrec_partition_canon`). Same output, compared directly in the C check (canonical arrays element-for-element, not just counts).

## PROBED-AND-HELD


**Answer to the ONE question: YES.** Built from the TEXT (with the all-marked guard SIMULATE-1 adds), the primitive produces exactly Moore's final partition, numbering included, on every machine I could build: 0 mismatches out of ~13.9M model runs and 15,045 real minimize calls.

**(a) Model** (`simulate/model.py`, python3 -I; written before I read the prototype). Three checks: Moore (minimize.c's loop as written, keyed first-occurrence init, `has_end` column), an independent greatest fixpoint over state pairs (n <= 40), and the design form (bit-set init built through the primitive; ALWAYS EOL + END labels, with views resolved as minimize.c resolves them: eolvar -1 = self, endvar -1 = the EOL target; Val12 loop, blocks from 1, cords from 0; lowest-element canon). Run three ways: tie = marked, tie = unmarked, block start 0. Compared as canonical arrays.
| set | machines | runs | mismatches |
|---|---|---|---|
| E1 exhaustive n=1,2, ncls=2, every tr incl. -1, every EOL and END view, every initial partition | 13,138 | 39,414 | 0 (pairs agree) |
| E1 n=3, ncls=2, views self, every initial partition | 20,480 | 61,440 | 0 (pairs agree) |
| E2 n=3, ncls=1, every view, every initial partition | 1,310,720 | 3,932,160 | 0 (pairs agree) |
| E3 n=4, ncls=2, every tr, 4 inits (all-in-one, singletons, alternating, last-alone) | 1,562,500 | 4,687,500 | 0 |
| E4 n=5, ncls=1, every tr, all 52 initial partitions | 404,352 | 1,213,056 | 0 |
| E5 n=6, ncls=1, every tr, 3 inits | 352,947 | 1,058,841 | 0 |
| E6 n=4, ncls=1, every tr x every EOL view x 3 END shapes x 2 inits | 2,343,750 | 7,031,250 | 0 |
| R1-R3 seeded random (1/2/3), n 1-200, ncls 1-4, density 0.2-1.0, chains/periodic-accept/random, 30% tagged accept values over 2 atoms, 40% random views | 23,300 | 69,900 | 0 (pairs agree, n <= 40) |
Model witness size: min n=1, max n=200. A NAIVE split (no all-marked guard) also gave the right canonical answers, but made an empty block on every machine and overflowed n/m block storage on ~99%: SIMULATE-1.

**(b) Real machines: a self-checking binary** (`simulate/pcrec_simchk`; source `simulate/minimize_simchk.c` = review-tree minimize.c + `simchk_funcs.c`, my C transcription of the TEXT, + `simchk_block.c`, linked with `$K/relink.sh`). After Moore's loop, it runs the design form on the same `Dfa` (bit-set init, always END, the Val12 loop, lowest-element canon), compares the canonical arrays element for element, logs one `SIMCHK` line per call to `$SIMCHK_LOG`, and `abort()`s on a mismatch or on a block count above n. Moore stays the output, so a mismatch surfaces as a crash (an asymmetric line in the sweep), and agreement as byte identity.
- Control (the check is not vacuous): `simulate/pcrec_sab`, the same binary with blocks processed from index 2, aborts with `SIMCHK MISMATCH` on 5 of 5 merging patterns (`(a|b)*abb` n=7, `x(ab|cd|ef)*y`, `(?:ab|ac|ad)+z`, `a(b|c)+d`, `(foo|bar|baz)+qux`).
- Sweep (ONE emit_sweep, under boxlock, review tree): self-check PASSED; real run c-default population 7,599, reach 7,023, **movers 0, asymmetric 0**; composition 468/38, movers 0; `emit_sweep: DONE rc=0` (66.4 s). `simulate/sweep_simchk.log`: **15,045 calls, 15,045 ok=1, 0 ok=0**; 1,279 merging, 230 tagged, 510 with > 2 initial blocks, 3,025 with natoms > 1, 62 with n >= 1000, max m = 238,556 transitions.
- **Real pool: min n = 2, max n = 27,706** (n <= 1 returns before refinement).

**Budget spent**: 1 emit_sweep (of 2); 17 single compiles (5 smoke + 5 control + the 7 sab/simchk checks above); 0 timing runs. Model runs were single-threaded python (up to 5 at once for about 5 min, no timing taken); one oversized run (n4views) I stopped myself with safekill.

CRITIC COMPLETE
