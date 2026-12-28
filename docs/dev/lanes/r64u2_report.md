# r64u2 — R-64 unit U2: the walk function (lane r64u2, opus, 2026-12-28)

## Summary

R-64 U2 is built as `docs/design/memfn/walk_vector.md` §9.2 charters it, in BRANCH 1 (R-62 landed first), on
lane/memfn-r64u2 cut from lane/memfn-r62 @ 794c3c778 (BASE for every comparison). At a window search that walks to
its stop byte by byte, the walk is now one call, `C = <H>wv(S, N, C); `. Its file-scope pair is `<H>wv__body`
(always_inline, unused), which holds the chosen search row's own find text (B-walk-table's over its `<H>st[256]`
table where `ren_find` chose it, else B-walk's) and then `return C;`, and the selector `<H>wv`, which always calls
`__body`: there is no level at U2. The deny `--memfn=no-walk-vector` restores BASE's bytes exactly, at every arm and
stream. abi is 121, unchanged (D207: program bytes only).

- Byte-move commit (code, pins, spec and sabotage, one commit): d0382ee93.
- (B) self-pin: 867f3b5ad. Report commit: the tip.
- Movers, BASE vs tip: c-default 637 corpus rows / 407 distinct patterns byte, 146 / 120 utf8. The set is the same
  at the default, x86-64-v3, armv8-a and x86-64. c-vm and composition: 0.
- Tip-deny vs BASE: 0 movers, 0 asymmetric, everywhere.

## What was built

- `memfn/src/window.h`: `ren_fn_row` (id, opt, contract, holds, find, define, basis); `wf_plan.fn`; `wf_fx.fnslot`;
  `wf_rc.WV`; the `wf_fn_call`/`wf_fn_define`/`wf_fn_ct` names. The header comment names the function slot. The
  field is `wf_fx.fnslot`, not the charter's `wf_fx.fn`, because `wf_fx.fn` already exists (B-fn's `wf_legacy *`).
- `memfn/src/window_ren.c`:
  - `ren_fn[]`, one row `walk-fn` (deny `walk-vector`, contract `wf_fn_ct`, predicate `fn_walk_holds`: define hooks
    present, not fused, an E-find search row whose pick is FF_WALK, so it holds for both B-walk-table and B-walk).
    The search rows gain no column.
  - `kit_table wf_fntable` ("wfn"), walked by `kit_walk` in `wf_find_decide` right after the search row is chosen.
  - The header comment: `ren_find` is ONE accessor, but the function slot is a `kit_table` on the kit's one walk. The
    exceptions list gains `ren_fn[]`. The "pieces, inline" sentence names the one piece the slot wraps.
