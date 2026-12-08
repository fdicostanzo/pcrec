# u3plan report: [CHECKERS] U3, the default flip, designed (2026-12-07, lane u3plan, opus)

Branch lane/u3plan from main 4a887001c. Design text and compile-side measurements only; no src/ change; NO timing run (see Bench).
The design of record is docs/design/checkers.md REVISION 8, section "U3: the default flip"; this report summarizes it and lists the owner's rulings.
REVISION 9 (lane u3rev9, review r190 applied) is appended at the end and SUPERSEDES this report's Plan, Bench, Policy options and Open rulings sections; they stay as rev 8's record.

## Summary

- PREMISE TRUE: the worktree build has `build/pcrec-harness`, and `--list-axes` lists `harness-only:--harness=product` (run U-0).
- OBSERVED MOVERS at 4a887001c (run U-1; lever vs default over census.py's population of 6,421 unique patterns): **520 VM -> DFA (514 corpus, 6 bench)**, no other engine move, plus **2 same-engine artifact movers** that stay VM but pay the lever's failed product build: `(?<=a{65535})x` and `(?<=(?:a{1000}){65})x`, compile x65 (60M -> 3.9G instructions), stamp `selected` -> `overflowed-dfa`. That is r161 rep 10's class (r175 GENERAL-4 item 1), found in the corpus. The 6 bench movers (syntax lka-neg, lka-pos, lka-nonatomic, lkb-neg; utf8 asr-lb-varwidth, asr-lb-neg) all get SMALLER artifacts.
- COST (runs U-3, U-4): over the 520, artifact bytes median x0.63 and compile instructions median x0.64; the population's total compile falls (2.38e10 -> 1.58e10). The tail: `(?<=\p{L})x` / `(?<!\p{L})x` under utf8 x17.4 / x16.6 bytes (692 KB / 665 KB), `(?<!x{300})c+` x5.19, `(?<=a{300})c+` x2.90; 82 movers compile slower (max x5.70). Largest charged work 188,414 elements.
- A FINDING FOR THE SIZE POLICY: reach (width) is the wrong proxy for the largest corpus growers. `(?<=\p{L})x` has reach 1 character; its growth is the class alphabet (28,800 forward table cells). A `w <= 32` admission misses it.
- BENCH NOT RUN: the harness of record is pcrec-bench's `quick`. It writes into the pcrec-bench tree, which my scope forbids. I told the manager at once. The run is designed (cells, arms, verdict rule frozen before data). The rev-end arm, the large-reach find-all cell and the grower cells have NO bench pattern; that gap is named as a bench request.
- POLICY: three options with counts, recommending P3 `budget-row` (one row, two limits: charged work + emitted bytes; decline to TODAY'S artifact). DENY: `-fno-lookaround-dfa` proposed; its tier (public/internal) is the bench's verdict. ISLAND WORDING: a rewrite that mirrors today's default refusal.

## Plan

The ordered build steps (checkers.md REVISION 8, "The build steps, in order"; each names its binding check, abi/identity event, spec hunk and carried rows):
0. Prerequisites, no code: (a) the D193 re-count by a SEPARATE D27-style classifier lane at U3's base on emit_sweep's tuples. It must also predict the same-engine artifact movers, unless the policy makes them non-movers, and the ENG_ATTEMPT-declined population. (b) The size policy ruled; with it, PROJECTION-NONMONOTONE's "before a default flip" clause is answered. (c) The bench run with the LEVER as the moved arm, which decides the deny's tier before anything is built.
1. Remodels whose trigger is the flip, each answer-free and default byte-identical: FOLD-FAMILY (3) ONE-LEVER (lever and deny become one axis cell); FOLD-FAMILY (2) with DECLINE-KIND (the size decline is a COST kind, not a `PcrecDeclineSite`); SEED-FACT-ACCESSORS; PRODUCT-NODE-RECORD. Named as NOT fired: NESTED-LOOP-GROWTH, SEEDCOL-DEDUPE, PRIME-WALK-WIDTH, STEP-CHARGE-ALL.
2. The island wording (D174), lever-visible only until the flip; tuning.md §2.32 row 2's quote.
3. The size policy row, under the lever. Its decline is DECLINE TO TODAY'S ARTIFACT: re-lower with `product` denied, so the output is byte-equal to today's default and never takes the overflow ladder. Declined patterns are therefore non-movers (GU1). Pins are two-sided on the witnesses.
4. THE FLIP, the one mover: default admission and the deny; three-way oracle; K35 identity against step 0(a); the units table's binding checks (registry_check.c, ctxnode §3 + manifest, S342, the VM lookaround rows, the 87+~60 REACH population re-aimed); ONE abi bump (readers by grep, D76/D94; regen_pins.py); spec hunks found by grep (§2.32 rows/¶2/¶3/¶5, the new §2.55 if public, registry.md §6¶3b, RX_ENGINE values, the lookaround engine sentence, compliance annotations); carried rows closed.
5. After: the bench's PINNED re-measure at the new pin (an inbox ask by the manager).

## Bench

- Bench of record: pcrec-bench, `python3 -m pcrecbench quick --subbench S --pattern P --regime R --testee pcrec-local --trials 5 --pin 7 --store <scratch>`, run from a bench WORKTREE.
  - MOVED arm: `PCREC_BIN=/home/pcrec/projects/pcrec/worktrees/u3plan/build/pcrec-harness PCREC_LOCAL_FLAGS=--harness=product`.
  - VM TWIN arm: `PCREC_BIN=/home/pcrec/projects/pcrec/worktrees/u3plan/build/pcrec` (today's default is the VM-forced twin for every mover).
  - UNCHECKED: that the adapter passes `--harness=product` through every phase it compiles. A `--iters 1 --synthetic` smoke on one cell first.
- Cells: syntax `lka-neg`, `lka-pos`, `lka-nonatomic`, `lkb-neg` x {search_short, throughput, match}; utf8 `asr-lb-varwidth`, `asr-lb-neg` x {search_short, throughput}. 16 cell-regimes x 2 arms.
- Verdict rule (frozen before data): MOVED median > TWIN median + TWIN IQR -> SLOWER. An `inconclusive-spread` record is re-run once, then counted SLOWER. Any SLOWER -> PUBLIC deny, with the cell named in the spec; none -> internal deny.
- MISSING, named (no pcrec-side harness built): bench rows, with subjects at both sizes, for:
  - the 8 rev-end movers (all corpus-only: `(?<=ab)c*\z`, `(?<!ab)c*\z`, `(?<!b\n)c*$`, `[ab]+(?<=ab)$`, `[ab]+(?<!ab)$`, `c$|\Z\w(?<=\nb)$`, `-?(?:(?=)|)$`, `\w{1,2}(?:(?=)|)$`), with arms lever / lever + `-fno-rev-end` / VM;
  - the large-reach dense find-all cell `(?<=(?s).{R})x`;
  - the growers the ruled policy admits.
  The bench owns subjects (BD2), so this is an inbox request.
- Box at 23:0x: `scripts/loadshame --present` -> none present; `scripts/loadshame` -> QUIET, load1 1.46 (gate < 2.00). A run tonight is possible if the manager runs it or widens scope.

## Policy options

From runs U-1, U-3 and U-4. "Declines" is counted over the 520 movers plus the 2 artifact movers.

| option | declines (corpus) | witnesses | cost |
|---|---|---|---|
| P1 `reach-admit` (reach <= 32 chars, at admission) | 5 movers + both x65 rows | declines r161 and `(?<=ab{64})b*`; ADMITS `(?<!é)\w+` --ucp (767 KB) | misses the x17 `\p{L}` growers; 32 is a frequency-argued constant; 1 admission loss (`(?<=a{1,255})x`, x0.60) |
| P2 `size-decline` (over `--warn-emit-bytes` 250,000 -> today's artifact) | 2 (`\p{L}`) | declines r161 reps 1/2/5 and the ucp witness | no new constant; does not bound compile work: rep 10 and the x65 rows still pay the failed build |
| P3 `budget-row` (one row: charged work, e.g. 1,000,000 = 5.3x the corpus max, AND P2's bytes) | 2 by bytes + both x65 rows by work, cheaply | declines every r161 rep and the ucp witness; admits `(?<=ab{64})b*`, `(?<!x{300})c+` | one new constant, to be derived and confirmed (D198 (g)'s shape) |

- Recommendation: **P3**. It is the only option that bounds both measured risks on our own corpus. It lands the r161 family and the two x65 rows on today's artifacts, which answers PROJECTION-NONMONOTONE's flip clause without its open design question.
- No option proves "never slower". The deny's tier stays the bench's verdict under all three.

## Open rulings

For the owner:
1. `size-policy` — which bound the default product carries: P1, P2 or P3 (above). Recommendation: P3, with the work limit derived from the corpus maximum (188,414) and a stated margin.
2. `deny-spelling` — the public deny's spelling, if the bench makes it public. Recommendation: `-fno-lookaround-dfa` (bit 58; "a lookaround longer than one character stays on the VM"; the `-fno-anchored-dfa` form). If internal: `--harness=no-product`.
3. `island-wording` — the refusal for a multi-character lookaround beside a Unicode `\b`. Recommendation: `a word boundary over the Unicode word set needs the character-stepped DFA, which cannot read (?<=...) at pattern offset N yet; restrict the word set with (?aW) (pattern offset M)`. It mirrors today's default refusal of the same pattern and drops "checker product".

For the manager:
4. `bench-run` — tonight's D195 run: you run it from a bench worktree, widen a lane's scope to one, or owe it to a later window. Recommendation: run it tonight from a bench worktree; the box is quiet.
5. `bench-cells` — the inbox request for the missing rev-end, large-reach and grower cells. Recommendation: send it now, so step 0(c) is complete before the flip build.

## Runs

- U-0: the build (boxlock, nice 19, -j8) -> rc=0; `--list-axes | grep product` -> the lever row.
- U-1: `u3plan_evidence/movers.py` (PROCS 8, boxlock, nice 10). 6,421 patterns, 12,842 compiles, rc=0. Extract: `u3plan_evidence/movers_4a887001c.tsv` (the 522 rows that move).
- U-3: `u3plan_evidence/cost.py` -> `cost_4a887001c.tsv` (520 movers + 9 witnesses, perf instructions:u, rc=0). Reproduces fbmeasure's r161 figures within 0.1%.
- U-4: `u3plan_evidence/charge.py` -> `charge_4a887001c.tsv` (`PCREC_DFA_BUILD_TRACE=1`). The 4 r161 witness rows are VOID: the cost file's pattern column is truncated at 200 characters. E-4's figures are cited instead.
- Spot runs: the two x65 rows (default vs lever, perf + stamps); `(?<=ab)\bc` under utf8 --ucp, default vs lever refusal text.
- U-5: loadshame, both forms, recorded above.
- No `make test` owed: no src/, tests/ or .rxt change.

## REVISION 9 (lane u3rev9, opus, 2026-12-07): review r190 applied

Brief: review r190 (`docs/dev/reviews/2026-12-07-r190-u3design.md`), its findings F1-F26, the coordinator's [DFA-MIN-FAST] note and "Manager rulings" 1-4. Premise test: after `git merge main` (5262e49b3) the review file is present and names F1..F26 (F1-F24 and more): TRUE. Design of record: docs/design/checkers.md section "U3: the default flip (REVISION 9)"; design text and compile-side measurements only, no src/ change.

### Summary (rev 9)

- ONE re-scored population (R9-2): the 522 rows of U-1 (520 movers + the 2 x65 artifact movers) + 24 witnesses (r190 F1/F5/F6, the r161 reps, the lower bound's edge), D / L / N arms each into `{D,L,N}/art.c` (ruling 4), both ratios. N is a reference build with N1 at 1M elements: F3's "product column of N1's row" simulated by today's code.
- The unit that tracks the risk is TABLE CELLS (Spearman 0.83 vs the bytes ratio, 0.73 vs the instructions ratio); charge 0.23 / 0.22, width 0.22 / 0.17.
- THE LOWER BOUND (ruling 2): `LB = sum over live lookaround occurrences of (min count) x (body min width + 1)`, a proved lower bound on the attempt's cells (any automaton for a language of min word length m has m + 1 live states). Measured: declines the 2 x65 corpus rows + 4 constructed witnesses, 0 movers lost, their compile x65 -> x1.00. Side condition found by probe: a DEAD lookaround (`{0}`) builds no machine and must not count (`(?:(?<=a{40000})x){0}y` is `dfa` under the lever). The width FACT saturates to `[1,inf)` above ~6,000-8,000 and must not be read.
- COMPOSED FAMILY ([LOOK-MERGE], R9-5): the layered family jumps at 5 overlays to x13-x17 bytes and x49-x54 instructions, all in the SEARCH machine's state tables (product tables <1%); merged and predicate-shaped families stay x0.6-x0.75 bytes.
- RECOMMENDATION (`size-policy`): the lower bound + ONE cells budget per product-bearing attempt (8,192 cells, a tuning constant inside the corpus gap [5,120, 57,397), confirmed after step 3's owed measurement) + every overflow exit declining to today's artifact; NO bytes row (D77) and `--warn-emit-bytes` untouched. On the population: max admitted x5.54 bytes / x5.70 instructions; corpus declines = the `\p{L}` pair and the x65 pair; strict admission losses 0; near-losses = F6's two constructed patterns, accepted.
- `deny-tier`: PUBLIC recommended (r175 GENERAL-4 item 6 quoted). `deny-spelling`: `-fno-lookaround-dfa` denying rows 1 AND 2 recommended. `island-wording`: the one-string WHY rewording recommended. `projection-clause` (manager): discharged by the decline, recommended.

### Disposition of every r190 finding

| finding | ruled | where rev 9 answers it |
|---|---|---|
| F1 work column does not bound compile work | FIX-NOW | "What predicts the risk" (cells 0.83/0.73 vs charge 0.23/0.22); the running budget is in CELLS at intern; the three F1 witnesses in "What each option must bound", the score and step 3's pins |
| F2 bytes column read `--warn-emit-bytes` | FIX-NOW | no option reads the warning (P2 is its own selection row); the recommendation builds no bytes row (D77, trigger named); the 4x asymmetry with today's DFA artifacts stated with its reason; non-goal "no `--warn-emit-bytes` meaning change" |
| F3 third threshold on N1's counter, round number | FIX-NOW | P3 scored AS a product column of N1's row (R9-1, measured); the recommended row is in cells, its scope stated (per attempt, mandatory, product-bearing, engine-independent), labelled a TUNING CONSTANT with the gap and the measurements that move it; N1/K7 keep rows and levers; the GENERAL FORM table and its trigger (U4 end-mark) |
| F4 P1 scored with sre's width, not the reach column | FIX-NOW | P1's measure named (max width in characters, both directions, computed in `applies`); re-counted with pcrec's width where sre cannot parse (9 rows); `(?<=ab{32})b*` and the other near-losses listed |
| F5 only the N1 class counted | FIX-NOW | site C: every overflow exit of a product-bearing attempt routes to the same decline; F5's witnesses (and the lower bound's edge) in the population, the per-witness table and step 3's pins |
| F6 absolute vs relative | FIX-NOW | P5 (the ratio form) scored on the same population: x4.10 total compile (both arms always built); the absolute form kept, F6's pair listed as accepted near-losses |
| F7 decline mechanism unnamed | FIX-NOW | "The decline": the one fit row `decline-product` with every column (PASS cells, KEEP, carry 0, no latch/note, not degrading, restart, new label, attempt bound + 1, cross-attempt latch), plants per leaking column |
| F8 two decision sites | FIX-NOW | sites A (pre-build), B (at intern, mandatory machines only) and C (overflow exits; the post-emit one by the no-row retry, before the warning), a plant per site |
| F9 `--engine=dfa` arm undesigned | FIX-NOW | the decline is engine-independent (not `fit_sel1_eligible`); step 3's pins in three arms (`auto`, `--engine=dfa`, `-fprefilter`); GU1 "every arm" |
| F10 K35 hole at the declines | FIX-NOW | the trace observable `DFABUILD decline=product site=...`; the declared decline list frozen before step 4; the two equalities; the residual stated; the lower bound's declines are text-predictable (standing question 2; `size-policy` says only P1/LB-only keep K35 fully independent) |
| F11 unions join a discarded attempt | PLAN | carried row DECLINE-UNIONS (fix shape: snapshot/restore at `decline-product`, or a trace-build superset assert; trigger: step 3's build) |
| F12 tier rule vs ruled public deny | FIX-NOW + question | `deny-tier` quotes item 6 verbatim, recommends PUBLIC; the verdict rule's first row (an uncovered risk class -> wait or waive); 6.3's sentence, register row 15 and the checklist row point at `deny-tier` |
| F13 no route/step for the tier evidence | FIX-NOW | step 0(d): one inbox request to the bench session (D78), Frank-cleared window never 20:00-01:00, rev-end cells with `-fno-rev-end`, the find-all cell, the admitted growers, the composed family's timing; a precondition of step 4 only; step 0(e) the composed SIZE run done (R9-5); step 5's internal-tier scratch-only re-read stated |
| F14 step 1 presumes outcomes | FIX-NOW | the deny is the `product` row's `deny` column in both tiers (no DENY kind in harness_levers.def); FLAG-DEMOTE's commit 1 first if internal; DECLINE-KIND not fired (the size decline is a fit row); PRODUCT-NODE-RECORD fires under the recommendation only |
| F15 spec text and spelling misdescribe | FIX-NOW + question | `deny-spelling`: row 2's applies cell (multi-character, or a non-ASCII character under utf8); option (b) denies rows 1 and 2 (survives FLAG-DEMOTE) recommended |
| F16 step 2 not a one-string change | FIX-NOW + question | step 2 lists the four sites (select_engine.c, run_core_tests.sh, S3896/S4006 REACH_POP, the d27 extract); `island-wording` gives (a) template + position columns vs (b) WHY-only, (b) recommended with its offset move declared |
| F17 §2.55 exists | FIX-NOW | "the next free number at landing (2.57 today)" (written without the section sign: a not-yet-existing section is a dangling cite for test-spec-history) |
| F18 re-aims bundled into the flip | FIX-NOW | step 3b: the deny lands as a default no-op (one declared stream-5 row) with every re-aim; lever + deny == today checked by emit_sweep |
| F19 abi bump vs identity | FIX-NOW | step 4 split: 4a the flip at the old abi, swept against the base (pre-bump candidate); 4b the bump alone |
| F20 `--harness=product`'s 68 readers | FIX-NOW | RETIRED at 4a after 3b re-aims all 68 (46 sabotage incl. S3953/S4022 + 22 others, named); a grep-empty binding check; two-arm checks become default vs deny, never deleted |
| F21 "87 at T" stale | FIX-NOW | 170 at this tree (re-counted) + 68 lever readers; units table row updated |
| F22 run_axes.sh RED at the flip | FIX-NOW | step 4's binding list: `REFUSAL_PATTERN`/`REFUSAL_FLOOR["-fno-ctx-node"]` re-set to the ruled island text, the deny's own row, the `--engine=dfa` floor's basis re-measured |
| F23 two refusal-text mover classes | FIX-NOW | step 0(a) predicts both as declared classes with counts; 4a's sweep adds `--extra --engine=dfa`; the D27 lane re-aims `dfl=` |
| F24 stream 5 deltas undeclared | FIX-NOW | "0 DIFF on streams 1-4, 6-8; stream 5 the declared rows" in the steps' preamble, step 3 (`--list-limits` + manifest 82 -> 83, `--list-axes` row 2 text) and step 4 (row 2 row by row) |
| F25 NESTED-LOOP-GROWTH "not fired" false | FIX-NOW | step 1: fired by shape (4 corpus movers), growth benign; R1 scheduled in step 1 (its byte-identical window closes at step 4); its effect on the lower bound's premise stated |
| F26 projection clause re-ruled silently; FOLD-FAMILY (1) conditional | FIX-NOW | (a) the manager's question `projection-clause`; (b) FOLD-FAMILY (1) NOT fired: R9-3 is the size census (product tables 14% of mover bytes, median 0%) |
| coordinator note [DFA-MIN-FAST] | DOC | step 0(f): landed 8abd4fb73, prerequisite met |
| ruling 2 (the lower bound) | added requirement | "THE LOWER BOUND": definition, proof obligation with its side condition, measurement (declines, compile saved, movers lost 0), folded into the recommendation |
| ruling 3 (the owner's questions) | | "The owner's questions": `size-policy`, `deny-tier`, `deny-spelling`, `island-wording`; `projection-clause` the manager's |
| ruling 4 (two-arm kit) | process | rev9.py / cells.py / composed.py write `{D,L,N}/art.c` |

No finding is answered by refusal; none was found wrong.

### Runs (rev 9)

- R9-1: the N reference build (`make -j8 BUILD_DIR=$PCREC_TMPDIR/scratch/u3rev9/build-n1m CFLAGS="-O2 -g -DPCREC_MAX_AUTO_DFA_ELEMS=1000000" .../pcrec-harness` under `scripts/boxlock run`, nice 19) rc 0; worktree status clean after it.
- R9-2: `u3plan_evidence/rev9.py` (boxlock, watchdog 3600 s / 24 GB, PROCS 8) rc 0, 546 rows x 4 compiles + body-width compiles -> `rev9_4a887001c.tsv`.
- R9-3: `cells.py` (boxlock) rc 0 -> `cells_4a887001c.tsv`.
- R9-4: `score.py rev9_4a887001c.tsv cells_4a887001c.tsv` -> `score_4a887001c.txt`.
- R9-5: `composed.py` (46 compiles) -> `composed_4a887001c.tsv` (two overlay lists were first contradictory, giving never-match artifacts; fixed so every family member is satisfiable; the committed file is the fixed run); cells per family row and the N cost of layered k = 4..8 by hand (in the design's R9-5).
- R9-6: spot probes (width-fact saturation, the dead-node witness, per-table cells on eleven rows).
- Box: compile-side runs only, 23:37-23:47, nice 19, under the box lock, inside the evening hold window as briefed (instructions:u is load-insensitive); no timing run.
- `make test-spec-history` and `make test-plan-lint` on the worktree: 0 failed (after replacing two `§2.57` cites, a not-yet-existing section).
- No `make test` owed: no src/, tests/ or .rxt change.

## REVISION 10 (lane u3rev10, opus, 2026-12-08): review r191 applied

Brief: review r191 (`docs/dev/reviews/2026-12-08-r191-u3rev9.md`), its findings F1-F20 and "Manager rulings" 1-4, the critic texts and verify runs beside it. Premise test: after `git merge main` (744f29d24) the review file is present and names F1..F20 (consolidated from BOUND-1..3, BUDGET-1..7, RULINGS-1..13): TRUE. Design of record: docs/design/checkers.md section "U3: the default flip (REVISION 10)"; design text and compile-side measurements only; nothing committed to `src/` (the counter is a scratch build). This section SUPERSEDES rev 9's summary and the earlier Plan, Bench, Policy options and Open rulings sections where they differ.

### Summary (rev 10)

- THE INSTRUMENT (R10-1): a scratch counter build (`u3plan_evidence/patch_counter.py`, diff `counter.patch`) that counts site B's own unit at its two interning sites (`intern`, the priming row loop; mandatory machines only; per attempt, pre-minimization) and prints it on the build trace, plus two exit probes for the decline's compile cost. It reproduces r191's hand counts (m5904 8,401; `(?<=ab{64})b*` 7,434; layered k = 4 search 1,775 x 5).
- THE BUDGET, DERIVED in that unit (R10-2, R10-4, 580 rows): the corpus gap is [8,401, 253,248); the witness intent narrows it to [9,174 (layered k = 4, keep), 20,620 (`(?<=\d\w{10})\s`, decline)); the rule "the power of two nearest the gap's geometric centre (13,754)" gives **16,384**, margins x1.95 / x1.79 / x1.26. VERIFIED, not adopted by quote. At rev 9's 8,192 the counter loses corpus mover m5904 and the k = 4 pin.
- MOVERS LOST OR GAINED vs rev 9: corpus 0 lost, 0 gained against rev 9's stated verdicts (declines: the `\p{L}` pair at site B, the x65 pair at site A); rev 9's two silent losses in the counter's unit (m5904, k = 4) are kept. Witness moves: `(?<=a{8000})x` site B -> site C (N1), x61.4 compile (today's default pays the same N1 cost on `a{8000}x`); the F5 trio and r161 rep 10 "O" -> site B; r191 F1's two shapes admitted.
- GU3 (R10-4): admitted maxima unchanged, x5.54 bytes / x5.70 instructions; corpus declines cost x1.07-x1.51 (the x65 pair x1.51 / x1.46, NOT rev 9's x1.00); constructed declines up to x8.11 (site B) and x61.4 (site C N1); population compile total x0.85 of today's.
- THE LOWER BOUND: read off `nfa->chks[]` of the first mandatory NFA (DEFINE bodies, row-1 takes and `{0}` subtrees excluded by construction; R1 tracked by construction); premises re-checked on the trace: 0 violations on 568 / 562 rows. Rev 9's LB column differed from its stated formula on 55 of 546 rows. The narrowing to lookaround bodies is a stated choice (`(?<=ab)c{20000}` declines at site B at x1.03).
- THE ROW (r191 ruling 2): `PCREC_MAX_LOOKAROUND_DFA_CELLS` = 16,384 (renamed, D174), stamp `RX_ENGINE_SEL "declined-lookaround-dfa"` + a WHY naming the budget, test-only `--harness=lookaround-dfa-cells=N`, public raise-only lever deferred to [IFACE-PUSH]; GU1 restated: a decline differs from today only in those two stamp lines.
- OWNER QUESTIONS rewritten with every fact run (`rev10_spot.txt`): `size-policy` (i)+(A) recommended, with D119 item 4 verbatim and the four admitted growers named; `deny-tier` (a) PUBLIC (bit count corrected: 6 free, 5 after, 4 after FLAG-DEMOTE C1 = the [IFACE-PUSH] hard trigger; D119 item 5 cited); `deny-spelling` now recommends (a) row-2 only (the twin cost of (b)); `island-wording` (b) node-free one string.

### Disposition of every r191 finding and ruling

| item | ruled | where rev 10 answers it |
|---|---|---|
| F1 the bound counts occurrences that build no checker | FIX-NOW | "THE LOWER BOUND, restated": LB = sum over `nfa->chks[]` of the first mandatory NFA (the general form); "WHAT AN ENTRY IS" with both counter-cases run (DEFINE `lb` 5, admitted; row-1 `lb` 5, admitted; `-fno-ctx-node` arm 5,001 entries); site A text; admitted pins in step 3; a plant (site A reading AST nodes) |
| F2 the formula stale after R1 | FIX-NOW | one definition (entries; per copy today, per node after R1, by construction); premise (2) restated; the re-check named and RUN (R10-4: lb <= checker states 568/568, lb <= attempt cells 562/562); step 1's R1 bullet; step 3's re-score names R1's shapes |
| F3 LB/P1 columns not the stated formula | FIX-NOW | R10-2's `lb` computes the stated formula (bytes, sum over entries); the FIDELITY note diffs every formula against its script line and counts rev 9's mismatches (55 of 546); "r161 LB <= 39" corrected (39/78/195/390); "CORPUS mover" (largest 301); P1's row labelled an approximation (sre 537 + width fact 9; no applies-time walk yet) |
| F4 ruling 2's "each counted repetition" narrowed | FIX-NOW | "THE NARROWING, BY CHOICE" with reason and the witness `(?<=ab)c{20000}` measured (site B, x1.03); said in `size-policy` fact (8) |
| F5 the constant scored in another unit | FIX-NOW + re-score | R10-1 (the counter's instrument), R10-2/R10-4 (the re-score); "THE CONSTANT, DERIVED IN THE COUNTER'S UNIT" (16,384, rule, margins, movers lost/gained vs rev 9); options table's site-B rows (rev 9's P4 rows withdrawn); per-witness table at 8,192 and 16,384; step 3 pins and step 0(d)(4)/(5) drawn from the site-B set; `size-policy` facts |
| F6 site B misnamed; two interning sites | FIX-NOW | "Site B": `intern` and the priming row loop, one helper beside the `PcrecBuildSite.cells` tests, not `subset_charge`; payload/gchk tuples excluded; memo restores intern nothing; the counter build is that shape; unlock u2 |
| F7 site B pre-empts site C; dead plant | FIX-NOW | "Site C": reachable exits at 16,384 named (N1 at a heavy-charge checker `(?<=a{8000})x`, K7, the NFA cap `x(?=(?:y{1,50000}){3})`), state/table caps unreachable, emit caps only via uncounted bytes; the F5 trio and rep 10 re-attributed to site B (pins, table); site-C plants run under the test-only lever; the optional-NFA `unframed` refusal stated outside the invariant with its fix shape |
| F8 `restart` true vs "+1" | FIX-NOW | the fit row mirrors `decline-dfa-size`: `restart` FALSE (cited compile.c:716-718, :3638), bound +1 matches `fit_attempt_bound()`; every differing cell justified (cells, carry, dd/cr/sdr KEEP, degrading, on, applies); a `restart` plant |
| F9 emit caps are FIT_L_SIZE arrivals | FIX-NOW | the row's `on` = OVERFLOW / SIZE / the new label, placed ahead of `sel1-collapse` and every size row; the no-row form dropped; one writer and one CANDTRACE record for every exit |
| F10 parallel `product_denied` latch | FIX-NOW | the deny is the row's FIRED BIT read into `cx.product_denied` at the attempt seed beside the four siblings (compile.c:2554-2561); `applies` reads PRODUCT-NODE-RECORD as `fit_decline_dfa_applies` reads `fit.chosen`; step 1's PRODUCT-NODE-RECORD bullet |
| F11 "degraded" second reader | PLAN | carried row DECLINE-DEGRADED-PART (fix shape, trigger U4/U6 widening the population) |
| F12 the budget family already has rows | FIX-NOW | "GENERAL FORM": the family by count (SEL-1 states, N1 elements, K177 bytes, four optional drops; cells a fifth row, fourth unit); not built in U3, reason (ordering vs the mover's identity window), proposed timing after U3 / before U4, the manager's; unlocks u1-u4 with triggers |
| F13 `deny-spelling` (b) breaks 3b's binding | FIX-NOW | step 3b: "the identity twin is the deny of exactly the moved row", (b)'s cost run (`(?<=a)b` dfa 10,877 vs vm 21,998); `deny-spelling` fact (3) and options; recommendation moved to (a) |
| F14 "3b left no reader" false | FIX-NOW | 3b keeps the lever word; 4a keeps it as a NO-OP ALIAS; 4c (same merge) deletes it from the 68 files with the empty-grep binding; the two D27 files edited by the D27 lane into 4c; F18's claim restated for 4a |
| F15 departure from r190 F3 unstated | FIX-NOW + ruling 2 | "THE ROW'S LEVER AND OBSERVABLE": the departure named in one sentence with its reason (unit elements -> cells); (a) stamp + WHY, (b) `--harness=lookaround-dfa-cells=`, (c) public raise-only lever at [IFACE-PUSH]; GU1/GU4, the fit row's cells and carry, step 3's spec hunk (`match_api.md §6.3.3`), stream 5 rows |
| F16 `deny-tier` bit count wrong | FIX-NOW | `deny-tier` fact (5) recounted from lib/pcrec.h (run) and the map quoted: 6 -> 5 -> 4 = the hard trigger after C1; C1 frees 2, R5 reserves; fact (6) and step 1's INTERNAL branch name C1's real content (two demotions + the bench item) or a C1 split for the manager |
| F17 `island-wording` (b) not one string | FIX-NOW | `island-wording`: both texts run and quoted; (b) is now the node-free one-string text; rev 9's per-node text is option (c) with its real cost; recommendation re-weighed ((b)) |
| F18 D119 item 4 trimmed | FIX-NOW | item 4 quoted whole in `size-policy` (fact (7)) with the admitted growers named and the exception put to the owner (option (A)/(B)); item 5 quoted under `deny-tier` (a) |
| F19 bench:utf8 rows in byte mode | DOC | R10-2 re-measures both under `-e utf8` (the bench's encoding, read from its outbox O-58 argv): `(?<=a\|é)x` D 28,835 / L 21,027 (x0.73), `(?<!日)本` D 30,084 / L 20,626 (x0.69); no verdict moves |
| F20 (a) one merge (b) undeclared order (c) missing pins | FIX-NOW | (a) step 4's three commits land as ONE merge (D76); (b) the island wording moved to step 3c, the order declared in the steps' preamble; (c) step 3's pins add a lookahead (`x(?=y{32000})`, `x(?=y{9000})`), two-occurrence (`(?<=a{9000})x(?=y{9000})` site A, `(?<=a{3000})x(?=y{3000})` site B), `{2,}` (`(?:(?<=ab{40})c){2,}`) pin and F1's two shapes as admitted |
| ruling 1 (FIX-NOW all, re-score at site B's unit, derive) | ACCEPTED | every row above; the derivation is "THE CONSTANT, DERIVED IN THE COUNTER'S UNIT" (16,384 verified by the counter) |
| ruling 2 (`cells-lever`) | RULED | "THE ROW'S LEVER AND OBSERVABLE"; listed as RULED under the owner's questions; consequence carried into GU1 (declines are stamp-only movers) and step 4a's gate |
| ruling 3 (owner questions only after the light check; facts run) | process | every fact in the four questions RUN or read at this tree and quoted (`rev10_spot.txt`, R10-n); the section says they are put only after rev 10's light re-check |
| ruling 4 (fidelity, counter's instrument) | process | R10's FIDELITY bullet (each formula diffed against its script line); the budget scored with the counter's own instrument (R10-1) |

No finding is answered by refusal; none was found wrong. One review fact was refined by measurement: r191's corpus gap upper edge 254,029 (a hand sum) is 253,248 by the counter.

### Runs (rev 10)

- R10-1: `patch_counter.py <tree> stop` on a `git archive HEAD` copy under `$PCREC_TMPDIR/scratch/u3rev10/tree`; re-applied to a fresh copy: `diff -r` IDENTICAL; `make -C <tree> -j8 build/pcrec-harness build/pcrec` under `scripts/boxlock run`, `nice -n 19`: rc 0, 0 warnings. Artifacts `cmp`-equal to `build/pcrec-harness`'s on the 13 rows R10-2 measures both ways (column `T_vs_L`: 13 `cmp-equal`).
- R10-2: `rev10.py` (boxlock, watchdog 3,500 s / 24 GB, PROCS 8, nice 19) rc 0, 580 rows -> `rev10_4a887001c.tsv`.
- R10-3: `cost10.py` at BUDGET 16,384 and 8,192 (boxlock, watchdog) rc 0 -> `cost10_16384.tsv` (33 rows), `cost10_8192.tsv`; `rev10_spot.sh` (boxlock) rc 0 -> `rev10_spot.txt`.
- R10-4: `score10.py rev10_4a887001c.tsv cost10_16384.tsv cost10_8192.tsv` -> `score10_4a887001c.txt` (re-run from the committed TSVs: identical).
- Box: compile-side only, R10-1..R10-3 00:15-00:30 on 2026-12-08 plus the `rev10_spot.sh` run, under the box lock, `nice -n 19`, inside the 20:00-01:00 hold as rev 9's runs were; no timing run.
- `make test-spec-history`: PASS. `make test-plan-lint`: RED on main's own files, not this lane's: 13 PL14 violations, all in the critic texts the manager filed under `docs/dev/reviews/2026-12-07-r190-u3design/` (deny.md, steps.md) and `docs/dev/reviews/2026-12-08-r191-u3rev9/rulings.md` (plan line-number cites); the checkers.md and report text of this lane cite plan rows by tag only. Reported to the manager; not edited (filed review records).
- No `make test` owed: no src/, tests/ or .rxt change.

### Plan, Bench, Policy options, Open rulings (rev 10)

- Plan: checkers.md's U3 steps 0-5, now with 3c (the island wording, moved per the ruled order) and 4a/4b/4c landing as one merge; step 3's owed run is a re-run of `rev10.py` on the step-3 binary (its `acells0` equal to R10-1's, R1's copies shapes re-scored).
- Bench: unchanged in shape (an inbox request, step 0(d)); items (4)/(5) drawn from the site-B set: the four admitted growers (m5141 x5.19, m5173 x2.90, m5904 x2.03, `(?<=ab{64})b*` x5.54) and layered composed k = 4 (9,174 cells). No bench run by this lane.
- Policy options: the options table in checkers.md (site-B rows measured; rev 9's post-hoc P4 rows withdrawn); recommended LB + cells 16,384 + every overflow exit declining, no bytes row; the elements column (u4) named, not recommended (D77).
- Open rulings, owner: `size-policy` (recommend (i) with (A), the growers as a named exception to D119 item 4), `deny-tier` (recommend (a) PUBLIC), `deny-spelling` (recommend (a) row-2 only; changed from rev 9), `island-wording` (recommend (b) node-free one string). Manager: `projection-clause` (recommend discharged by the decline); the optional-attempt budget table's timing (proposed after U3, before U4); a [FLAG-DEMOTE] C1 split only if `deny-tier` rules INTERNAL; the red plan-lint on main's filed review texts (13 PL14, not this lane's). RULED: `cells-lever`.

## REVISION 10.1 (lane u3rev101, sonnet, 2026-12-08): review r192 applied

TEXT ONLY: checkers.md "U3: the default flip" REVISION 10.1; no build go; nothing under src/ or tests/ changed. Every figure it adds names its script: `u3plan_evidence/rev101_spot.sh` -> `rev101_spot.txt` (R101-1..3, the counter build of R10-1), `rev101_check.py` -> `rev101_check.txt` (R101-4), and `score10.py` re-run on the committed TSVs (byte-identical to `score10_4a887001c.txt`). Every re-run number equals r192's: x61.40 (rev10_spot.txt's probe), x0.90 (score10 section 3) and x0.85 / x61.89 (section 6), the F1/F5/F6 witnesses' bytes, cells and rc, the movers' median 0.6325.

Process change (r192 ruling 4) applied to my own edits: for every row the design adds to a declared table the section lists every reader found by grep: `fit_rungs[]` (13 compile.c readers, the registry/fallback/island/resource tests, the sabotage rows that quote it, four spec files), `decline_kinds[]`, the new `ESEL` value, the `--list-axes` projections, the WHY's two emit sites, `LEVER_PRODUCT` (two readers + S3898/S3994).

| r192 item | edit in checkers.md |
|---|---|
| F1 | new paragraph "PRODUCT-BEARING HAS ONE MEANING": the built-a-checker bit (the counter's `u3c_pb`) is the ONE signal for site B, site C and the row's `applies`; dead-node movers have no decline and are bounded by today's caps (R101-1: 321,740 bytes, 32,832 cells, admitted); witness added to step 3's ADMITTED pins; the step-1 PRODUCT-NODE-RECORD bullet no longer fires |
| F2 | FIDELITY bullet (score10.py:74: L + D is the bound for EVERY site-C row), standing question 1(b), the options-table cell (x61.9 = bound, probe x61.4), the sentence after the table |
| F3 | LOWER BOUND paragraph: sum-and-discard pass (option a) with the second lowering stated, the one-body measurement stated, the two-occurrence pin's +-2% reference "owed at step 3" |
| F4 | fact (4), the "TWO TOTALS" bullet: x0.85 = rev 9's 546 rows, x0.90 = GU3's population |
| F5 | K7 clause withdrawn; per-arm expected site (auto / `--engine=dfa` / `-fprefilter`) in the SITE C pin; "N1 bounds both" scoped to the auto route |
| F6 | site C names the goto cap; the per-cap reachability table (cap x minimum cells per state < B); pin `^(?s)(?=.{2}).{12000}`; the "goto-cap route disabled" plant |
| F7 | the unit stated as the row's cells (two places) |
| F8 | (ii) the general form is the attempt grain, `grain` column named; unlocks u5-u7; (i) carried row BUILD-SITE-ROWS (the plan row is the manager's) |
| F9 | every `FitRung` field stated; the `fit_seq_legal[]` pairs (VM-side floor of six, completed by step 3's trace run; dec_fallback.md §1.7 hunk) |
| F10 | ONE `decline_kinds[]` row arriving as OVERFLOW; `on` = OVERFLOW or SIZE; `FIT_L_PRODUCT` withdrawn |
| F11 | `--list-axes`: `fallback` rows 3..16 -> 4..17, `engine-route` gains its value at position 4 (5..9 after); declared in step 3's identity bullet; the row's own `axlist` cell |
| F12 | limits.md section 8.4 gains the row FIRST; the first placement stated as deliberate with what it gives up |
| F13 | GU1, standing question 3, step 3's pins, the declared list, owner fact (5): THREE stamp lines; the footprint bullet names both emit sites |
| F14 | step 4a edits `t3_product_applies` and the `applies` text; S3994/S3898 re-aimed or retired in 4a; ONE named dead-lever exemption until 4c (chosen over folding 4c into 4a) |
| F15 | step 3b: the D27 lane delivers both edits |
| F16 | GENERAL FORM item (4): the fourth latch is `decline-dfa-size` |
| F17 | (a) fact (2)/(3) name the gap [9,174, 20,620); (b) option (B) names the layered k = 3 and k = 4; (d) x0.63 (R101-4) |
| F18 | `lb-narrowing` ACCEPTED (ruling 2), recorded at the narrowing bullet |

Findings reported rather than applied as stated:
- F3 says rev10.py's `lb` stops inside the FIRST `checker_build`. The committed TSV says otherwise for complete groups (`x:F2-copies` lb 8,200 = 200 bodies; the `-fno-ctx-node` row 10,005): `lb` is a complete sum over every entry built before the first non-checker build line and is partial only where a checker REFUSES first (the two-occurrence pin, by hand). It is the exit PROBE (`PCREC_U3_STOP`) that covers one body. The text states that split.
- F9's pair set: r192 names no list; I give the VM-side floor (six rows) and leave the complete set to step 3's trace run (the "fit-sequence" invariant is the detector). Not verified by a run, since it needs the build.
- F5/F6 arms: only `--engine=auto` and `--engine=dfa` were run for the witnesses; `-fprefilter` is marked owed at step 3.
- F8 (i) is PLAN: filed as a carried row in the section; no plan.md row was written (the manager's).
- The R101 runs started 00:59, inside the 20:00-01:00 hold's last minute and ending near its end; compile-side only, boxlock, `nice -n 19`, as r192's own re-runs.

Owner questions: `deny-tier`, `deny-spelling`, `island-wording` fit to put as written (r192 ruling 3); `size-policy` after F2/F4/F17, which this revision makes (manager checks against score10.py).

## REVISION 11 (lane u3rev11, opus, 2026-12-08): readiness review r193 applied

### Summary (rev 11)

TEXT AND MEASUREMENTS ONLY: checkers.md "U3: the default flip" REVISION 11; no build go; nothing under src/ or tests/ changed; the counter build (`$PCREC_TMPDIR/scratch/u3rev10/tree`) is scratch only. The five blocking decisions are applied AS RULED (r193 ruling 1); none proved unworkable against the code at the build commit, so the STOP RULE did not fire. r193 ruling 4's process change ran FIRST: a small mover compiled under the lever in EVERY pinned arm (R11-1), before any text was written.

### Plan (rev 11)

The build order changes in one place: rev 10.1's step 3b (the deny and its re-aims) is now STEP 2, ahead of the size policy, because the decline row's cross-attempt deny IS the deny's bit (`sets.flags_or`) and step 3 needs it to exist (F5). Step 2 also lands row 2's `yields_to` column (F1). Step 1's PRODUCT-NODE-RECORD now FIRES (F2). Steps 3c, 4a-4c and 5 keep their places, with each commit's green/red suites stated (F20).

### Bench (rev 11)

Step 0(d)'s request names its binary: `pcrec-harness --harness=product` at the step-3c tip, sent after 3c lands (F23). Step 5's pinned re-read uses the same frozen four-row rule (F21 (d)). No bench run in this revision.

### Policy options (rev 11)

`size-policy`'s FACTS re-checked against F3/F4/F1: fact (5) re-worded (the stamp's precedence, the WHY example `lookaround DFA: 16386 cells > budget 16384`, three lines by default and four under `-fcomments`, the `-fprefilter`/`--engine=dfa` arms). Options and recommendation unchanged (ruling 3). `deny-tier`, `deny-spelling`, `island-wording` unchanged.

### Open rulings (rev 11)

None new. The INTERNAL tier's cost gains one item (the decline row's `flags_or` must carry the tagged key), stated at step 1; it is a fact for the existing `deny-tier` question, not a new question.

### Runs (rev 11)

Every figure names its script under `u3plan_evidence/`; scores re-run on the committed TSVs.
- R11-1 `rev11_arms.py` -> `rev11_arms.tsv`: `(?<=ab)c` in 7 arms (auto, `--engine=dfa`, `-fprefilter`, `-e utf8`, `-e utf8 --ucp`, `-fcomments`, `-fno-ctx-node`) and the 47 pins in auto / dfa / pf, default (D) vs lever (L). `(?<=ab)c` moves vm 22,158 -> dfa 15,560 bytes in auto, utf8, ucp, cmt, noctx; under `--engine=dfa` today refuses and the lever ships `forced` (a new class for step 0(a)); under `-fprefilter` L REFUSES on all 47 pins and the small mover (D ships on 43, refuses on 4), which is F1's finding measured; D's WHY on 2 lines by default, 3 under `-fcomments`. Today's stamps of the five F3 pins confirmed (aab13/aab14 `declined-nullable-default`; crep, dblexit, goto `collapsed-prefilter`). (L+D)/D upper bounds (auto): crep x1.26, dblexit x2.39, dead x1.97, a8000 x61.89, nfacap x1.84, goto x2.06, nfacap-pre x2.00.
- R11-2 `score11.py` -> `score11_4a887001c.txt`: score10 with the product-bearing bit required at A, B and C; its only difference from score10's committed output is section 0 (3 rows where the bit differs from `pb0`: m2828 admit, m5953 admit, `x:F7-nfacap` C); every verdict and total equal (x0.90 section 3 at 16,384; x0.85 / x61.89 section 6). score10.py re-run reproduces its committed output byte for byte.
- R11-3 `rev11_spot.sh` -> `rev11_spot.txt`: STOP probe, one two9000 body 4,523,727 instructions, x65 30,402,152; gdb frames place the checker build in `pcrec_build_nfa` <- `checker_build` <- `pcrec_build_min_dfa` (F27's hook); `(?:y{1,50000}){3}(?<=ab)c`: default `collapsed-prefilter` WHY "(\?<=...) at pattern offset 17", lever `collapsed-prefilter` WHY "dfa overflowed: >131072 NFA states at pattern offset 0" (the NFA cap before any entry: site C under the port-recorded bit).
- R11-4 `rev11_r1except.py` -> `rev11_r1except.txt`: the 11 rows whose first checker group built more checkers than the pattern has lookaround nodes (R1's exception set, fixed now; five corpus rows, m1899 among them, which rev 10.1's list of four missed).

### Disposition of every r193 item

| r193 item | edit in checkers.md |
|---|---|
| ruling 4 (process) | R11-1 run before the text; per-arm table committed (`SITE_rev11`) |
| F1 (ruled) | step 2: `PcrecLookRow.yields_to` (row 2 = `PCREC_FORCE_PREFILTER`), read in `look_row_admits`; the row's `applies` text, tuning §2.32 row 2, §2.5; GU1's "any arm" restated with the arm list; the fit row's `applies` bullet; step 0(a) states the `-fprefilter` class as count 0; `REFUSAL_FLOOR["-fprefilter"]` unchanged with a two-sided check; the yield's plant |
| F2 (ruled) | "PRODUCT-BEARING HAS ONE MEANING" rewritten: the port-recorded bit (written in `pcrec_look_lower`, ANDed with `fit.chosen == ENGM_DFA`), its readers in pass order; PRODUCT-NODE-RECORD fires at step 1; NFA-cap-before-entry pin added (site C); R101-1's dead-node mover moves from ADMITTED to SITE B; the per-witness table gains both rows |
| F3 (ruled) | `FitRung.attrib_first`; `fit_attrib_walk` returns a fired `attrib_first` row's cell before the admission test; selfcheck "at most one"; the 5 pins as witnesses; plant; `engine-route` position 2 with the seven hand order cells; the narrowing in match_api §6.3.3 |
| F4 (ruled) | WHY as data: `decline_arrival` records the DK row + `DeclineArg`; `why` takes a prefix; `pcrec_decline_render`; the `look_why` carry, its seed on the fired bit, the `look-declined` analyses row first; the four texts; the bound (96-byte `PCREC_DFA_OVERFLOW_WHY_LEN`, `why_text`'s 128; longest render 89, nothing cut); the readers by grep incl. the `-fcomments` copy and the `--emit-ir` role line; normalizer derived from the grep |
| F5 (ruled) | the deny lands at STEP 2 (before step 3); `sets.flags_or` = the deny's bit; `product_denied` dropped; binding: the trace-build invariant "after decline-product fires, no later attempt is product-bearing" + the `flags_or`-zeroed plant; `rx_info.flags` masks the bit (no stamp moves) |
| F6 | footprint: run_prefilter_collapse.sh §7 closed set, cross-check bucket, `sel_witness` row |
| F7 | footprint: run_fallback_table.sh ENGINE_SEL count 8 -> 9, lever-keyed witness until 4c |
| F8 | `READ_HARNESS` third shape; the limits row spelled out; the VALUE row's src reader; MEMBER_FLOOR comment |
| F9 | 4c: the deleted row's readers by ID/field/spelling; harness_levers_check.py's duplicate-spelling plant re-aimed; comments; exemption deleted |
| F10 | the cells lever has no `--list-axes` row or registry cell (lever text, step 3 identity) |
| F11 | step 2's declared stream-5 cells; the registry PASS-count re-pin; the `harness-only:*` arm retired; registry.md §6 and tuning §2.32 lever cell; 4a's stream 5 is the `applies` text only |
| F12 | step 2: cloud_axes_shards.tsv job (basis 387), `make cloud-check` |
| F13 | footprint: `fit_act_verb` + the driver switch, the verb text |
| F14 | DEFINE witness `(?(DEFINE)(?<=a{20000})x)(?<=ab{3})y` (113 cells, admitted pin); `degrading` with `fof` IN together |
| F15 | S3953 retired at step 2 (its cell is replaced then); S3898's coverage replaced by the inverse gate plant |
| F16 | compile pins as same-binary ratios with bounds fixed now; the opt-in card `tests/lookaround/card_decline_cost.sh` |
| F17 | `fit_seq_legal[]` derived: `{FIT_DECLINE_PRODUCT, X}` for every other act; two-sided check against the base binary's sequence |
| F18 | per-arm expected sites committed from R11-1; two hand-read cells stated |
| F19 | R1's binding (DFACHK count per NFA == distinct nodes, run_product_emit leg) + "spec: none" per remodel; the deny-home bullet is a ruling, not a commit, under PUBLIC |
| F20 | per-commit green / red-by-design suites for 4a/4b/4c; the dangling fragment replaced |
| F21 | (a) floors predicted by 0(a), equal-or-finding, half-count rule; (b) S122.. survivors by name; (c) R1 exception set fixed (R11-4) and the re-open rule; (d) step 5 by the frozen rule |
| F22 | step 2: S<next> "row 2's deny ignored" + run_axes deny row |
| F23 | step 0(d): the step-3c tip, named in the request |
| F24 | site C as two `on`-cell plants with one REACH witness per cap |
| F25 | PRODUCT-NODE-RECORD struck from step 3's list |
| F26 | the `\p{L}` pair pinned under `-e utf8` |
| F27 | site A's hook: `pcrec_build_min_dfa` (dfamemo.c) ahead of its checker loop, the `look_lb_done` guard; the arrival call |
| F28 | FitCells `pflw`/`pfwhy`; every `decline_kinds[]` field; the `what` discriminant |
| F29 | GENERAL FORM: the table as columns of `fit_rungs[]` + `decline_kinds[]`; `drop-compound` added; (u8) the join key; (u9) WHY as data, its first step taken |
| ruling 3 | size-policy fact (5) re-worded; options/recommendation unchanged |

Findings reported rather than applied as stated:
- The asker list r193 F2 carried (`forces_product_unemitted`) is gone from the tree; the text lists the askers by grep (`ix_product`/`product_seen`, `product_lb_seen`, `earliest_dfa_excluding`'s `or_product`).
- The R11-1 classifier reads two cells wrongly, stated in the text rather than patched: the two-occurrence pin's auto site (counter has no pre-pass, reads `lb` 9,001; by design the pass sums 18,002, site A), and the two NFA-cap pins under `--engine=dfa` (rc-only test reads `none`; their texts differ, site C).
- F15 named S3953 dead at 4a; under F11 its cell disappears at step 2, so it is retired there.
- F16's two-occurrence estimate (x1.11) is arithmetic from R11-3's one-body probe, not a measured compile; the card measures it at step 3.

## REVISION 11.1 (lane u3rev111, sonnet, 2026-12-08): confirmation review r194 applied

### Summary (rev 11.1)

TEXT ONLY: checkers.md "U3: the default flip" REVISION 11.1; no build go; nothing under src/ or tests/ changed; no compile run beyond two committed evidence scripts. All 16 named edits of review r194 applied as stated (verdict READY-WITH-NAMED-EDITS, rulings 1-5), with ruling 2's choices (F2: `attrib_first` a `FitCells` member; F4 (iii): the driver prints the `decline=product site=` line) and ruling 3 (F1: the normalizer's line set derived from every output surface). Nothing was reported rather than applied: no edit failed to apply.

### Plan (rev 11.1)

Build order unchanged. Step 2 gains the deny's kill row and the yield's witness row in the lever leg of run_core_tests.sh, the one-sided emit_sweep invocations, the fence-marker and retirement text, and drops `--list-flags`; step 3 gains the exported site-A wrapper, the designed site column, the driver's trace line and the normalizer's line set.

### Bench (rev 11.1)

Unchanged. No bench run.

### Policy options (rev 11.1)

`size-policy` options and recommendation unchanged; its fact (5) gains the facts listing's two stamp rows per encoding and `--emit-ir`'s role line (F1). `deny-spelling` fact (3)'s stale step number fixed (F16).

### Open rulings (rev 11.1)

None new. F9 is recorded as CONDITIONAL on `deny-tier` (a): under PUBLIC the INTERNAL text and the arm retirement's PUBLIC-only qualifier are moot (r194 ruling 4).

### Runs (rev 11.1)

Both scripts committed under `u3plan_evidence/`; both re-run after the last edit.
- R111-1 `rev111_surfaces.sh` -> `rev111_surfaces.txt` (`build/pcrec` of this worktree, `src/` identical to the evidence base): every output surface run on `(?<=ab)c` and `a+b`. Artifact `.c`: 3 stamp lines by default, 4 under `-fcomments` (the `.h`: 0); `--emit-facts`: 2 rows (4 for `byte,utf8`); `--emit-ir`: 1 role line. The grep of `fit.why`'s readers under src/gen prints six lines, the four sites GU1 lists.
- R111-2 `rev111_site.py` -> `rev111_site.txt` (stdlib only, from the committed `rev11_arms.tsv`; exits non-zero unless exactly three cells differ): 47 pin rows per arm; `SITE_designed` differs from `SITE_rev11` on 3 cells (two-occurrence pin auto C -> A; the two NFA-cap pins `--engine=dfa` none -> C). Counts: auto A 7 / B 23 / C 4 / admit 13; `--engine=dfa` A 7 / B 24 / C 3 / admit 13; `-fprefilter` yields 47.
- Owed: `bash scripts/plan_lint.sh` and `make test-spec-history` (see STATE AT HANDOFF for their results).

### Disposition of every r194 item

| r194 item | edit in checkers.md |
|---|---|
| F1 (ruling 3, 5) | GU1: the stamp line set defined by two derivations (the field's readers AND every output surface run); the facts listing's two rows per encoding and `--emit-ir`'s role line added; GU1's "facts ... byte for byte" corrected; standing question 3; the footprint's WHY-readers paragraph; step 3's declined binding pin, its derivation bullet (rewritten as two derivations, one normalizer table for streams 1, 2, 3, 6, 7), the declared-list bullet, step 4a's gate sentence; a plant (normalizer without the facts rows); `size-policy` fact (5); R111-1 |
| F2 (ruling 2) | `attrib_first` is a `FitCells` member after `pfwhy`, true only in `decline-product`'s `.cells`; the walk scans `fit_seq[0..n)` forward and sets `*from = ESEL_FROM_ROW + i`; selfcheck rule and footprint (typedef, `.cells` initializers, `pcrec_fit_cells_row_name`, sabotage rows) named |
| F3 | site A's call: the exported wrapper `pcrec_look_lb_decline(cx, limit, lb)` in dfa.c; the pass runs with `build_site` saved/set/restored (prime_build's shape); the false rationale replaced with the cites |
| F4 (ruling 2, 3) | the designed site column committed (R111-2, three overrides with reasons) and bound to; "three cells"; the driver prints `decline=product site=<exit>` once, vocabulary `lb`/`cells`/the `decline_kinds[]` `.name`/`size`, mapped lb -> A, cells -> B, other -> C; `yields`'s observable stated |
| F5 | the DFA conjunct latched where selection writes `cx->job->fit`; the [NEVER-MATCH] reassignment never makes an attempt product-bearing; the fit row's `applies` reads the latch |
| F6 | step 2: one row in run_core_tests.sh's lever leg, `(?<=ab)c` under `--harness=product <deny>` -> `RX_ENGINE "vm"`, named as S<next>'s kill |
| F7 | step 2: a second row, `(?<=ab)c` under `--harness=product -fprefilter` -> rc 0, `cmp`-equal to `build/pcrec -fprefilter`, named as the yield plant's witness |
| F8 | step 2's binding: REF = the base `build/pcrec` (`--ref-bin`), `--bin` = a wrapper over the step's `pcrec-harness --harness=product <deny>`; the `-fprefilter` half the same pair with `--extra=-fprefilter` over streams 1-2 and 7, `--no-differ-floor` stated |
| F9 (ruling 4) | conditional on `deny-tier` (a): the INTERNAL mechanism stated per flag_demote_map.md §1.2/§1.3 item 3 (`xdeny`, `xflags_or`, `pcrec_cx_has`); the `harness-only:*` arm retirement and S3953's marked PUBLIC-only |
| F10 | every rewritten spec line still naming `--harness=` keeps the `harness-only` marker (run_lever_fence.sh (c)); registry.md §7¶5 and §6's `harness-only:` value retired with the arm |
| F11 | `--list-flags` struck (the option does not exist) |
| F12 | `kept` described correctly; the check named: run_prechecks.sh [6b] |
| F13 | step 3's spec list: dec_fallback.md §1.7's new first rule, §1.2's column, §6.2's order |
| F14 | the three readers of the fired record named with their holding reasons (`pf->degraded`, the `VM_PREFILTER_WHY` scan, the `fit-sel1-drop` invariant); the first cross-refers DECLINE-DEGRADED-PART |
| F15 | the plant's stated outcome corrected: the arrival reaches the [SEL-1] rows, the artifact stamps their value, never `declined-lookaround-dfa`; to be confirmed on the step-3 plant build |
| F16 | both stale "step 3b" references fixed ("step 2"): the units table's U3 row and the `deny-spelling` fact (3) |

### Checks

No `plan.md:N` cites added (plan_lint 0 violations). The facts-listing claim (F1) was reproduced by running the surface, not copied from the review.

## STATE AT HANDOFF

Lane u3rev111 (2026-12-08): REVISION 11.1 delivered on lane/u3plan (r194's 16 named edits and rulings 1-5 applied; this report's "REVISION 11.1" section; evidence `rev111_surfaces.sh/.txt`, `rev111_site.py/.txt`); rulings file `u3plan_rulings.md` empty at every read, last R-n: none. No build go; nothing under src/ or tests/ changed. Next: the manager's diff read of 11.1 against the r194 list (no further critic round, ruling 1), then the owner questions. Before it: lane u3rev11 (2026-12-08): REVISION 11 delivered on lane/u3plan (r193 applied, rulings 1-4; this report's "REVISION 11" section; evidence `rev11_arms.py/.tsv`, `score11.py`/`score11_4a887001c.txt`, `rev11_spot.sh/.txt`, `rev11_r1except.py/.txt`); rulings file `u3plan_rulings.md` empty at every read, last R-n: none. No build go; nothing under src/ or tests/ changed. Next: the manager's check of rev 11 against r193 (or a light re-check), then the owner questions (`size-policy` facts re-checked, options unchanged). Before it: lane u3rev101 (2026-12-08): REVISION 10.1 (r192 applied); lane u3rev10 (2026-12-08): REVISION 10 (r191 applied); rulings empty at every read throughout.
