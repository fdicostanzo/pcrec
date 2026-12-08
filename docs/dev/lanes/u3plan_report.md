# u3plan report: [CHECKERS] U3, the default flip, designed (2026-12-07, lane u3plan, opus)

Branch lane/u3plan from main 4a887001c. Design text and compile-side measurements only; no src/ change; NO timing run (see Bench).
The design of record is docs/design/checkers.md REVISION 8, section "U3: the default flip"; this report summarizes it and lists the owner's rulings.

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

## STATE AT HANDOFF

- STATE: delivered. Design and compile-side measurements done; the timing run is NOT done and is owed to whoever the manager names (`bench-run`).
- Rulings file `u3plan_rulings.md`: empty at every re-read. Last R-n applied: none.
- Commits on lane/u3plan:
  - checkers.md REVISION 8 (the U3 section, the status line, the units-table pointer);
  - u3plan_evidence/;
  - this report and the lanes history index line.
- Resume from: checkers.md "U3: the default flip (REVISION 8)" and this report's "Open rulings". The next actor is the design critic round, then the owner's rulings.