- `memfn/src/window_find.c`:
  - `wf_srch_find`, the search row's find, split out of `wf_find_b`. `wf_find_b` calls the slot's find where the
    plan carries `fn`, else that inline find.
  - `wf_fn_call` writes the call line. `wf_fn_define` writes `__body` (head, the search row's find, `return C;`), then
    the selector through `kit_selector` with no level.
  - `wf_find_define` calls the slot's define right after the search row's define, so R-62's table comes first.
  - `wf_fn_ct` (form STMT, handoff ASSIGN).
- `memfn/src/window_efind.c`: `w->fn = fx->fnslot`.
- `memfn/src/window_text.c`: `rc->WV` (`<H>wv`).
- `memfn/src/window_plan.c`: `wf_plan_fn`; the renderer-row comment amended. `kit.h` declares `wf_plan_fn`.
- `memfn/src/compose.c`: FDROUTE prints ` fn=walk-fn` after `frame=` where the slot chose a row.
- `memfn/src/options.def`: row `walk-vector` (DENY, MF_B_ANY, MF_L_SCALAR, caller-facing). `span-vector`'s comment
  gains "the walk function aside".
- `memfn/tests/g2/g2_win_gen.c`: the walk-table cursor probe and `ef_walk` also read the walk function's body in the
  define text `ft`. Measured on the Mac at BASE and at the tip: e-find walk 395 at both (floor walk:103 kept), and
  the whole log is identical apart from timings.
- `tests/memfn/wrap_shape_check.py` (NEW): the wrap identity check's same-binary arm at make tier.
  - It holds V's shape (moved verbatim from span_vector_identity.py) and the walk form's shape.
  - The walk shape is checked by UNDOING it: cut every declared pair, put each body's statement back in place of
    its call, and require the deny's artifact byte for byte.
  - Corpus floors at the default layer (407 / 120); witnesses at every target row; `--target` for a census.
- `tests/memfn/span_vector_identity.py`: the per-form gate. `--form span-vector|walk-vector` and `--also-deny`;
  its shapes are imported from wrap_shape_check.py.
- `tests/memfn/run_simd_floor.sh`: runs wrap_shape_check after C18 and sums both trailers into one, so mech's
  `simdfloor` arm scores both.
- `tests/memfn/decider_census.py`/`.tsv`: the `ren_fn` row; HITS 82 -> 83 (`kit_walk(&wf_fntable`); MEMBER_COUNT
  86 -> 87.
- `memfn/docs/trace_format.md`: table `wfn`; FDROUTE `[ fn=FN]`. `memfn/NOTES.md`: the function slot.
  `tests/memfn/CLAUDE.md`: the new file.

## Movers census

emit_sweep, ref-bin = BASE 794c3c778 (a `git archive` export built clean with gcc-16), bin = the tip's pcrec,
streams c-default, c-vm, composition, `--movers-out`. Arms: default, utf8 (`-e utf8`), `-fmemfn-simd=x86-64-v3`,
`armv8-a`, `x86-64`. Driver: `r64u2_evidence/sweep.sh`; summaries in `r64u2_evidence/sweep_{tip,deny}/`; mover lists
in `sweep_tip/{default,utf8}.movers`.

| arm | c-default movers (rows) | c-vm | composition | asymmetric |
|---|---|---|---|---|
| default (byte) | 637 | 0 | 0 | 0 |
| utf8 | 146 | 0 | 0 | 0 |
| x86-64-v3 | 637 | 0 | 0 | 0 |
| armv8-a | 637 | 0 | 0 | 0 |
| x86-64 | 637 | 0 | 0 | 0 |

- **Distinct patterns:** 407 byte, 120 utf8. The same counts come from `memfn_arm.py --measure` (both layers), from
  emit_sweep's one-binary arm (`--extra=--memfn=no-walk-vector`) and from wrap_shape_check.
- **Every mover is an E-find WALK site in the declared shape.** wrap_shape_check `--every 1` passed at the default
  layer and at `--target x86-64-v3`, `armv8-a` and `x86-64`: 6297 byte / 6371 utf8 compiled, 407 / 120 movers, 18/18
  checks each time (`wrap_shape.txt`). The four mover files are identical.
- **K35 floor recorded** in scripts/emit_sweep.py DIFFER_PINS: (407, 0, `\d{8}`) byte and (120, 0, `\d{8}`) utf8 on
  c-default; the two c-vm cells are in ASSERT_ZERO.
- **The cost:** about 400 bytes of C per walking window search (`\d{8}`: 28797 vs 28383). Spec'd as the cap edge.
- **Machine-code half:** OWED (see OWED).

## Identity

- **Deny restores BASE exactly:** emit_sweep BASE vs `tipbin/pcrec-deny` (`--memfn=no-walk-vector`): movers=0,
  asymmetric=0 in all three streams at all five arms. Each arm's self-check passed at full reach (c-default 8245,
  c-vm 8245, composition 40 producing).
