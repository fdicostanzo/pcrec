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

## r197 fixes (lane u3s3fix, 2026-12-08)

Brief: docs/dev/reviews/2026-12-08-r197-u3s3.md, rulings 2-4; lane rulings docs/dev/lanes/u3s3fix_rulings.md (R-1 superseded by R-2; R-2; R-3). `git merge main` first (9b8473d93, r197 present). One commit per finding group.

### Item -> commit

| item | commit | what |
|---|---|---|
| F1 (the class) | 2bf6cd453 | `pcrec_limit_count` saturates a raise-only read at LLONG_MAX; the CLI refuses a value past 2^64-1 (ERANGE); limits.md §3.3.2¶1 |
| RAISE-ONLY-FAMILY (ruling 3) | 3ada18319 | `src/core/raise_only.def` declares each of the 7 levers once; the library refuses a lowered member before any attempt; spec hunks in the same commit |
| F2, F3, F4, F5 (a, b, d) | 2da1fa43f | the caller-readable texts agree with the behaviour (limits.md §3.3.4a¶2, §3.3.4¶1, §8.4; match_api.md §6.3.3¶4; limits.def unit "cells"; `--help`); pin `w-size-rung` |
| F8 | 218c9046d | S4431's REACH_POP named the nonexistent `C-n1`; now `C-a8000` (REACHED) |
| F14 + test2's two card reds | 218c9046d | the card measures both sides on pcrec-harness; temp dir rooted via tmpdir.sh; compiler call bounded by `$TIMEOUT_BIN 900` outside perf |
| F10 | b9592f8ff | `decline=product` trace line printed where the row fires, not inside the carry; the pins gate their declined asserts on the DESIGNED site |
| F11 | bb309ba9e | negative fixtures: RX_ENGINE, RX_DFA_SCAN, facts RX_ENGINE / RX_ENGINE_SELF, the listing role line; four in-memory widened-row plants each RED |
| F9 | 8f7c9f01a | lever trace witness in run_fallback_table.sh (`trharn` = -DPCREC_CAND_TRACE -DPCREC_HARNESS); S4429 header/suites/pop and the Plants sentence corrected |
| F12 | 012fbaf78 | `run_decline_pins.sh` shim in san_scripts.txt; the pins default to the harness beside $PCREC |
| F7 (shape (c), R-3) | b5a190831 | the two-N1 worst case stated with measurements; card rows C-la40K4000 / C-la40K8000; named the optional-attempt budget table's first witness |
| F13 (ruling 4) | 733ce7416 | DECLINE-UNIONS restore removed as dead (no witness in a bounded search); the row is carried on its second trigger |
| R-2 (D27 re-pin) | 2f355d873 | P9 (N >= 12), W3.6 (N = 16/20/21), W3.7 and P11-ok (`a(?=bc)\w`, `(?<=ab)c\w\W\d\s` under utf8 --ucp) re-pinned to the decline with their measured cells; floor re-recorded (full run 141,566 / 0) |

### F1 class list
By grep of every `(long long)pcrec_limit_value` read and every hand `opt->max_*` read. Readers of the shape (a uint64 cap cast to a signed count), all five now on `pcrec_limit_count`:
- `look_lb_pass` (dfamemo.c);
- `look_cells_charge` (dfa.c);
- `subset_charge` x2 (dfa.c);
- `nst` (nfa.c).

Not of the shape:
- `build_limit`, which already clamps to int;
- compile.c's `(int)` read of the FIXED `PCREC_MAX_TABLE_ENTRIES` row, which cannot be raised;
- the emit caps, which are unsigned reads.

### RAISE-ONLY-FAMILY: plan-row closure fields (for the manager's plan.md edit)
- **STATE:** done.
- **BUILT (3ada18319):**
  - One `.def` row per raise-only lever, 7 rows.
  - Three readers, each an X-macro expansion of the rows: `limit_reads[]` (limits.c), `pcrec_raise_only_check` (limits.c), and the CLI's `raise_only_limits[]`.
  - `pcrec_compile` returns -1, with `pcrec_error.msg` naming the member, when a nonzero member is below its built-in.
