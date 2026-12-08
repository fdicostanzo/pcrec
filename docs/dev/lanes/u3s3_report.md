# u3s3 — [CHECKERS] U3 build steps 3 and 3c (lane u3s3, opus, 2026-12-08)

## Summary

Step 3 (the size policy, D206 size-policy (i)+(A)) and step 3c (the island
wording, D206 island-wording (b)) are built **under the lever** (`--harness=product`);
the default is byte-identical (sweep D: 0 movers on all four streams).

- **Site A** (`look_lb_pass`, src/opt/dfamemo.c): the lower bound summed over
  `nfa->chks[]` (each body's minimum width in bytes + 1), before any machine
  over the attempt's first mandatory checker-bearing NFA; declines through
  `pcrec_look_lb_decline`.
- **Site B** (`look_cells_charge`, src/ir/dfa.c): the running count of mandatory
  cells at intern and in the priming row loop, budget 16,384
  (`PCREC_MAX_LOOKAROUND_DFA_CELLS`); one `decline_kinds[]` row `lookaround-cells`.
- **Site C**: every other DFA/emit-size exit of a product-bearing attempt.
- Every arrival DECLINES via one fit row, `decline-product` (first after
  `size-term-trial`; non-degrading, ONCE; `sets` the deny bit 58; carries the
  WHY rendered from the decline record). The compile ships the
  `-fno-long-lookaround-dfa` compile with `RX_ENGINE_SEL "declined-lookaround-dfa"`,
  whose stamp outranks the walk (`attrib_first`).
- **The public dial (D206 CHANGE).** The name is `--max-lookaround-dfa-cells=N` /
  `pcrec_options.max_lookaround_dfa_cells`. It is a numeric option, NOT a flag bit, and
  raise-only like the §3.3.2 caps; 0 means the built-in. Name per D174: it says what
  the caller sees (the lookaround DFA's cells), with no mechanism name. Its
  spec text is limits.md §3.3.4a ¶3 (quoted in Bindings). R-3 (owner via
  manager) kept raise-only; pcrec.h cites D206's `size-dial-direction` addendum.
- The four growers are admitted as D119 item 4's named exception in limits.md §3.3.4a ¶4.
- **Step 3c**: `ISLAND_PRODUCT_WHY` is one node-free string, "a lookaround
  beside a word boundary over the Unicode word set" (lever-visible until step 4).
- **Carried row DECLINE-UNIONS fired** (its trigger is step 3's build): the
  findings/measures unions are restored where `decline-product` fires.
- Step 1's PRODUCT-NODE-RECORD trace assert and its runner are retired, as step 1 stated.

Findings sent to main during the run and ruled in the rulings file:
- the stderr warn note's two figures (**R-1**, accepted as a design correction);
- the two R1-excepted rows that changed verdict (**R-2**: 16,384 stands).

## Commits

- `04f84a1df` the public dial (limits.def row, pcrec.h field, CLI, limits.md §3.3.4a, match_api.md §8.2, cli.md, census).
- `b6048a3fd` step 3: sites A/B/C, `decline-product`, the stamp, trace lines, spec hunks (limits.md §8.4 ¶1b + row, match_api.md §6.3.3, tuning.md §2.17/§2.32, dec_fallback.md), test re-pins.
- `9109abbfc` step 3c: the island wording, its four sites.
- `43248c175` emit_sweep's decline normalizer (`DECLINE_NORM`, `--decline-normalize`) + self-test block; pcrec.h cite fix.
- `69f935da6` DECLINE-UNIONS.
- `d87081b54` binding pins `tests/lookaround/run_decline_pins.py` (make test-lookaround); step 1's record assert retired.
- `2a9268c4f` plants S4425-S4442 + mech arm `declinepins`; S627/S631/S645 re-anchored; cloud mech shards regenerated.
- `9ccbb02c1` compile-pin card `tests/lookaround/card_decline_cost.sh`; limits.md §3.3.4a ¶2 R-1 sentence; pcrec.h R-3 cite.
- (this report's commit) report, evidence `docs/dev/lanes/u3s3_evidence/`, history index.

## Bindings

- **Dial spec text** (limits.md §3.3.4a ¶3): "`--max-lookaround-dfa-cells=N`
  (library: `pcrec_options.max_lookaround_dfa_cells`) raises the budget per
  compile, raise-only as §3.3.2's overrides, and moves both tests; `0` means
  the built-in. It does not move the other limits of ¶2, which keep their own
  levers. `-fno-long-lookaround-dfa` is the opposite remedy: no lookaround
  DFA, so nothing to bound." Limits table +1 row (82 -> 83; raise-only 6 -> 7).
- **Pins** (`run_decline_pins.py`, 152 checks, ~3 s, green):
  - 141 pin-arms (47 pins x auto / `--engine=dfa` / `-fprefilter`), each at the
    design's `SITE_designed` (observed A=14, B=47, C=7, admit=26, yields=47; counts pinned, K35).
  - Declined auto arms: the stamp, the WHY naming the site, the artifact and
    the own-encoding facts rows equal to `build/pcrec`'s past `DECLINE_NORM`,
    stderr equal except the size note's two figures (R-1).
  - `--engine=dfa`: rc/stderr equal to today's.
  - `-fprefilter`: bytes/rc/stderr equal to today's, with no decline line.
  - Eleven plant witnesses: the raised-dial site-C exits (size, N1, NFA cap in a
    body and before any entry, the goto cap, the table-state cap);
    `--size-cap=refuse`; the yield; the acells trace pins (m5904 8,401,
    layered k = 4 9,174); the DEFINE-body site-A witness (113 cells).
- **Stamp line set**: both derivations re-run on the step-3 binary.
  - (i) the grep names GU1's four sites.
  - (ii) rev111_surfaces.sh prints IDENTICAL output to the committed R111-1
    file (artifact 3, 4 under `-fcomments`; facts 2 per encoding; `--emit-ir` 1).
  - The normalizer is one table built from them; its facts-row plant reddens the self-test.
- **Plants S4425-S4442** (one per design Plants entry):
  - the row's cells PASS;
  - `attrib_first` cleared;
  - the carry dropped;
  - the `look-declined` read removed;
  - `flags_or` zeroed;
  - the `-fprefilter` yield ignored;
  - `latch` on;
  - `degrading`+`FOF_IN`;
  - `dd` set;
  - `restart` on (fallbacktable: the trace self-check);
  - the normalizer's facts rows;
  - site A off;
  - site A reading an AST node (the record's first product node, so a DEFINE body counts);
  - site B off;
  - site B skipping priming;
  - site B counting optional machines;
  - `on` without `FIT_L_SIZE`;
  - `on` without `FIT_L_OVERFLOW`.

  The field validation, `check_sab_reach_arms.py` (+ `--selftest`),
  `m6read_check_sab_anchors.py` and `cloud_population.sh` all run green.
- **Re-grep of the named rows**:
  - S627/S631: the comment and engine-route renumber.
  - S645: the attrib pre-scan repeats its line, so the anchor now carries the backward loop's header.
  - S637-S644, S1709, S1710, S1826, S237, S238, S253, S4390, S897, S3861 and S3798 anchors are unchanged.
- **DECLINE-UNIONS has no plant**: there is no witness. No declined compile's stamps differ
  from today's, so a dropped restore is invisible on this tree. The pins cover
  the outcome, and the trigger for a plant is the first findings query asked
  only on a product path.

## Policy measurements

Each verdict rule was stated before its data.

- **At-intern counter confirmation of 16,384** (rule: the step-3 `acells0`
  equals R10-1's on R10-2's population, except the eleven R11-4 rows; an
  excepted row that changes verdict or lands in [9,174, 20,620) re-opens
  THE RULE).
  - 569/569 non-excepted rows are equal.
  - Two excepted rows changed verdict, decline -> admit: x:F1-row1-noctx
    40,094 -> 157 and x:F2-copies 34,006 -> 1,292.
  - No excepted row lands in the gap.
  - **R-2: 16,384 stands.** The gap's endpoints come from non-excepted rows
    that re-score exactly. Both changes are R1's effect (one checker per node),
    so they are correctly ADMITTED now and recorded as R1-effect admits.
  - Neither row served as a decline witness in any pin, plant or site witness,
    so no re-witness was needed. In run_product_emit.sh they are checker-count
    rows only.
- **The ±2% two-occurrence pin** is superseded by the design's restated compile
  pins (r193 F16): ratio bounds, 1.10 x R10-4, in the opt-in card.
  - The card was smoked: x65 x1.49 (bound 1.66), `(?<=\p{L})x -e utf8` x1.07 (bound 1.18).
  - The landing run is OWED (`200-main-u3s3-card2`).
  - The two-occurrence pin `(?<=a{9000})x(?=y{9000})` takes site A's class bound, x1.66.
- **fit_seq_legal[]** (rule: every fired sequence on the declined pins is
  `decline-product` + the base sequence (R5), and each observed successor
  pair is in the table).
  - 68 declined pin-arms: 30 `decline-product` alone, 34
    `decline-product,refuse`, 4 `decline-product,sel1-collapse`.
  - R5 holds on all 68.
  - The CAND_TRACE `fit-sequence` / `fit-decline-product` invariants held on every trace compile.
- **-fprefilter witnesses** (rule: under the lever, `-fprefilter` == today's
  `-fprefilter`, bytes/rc/stderr, with no decline line).
  - 47/47 pin-arms hold, and so does `(?<=ab)c -fprefilter` (w-yield).
- **R-1 cap margins** (rule: a finding is any declined compile whose today
  figure is within the max WHY delta of either cap).
  - Pins: 35 declined compiles, max delta 153 bytes, nearest margin 287,377 (B-r161-5's code bytes).
  - Corpus: the five corpus declines (below), the nearest at 471,946 (`(*UCP)(?<=\w)x`, utf8).
  - **0 findings.** Declared in limits.md §3.3.4a ¶2: "Those stamps lengthen
    the artifact by their own text, so a compile within that many bytes of an
    emitted-size cap of §8 may take that cap's rung where the deny's compile does not."
- **R1-2** (the priming walk's K^2 before the budget refuses): measured on K
  distinct nodes `x(?<=x)...{K}y` under the lever + `-fno-ctx-node`.
  - The priming walk is never reached at large K. From K = 4,000, site B
    declines during the checker builds (4,097 built, 1.2 s).
  - From K = 8,193 (lb 2K > 16,384), site A declines before any checker build.
  - K = 32,000: the declined compile takes 4.23 s / 1.28 GB against today's
    3.93 s / 1.28 GB (x1.08). Both refuse `pattern too large` at the code cap,
    so the decline returns today's refusal, as limits.md §3.3.4a ¶2 states.
  - The repeated form `x(?:(?<=x)){K}y` is one node after R1 and costs 0.08 s at any K.
  - **Verdict: sites A and B bound it; nothing to report beyond this.**
- **The decline list, frozen for step 4**: `u3s3_evidence/decline_list.tsv`.
  - 34 pins on the auto arm.
  - The corpus's five: the x65 pair at site A; at site B under utf8, the `\p{L}`
    pair and `(*UCP)(?<=\w)x`.

## Runs

- **Spot identity** (24 compiles, base vs step, default/lever/lever+deny): only the 3 lever declines differ.
- **Sweep D** (REF 2619c16e8 vs the step's build/pcrec; c-default, c-vm,
  emit-ir, facts; self-check passed): **0 movers, 0 asymmetric**. Reach:
  7,294 / 7,294 / 7,318 / 7,312. rc 0.
- **Sweep D2** (dumps): 2 movers, both the step's designed rows: `--list-axes`
  gains engine-route `declined-lookaround-dfa` at order 2 (the rest renumber
  3..9), and `--list-limits` gains `PCREC_MAX_LOOKAROUND_DFA_CELLS`. rc 1 by
  that, not gated.
- **Sweep L** (main's harness lever vs the step's harness lever,
  `--decline-normalize`; self-check passed): 7 mover keys, 5 patterns. All are
  the corpus's declared declines: the x65 pair (c-default `RX_REQ_WHY`, facts
  `end_pin` consulted), and the utf8 facts half of `(?<=\p{L})x`,
  `(?<!\p{L})x` and `(*UCP)(?<=\w)x`. Each step side equals TODAY'S DEFAULT past
  `DECLINE_NORM` (checked per pattern). c-vm and emit-ir: 0. rc 1 by design:
  lever vs lever sees a decline as a mover; the normalizer compares against today.
  Movers: `u3s3_evidence/movers_L.tsv`.
- **Queue job `190-main-u3s3-sweep`**: RED by the D2/L rc lines above (judged
  here). Logs: `$PCREC_TMPDIR/scratch/u3s3/sweep_{D,D2,L}.log`, `margin_corpus.log`.
- **`make strict`**: green. **`run_decline_pins.py`**: 152/0.
- **`scripts/tests/emit_sweep.py.test`**: 25 pass / 6 fail. The six are the
  floor-plant rows (vm, -fmemfn-simd, -fcomments x producing/artifacts). Main's
  own tree (2619c16e8, the same test from a scratch copy) gives 24 / the SAME six,
  so they are not this lane's. The new decline-normalizer block passes, and its
  plant reddens it.
- **OWED** (queued, prio 200, owner main):
  - `200-main-u3s3-test2`: make test via perfrun, expect 89 sections;
  - `200-main-u3s3-mech2`: 21 rows, S4425-S4442 + S627 S631 S645, after test2;
  - `200-main-u3s3-card2`: the compile-pin card, after test2; it writes
    `$PCREC_TMPDIR/scratch/u3s3/card.tsv` and exits 1 on any ratio over its bound.

  All three are queued before 22:00 and expected done well before 00:30. The
  verdicts are main's to read (`scripts/verdict` on each job log).

## STATE AT HANDOFF

- Branch `lane/u3s3`: everything is committed. Steps 3 and 3c are complete under the lever; the default is byte-identical.
- **OWED**:
  - make test (`200-main-u3s3-test2`), mech (`200-main-u3s3-mech2`) and the card (`200-main-u3s3-card2`). Read each verdict before the merge.
  - Mech expectations: every new row DETECTED; S4434 by fallbacktable.
  - A row that comes back UNDETECTED is a finding against the plant's witness, not to be guessed.
- **Not done**: none of step 4 (BUILD GO was steps 3 and 3c only).
- **Pre-existing, not this lane's**: emit_sweep.py.test's six floor-plant
  failures (reproduced on main 2619c16e8).