- **Default vs deny in its declared shape:** wrap_shape_check, above.
- **The delivery gate:** `span_vector_identity.py --form walk-vector`, BASE vs the tip, every layer (default, x86-64, x86-64-v3,
  armv8-a; byte and utf8; c-default and c-vm: 16 cells), abi 121 on both sides with the declared mask: PASS.
  deny_differs=0 in every cell, default_movers 407 byte / 120 utf8 on c-default at every layer (floor 407 / 120)
  and 0 on c-vm, mover_not_vsite=0, 101224 compiles, 0 failures (`identity_walk_vector.txt`).
- The samples checked first by hand (`\d{8}`, `\w`, `\d{30}`, `([a-z]{2})[0-9]`, `(*UCP)(?aP)[[:word:]]` at default,
  x86-64-v3 and armv8-a) were byte-identical under the deny and moved by default. The text is exactly design
  §3.4.2's, and the `\d{8}` artifact compiles with `gcc-16 -O2 -Wall -Wextra -Werror`.

## Pins and spec

Found by grep, all in d0382ee93 unless noted:

- tests/axes/memfn_arm.py MEMFN_CLASS `walk-vector`: DIFFER at both layers. Floors 407 byte / 120 utf8 on
  c-default and 0 on c-vm; witnesses `\d{8}`, `\w`. Measured by `--measure`, both layers identical.
  `run_class_population.sh`: 1/0.
- scripts/emit_sweep.py: `IDENT_MEMFN` += `walk-vector`; DIFFER_PINS for the four cells (shape of byte-table's
  entries); ASSERT_ZERO c-vm.
- tests/ci/cloud_axes_shards.tsv: `--memfn=no-walk-vector`, shard 6. tests/ci/cloud_mech_shards.tsv: S5665 (48),
  S5666 (54), S5667 (60), each on the lightest shard at the ESTIMATE weight. The tables were not regenerated (a
  regenerate rewrites about 2400 lines). `cloud_population.sh`: all kinds PASS.
- tests/codegen/run_recursion_identity.sh: FILEPIN and ABASEPIN are self-pinned to d0382ee93 in 867f3b5ad. A commit
  cannot name itself, so this follows R-62's precedent (b619eaff5 + 1fc70426d). The manager re-pins to the landing
  merge.
- Stamps: none move (no stamp line in any mover's diff, by the undo check). abi stays 121.
- Spec:
  - docs/spec/registry.md §6¶8a: the row `walk-vector` (with its cap-edge sentence) and a place in the lead's
    scalar/any group. `span-vector`'s "build before" sentence gains "the walk function aside (`walk-vector`, its own
    row ...)". §6¶8b floor 21 -> 22.
  - docs/spec/tuning.md §2.43¶3c: the `--memfn=no-walk-vector` switch sentence. §2.43¶3d: the same amendment.
- History, not edited: window_site.md, plan_frame.md.
- **Tuning §2.64 cites (ruling R-1):** NONE. No line this branch adds outside docs/dev/lanes cites tuning.md §2.64
  or `s2-64` (`git diff 794c3c778 HEAD -U0 | grep -E '^\+.*(2\.64|s2-64)'` is empty). The new rows name `byte-table`
  as "its row". The rebase renumbers nothing of this lane's.
- renderer_rows.tsv, purity_rows.tsv, stream_support.tsv and d27_frame.c: unchanged. No row id or search-row column
  moves; FDROUTE's readers split on tokens, so ` fn=` is one more key.

## Sabotage

All AFTER texts compile (`gcc-16 -fsyntax-only -Wall -Wextra` on the edited file). REACH_ONLY: all 3 REACHED.
`check_sab_reach_arms.py --selftest`: green. `m6read_check_sab_anchors.py`: green.