- **SPEC:**
  - limits.md §3.3.2¶1 ("on the command line and by `pcrec_compile` alike");
  - limits.md §3.4a¶5 ("seven");
  - match_api.md §8.2¶2.
- **CHECK:** run_n1_budget.sh §9 links tests/codegen/raise_only_lib.c, which has its own member table and does not read the `.def`.
  - Per member it tests built-in−1, built-in, 0 and 2^64−1.
  - Result: 7 refused, 21 compile. On the pre-fix library, 0 of 7 were refused.
  - S3822 is re-anchored to the new table.
- **STOP-AND-REPORT cases** (a member whose library behaviour the spec does not state): none. Every `max_*` member falls under §3.3.2¶1's rule.

### test2 (200-main-u3s3-test2, the pre-fix step-3 tip): RED on three sections
- **test-gentimeout:** the temp-root census flagged card_decline_cost.sh:67 (a bare mktemp). Fixed in 218c9046d.
- **test-codegen:** [K37] flagged card_decline_cost.sh:80 (an unbounded compiler call). Fixed in 218c9046d.
- **test-checkers-d27:** 67 cells. These D27 promises expect `dfa` above the 16,384 budget. Ruled R-2 and re-pinned in 2f355d873.

### F7 measurements
`(?:(?<=a{40})a){K}`, lever vs today, `instructions:u`, taskset -c 3, nice 19.

| K | lever | today | ratio | today's SEL |
|---|---|---|---|---|
| 4000 | 5.26G | 1.67G | x3.15 | selected |
| 8000 | 8.85G | 5.23G | x1.69 | collapsed-prefilter (today crosses N1 itself) |
| 16000 | 8.95G | 5.29G | x1.69 | collapsed-prefilter |
| 32000 | 9.15G | 5.39G | x1.70 | collapsed-prefilter |

The trace shows the product attempt's search machine refused at N1, and the retry is exactly today's compile.

### F9: the second mechanism (a question for the manager)
- **S4429 alone** (flags_or zeroed): the auto arm is byte-equal to today apart from the stamps, and the invariant HOLDS. The retry's `look-declined` analyses row (src/opt/select_engine.c) excludes the DFA by itself, so the product node is recorded but never product-bearing.
- **Both planted** (S4429 plus `look-declined` removed): `CANDORACLE fit-decline-product` fires on both arms (rc 134). So the new runner is live.
- **Conclusion:** two mechanisms do one job on the auto arm. Which to keep is not decided here.
- **What detects S4429:** only the `--engine=dfa` arm. Its refusal names the decline WHY instead of today's node text, and 8+ pins go red.

### F13 evidence
- The coordinator's plant: declinepins 152/0.
- The lane's bounded search compared the ok build against the planted build (restore deleted), on artifact and rc:
  - patterns: 178 (the pin patterns plus a generated lookbehind/lookahead set);
  - flag sets: 6 (byte; utf8; utf8 --ucp; the raised dial; raised + utf8; -fprefilter);
  - compiles: 1,068 lever compiles, 401 of them declined;
  - result: 0 differ.

### Per-commit checks
- **emit_sweep, sweep D** (the u3s3 tip's build/pcrec vs the commit's; streams c-default, c-vm, emit-ir, facts): 0 movers at every binary-changing commit.
  - Those commits: c1 (F1), c2 (RAISE-ONLY), c3 (F2-F5), c5 (F10), c9 (F13, the final binary).
  - Reach 7,294 / 7,318 / 7,312 of 7,964.
  - The other commits touch tests and docs only. Their binary is the last one swept.
