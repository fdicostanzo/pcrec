# r64u2fix report: code review r411's FIX-NOWs on R-64 U2 (the walk function)

## Summary

Lane r64u2fix (opus), on `lane/memfn-r64u2` from 348333ee0 (the U2 tip r411 reviewed); BASE for identity 794c3c778.
Every FIX-NOW of r411 (`docs/dev/reviews/2026-12-28-r411-memfn-u2code.md` on lane/memfn-r64, all dispositions
ruled as proposed) is applied, each as its proposed fix says. Ruling R-1 (rulings file: SLOT-1 needs a witness
that reaches it, failing to compile without the decline) is applied: G2's window family now declares the offered
tables of every STMT site inside the site's holding function, as pcrec does, and without the decline the generated
family does not compile (`'g2w_t55_1' undeclared` in `g2w55_mf1_wv__body`, 10 of 10 G2 compile passes red); with
it, it compiles and the driver's answers pass. No pcrec byte moves (identity below). No new S, D, K or R id.

Evidence: `docs/dev/lanes/r64u2fix_evidence/`.

## Disposition by finding

- **SLOT-1 (FIX-NOW, done).** `fn_walk_holds` (memfn/src/window_ren.c) gains the conjunct
  `!f->w->table[f->w->stop_ix]` (the slot's input `fn_x` now carries the plan): a WALK whose stop reads a
  host-OFFERED table stays inline, today's text. The predicate's header says which conjuncts decide (`def`,
  `pick == FF_WALK`, the offered table) and that the rest hold by construction (r411 SLOT-3's reading).
  window_find.c's header and walk_vector.md §3.4.2 (a separate design-revision commit, 03f9e7506) amended.
  0 pcrec bytes move (identity). THE CHECK (review's tripwire V1, ruling R-1's witness), in
  memfn/tests/g2/g2_win_gen.c: (1) STMT sites' offered tables are declared inside `g2w_call<id>` (FUNC sites keep
  file scope: their function is the kit's, at file scope, and reads them there), so a hoist does not compile;
  (2) two text checks, "walk function: its body at file scope reads an offered table" and "B-walk's offered stop
  table is read only at file scope", over the af_walk population (83 at tip, floor 21). Shown to fail on the
  defect: a git-archive copy of the tip with the conjunct replaced by `1` gives `FAIL: plain: the generated family
  does not compile warning-free ... 'g2w_t55_1' undeclared` and 92 `walk function` FAIL lines; the clean tip gives
  base's 2 FAIL lines and `ASan+UBSan driver: passed 7740 failed 0` (`slot1_witness_g2win.txt`). WITNESS NAME:
  G2's window family (memfn/tests/run_g2_win.sh, suite g2win), sites with an offered WALK stop (e.g. site 55).
  A first try that declared EVERY site's tables function-local broke FUNC-form sites (`g2w_f299` reads its table
  at file scope): that is G2's FUNC host model, not a kit defect (pcrec's FUNC, ofsskip, takes its table as a
  parameter of the same name); the witness is scoped to STMT sites accordingly.
- **CONTRACT-1 (FIX-NOW, done).** docs/spec/tuning.md §2.43¶3c (walk-vector) and ¶3d (span-vector), and both
  registry.md §6¶8a rows: at the default `--size-cap=degrade` a pattern pushed over a cap is not refused, it takes
  the size-cap ladder's next rung (`limits.md` §8.4), as far as rung 4b `decline-dfa-size` (the VM with no
  prefilter) where the deny keeps the DFA; refused only under `--size-cap=refuse`. Re-measured on the witness
  `\d(?:[acegikmoqsuwy][bdfhjlnprtvxz]){532}[0-9][0-9]` at `--window-search-width=4095`: default rc 0
  `RX_ENGINE "vm"` `RX_ENGINE_SEL "size-cap-retry"`; deny rc 0 `RX_ENGINE "dfa"`; `--size-cap=refuse` rc 1.
- **CONTRACT-3 (FIX-NOW, done).** The figure is 414 bytes at the canonical two-byte prefix every size decision
  reads (`limits.md` §8.2¶1), measured: `\d{8}` code bytes 15595 default / 15181 deny, the cap witness 500226 /
  499812 under `--size-cap=refuse`. The texts now name both caps (`PCREC_MAX_VM_EMIT_CODE_BYTES`,
  `PCREC_MAX_EMIT_BYTES`) and `--warn-emit-bytes`.
- **CHECKS-1 (FIX-NOW, done).** S5667's SAB_REACH reads the body's statement line for `_st[`: clean
  `WALK-TABLE-BODY`, plant `NO-WALK-TABLE-BODY` (`sab_reach_plant_vs_clean.txt`).