| row | plant | suites | Mac run (`run_sabotage_matrix.sh ID`, at the WIP HEAD 4d179b189; d0382ee93 differs from it only in the OS-1 extractor fix, wrap_shape_check's `--target` and the identity floors, and touches no planted file) |
|---|---|---|---|
| S5665 | the slot's `opt` accessor returns NULL (deny unread) | axesmemfn | DETECTED: axesmemfn 8 fail / 584 pass (the witnesses, 2 x 2 encodings x 2 layers) |
| S5666 | the call without its assignment | g2win, harness (tests/ucp) | DETECTED: corpus 589 fail / 8558 pass; g2win 639 fail, but red on the clean tree (below) |
| S5667 | `__body` from B-walk at a B-walk-table site | simdfloor, g2win | ANOMALY on the Mac: both arms red on the clean tree; the plant's logs read simdfloor 195 fail (194 of them the wrap check's), g2win 44 fail vs the clean tree's 2 |

- **The two clean-tree reds are Mac host lines, red at BASE too:**
  - g2win: `floor default loops report: 5 < 7` and `floor head 64 loops report: 5 < 7`. Run at BASE and at the tip
    on the Mac: the same two FAILs and 22757 passes at both (`g2win_{base,tip}.txt`).
  - simdfloor: C18 (`simd_floor_check.py`) raises `ValueError: not allowed to raise maximum limit` in
    `compile_class_selftest.run_sweep` (RLIMIT_CORE) on the Mac, at BASE too. Before this lane the arm then read no
    trailer (no-count). Now the summed trailer counts that as a FAIL (`[simd-floor-trailer] c18 wrote no trailer`).
    Either way the arm is unmeasured on the Mac.
- S5667's verdict is therefore owed to the cloud mechrows run (Linux).

## Checks base vs tip

`make -k -s -j4 CC=gcc-16 test`, the tip worktree vs the BASE export, FAIL lists compared:

- **Red sections: the same 26 at BASE and at the tip** (`maketest_red_{tip,base}.txt`): alloc, callouts, cli,
  code, codegen, compound, doc-lint, encoding-checks, findall, findings, island, lookaround, memfn-d27frame,
  memfn-d27region, memfn-g2, memfn-simdfloor, memfn-stamps, partlayout, remover, resource, rxtsource, stackdepth,
  subst, tune-dial, ucp, uprops. These are Mac host lines.
  - The tip's 27th red, test-subst-d27, is red at BASE too: diff big FAIL=15 of 15 at both, `driver exit 124`
    timeouts. BASE's run was stopped after its first group matched (34 min): every tip FAIL
    there is the same `driver exit 124` on one-line cases, a host hang of the subst driver, not window-search text.
  - The tip ran all 94 sections; BASE ran the tip's red sections only (`make -k test-X ...` in the BASE export).
- **FAIL lines found at the tip and not at BASE** (paths, temp names and timings normalised;
  `maketest_fail_{tip,base}.txt`):
  - **(1) A REAL ONE, fixed:** codegen `OS-1: -i '[^a]' collapsed to '[^A]'`.
    - Cause: the check extracts only `rx_search`'s body, and the walk's test (the one thing telling `[^aA]` from
      `[^A]`) now sits in the file-scope `rx_mf1_wv__body`.
    - Defect class: an engine-body reader that does not follow the walk to its function. 6 `body ... rx_search`
      extraction sites in run_codegen_tests.sh; only this one changed verdict between BASE and the tip.
    - Fix (in d0382ee93): `gensc` appends every `rx_mf<h>_wv__body` definition to the extracted body. The test-codegen
      rerun at the tip shows all six OS-1 checks PASS and no codegen FAIL line absent at BASE
      (`codegen_fail_tip_rerun.txt`).
  - **(2) `[simd-floor-trailer] c18 wrote no trailer`:** this lane's summed trailer counts C18's Mac crash (RLIMIT_CORE
    in `compile_class_selftest`, BASE too) as a FAIL instead of a missing trailer. The section is red at both.
  - **(3) subst-d27's timeouts, d27frame's pass count:** big-*/bsk-* `driver exit 124` and `d27 api t_bind/t_element:
    not run` are subst-d27's, compared above. d27frame reads rc=1 failed=0 at both (8522037 vs 8521197 passes).