- **emit_sweep, sweep L** (lever raw, the tip's harness vs the commit's): 0 movers at each of those commits. So only the frozen decline list moves vs today. It is NOT re-frozen, because F7 changed no behaviour.
- **Pins** (run_decline_pins.py): 156/0. Sites A=14, B=47, C=7. Witness count pinned at 15.
- **UBSan build:** the pins via the shim give 156/0 with 0 runtime errors.
- **Build and static checks:** make strict is clean. `python3 tests/core/start_readers_check.py` is green.
- **Sabotage rows (the BOILERPLATE line):**
  - Changed: S3822 (re-anchored), S4429 (suites/pop/header), S4431 (pop).
  - None added or deleted.
  - Lints: m6read_check_sab_anchors and check_sab_reach_arms are green.
  - Spot mech: S4427 DETECTED (79 fail, now by the WHY); S4431 DETECTED (REACHED).
- **fallbacktable:** 185/0.
- **emit_sweep.py.test:** the decline block PASS. The 6 pre-existing floor-plant failures are unchanged.
- **D27 full run:** 141,566 cells, 0 not holding.

### Left for the manager
- The class of tests/*/run_*.py runners outside TT-9's scan (6 other runners): a K or plan row.
- The F9 second-mechanism question.
- The F7 one-budget-per-compile question. It belongs to the optional-attempt budget table, after U3 and before U4.

### STATE AT HANDOFF (u3s3fix)
- Branch `lane/u3s3`: every fix is committed.
- **OWED** (queued 14:34, prio 200, owner main). Mech and card run after test; all are expected done long before 00:30.
  - `200-main-u3s3fix-test`: make test, 89 sections.
  - `200-main-u3s3fix-mech`: 23 rows (S3821, S3822, S4425-S4442, S627, S631, S645).
  - `200-main-u3s3fix-card`: the card, writing `$PCREC_TMPDIR/scratch/u3s3fix/card.tsv`.

## Triage (lane u3s3tri, 2026-12-08)

Job 200-main-u3s3fix-test (job.log.make; verdict RED, make's own
`*** [Makefile:748: test-codegen]` and `*** [Makefile:595: test-cloud-population]`
lines, nothing else red). Both were stale pins/guards moved by the r197 fixes,
not product regressions.

1. test-codegen: `[K37]` bare-compiler-call guard (run_codegen_tests.sh, script 0 of
   run_group; the other 21 scripts passed). It flagged
   tests/codegen/run_n1_budget.sh:204 `LIBA="${LIBPCREC:-$(dirname "$PCREC")/libpcrec.a}"`,
   a line added by 3ada18319 (RAISE-ONLY-FAMILY §9): the loose site regex sees the bare
   compiler token on an assignment that is not an invocation. Fix (a0bb3b434): spell it
   `${PCREC%/*}` (the form run_encoding_checks.sh:430 already uses); no allowlist row
   added (stop rule not reached; K37 allowlist untouched).
2. test-cloud-population: kinds ubsan and asan: `DROPPED (in no shard):
   tests/lookaround/run_decline_pins.sh`, the san shim 012fbaf78 (F12) added to
   tests/lib/san_scripts.txt without regenerating tests/ci/cloud_san_shards.tsv. Fix:
   `make cloud-reweight KIND=ubsan` and `KIND=asan` (table regenerated, no measuring),
   committed alone. The mech shard table was NOT stale (90 shards hold the 1693 ids).
   `git log --since=14.days` on cloud_san_shards.tsv: one prior row (5c3fad200, a
   different cause), so the stop rule did not fire.

Checks run on the branch after the fixes: `bash tests/ci/cloud_population.sh` (all four
kinds hold their populations), `python3 scripts/check_sab_reach_arms.py --selftest`
(green), `python3 scripts/m6read_check_sab_anchors.py` (all anchors resolve, plants
apply), `python3 tests/core/start_readers_check.py` (all PASS). No sabotage rows were
added or deleted by the triage.

OWED: fresh full make test, queued as 200-main-u3s3tri-test (owner main, prio 200;
the box was held by the bench check job b154chk when queued; cap 9000 s, last run
took 2948 s, so it must start by about 21:30 to finish before the 00:30 bench window).
Completion line: `sections ran: 89/89` in its job.log.make; verdict = make's
`*** [(Makefile:N: )test-X] Error` lines (grep -E). The mech and card jobs
(200-main-u3s3fix-mech/-card) stay queued, waiting on the failed fix-test key.