- **CHECKS-3 (FIX-NOW, done; CHECKS-4 folded in).** S5665/S5666/S5667 headers name their red lines. S5665: memfn_arm.py's
  `WITNESS ... did not differ under the deny`, the identity gate's deny arm marked a by-hand step. S5666: the
  harness line (measured on the plant: `tests/ucp/byte.rxt:22: expected 'nomatch' got 'match 0 1' ...`), g2win's
  driver `FAIL: site <name> PLAN:` lines (r411's count; see "Sabotage"), and CHECKS-4's "49 of 50 wrong".
  S5667: simdfloor's `[wrap-shape-byte] ... not the deny's text` / witness line and g2win's walk-table line.
- **CHECKS-6 = CHECKERS-4 (FIX-NOW, done).** g2_win_gen.c's `ef_walk` and frame_classes' cursor test search only
  the walk function's body (`wv_body`: head to the first `\n}\n`; `span_has`). Probe of the file's own functions
  (`checks6_wv_body_probe.c`/`.txt`): a body that stopped walking before a later file-scope loop counts 0 (the
  unbounded scan counted 1); a walking body counts 1. TRADE-1 stated: the counters see a non-walk body again;
  `walk:113` (FRAME_CLASS_FLOORS) is kept, re-measured 395 at tip.
- **CHECKERS-5 (FIX-NOW, done).** run_simd_floor.sh: `rc != 0` with a summed `checks failed: 0` prints
  `FAIL: [simd-floor-trailer] a checker exited non-zero after a clean trailer` and scores 1
  (`checkers5_trailer.txt`: tip red, 348333ee0's tail 0 failed, tip clean 0 failed).
- **CHECKERS-2 (FIX-NOW, done).** wrap_shape_check.py prints the witness cell count and fails
  `[wrap-shape-witness-count]` unless 4 or more witnesses ran at every target (`checkers2_witness_count.txt`:
  clean 16 cells, emptied list `0 witness cells ran` red).
- **CHECKERS-3 (FIX-NOW, done).** span_vector_identity.py scales only the walk form's floor, by wrap_shape_check's
  rule (half of 1/K); span-vector's 28/20 are unscaled again (they hold at any `--every`, span_seed.rxt unioned).
  See "Checks base vs tip" for the printed floors.
- **SLOT-2 (FIX-NOW, done).** `wf_find_ct` and `wf_fn_ct` are one initializer, `WF_FIND_SERVES(tbl, row)`
  (window_find.c).
- **SLOT-4 (FIX-NOW, done).** `wf_plan.fn` renamed `wf_plan.fnslot`, the slot row's one name in both structs.
- **PLAN items (no code; one line each, with trigger):**
  - CONTRACT-2: an optional-form fit row ahead of the degrading rungs (drop the walk/span function, retry), trigger: the first real pattern a caller reports at the cap edge, or U3's level text widening the band.
  - CHECKERS-1: wrap_shape_check's sampled floor reds the clean subject at large `--every`; a documented cap or a population-aware floor, trigger: the first standing caller that passes `--every` above 1.
  - SLOT-6: extract one wrapped-function writer (`__body` + selector pair, today `wf_fn_define` and `wf_span_v_define`), trigger: U3, before its level rows land.
- **Not this lane's:** EMIT-1 (the timing prep), SLOT-3/SLOT-5 (DOC; SLOT-3's code half is the predicate header above), CHECKS-2/4/5/7/8, CHECKERS-6, EMIT-2 (NOTED).

## Identity

OWED-FILL

## Checks base vs tip

OWED-FILL

## Sabotage

Rows touched: S5665, S5666, S5667 (headers; S5667's SAB_REACH). For each: the plant (SAB_BEFORE -> SAB_AFTER, count 1)
on a git-archive copy of f8cf0373b passes `gcc-16 -fsyntax-only -Wall -Wextra` with no warning, the copy builds, and
its SAB_REACH differs from the clean compiler's (`sab_reach_plant_vs_clean.txt`): S5665 DENY-HONOURED / DENY-IGNORED,
S5666 WV-CALL-ASSIGNS / NO-WV-CALL, S5667 WALK-TABLE-BODY / NO-WALK-TABLE-BODY. `scripts/m6read_check_sab_anchors.py`
rc 0 (every anchor still applies after the SLOT-2/SLOT-4 edits). No row added, none deleted. A sabotage row for
SLOT-1's decline is not added (ids are main's): the G2 witness above is its detector, so a row planting the decline's
removal (`!f->w->table[f->w->stop_ix]` -> `1`, SAB_FILE memfn/src/window_ren.c, suite g2win) would be DETECTED; main may add it.

## Cloud runs

OWED-FILL

## Charter vs committed

Every FIX-NOW in the brief is committed (list above); PLAN items are lines only; EMIT-1 not touched. The extra
the brief did not name: ruling R-1's G2 witness (function-local tables at STMT sites) and the §3.4.2 design
sentence (named by SLOT-1's fix shape (a)). Summary drift (`summary_lint --drift`): 5 summaries drift, none from
this lane's anchors (tuning.md §2.43 is cited by none of them).

## STATE AT HANDOFF

OWED-FILL
