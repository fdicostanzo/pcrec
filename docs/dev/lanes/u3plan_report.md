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

## STATE AT HANDOFF

- STATE: delivered (rev 9). Design and compile-side measurements done; no timing run (the bench evidence is step 0(d)'s inbox request, the manager's to send).
- Rulings file `u3plan_rulings.md`: empty at every re-read (start, before each commit, before this report). Last R-n applied: none.
- Commits on lane/u3plan: the merge of main (5262e49b3); the rev-9 evidence (rev9.py, cells.py, composed.py, score.py and their TSV/TXT outputs under `u3plan_evidence/`); checkers.md REVISION 9 (the U3 section, the status line, the REVISION 9 block, 6.3's tier sentence, register row 15, the checklist's S22/S23 row, the units table's U3 row); this report.
- Owed measurement (design-level, not this lane's): step 3's at-intern cells counter on R9-2's population (its real decline set and cost) before the 8,192 constant is confirmed.
- Resume from: checkers.md "U3: the default flip (REVISION 9)" and this section. Next actor: the light re-check round on rev 9 (ruling 1), then the owner's questions.