- **FAIL lines found only at BASE:** C1 leg A/B, findall watchdog timeouts, §16 sanitizer SEGVs. Load-sensitive host
  lines.

- Other runs:
  - decider_census.py with plants: 122/0.
  - run_class_population.sh: 1/0.
  - G2 window (Mac): BASE = tip, 2 host-line FAILs each.
  - summary_lint `--drift`: rc 0, 5 pre-existing drifts, none from this lane.
  - check_claudemd_size `--all`: within limits.

## Cloud runs

All four were pushed at 05f410a7e (the code is d0382ee93 + the self-pin 867f3b5ad; the commits after it are
report-only). Proved by `git ls-remote origin 'refs/heads/cloud/kit/*'`. Not waited for; the verdicts arrive as
CLOUD-DONE via queuewatch.
- `cloud/kit/test/05f410a7eaff0009ad2b88e89ca2014421098e75-05f410a`
- `cloud/kit/axes/05f410a7eaff0009ad2b88e89ca2014421098e75-05f410a`
- `cloud/kit/recidentity/05f410a7eaff0009ad2b88e89ca2014421098e75-05f410a` (the (B) self-pin's first Linux run)
- `cloud/kit/mechrows/05f410a7eaff0009ad2b88e89ca2014421098e75-05f410a.rows.S5665_S5666_S5667_S5845` (S5667's
  first measurable run: the Mac cannot measure it)

## Charter vs committed

- Every §9.2 item is built. There is no level body and the selector always calls `__body`. Branch 1: the slot wraps
  B-walk-table where `ren_find` chose it, else B-walk; S5667 is live.
- Deviations, each a naming or placement choice that moves no byte:
  - (1) `wf_fx.fnslot` rather than `wf_fx.fn`: the name is taken.
  - (2) The slot is chosen in `wf_find_decide` (window_ren.c) and copied into the plan in `wf_find_prepare`
    (window_efind.c), beside `fused`. Neither is in window_frame.c.
  - (3) "The define sink exists" is read as the define hooks being present (`fn_walk_holds`' `def`). A query
    (`mf_wdecide`) renders no slot.
  - (4) The make-tier arm runs inside `test-memfn-simdfloor` (run_simd_floor.sh), beside C18, with one summed
    trailer, as the charter names.
  - (5) The cloud shard rows were placed by hand, not regenerated.
- Recorded and not fixed: register row 38 (window_ren.c, B-walk-table FIRED, DEFERRED to U3).

## OWED

Not this lane's:
- The code critic, review r391's successor round on U2.
- The rule freeze and timing: main's x86 window and the Mac leg. Main's `vector-loop-r62-inside` rule (re-time the
  patterns whose B-walk-table code inside the function differs from the timed in-statement code) applies before
  landing.
- U3.
- The machine-code half of the movers census, to run on the timed programs. Per program P (each pattern of the
  timing set), at BASE and at the tip, with gcc-16 and each -O level the timing uses:
  `pcrec -p rx -o P.c --pattern "$P" && gcc-16 -O2 -c P.c -o P.o && objdump -d --no-show-raw-insn P.o | sed 's/^ *[0-9a-f]*://' > P.dis`.
  Then `diff BASE/P.dis TIP/P.dis`: which programs' code differs.
- S5667's verdict on Linux (cloud mechrows, below). The Mac cannot measure it.

## STATE AT HANDOFF

- Branch lane/memfn-r64u2: d0382ee93 (U2), 867f3b5ad (self-pin), then this report's commit; pushed.
- Rulings file docs/dev/lanes/r64u2_rulings.md: last entry applied R-1 (tuning §2.64 is renumbered 2.65 on
  main; nothing renumbered here).
- The Mac suite lock /Users/claude/pcrec/worktrees/.mac-suite.lock is removed.
- No background jobs left running.
- OWED: none
