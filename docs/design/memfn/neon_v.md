# NEON V: the vector span on arm64 (R-48), design note

STATUS: PROPOSED, rev 2 (lane neonvd2, 2026-12-10; base 9295a785f on lane/neonvd2, whose code equals
lane/memfn-winsplit's fe541e182 (`git diff --stat 363235e87 9295a785f -- memfn/src` moves comments only), the
window split BUILT). Rev 1: lane neonvd, same day, base 363235e87, reviewed by r209
(`docs/dev/reviews/2026-12-10-r209-memfn-neonvd.md`, NOT READY, RULING by the kit manager). Design only: no
build go is asked or implied. Next: r209's short re-check (one readiness critic per build unit: N0, N1, P1+N2,
N3+N4, plus measurement, since §6 changed), then a build go via main (R-48's ASK). **Read §R2 first**, then §0,
§3, §4, §11.

Inputs: R-48 (memfn/docs/requests.md); `block_span.md` (the x86 V form, rev 4.2: §3-§5, §8, §12-§14);
`window_split.md` §9 (NEON V's places; its IFACE-4 bullet corrected by this lane, §4.4) and §R2.3 (R-1's
reading); the kit's accepted architecture note `memfn/docs/arch_review_2026-11.md` rev 4 (B-s2: ARV-6 +
ARV-11, H4); D144 (add. 1, 4), D147 (add. 8), D149, D155, D204 (R-1's reading), D207. The x86 V numbers (job
710, C6 job 760) say nothing about ARM (R-48: "I view those two architectures as independent from a simd
perspective").

Every number carries its command (§13). `$W` is the worktree root; `$E` = `$W/docs/design/memfn/neon_v`, the
committed probe sources (r209 C-1); `$S` a scratch dir under `$PCREC_TMPDIR` the probes are built into. Every
probe number is **MEASURED, directional (Mac M1 Max, D144 add. 1)** unless it says otherwise.

## §R2 — what rev 2 changes, by review id (r209)

The r209 RULING's choices are applied exactly. 34 consolidated findings (41 ids counting the aliases PREM-1,
SLOT-2, SLOT-6, SLOT-14, SLOT-11, PREM-7, SLOT-13): 33 answered as ruled, 1 answered as ruled plus an argued
addition (MEAS-1, marked ARGUED). Changed text below carries `[r209 <id>]`.

Answer / build level
- **PREM-11** (header gated on a region): a pcrec-side site, unit **P1** (§2, §11), with its class fix: the
  header writer `pcrec_memfn_target_headers` keys on "the art has header facts" (has a level), not "a region was
  placed". Four grep sites audited, one is the stand-in; two check sites follow. Filed as a REQUEST to main
  (a responses.md notice, §12 Q-8). Shape: §3.8.
- **SLOT-1 = PREM-1** (vany refuses at armv8-a): SKIP to the scalar body, never a refusal: vany's admitted
  levels are masked by the levels it has a row for (§4.7); the family's one absent-row semantics (SLOT-10).
  vany.c, targets_check.c's armv8-a literal (it holds) and memfn.h's kernel-contract sentence are in N2.
- **SOUND-2** (no compile under `+nosimd` / `-mgeneral-regs-only`): option (a). An armv8-a SIMD-on artifact
  needs a NEON-enabled compile (D147: the SIMD-on layer "may not execute elsewhere"). The two match_api.md hunks
  (§6.3.10¶15, §10.7¶4) are written out in §7; N3's compile matrix names the flag.

Speed level
- **MEAS-1** (scan-site `\d{32}` loses 12-13 % whole-search; the rule reads TIE): §6.3 and §10 state the
  rule's power honestly (it cannot see a per-cell regression under 15 %), name the scan site's `random` /
  fail0-dominated cells as THE risk, print every cell's ratio, and give the contingent first-byte pre-test a
  ratio trigger (> 1.05 at a real-site cell, reproduced on RE-TIME). **ARGUED addition:** the lane re-ran the
  scan site whole-search with the pre-test built (§13 item 9): it does NOT recover the loss (`random` 0.722 vs
  0.639 ns/B, the same 13 %) and it gives back the wins (`dlog` 2.51 vs 2.21). The block's first-byte cost is
  not the cause; the loss tracks the skip loop's shape around an inlined V call (SUSPECTED, asm read). So the
  trigger fires TWO measured arms, the pre-test and a scan-role narrowing (the block serves window stretches
  only), and the directional probe predicts the trigger fires (§6.3).
- **MEAS-2** (+0.56 ns fail0 does not reproduce): RE-RUN with both arms built the same way, both inlined and
  both noinline, two harness shapes (§13 item 7). The suspected mixed inlining is REFUTED (rev 1's bench
  inlines every arm: `bench1.s` has no `bl` to any kernel); the fail0 per-call delta is HARNESS-BOUND: +0.31
  ns (rev 1's harness shape, inlined or not), +0.035 ns (the critic's shape, inlined), +0.53 ns (rev 1's
  bench binary itself, re-run today). §6.3's risk number is now the whole-search one (MEAS-1), and every
  per-call number is labelled MEASURED, directional, with its command.
- **SOUND-1** (gcc reloads the bitmap inside the loop): hoisted. `__<s>` loads the two table vectors once and
  passes them to `_b` (§3.3). gcc-16's loop is now 10 block instructions + 3 loop control (was 12 + 3); pass regime
  K 1000 -7 to -22 % per call (44.2 -> 34.3 ns inlined), K 31 -3 to -12 %, equal at fail0 (§13 items 7-8).

Checks red from N2 (now in N0/N2's site map, §2, each with its fix shape, §8.4)
- **PREM-2 = SLOT-2** (check_targets.sh's "last row is widest"): `top` per host family; levels.def's and
  memfn.h's ORDER text "ascending width within a family"; needs-suffice defined for a V-only level.
- **PREM-3** (one-target family never refuses): a synthetic refusing cell, `-march=armv8-a+nosimd`.
- **PREM-9 = SLOT-6 = SLOT-14** (C18 and the stamp's spelling): every check reads stamps from `mf_levels()`,
  never `w(\d+)`; C18's population, C9 cells and -O0 instruction are per host family; an armv8-a FLOORS row;
  the empty-region rule reads needs; the `__w32` literals read the level table. Q-2 is answered with this in
  view (§12).
- **PREM-8** (run_g2_pres.sh coverage): per host family, other-family levels SKIPPED and counted.
- **PREM-4** (axes sweep is x86-64-v3 on every host): §5 corrected (ASSERT_ZERO on every host); `make
  test-axes` does not cover NEON, stated, with the controls that do; Q-6 retired.
- **PREM-5 = SLOT-11** (anchors, one span fact): one shared span writer `vs_span_fn` (refusal + loop +
  flush-last) and one shared set walk, landed in N1 where they are answer-identical; per-algorithm `_b`
  writers only; every re-aimed row listed (§8.3).
- **PREM-10** (form hash couples the architectures): the NEON instance has its own form id
  `span-vector-<s>` and dep `kit:form.span-vector-<s>`; x86 C6's key does not move (§6.1).

Ruling / design
- **SLOT-4** (D147 add. 8): cited in G-3 and §6.5; owner question Q-7 in §12 (asked by the kit manager the
  same day; no answer in the rulings file at handoff).
- **SLOT-5** (card in the same change), cheap form: the UNMEASURED kit-grid row, `c6n_rule.md` and the
  form-hash instance move into N2; only cards.py's Darwin timing path stays in N4 (§11).
- **SLOT-7** (deny key): the (form, level) reading, stated with its reason (§5); the name stays main's.
- **SLOT-8** (accessors over a public struct): DROPPED. `mf_level` is memfn.h's published struct; the V
  writer reads it through its row's level, one site (§4.6).
- **SLOT-9** (H4's items): the fact columns stay in vrun.c (unchanged; S815-S817 do not move);
  `kit_selector` stays in ofsskip.c; B-s2's later unit is taken for V only and filed for the rest with
  SLOT-10's trigger (§4.3).
- **SLOT-10** (the dispersed family): named, its general form stated (one (form, level) relation beside
  levels.def, one absent-row semantics: the form renders its body), its trigger stated; the k-bounds and
  B-rule columns are dropped (§4.2, §4.8).
- **SLOT-12** (lookup shape): one signature, `kit_level_c(lv, b, op)`, the (level, width) rule applied inside
  levels.c; the ops declared once, in the `.def` that also holds the rows (§4.3).
- **SLOT-3** (G-4's greps): rewritten so each can fail (§0).
- **C-2** (window_split.md §9 vs this note): reconciled on this note's floor-rule argument (§4.4);
  window_split.md §9's IFACE-4 and W14 bullets corrected on this branch.
- **C-1** (probe sources in scratch): committed in `neon_v/` with a CLAUDE.md naming each file.

Measurement plan (rest)
- **MEAS-3**: §6.3 names `random`/`miss-heavy` per real site and the N/A cells; the RECORD carries a
  failing-depth histogram per cell.
- **MEAS-4**: one named reference arm (H64), V-body its checked A/A, the off arms identity checks,
  V-N-clang's reference H64-clang (§6.2).
- **MEAS-5**: F2-N's shipped side is the bench's own command line (§6.4).
- **MEAS-6**: B 16 labelled CHOSEN; the bitmap-vs-nibble 14-20 % labelled pass-regime, directional (§3.1,
  §3.4, §9).
- **MEAS-7**: the RECORD header carries the QoS class and the warm-up spin rate; a run below 0.7x the P-core
  reference is refused (§6.5).
- **MEAS-8**: NOTED (G2-V's `__w32` unit check is re-keyed in N2 with the other stamp readers, §8.4).

Doc
- **SOUND-4 = PREM-7 = SLOT-13**: §1's two rows corrected (22 lines: vany 2, vrun 14, window_vform 6;
  `grep -in neon`).
- **SOUND-3**: G-2 and §5 say "identical modulo the abi mask".
- **PREM-6**: §4.6's measure adds the accessor grep over every kit file beside the census; tables.py's (file,
  name) keying is the kit's PLAN item (trigger: the next D204 census use), not this note's.
- **PREM-12**: options.def's `span-vector` doc string is in N2 and §7.
- **PREM-13**: N1 deletes `WF_VBLK_MAX` (B derives from the level's vw) and updates window_span.c's comment;
  `WF_VBLK_MIN` stays (§3.4, §2).

## 0. Goals (ranked; a conflict goes to the higher one)

| # | goal | who benefits | checkable form |
|---|---|---|---|
| G-1 | **Answer identity.** Every artifact answers exactly as today, at every layer and target; at `armv8-a` the NEON block returns 1 iff every byte of [p, p+K) is in the stretch's set. | every caller | G2-V run at the arm64 target (§8.1) AND the D27 blinded G2-N (§8.2): 0 differences against python `re` on guard-page subjects; the probe's exhaustive lane check (§13 item 4) is the design-time witness |
| G-2 | **Nothing else moves.** x86 artifacts (both layers, every x86 target), the portable target, and every `-fno-memfn-simd` artifact are identical to the merge base modulo the abi mask [r209 SOUND-3]; at `armv8-a` the NEON deny restores the base's bytes modulo the same mask; `mf_kernel_find_any` at armv8-a renders the body and selector as today [r209 SLOT-1]. | default-build users, x86 users, pcrec-bench's per-program hashes | the identity gate (`span_vector_identity.py` shape, its declared mask M1-M9) over the corpus + SPAN-SEED at widths 32 and 4095: 0 movers at x86-64, x86-64-v3, generic and SIMD-off; at armv8-a 0 movers under the deny, movers only at V sites without it; `targets_check.c`'s `admission("armv8-a", 0, 0, "body")` green |
| G-3 | **No repeated LOSS on the Mac where it ships, and a WIN somewhere.** NEON V beats the CURRENT best scalar layer on the target hardware. | `-fmemfn-simd` users on arm64 | card C6-N (§6, kit, unofficial) then the pcrec-bench verdict on the Mac via main (official, D144 add. 4): 0 repeated LOSS against the reference arm (§6.2), >= 1 WIN (D155 item 2), every real-site ratio printed (§6.3); ACCEPTED only if the owner admits Mac readings as verdict-grade for these cells (D147 add. 8, §12 Q-7) [r209 SLOT-4]; until then CANDIDATE behind the OFF switch |
| G-4 | **One mechanism per question.** Which level a V stretch renders at is ONE declared table (§4.2) in window_vform.c with its searcher; a level's shared C spellings come from ARV-11's one table; one selector writer. | maintainers (D204, R-1's reading) | [r209 SLOT-3] (a) every `LV_` line in window_vform.c lies inside the V level table's initializer: `awk '/^static const .*v_levels\[\]/,/^};/' memfn/src/window_vform.c \| grep -c LV_` equals `grep -c LV_ memfn/src/window_vform.c` (1 after N1, 2 after N2); (b) the shared vocabulary is not spelled in the file: `grep -c -E '__m(128\|256)i\|_(loadu\|set1)_\|_(and\|or)_si(128\|256)\|uint8x16_t\b\|vld1q_u8\|vdupq_n_u8\|vandq_u8' memfn/src/window_vform.c` = 0 after N2 (each such spelling is `kit_level_c(..)` text); (c) one selector writer: `grep -c 'return %s__%s(' memfn/src/vany.c` = 0 and `grep -c 'kit_selector(' memfn/src/vany.c` >= 1 |
| G-5 | **The floor rule stays exact at arm64.** SIMD-on at `armv8-a` = SIMD-off plus guarded blocks only (D155 item 6). | the C18 contract | `make test-memfn-simdfloor` with an `armv8-a` NAMED witness, green on the Mac AND on the dev box (armv8-a cells counted SKIPPED there, §8.4) |

Non-goals: SVE/SVE2 (no Apple core has SVE, isa_evaluation.md; no arm64 bench box has it); run-time dispatch
([MEMFN-RTDISPATCH]); 32- and 64-byte unrolled blocks (measured directionally in §13, filed with a trigger, §3.4);
widening V's k bounds (§4.4: a wfS change at every target, its own event); x86 V development (the dev box's
item); flipping `-fmemfn-simd` on by default (its own ruled event); NEON forms of vrun, mfind, vany or fn-pair
(vany SKIPS the arm64 level, §4.7); big-endian aarch64 as a TESTED target (the text is endian-safe by
construction, §3.6, but nothing runs it); the unified (form, level) relation (§4.8: named, filed with a trigger).

## 1. Premise and today

| fact | command | seen |
|---|---|---|
| base | `git -C $W rev-parse HEAD` | `9295a785f8c5a769acce4aae928a9381c6ec89b8` (code = fe541e182's; rev 1's base 363235e87 differs in comments only) |
| V's level is hard-coded | `grep -n LV_X86_W32 $W/memfn/src/window_vform.c` | 6 lines: 117, 118, 164, 165, 170, 173 |
| arm64 target exists, no level | `grep -in neon $W/memfn/src/targets.def` [r209 PREM-7] | :51 (comment, `NEON`), :94 `MF_TARGET(MF_TGT_ARMV8_A, "armv8-a", ..., MF_NO_NEEDS, "neon", ...)`, :95 |
| NEON compiles | `gcc-16 -O2 -march=armv8-a -S` of a `vceqq_u8`+`vmaxvq_u8` function | `cmeq` + `umaxv` emitted |
| levels named outside levels.* | `grep -c LV_X86 $W/memfn/src/{vany,vrun,window_vform}.c` [r209 SOUND-4] | 22: vany 2, vrun 14, window_vform 6 (rev 1's `grep -v levels` also dropped window_vform.c:164, `art->levels >> LV_X86_W32`) |
| V at arm64 TODAY | `$W/build/pcrec -p rx -fmemfn-simd=armv8-a -o $S/hex_fon.c --pattern '[0-9a-f]{32}'` (build: `make -j8 CC=gcc-16 build/pcrec` in `$W`) | the wrapper `rx_mf1_vs0` calls `rx_mf1_vs0__body` (the H64 text, 31 inline range tests); `RX_MEMFN_FORMS "none"`; `RX_TARGETS "arm64:armv8-a"`; the family guard `#if !(defined(__aarch64__))`; no region (no `pragma` line) |
| the header writer is region-gated [r209 PREM-11] | `sed -n 225,235p $W/src/gen/memfn_targets.c` | `if (!cx->job->region_placed) return "";` first line of `pcrec_memfn_target_headers`; `region_placed` set only by `pcrec_emit_target_open` (:288), which returns early when the target's region text is "" (armv8-a) |

So today an arm64 SIMD-on artifact already carries V's WRAPPER (option A, block_span.md §5: the wrapper is at
every layer and target) and no level block, because `wf_span_v_define` admits only `LV_X86_W32`
(window_vform.c:164). NEON V adds what an artifact can see: the level block and the selector's replaced call
at targets admitting the new level, and (P1 + N2) the `<arm_neon.h>` line ahead of where a region would be.

## 2. Site map (found by grep at the base) [r209: PREM-1/2/3/4/5/8/9/10/11/12/13, SLOT-1/2/5/6/11/14]

| site | what NEON V does there | unit |
|---|---|---|
| `src/gen/memfn_targets.c` `pcrec_memfn_target_headers` (:225-232) | the class fix: write the kit's header facts whenever the art has any, region or not (§3.8); its comment's premise "no region => no level renders" restated | **P1** (pcrec-side, request to main) |
| `tests/memfn/simd_floor_check.py` :452-454 (empty region => bad), `tests/memfn/target_text.py` `header_run`/`moved_headers_aside`/`moved_out` (:69-106) | the empty-region rule reads the target's needs (empty region legal iff needs empty, guard never empty); the header run anchors on the region open where there is one, else on the target-headers position (after the prologue's last `#include`) | P1 (the check half of the class fix) |
| `memfn/src/levels.def` (2 rows; ORDER comment) | +1 row, the arm64 level: family `arm64`, needs `neon`, its include bit, vw 16 (DERIVED: the register), test_march `armv8-a`, forbid 0, stamp `<s>`; ORDER becomes "ascending width WITHIN a family" | N2 |
| `memfn/include/memfn.h` `MF_INC_LEVEL_*` (bits 1, 2); `mf_levels()` comment (:2050, "ascending width"); `mf_kernel_find_any`'s contract sentence | +1 bit `MF_INC_LEVEL_<S>` (1u << 3); "ascending width within a family"; "a target admitting no level THIS KERNEL HAS A FORM FOR renders the body and selector alone" | N2 |
| `memfn/src/fields.def` (`NO_<level>` classes, POSITIONAL after SIZE) | the row brings its class `NO_<token>`; appended last among the levels, it renumbers every later class (gate.c's `_Static_assert` holds the order; r209 premise: no test reads a class index) | N2 |
| `memfn/src/includes_c.def` | +1 row: `"#include <arm_neon.h>\n"` | N2 |
| `memfn/src/levels_c.def` (ARV-11, new; window_split.md §9) | the ops list and the (level, op, text) rows for x86 (N1), the arm64 rows (N2); compiled into levels.c; joins Makefile KITHDRS and check_targets.sh's file list | N1, N2 |
| `memfn/src/vany.c` :208 (`levels = kit_target_levels(t)`), :221-223 (the refusal) | `levels` masked by the levels with an `ops_of` row (SKIP, §4.7); the refusal stays for an unknown target only; ARV-6: `vany_selector` writes through `kit_selector` (S2996 re-aimed) | N1 (ARV-6), N2 (the mask) |
| `tests/memfn/targets_check.c` :317 `admission("armv8-a", 0, 0, "body")` | unchanged literal, now a witness of the SKIP (G-2) | N2 (gate) |
| `memfn/src/window_vform.c` `vs_w32_block`, `wf_span_v_define` | the V LEVEL TABLE (§4.2) replaces the 6 `LV_X86_W32` lines; the span function, its refusal and flush-last move to the shared `vs_span_fn`, the set walk to the shared `vs_set_bitmap`; x86's block test becomes `vs_nib_b` reading `kit_level_c`; `vs_tbl_b` is added | N1 (table, shared writers, x86 row), N2 (NEON row) |
| `memfn/src/window.h` `WF_VBLK_MAX` (:298) | DELETED (B = the level's vw where K >= vw, else `WF_VBLK_MIN`); `WF_VBLK_MIN`, `WF_VWIN_*`, `WF_VSCAN_*` unchanged [r209 PREM-13] | N1 |
| `memfn/src/window_span.c` (:47-51, the comment over the two `_Static_assert`s) | comment names `vs_span_fn` instead of `vs_w32_block` and drops "its B choice"; Table wfS untouched (§4.4) | N1 (comment only) |
| `memfn/src/options.def` | +1 deny row `<deny>` (§5); the `span-vector` row's doc string becomes level-neutral [r209 PREM-12] | N2 |
| `memfn/src/formhash.c` | +1 form id `span-vector-<s>` (one instance, k 31 at armv8-a), its own dep; `span-vector`'s three x86 instances untouched [r209 PREM-10] | N2 [r209 SLOT-5] |
| `memfn/data/cards/kit-grid.tsv`, `memfn/tests/span_forms/c6n_rule.md` | the C6-N row, visibly UNMEASURED, a new `kit-grid@N` rev; the rule file, committed before any timing | N2 [r209 SLOT-5] |
| `memfn/tests/check_targets.sh` | the aarch64 vocabulary; the per-family "enable a need" spelling; admission's refusing cell (`+nosimd`, §8.4); `top` per host family; needs-suffice for a V-only level | N0 (vocabulary, rules), N2 (the arm64 cells read the row) |
| `memfn/tests/run_g2_pres.sh` :80, :802-814 | level coverage per host family; other-family levels SKIPPED and counted | N2 |
| `tests/memfn/simd_floor_check.py` (:164-176 regexes, :445 population, :573 width->stamp, :116 FLOORS, :177 C9_MARCH, :173 PSHUFB, :657 -O0 compile), `simd_bounds.tsv`, `simd_guarded_check.py` NAMED | stamps from `mf_levels()`; per-host-family cells (other family SKIPPED, counted); arm64 C9 cells; the -O0 rule's level instruction per family (`pshufb` / `tbl`); a measured armv8-a FLOORS row; +1 bound row; +1 NAMED witness | N2 |
| `tests/memfn/span_vector_identity.py` (:94, :210), `memfn/tests/g2_vspan.py` (:220-225, :301, :670), `tests/memfn/span_pins.py` (:103), `memfn/tests/span_forms/cards.py` (:794) | the `__w32` literals read the level table's stamp for the target | N2 |
| `memfn/tests/g2_vspan.py` TARGET, `g2/g2_vspan_drv.c`, `g2/g2_vwhole_drv.c` | TARGET per host family; the drivers' host test a family fact (aarch64: none; never `__builtin_cpu_supports`) | N3 |
| `tests/axes/memfn_arm.py` | the deny's `MEMFN_CLASS` rows: ASSERT_ZERO at both layers on every host [r209 PREM-4] | N2 |
| `tests/mech/sabotages/` + `tests/memfn/c4_allowlist.tsv` | the re-aims of §8.3; the NEON `_b` rows and their C4 allowlist rows (+ C4_ALLOW_FLOOR review) | N1 (re-aims), N3 (new rows) |
| `memfn/tests/span_forms/cards.py` | the Darwin box path (no `taskset`, no `/proc/stat`) and the arm64 layer rows | N4 |

## 3. The NEON form

### 3.1 The block test: a 256-bit bitmap through a 32-entry table lookup

x86's block test is the NIBBLE test because `pshufb` indexes 16 entries per lane: two 16-entry tables
(high nibbles 0-7 and 8-15, the second reached through `xor 0x80`) and a third lookup for the bit
(block_span.md §4.1, §4.3). NEON's `tbl` with two registers (`vqtbl2q_u8`) indexes 32 entries, which is the
whole 256-bit membership bitmap addressed by `x >> 3`. So the NEON form is a different, shorter algorithm, not
x86's ops re-spelled:

```
x  = load 16 bytes at p                      vld1q_u8(p)                       ldr q
by = bitmap[x >> 3]   (32-entry lookup)      vqtbl2q_u8(T, vshrq_n_u8(x, 3))   ushr + tbl (2 regs)
bt = 1 << (x & 7)     (16-entry lookup)      vqtbl1q_u8(B, vandq_u8(x, 7))     and + tbl (1 reg)
ok = (by & bt) != 0, per lane                vtstq_u8(by, bt)                  cmtst
all lanes ok?                                vminvq_u8(ok) == 255              uminv + umov + cmp
```

`T` is the stretch's set as 32 bytes (bit `x & 7` of byte `x >> 3`), computed by the kit from `w->set[st->i]`
by the shared set walk (§4.1) that also yields x86's nibble tables; `B` is the constant
`{1,2,4,...,128,1,2,...,128}`. Correct for every set, the empty and the 255-member ones included: `x >> 3` is
always in 0..31, so `tbl`'s out-of-range zeroing never fires (contrast `pshufb`, whose zeroing the x86 form
relies on). The probe holds it exhaustively (§13 item 4: 1,064,960 (set, byte, lane) cells, 0 mismatches;
r209's soundness lens: 4,751,360 cells, 0 mismatches).

Measured against the alternative (§13 item 2): the nibble test ported to NEON (one 32-entry lookup of
`(x & 15) | ((x >> 3) & 16)` plus the bit lookup) is 14-20 % slower than the bitmap at every K in the PASS
regime (K 31: 2.16 vs 1.81 ns; K 256: 17.8 vs 15.6 ns). **MEASURED, directional, pass regime only** (the nibble
arm has no uniform column; its whole-search effect is bounded by the pass fraction) [r209 MEAS-6]. The bitmap is
the form (D155 item 4: fastest wins).

### 3.2 The reduction (the movemask substitute)

V needs only "are all lanes true", never a lane index, so NEON needs no movemask emulation: one across-lanes
minimum `vminvq_u8` (`uminv`). The `shrn`-narrowing substitute (`vshrn_n_u16(.., 4)` to a 64-bit word, compared
with all-ones) measured the same within noise per call (§13 item 2: K 31 pass 1.80 vs 1.81 ns; K 1000 61.6 vs
61.6) and whole-search (r209 measurement lens, 12 pairs at both real shapes within 1 %). CHOSEN: `vminvq_u8`, one
ACLE intrinsic; labelled MEASURED-EQUAL on M1 Max (D149), re-opened by a box where they differ.

### 3.3 The emitted text, per V stretch, inside the arm64 bracket [r209 SOUND-1]

Names follow block_span.md §4.1's rule; `<s>` is the level's stamp (§12 Q-2). B = 16 always (§3.4). The two
table vectors are loaded ONCE in `__<s>` and passed to `_b` (rev 1 loaded them in `_b`, and gcc-16 re-loaded the
32-entry pair on every trip of the loop at K >= 33):

```c
static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>_b(const unsigned char *p, uint8x16x2_t t, uint8x16_t b)
{
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(b, vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>(const unsigned char *rx_mf1_s, size_t rx_mf1_c)
{
    static const unsigned char m[32] = { <the set's bitmap, index order> };
    static const unsigned char bb[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };
    const uint8x16_t b = vld1q_u8(bb);
    const unsigned char *p = rx_mf1_s + rx_mf1_c + LO;
    size_t i = 0;
    for (; i + 16 < K; i += 16) if (!rx_mf1_vs0__<s>_b(p + i, t, b)) return 0;
    return rx_mf1_vs0__<s>_b(p + (K - 16), t, b);
}
```

then the selector's one line `return rx_mf1_vs0__<s>(rx_mf1_s, rx_mf1_c);` by `kit_selector`, `__body`
unchanged (its `unused` attribute already covers the uncalled body, block_span.md §5), the include bit on the
ART (`art->includes |= kit_level(row->level)->includes`), written by pcrec at file scope at the target-headers
position (P1, §3.8), and the MEMFN_FORMS token `span-vector@<s>`. The function `__<s>`'s head, loop and
flush-last are written by the shared `vs_span_fn` (§4.1), the same writer x86's `__w32` uses; only `_b`'s body
and `__<s>`'s two table loads are the NEON writer's.

- **No `#if`, no `#include` in kit text** (D155, review r5 X-1): the family guard comes from pcrec's target
  text; the header is an `mf_includes` fact. The armv8-a target has `MF_NO_NEEDS`, so it has no region
  (targets.c's `MF_NO_NEEDS "", ""`): NEON is the baseline OF THE FAMILY, and the artifact needs a NEON-enabled
  compile (§7's match_api.md hunks) [r209 SOUND-2].
- **Fidelity** (§13 items 5, 8): rev 2's text, compiled `gcc-16 -O2 -march=armv8-a`, keeps both table vectors
  in registers across the loop: per block `ldr q`, `ushr`, `and`, `tbl` (2 regs), `tbl` (1 reg), `cmtst`,
  `uminv`, `umov`, `cmp`, branch, plus 3 loop-control instructions (rev 1's text: + `ldr q` + `movi` per trip).
  It compiles warning-free under Apple clang 21 (`-O2 -Wall -Wextra`) and gcc-16 `-O0 -Wall -Wextra`; under
  gcc-16 `-march=armv8-a+nosimd` it is refused (`inlining failed ... 'vminvq_u8': target specific option
  mismatch`), which is §7's documented contract.
- **Tables as function-local `static const` arrays loaded by `vld1q_u8`**, never vector literals: see §3.6.

### 3.4 Block width B (D149) [r209 MEAS-6, PREM-13]

| constant | value | label |
|---|---|---|
| vw (the level's register width) | 16 | DERIVED: the AArch64 Q register |
| B | 16 at every K | CHOSEN: B = vw (the largest block one register holds); 2- and 4-register blocks measured faster in the pass regime at K >= 64 and declined for the real sites (K 31, where B 32 is unreachable); same rule as x86's (B = the level's vw where K >= vw, else `WF_VBLK_MIN`), so the x86 row keeps B in {32, 16} with no byte moved, and `WF_VBLK_MAX` (a second spelling of x86's vw 32) is deleted in N1 |
| K >= 16 | safety floor | DERIVED (block_span.md §4.2): below 16 no block fits; `WF_VBLK_MIN`, read by `vs_span_fn`'s `kit_fail` and window_span.c's two `_Static_assert`s |
| the loop (not unrolled) | 1 block per trip | MEASURED as a form on M1 Max (§13 item 2), directional, CANDIDATE until C6-N |

The 2- and 4-register blocks (AND of the lane masks, one reduction per 32 or 64 bytes) were measured as
alternatives (§13 item 2): they win in the pass regime at K >= 32 (K 256: 13.3 / 11.5 ns vs 15.6 for B = 16;
K 1000: 52.9 / 46.4 vs 61.6) and lose when the span fails in its first block (fail0, K 64: 1.93 / 2.97 vs 1.30
ns, rev 1's harness; harness-bound, §13 item 7). The uniform regime was not measured for them. They are an UNROLL
(D149: measured, never adopted silently), and every real V site has K = 31 (block_span.md §0.1). So B = 16 only.
FILED, not built (D77): a 32-byte NEON block, trigger "a real V site with K >= 64 enters the corpus or the bench,
or C6-N's long-K cells read a standing WIN margin under 2x".

### 3.5 Over-read and boundary argument

block_span.md §4.2's argument holds with B = 16: the hoisted bound puts [p, p+K) inside the subject; each trip
reads [p+i, p+i+16) with i+16 < K; the final block reads [p+K-16, p+K), K >= 16. No read below p or at/after
p+K on any path. `vld1q_u8` has no alignment requirement (byte elements; AArch64 normal memory allows any
address), so an unaligned span needs nothing. The `m`/`bb` table loads read the kit's own static arrays (rev 2
moves them ahead of the loop; they read no subject byte). r209's soundness lens hand-executed rev 1's text at
K 16..1000 and ran 8.9 M guard-page cases, 0 faults; rev 2's change touches no subject address.

### 3.6 Answer identity, lane order and endianness

Today's text and V compute the same pure conjunction over the same bytes (block_span.md §4.3). Lane order:
`vld1q_u8` loads byte i into lane i, and `tbl` indexes lanes, on BOTH endiannesses, so tables written in INDEX
ORDER into byte arrays and loaded with `vld1q_u8` are endian-safe. A GNU vector literal `(uint8x16_t){...}` is
NOT (its element order follows GCC's big-endian lane numbering, the inverse of `vld1q_u8`'s); the writer never
emits one. The family guard `defined(__aarch64__)` admits `aarch64_be`; the text is correct there by this
argument but untested (§12 Q-4). x86's lane-order hazard (`_mm*_set_epi8` takes the highest lane first,
block_span.md §4.1, r68 SOUND-1) has no NEON counterpart in this text.

### 3.7 Compilers

The text is ACLE intrinsics only (`<arm_neon.h>`), valid under gcc and clang. On the Mac the platform compiler
is Apple clang (the plain `gcc`); pcrec's house compiler there is `gcc-16`. Both compile it (§13 items 5, 8).

### 3.8 The header on a target with no region (P1) [r209 PREM-11]

**Defect class:** "has a region" stands in for "has a level". At the base every target admitting a level has a
region (x86), so pcrec's header writer returns "" without one (`memfn_targets.c:230`, its comment's premise
"no level renders"). armv8-a admits a level from N2 and has no region, so `<arm_neon.h>` would never be
written and every NEON V artifact would fail to compile (`unknown type name 'uint8x16_t'`, r209 V1).

**Sites, by grep** (`grep -n 'region_placed\|has_region' src/gen/*.c`: 4 code sites + the field):
- :230 `if (!cx->job->region_placed) return "";` — THE STAND-IN. Fix: drop the early return; the writer's text
  already follows its inputs: the held lines exist only where a region opened (`pcrec_emit_include_line` holds a
  line only inside one), and `inc` is the art's (and each compound part's) header facts. With no region and no
  facts the text is "" as today. The comment's premise is restated ("" when the art has no header facts and
  nothing is held).
- :257 `pcrec_memfn_target_has_region` — the region fact itself: correct.
- :274 `pcrec_emit_include_line` — holds a line only where it would land inside a region: correct (no region,
  the plain line is at file scope already).
- :286/:288 `pcrec_emit_target_open` — opens a region only where there is one: correct.
So one site changes. The mark the text replaces (`pcrec_emit_target_headers_mark`) is placed in every artifact
but a part, at file scope after the prologue's `#include` lines, so the line lands where match_api.md
§6.3.10¶15 says headers go, with or without a region.

**Check sites** (same class, tests side): `simd_floor_check.py` :452-454 refuses an empty region for any target
with a level (fix: an empty region is legal exactly where the target's needs are empty; the guard is never
empty); `target_text.py`'s header helpers anchor the header run on the region open (fix: on the open where there
is one, else on the target-headers position, the line after the prologue's last `#include`). 6 `t['open']`
readers in 2 files (r209 premise), each re-read under that rule.

**Identity proof:** inert at the base by construction (every art with a nonzero `MF_INC_LEVEL_*` bit is at a
target with a region); the identity gate over the corpus at x86-64, x86-64-v3, generic, armv8-a and SIMD-off,
both engines, reads 0 movers with P1 alone. Not an abi event (no byte moves). Because it edits src/gen beyond an
abi package, it is a REQUEST to main (§12 Q-8), landing before N2.

## 4. Where it lives

### 4.1 Recommendation: the TABLE route, one span writer, one writer per algorithm [r209 SLOT-11]

**Recommended: N1 lands ARV-6 + ARV-11 first, as their own no-mover unit, builds the V LEVEL TABLE in
window_vform.c with its x86 row only, and splits V's level block into a shared span writer and a per-algorithm
block writer; NEON V (N2) is then one row in each of levels.def, levels_c.def, includes_c.def, options.def,
formhash.c, kit-grid.tsv and the V level table, plus its block writer `vs_tbl_b`.**

Grounds:
1. **The design of record says so.** The architecture note fires ARV-6 + ARV-11 on "R-48's architecture note
   (the next per-level form)" (B-s2) and its goal 4 lands a remodel "FIRST, as its own answer-identical unit"
   at its event; window_split.md §9 names the table's home (a `.def` beside targets_c.def, compiled into
   levels.c, its lookup the only public name; vform and vrun.c call it).
2. **The admission fact is R-48's to decide** (B-s2 bounds ARV-11 at spelling and leaves "which levels does the
   V form serve", mech row S3535, to R-48). §4.2 decides it as a declared table.
3. **R-1's reading of D204** puts each table's layout in its owning file: ARV-11's rows in levels.c (reached by
   `kit_level_c`); the V level table in window_vform.c (static; read only by its searcher).

**One fact, one writer.** The span function (head, `p = S + C + LO`, the loop, the flush-last block) and the
K >= 16 refusal do not depend on the block algorithm, only on B; they are ONE fact for both levels. N1 moves them
into `vs_span_fn(o, rc, st, fn, blk, b, args)` (static, window_vform.c), which writes them once and calls the
row's block writer for the `_b` helper and any per-call setup lines (`__<s>`'s two table loads at arm64; none at
x86). The set walk (`kit_pos_in(w->set[st->i], x)`, S3525's anchor) likewise moves into one `vs_set_bitmap(w, st,
bm[32])`; x86's nibble tables and NEON's bitmap are both computed from that bitmap. At N1 the split is
answer-identical at x86 (byte identity is its control), so the anchors move once, at N1, and keep count 1 after
N2 (§8.3).

**What the table route CANNOT do.** ARV-11's table spells a level's SHARED vocabulary (vector type, load,
broadcast, and/or). It cannot make one block writer emit both levels' blocks, because the two block tests are
different ALGORITHMS (§3.1), and their nearest "same-named" ops have different semantics: `pshufb` zeroes a lane
on index bit 7, `tbl` on index >= 16 or 32; `movemask(cmpeq(and, 0)) == 0` tests a FAILURE mask, `vtst` + `uminv`
a SUCCESS mask. A vocabulary entry `lookup16` spelled `pshufb` on one row and `vqtbl1q_u8` on the other would be
one name over two meanings. Running x86's nibble algorithm on NEON is measured 14-20 % slower (§3.1). So the V
level table's row names a BLOCK WRITER (two after N2: `vs_nib_b`, x86's block test lifted out of `vs_w32_block`
and re-spelled through ARV-11 with zero byte move; `vs_tbl_b`, NEON's), each reading ARV-11 for the vocabulary
it shares and spelling its algorithm-specific ops itself.

### 4.2 The V level table (window_vform.c, static) [r209 SLOT-10: k-bounds and B-rule columns dropped]

```
V LEVEL TABLE (v_levels[]), first match over the art's admitted levels, widest first:
  level        block writer
  LV_X86_W32   vs_nib_b
  LV_<arm64>   vs_tbl_b
```

- Its searcher `vs_level_of(art)` (static) returns the first row whose level is in `art->levels`, or none;
  NONE is the family's absent-row semantics: the stretch keeps its wrapper and the selector calls `__body`
  (today's arm64 bytes; §4.8). `wf_span_v_define` calls it once and, with a row and the sink's bracket, opens
  `simd_open(row->level)`, sets `art->includes |= kit_level(row->level)->includes`, calls `vs_span_fn` with
  `row->writer` and `b = k >= vw ? vw : WF_VBLK_MIN` (`vw = kit_level(row->level)->vw`), closes, and passes
  `(top, row->level)` to `kit_selector`; the form token is `span-vector@<kit_level(row->level)->stamp>`.
  This replaces the 6 `LV_X86_W32` lines (window_vform.c:117-173) by reads of the row; mech row S3535 re-aims in
  N1 (B-s2: it binds "the admission change").
- No row's level is named anywhere else in the file (G-4 (a)).
- A target admits at most one family's levels (levels.c `admits`), so the table never picks across families;
  "widest first" orders x86's future rows and is a no-op on arm64.
- The B rule is ONE line in `wf_span_v_define` (rev 1 restated it per row); the k range is the wrap bounds,
  with no per-row column until a narrowing is measured (D77; §4.4).
- The table is the one place "at which level a V stretch's block renders" lives. It is not a second walk over a
  decision table already walked: wfS decides WHETHER a stretch is a V stretch (every layer); this table decides
  AT WHICH LEVEL its block renders (SIMD-on only). Plain first-match array (Q-5's leaning, plan_frame.md R5's
  shape): the deny is the options row's (§5) and the rows serve no contract field.

### 4.3 ARV-11's table: what N1 builds and what it does not [r209 SLOT-9, SLOT-12]

N1 is the arch note's unit as filed (B-s2), with H4's five choices made here:
- **File and shape:** `memfn/src/levels_c.def`, compiled into levels.c. ONE file declares the ops and holds the
  rows: `MF_LEVEL_OP(LC_TYPE)`, `MF_LEVEL_OP(LC_LOAD)`, ... (the op list, which also generates kit.h's op enum by
  inclusion: no second hand-kept list), then `MF_LEVEL_C(LV_X86_W16, LC_TYPE, "__m128i")` rows, one per
  (level, op). A missing (level, op) row is NULL. Joins Makefile KITHDRS and check_targets.sh's file list.
- **Lookup, one signature:** `const char *kit_level_c(unsigned lv, unsigned b, unsigned op)`: the spelling of
  `op` for a width-`b` block inside level `lv`. levels.c applies the (level, width) rule itself: it resolves the
  row of `lv`'s FAMILY whose vw = b (x86's 16-byte rung inside `w32` reads `LV_X86_W16`'s spellings, which is the
  text today: `__m128i`, `_mm_`), so no caller reads a level's family or vw to find a rung. The row struct is
  static in levels.c (R-1 (1)); unlike `mf_target_c_of` (published: pcrec reads target text across the seam),
  level spellings are read only inside the kit, so no row type is exported.
- **Vocabulary: the ops at least two forms use** (B5: type, broadcast, load, and, or). V's algorithm-specific ops
  are NOT vocabulary (§4.1).
- **Fact columns** (`npos` in vrun's `ops_of`, `vw`/`shift` in `mfind_lv`): UNCHANGED in vrun.c. They are
  per-(form, level) facts of forms NEON V does not touch; moving them is the (form, level) relation's work
  (§4.8), so it is filed with that relation's trigger, not done here (D77, R-1 (3)). Mech rows S815, S816, S817
  do not move.
- **`kit_selector`'s home:** unchanged, ofsskip.c (its callers vany.c after ARV-6 and window_vform.c reach it
  by name; R-1 (2): cross-file function names need no reason).
- **ARV-6:** `vany_selector` writes through `kit_selector`; S2996 re-aims.
- **B-s2's later unit** (level CHOICE and block-OPEN with its include report): V's instance is taken here
  (§4.2: `vs_level_of` chooses, `wf_span_v_define` opens and reports through `art->includes`). vany's (top
  admitted bit, the public out-param `uint32_t *includes`) and vrun/mfind's (fn_rows' order, ofsskip.c's open)
  are FILED with §4.8's trigger; their mech rows (S2995, S3001, S3002, S724, S3004) stay.
- **Control:** byte identity over the corpus at x86-64 and x86-64-v3, both layers, both engines (no-mover at x86,
  as filed), and G2 (vany's `run_g2_any.py`, vrun's G2, G2-V on the dev box).
- **Box:** the identity arm is runnable on the Mac (emission is host-independent: `-fmemfn-simd=x86-64-v3` emits
  x86 text on any host); the x86 G2 runs that EXECUTE x86 text are dev-box arms, OWED to main.

### 4.4 IFACE-4: per-level k bounds [r209 C-2: reconciled; window_split.md §9 corrected]

**V's k bounds must stay LAYER-INVARIANT, so a per-level bound can only NARROW, and a narrowing lives with the
level's row of V (the V level table), not in wfS or window.h.** Reason: Table wfS (window_span.c) decides which
stretches are WRAPPED, and the wrapper is rendered at EVERY layer (option A, block_span.md §5). If wfS read a
level's bounds, SIMD-on and SIMD-off would wrap different stretches, and SIMD-on would no longer be SIMD-off
plus guarded blocks (D155 item 6, the floor rule; C18). So:
- the WRAP bounds (`WF_VWIN_*`, `WF_VSCAN_*`, window.h) stay as they are and stay level-free;
- a level whose card measures a loss INSIDE the wrap bounds narrows ITS block's range (k, or the stretch's role:
  scan vs window, §6.3) as a column of its V level table row, added with that first measured narrowing: the
  stretch stays wrapped and the selector calls `__body` there (today's arm64 bytes);
- a level that would WIN OUTSIDE the wrap bounds cannot widen them alone: that moves the wrap at every target
  and layer, a wfS change with its own measurement on every box (a non-goal).

window_split.md §9's [r206 IFACE-4] bullet put a NEON bound change in "window_span.c's two holds plus N window.h
lines"; that home would break the floor rule, so this lane corrects the bullet on the same branch (the kit's
doc), pointing at this section. Consequence for window_split.md's Goal 2 ("NEON V touches only window_vform.c +
one window.h line"): NEON V adds ZERO window.h lines, and N1 REMOVES one enum member (`WF_VBLK_MAX`, §3.4); the
files NEON V touches outside window_vform.c are the level's own tables (§2), which Goal 2 does not count.

The NEON row starts with NO narrowing: the x86 bounds, "UNMEASURED ON arm64, CANDIDATE until C6-N" (D149,
§9). The per-call probe gives no reason to narrow inside the window role; the scan role's whole-search loss
(§13 item 9) is exactly the case this rule covers, and C6-N decides it (§6.3).

### 4.5 D155 and D204, applied

- **D155 (a function that does work contains no `#if`):** no kit function gains an `#if` (the kit's only `#if` is
  targets_c.def's host chain); the emitted functions contain none; the guard is pcrec's, around them.
- **D204 (R-1's reading):** levels.c owns levels.def and levels_c.def and their searchers (`kit_level`,
  `kit_level_c`, `kit_target_levels`); window_vform.c owns the V level table and its searcher; neither table's
  layout is read outside its file.

### 4.6 R-1 (the owner's D204 reading), applied [r209 SLOT-8, PREM-6]

R-1: D204 protects REPRESENTATIONS, not names; a table's or struct's layout is read or written only in its owning
file; applied when code is touched for a reason, never by a stand-alone refactor; measured by the table census.
- **ARV-11's table (levels.c):** its row struct is not exported; `kit_level_c(lv, b, op)` returns one string
  (§4.3). Adding an op touches levels_c.def only (the op list generates the enum).
- **The V level table (window_vform.c):** static, read only by `vs_level_of` and `wf_span_v_define`;
  window_span.c reads no part of it.
- **`mf_level` (levels.def's rows):** NOT wrapped. `mf_level` is memfn.h's PUBLISHED struct, returned by the
  public `mf_levels()` and `kit_level()`; its fields are a header contract (D1), so a change to them already
  touches every reader by contract, and accessors would encapsulate nothing the header does not export. Rev 1's
  three accessors (`kit_level_stamp/includes/vw`) are DROPPED (D77; R-1 (3): no new accessor over a public
  struct to save later work). After N1 window_vform.c reads `kit_level(row->level)->stamp/includes/vw` in ONE
  function (`wf_span_v_define`) through the row's level, instead of three hard-coded `kit_level(LV_X86_W32)->`
  lines.
- **Measure:** the `tables.py` census at N1 and N2 (0 new table names in another file's function bodies) AND,
  because the census blanks `->member` and keys tables by bare name (r209 PREM-6; its one CROSS today, `ops_of`,
  is a name collision), the accessor grep over every kit file:
  `grep -c 'kit_level([^)]*)->' memfn/src/*.c` — today 10 (ofsskip 3, vany 4, window_vform 3); after N1 at most
  10 with window_vform's reads in one function; no file that has none today gains one. Keying tables.py by (file,
  name) is the kit's PLAN item (trigger: the next D204 census use), not this note's.

### 4.7 vany at the arm64 level: SKIP [r209 SLOT-1 = PREM-1]

vany.c:221-223 refuses the whole kernel when the target admits a level with no `ops_of` row; after N2 armv8-a
admits the arm64 level and has no NEON vany form (a non-goal), so `mf_kernel_find_any` at armv8-a would flip from
"body + selector" to -1. Ruled: SKIP. N2 masks the target's levels by the levels vany has a row for, at :208:
`levels = kit_target_levels(t) & vany_served` (`vany_served` = the OR of `1u << lv` over `ops_of` rows with a
type, computed once). The loops at :221/:234/:239 then never see an unserved level, so their lines (and S3003/
S3004's anchors) do not move; the refusal at :221-223 can only fire for a served level missing a spelling, which
is an internal inconsistency (kept). memfn.h's contract sentence becomes "a target admitting no level this kernel
has a form for (the portable one, and armv8-a) renders the body and selector alone" (D80: the kit's public
header IS its contract; N2's spec hunk). Witness: `targets_check.c:317`'s armv8-a literal, unchanged, green.

### 4.8 The family "which levels does form F serve, by what writer" [r209 SLOT-10]

**Named.** After N2 the question has four spellings: (1) vany: presence of `ops_of[lv]` (vany.c:96-101);
(2) vrun: one `mf_formdecl` per level plus `rungs` (vrun.c:440-449), gated by `CM_NO_LEVEL`; (3) mfind: the same
decl shape plus `mfind_simd[MF_NLEVEL]` (vrun.c:548-550, :706-711); (4) the V level table (§4.2). Plus the
level-ORDER fact (vany_selector's top bit, ofsskip's rungs, check_targets.sh's `top`). At the base the
absent-row semantics differ (vany refuses, vrun/mfind do not offer the row, V hard-codes); after N2 they are ONE:
**a level a form has no row for is not served, and the form renders its scalar body there** (vany by §4.7's mask,
vrun/mfind by row absence, V by `vs_level_of` returning none).

**General form.** One declared (form, level) -> writer relation, owned beside levels.def (levels_c.def's
neighbour, so "a new level FAMILY becomes one facts row plus one spelling row", B-s2's unlock), with that one
absent-row semantics; it also takes the per-(form, level) fact columns (`npos`, `vw`, `shift`, §4.3) and B-s2's
level choice and block-open. Unlocks: adding a level cannot change another form's answer at the new family's
targets (SLOT-1 by construction); a NEON vrun/mfind/vany is one row each; `--list-axes`/REACH could list "form F at
level L" from one table.

**Not built now (D77).** NEON V alone does not need it: the SKIP semantics is already one rule after N2, and
moving vrun/mfind's tables is a refactor for later work (R-1 (3)). **Trigger:** the first form OTHER than V that
gains a second family's level (a NEON vany, vrun or mfind row), or a fifth member of the family.

## 5. The deny row [r209 SLOT-7, SOUND-3, PREM-4]

```
MF_OPT("<deny>", MF_OPT_DENY, MF_B_ANY, MF_L_SIMD,
       "a long window span of one byte set is tested 16 bytes per step with the target's 16-byte vector "
       "table lookups (arm64); denied, the span's function tests it byte by byte as at -fno-memfn-simd")
```

- **Layer SIMD** (inert at `-fno-memfn-simd`): it removes the level block only; the wrapper stays. Its OFF arm is
  therefore today's arm64 SIMD-on bytes modulo the abi mask (§1's artifact), which is G1's alpha control (D144
  item 4: the change's own deny). `span-vector` (layer scalar) keeps its meaning: it un-wraps the stretch at every
  layer and target, so it denies NEON V too.
- **The key is (form, level), and why** (D155 item 7 reads "one deny per (form, width)"). x86's real V site
  (K 31) already renders a 16-byte block inside the w32 level with no SIMD-layer deny (r209 V14), so a deny keyed
  by BLOCK width would be the arch-blind (V, 16) deny and would move x86 bytes under an ARM verdict. That contradicts
  R-48 ("independent from a simd perspective") and D144 item 4 (the deny is THE CHANGE's own control: this
  change is a level's block, measured by its own card C6-N). So "width" in item 7 is read as the LEVEL's width
  (the precedent rows `vrun-w16`/`vrun-w32` deny levels' rows; at x86 level and width were one-to-one when item 7
  was ruled). The name stays arch-blind and main's to assign (`<deny>`; D147 add. 9). x86 V's own missing
  SIMD-layer deny is a finding for the dev box's x86 V development (§14 F-4).
- The row's `MEMFN_CLASS` rows in `tests/axes/memfn_arm.py`, same commit: `(<deny>, "default")` ASSERT_ZERO
  (inert at SIMD-off) and `(<deny>, "simd")` ASSERT_ZERO **on every host**: the sweep's SIMD layer is
  `memfn_top_target` = x86-64-v3 on every host (run_axes.sh :1337; arm64 has one target, never picked), and
  x86-64-v3 does not admit the arm64 level. `make test-axes` therefore does NOT cover NEON V; NEON's answer
  identity is G2-V's and G2-N's (§8.1-§8.2), its population G1 alpha's (§8.3). Rev 1's "DIFFER at an arm64
  host" and Q-6 are withdrawn. An armv8-a sweep cell is FILED, trigger: a second NEON form, or test-axes gaining a
  per-family layer for any reason. Plus `registry.md` §6¶8a's row and §6¶8b's floor +1.

## 6. The measurement plan

### 6.1 Cards and cells [r209 SLOT-5, PREM-10]

**Card C6-N `span_vector_neon`** (kit, unofficial). Its row in `memfn/data/cards/kit-grid.tsv` (append-only, a new
`kit-grid@N` rev) lands IN N2, visibly UNMEASURED, with the form-hash instance and `c6n_rule.md`; only cards.py's
Darwin timing path waits for N4. The form id is `span-vector-<s>` (its own instance, k 31 at armv8-a, its own dep
`kit:form.span-vector-<s>`), so x86 C6's key `kit:form.span-vector` does not move and an ARM text change stales
only C6-N. Same population as C6 (block_span.md §8), for comparability and because every rung is the 16-byte
one on NEON:
- the 3 real sites (`[0-9a-f]{32}`, `\b[0-9a-f]{32}\b` (with `--features all`), `\d{32}`), width 32;
- window k 16 and 31 at width 32; k 32 and 1000 at width 4095;
- scan k 24 at width 32; k 64 at width 4095;
- k 17 at width 32 (the smallest two-block span, the overlap's worst case: 15 of 16 lanes re-tested);
- every F2-N DIFFERS pattern (§6.4), width 4095.

### 6.2 Arms and layers (both layers, D147) [r209 MEAS-4]

| arm | layer | text | role |
|---|---|---|---|
| V-N | on (`-fmemfn-simd=armv8-a`, gcc-16 -O2) | default | the subject |
| H64 | on | `--memfn=no-span-vector` (inline H64) | **THE reference arm** (the rule's comparison is V-N vs H64) |
| H64.b | on | `--memfn=no-span-vector`, own salted layout pool | H64's A/A (C6's clause) |
| V-body | on | `--memfn=<deny>` (wrapper + `__body`: today's arm64 SIMD-on) | G1 alpha: the change's own deny; a CHECKED A/A of H64 (it differs from H64 only by the wrapper; a non-TIE V-body vs H64 is reported and re-timed, and if it reproduces the rule reads V-N against the faster of the two, named in the RECORD) |
| V-off, H64-off | off (`-fno-memfn-simd`) | default / `no-span-vector` | IDENTITY CHECKS: at armv8-a SIMD-off and V-body / H64 differ only in text that is absent (G-5), so they time the same two texts (r209 measured them identical); reported, not gated |
| V-N-clang, H64-clang | on, Apple clang -O2 | default / `no-span-vector` | compiler axis, REPORTED, not gated (C6c's precedent; §12 Q-3); V-N-clang's reference is H64-clang |

"The CURRENT best scalar layer" (D147) is H64 at the on layer, with V-body as its checked A/A; the off layer's
texts are the on layer's scalar texts by construction at armv8-a, which the identity checks confirm.

### 6.3 Regimes and the rule [r209 MEAS-1 (ARGUED addition), MEAS-2, MEAS-3]

The cards' six regimes plus near-miss-in at the window sites (C6's cuts, by name: not-warm and short-subject VOID
BY METHOD; near-miss at window k <= 32 N/A by construction; `\b..\b`'s miss byte a space). **The risk cells are
the scan site's `random` and fail0-dominated cells** (`random`, and `miss-heavy` where the set's bytes occur;
plain near-miss at the scan site ends in a late failure, where NEON wins): r209 measured `\d{32}` whole-search
`random` at +13 % and plain text at +12 % (V-body 0.640 vs NEON 0.722 ns/B), and this lane re-measured it with rev
2's text (§13 item 9: `random` 0.639 vs 0.721, `eng` 0.732 vs 0.824; `dlog` 2.54 vs 2.21 and `nmi_short` 4.07 vs
3.75 are WINS). Rev 1's per-call "+0.56 ns fail0" is withdrawn as the risk number: per-call fail0 deltas are
harness-bound (+0.035 to +0.53 ns, §13 item 7).

**The rule's power, stated.** `c6n_rule.md` adapts C6's rule (`9a2875a6bf089837`) clause by clause BY NAME:
UNIT, RE-TIME, N/A count, A/A (H64.b, 0.05 VOID rate; V-body as H64's checked A/A, §6.2), WINDOW, first-match
VERDICT, RECORD header, the power statement; plus a DARWIN clause (§6.5). Its FLOOR_MIN is C6's 0.15: **the
verdict cannot see a per-cell regression under 15 %**, so it reads the scan-site 13 % as a TIE and "NO LOSS"
alone does not mean "no site is slower". Therefore:
- the RECORD prints every cell's ratio V-N / H64 (median of medians), always, and a failing-depth histogram per
  cell (the span call's failing byte offset, from the instrumented build that already counts calls), so
  "near-miss" is read by depth, not by name;
- **REAL-SITE TRIGGER:** a real-site cell (the three sites above, any regime) whose ratio is > 1.05 and
  reproduces on RE-TIME fires the contingent arms below BEFORE the bench request, whatever the verdict says.
  The directional probe predicts it fires at `\d{32}` `random` and plain text (1.13).

**Acceptance (G-3):** per (card, layer) on the Mac: 0 repeated LOSS of V-N against H64 over the readable cells;
at least one WIN (D155 item 2); verdict NO LOSS; and the real-site trigger resolved (its arms measured and ruled).
A repeated LOSS confined to one k range or one role is a narrowing of the NEON row (§4.4), re-measured; a repeated
LOSS at the real sites blocks the level (D155 item 2). D147 add. 8 governs whether any Mac reading ACCEPTS (§12 Q-7).

**Contingent arms (NOT built, D77; fired by the trigger):**
1. **Scan-role narrowing:** the NEON row serves window-role stretches only; a scan-role stretch's selector calls
   `__body` (today's bytes there). A program-only byte move (D207), a column of the V level table row (§4.4).
   Directionally it recovers `random`/plain text at the scan site exactly (it IS V-body there) and gives back
   `dlog` -13 % / `nmi_short` -8 %.
2. **The scalar first-byte pre-test** (`if (!in(p[0])) return 0;` ahead of the first block), a new form with its
   own deny and card. **ARGUED, measured directional (§13 item 9): it does NOT recover the scan-site loss**
   (`random` 0.722 vs 0.639, the same 13 %) and it gives back the wins (`dlog` 2.51-2.53, `nmi_short` 4.28 vs
   V-body 4.07). An arm whose `__<s>` is out of line recovers part (`random` 0.687, +7.5 %) and loses the wins
   too. So the loss is not the block's first-byte path but the composition: with the block inlined, gcc-16's
   skip loop around the V call carries two induction variables and one more instruction per skipped byte (asm of
   `dig_on.c` vs `dig_neonpre.c`, §13 item 9; SUSPECTED as the cause). The pre-test stays on the list because the
   rule ruled it as THE contingent arm; the note's prediction is that arm 1 (or a composition change the kit does
   not own, the skip loop's text, pcrec's) is the one that answers the trigger.

### 6.4 F2-N, machine-code fidelity [r209 MEAS-5]

block_span.md §6's F2 applied to arm64: `objdump -d` (or `otool -tv`) of `rx_search` of the SHIPPED artifact
against the C6-N timed build, addresses normalized, on each C6-N cell. The shipped side is defined by the bench's
OWN command line (the CLI with `-fmemfn-simd=armv8-a` and pcrec-bench's flags for the testee, never cards.py's
`artifact()`), so F2-N's population is "cards.py's build vs the bench's command line" and it can catch flag drift
between the two paths; a text defect is G2-V's and G2-N's to catch, not F2-N's. A DIFFERS enters the population
and blocks the landing until the code round rules it.

### 6.5 The regime on the Mac (the target hardware) [r209 SLOT-4, MEAS-7]

- Box: Apple M1 Max (8 Firestorm P-cores, 2 Icestorm E-cores; `sysctl -n machdep.cpu.brand_string
  hw.perflevel0.physicalcpu hw.perflevel1.physicalcpu`), macOS, gcc-16 (Homebrew GCC 16.2.0), Apple clang 21.
- macOS has no `taskset`, and cards.py's quiet sample reads `/proc/stat`. The DARWIN clause: no pin; a warm-up
  spin of at least 300 ms before each timed launch (pcrec-bench O-69's frequency-ramp finding); LAUNCHES 5, the
  median; the A/A arm catches the P/E-core lottery a launch may draw (a launch landing on an E-core reads as an
  A/A non-TIE and is re-timed); the quiet sample is `sysctl -n vm.loadavg` plus a per-launch `getrusage`
  involuntary-switch count, thresholds CHOSEN and labelled in the rule.
- **A whole run on E-cores** (every launch inheriting background QoS, where A/A ties and every arm is 2-3x slower,
  r209 MEAS-7) is caught by the RECORD header: it records the QoS class each timed launch runs at (read by the
  launcher itself, `pthread_get_qos_class_np`) and the warm-up spin's rate (iterations per ms), and the rule REFUSES a run whose spin
  rate is below 0.7x the box's P-core reference (a CHOSEN constant, measured once per box into the rule file).
- Throughput (ns/B, find-all, 1 MiB subjects) as C6; per-call latency is what the probe measured, and the probe
  is directional (D144 add. 1). C6-N is never the alpha tier either (add. 1: "never the loaded Mac").
- **The official verdict is a pcrec-bench run on the Mac via main** (D144 add. 4), testee at
  `-fmemfn-simd=armv8-a` against `--memfn=no-span-vector` (the reference) and `--memfn=<deny>`. The Mac is the only
  arm64 box that runs V, so "every box" (D155 item 2) is this one (U-13: no Graviton-class box). **D147 add. 8
  governs what a Mac reading may ACCEPT** ("SIMD-on forms tuned for aarch64 are not ACCEPTED until Frank admits
  Mac measurements as verdict-grade for those cells, or an aarch64 Linux box exists"; D144 add. 4 says it "still
  governs"): without the owner's admission (Q-7) a NO-LOSS bench verdict leaves NEON V CANDIDATE. Whether
  pcrec-bench has a SIMD-on arm64 testee is main's to check (§12 Q-1).

## 7. The abi package (D146/D147, D207) [r209 SOUND-2, PREM-12]

**N2 is an abi event (a real bump, `<abi N+1>`).** Under D207 the number steps for INTERFACE and SCAFFOLDING
bytes, not for program text. N2 moves both kinds, but only in arm64 SIMD-on artifacts:
- interface: the stamp `MEMFN_FORMS` gains a value (`span-vector@<s>`), a new member of a stamp's value set;
  `SIMD_GUARDED_BYTES` changes value;
- scaffolding: a new file-scope `#include <arm_neon.h>` line at the target-headers position (P1);
- program text: the two block functions and the selector's call line.
The ritual is D94's: every reader of the number found by an unfiltered `git grep -n -w <N>` (block_span.md §9.2's
reader list as the starting point, never as the list), then the suites that count (registry, codegen,
rxtsource). P1 alone moves no byte and is no abi event.

Spec hunks (D80), all in N2:
- `registry.md` §6¶8a/¶8b (the row, the floor); `tuning.md` §2.43¶3a/¶3b (what On renders at arm64, and the
  NEON-enabled compile below); `limits.md` §8.3¶3 (the per-form bound); `match_api.md` §1 and §6 through the abi
  ritual; the `span-vector` row's `--list-axes` text (options.def, caller-visible): "... or, where the SIMD layer
  admits a level the vector span serves, a block test of that level's width (under it, 16 bytes) per step".
- **`match_api.md` §6.3.10¶15** (SOUND-2, option (a)): after "...has the guard alone (`armv8-a`)", add: "Its
  SIMD-on artifact may hold vector code for that baseline (`<arm_neon.h>` included ahead of the code like any other
  header the code needs), so it compiles only where the family's baseline is enabled: under gcc's
  `-march=armv8-a+nosimd` or `-mgeneral-regs-only` it does not, which §10.7¶4 covers."
- **`match_api.md` §10.7¶4** (SOUND-2, option (a)): replace "so its baseline region compiles, and runs vector code,
  under `-mno-sse2` or `-mgeneral-regs-only`" with "so an amd64 target's region compiles, and runs vector code,
  under `-mno-sse2` or `-mgeneral-regs-only`; a target with no region (`armv8-a`, whose baseline every compiler
  for its family assumes) needs that baseline enabled in the consumer's compile, and its SIMD-on artifact does
  not compile under `-march=armv8-a+nosimd` or `-mgeneral-regs-only`". The paragraph's remedy sentence (a
  consumer that may not touch vector registers compiles at the default `-fno-memfn-simd`) is unchanged and now
  covers arm64 too. (Ruled reading: D147 says the SIMD-on layer "may not execute elsewhere".)
- memfn.h (the kit's contract): `mf_levels()`'s "ascending width within a family"; `mf_kernel_find_any`'s
  sentence (§4.7).

`_MEMFN_LIBC`: unchanged (no libc call). `MF_SITE_ABI`: unchanged (no site field). `MF_CLASS_V`: unchanged by
the include bit (it rides the art, block_span.md §9.3); N2's lane checks that the `NO_<level>` class renumbering
reaches no pinned or traced class number (`git grep` the tests for class indices; r209 premise: 0 hits) and
records it.

**N0, N1, N3, N4 move no emitted byte** (N1's control is byte identity), so they carry no abi event.

## 8. G2 and the checks (independent controls)

### 8.1 G2-V at the arm64 target

`memfn/tests/g2_vspan.py` (unit and whole) already has the right control (python `re`, never the kit's set) and
the right space (generated sets of 1-8 ranges in both polarities, >= 0x80 sets, empty, 255-member and
one-removed sets; k at every rung edge and random interior k; guard pages at both ends; drive-witness lines).
N3 makes TARGET a per-host-family fact (arm64: `armv8-a`; x86: `x86-64-v3`) and makes the drivers' host test a
family fact (aarch64: none needed, NEON is the baseline; never `__builtin_cpu_supports`, which is wrong on Darwin,
isa_selection.md §0 item 3); its floors re-measure on the Mac (K35: literals less ~10 %). Its unit check reads
the kit's own numbers off the `__<s>` text (`p = S + C + LO`, K, B) with `<s>` from the level table (N2, §8.4;
r209 MEAS-8: today it reads `__w32` literally and fails loudly at arm64, which is acceptable until then).

### 8.2 G2-N: a D27 blinded author (recommended; r209 endorsed)

A second, independent G2 written FROM THE GOAL by an author denied `memfn/src/`, `tests/` and this note's §3-§4
(the D27 cell, `scripts/mk_d27_cell.sh`), given only a cut extract `neon_v_d27_extract.md` (§0, the contract
sentence "at an arm64 target with `-fmemfn-simd`, every pattern answers as python `re`; the span function reads
no byte outside the span", the CLI flags, the guard-page method's interface, and r209's recommendation: the
COMPILE surface, i.e. the artifact compiled with the caller's flags, `-march=armv8-a+nosimd` and
`-mgeneral-regs-only` included, with §7's contract sentences). Its GENERATED predicate space is its own; its
oracle: python `re` and the scalar byte loop. It lands at N3 beside G2-V; a disagreement between the two is a
failure.

### 8.3 The rest [r209 PREM-5 = SLOT-11]

- the identity gate (G-2), with its declared mask, at x86-64, x86-64-v3, generic, SIMD-off and armv8-a + `<deny>`
  (P1 alone: 0 movers everywhere);
- C18 / `simd_floor_check.py` and `simd_guarded_check.py`: a NAMED armv8-a witness (`[0-9a-f]{17}`), the
  `simd_bounds.tsv` row `span-vector-<s>` (guarded_max CHOSEN at build, labelled UNMEASURED DEFAULT); §8.4's
  amendments;
- G1 alpha (integration.md §17.2): the population by pcrec's diff of default vs `--memfn=<deny>` at
  `-fmemfn-simd=armv8-a` over the corpus and the bench patterns (never the kit's `moved`), SPAN-SEED as the
  floor witness; at SIMD-off the deny is inert, so G1's SIMD-off population is EMPTY BY CONSTRUCTION (stated, and
  checked: 0 movers);
- **mech anchors, by unit** (`python3 scripts/m6read_check_sab_anchors.py` after each):
  - N1 re-aims: S3535 (the admission block's stamp read -> the V level table's row read); S2996 (vany's call-line
    writer -> `kit_selector`); S3515 and S3534 (`vs_head(...)` moves into `vs_span_fn`, still one occurrence;
    S3534's AFTER re-opens the bracket, which now opens in `wf_span_v_define`: its plant is re-written there); S3526
    (the flush-last `kit_out`, into `vs_span_fn`, one occurrence); S3525 (`kit_pos_in(w->set[st->i], x)`, into
    `vs_set_bitmap`, one occurrence). After N2 these rows plant the shared lines and so reach BOTH levels; their
    REACH witness stays x86-64-v3 (simdfloor), which still proves the plant is caught; S3536 (x86-algorithm line)
    stays with `vs_nib_b`.
  - N2: none moves (the vany mask is at :208, outside S3003/S3004's lines; §4.7).
  - N3 adds NEON rows for `vs_tbl_b`'s load-bearing lines only (the `>> 3` shift, the table index order, the
    `== 255` test, the hoisted table loads), each with a REACH witness at armv8-a (run on the Mac; SKIPPED-and-
    counted on the dev box), and their `tests/memfn/c4_allowlist.tsv` rows (they name the level token or
    `armv8-a`) with a C4_ALLOW_FLOOR review in the same commit;
- `make test-memfn-targets` (the table check) green on the Mac and the dev box (§8.4).

### 8.4 The checks N2 would turn red, and each fix shape [r209 PREM-2/3/4/8/9, SLOT-2/6/14]

One defect class: a check that iterates the level list, or the targets admitting a level, written when every
level was x86. The general fix: **read levels and stamps from `mf_levels()` (the `simd_levels` dumper the checks
already run), run a cell only for the HOST's family, and count the other family's cells SKIPPED** (the shape
check_targets.sh already uses for targets).

| check | red how (r209) | fix shape | unit |
|---|---|---|---|
| `check_targets.sh` needs-suffice (:404-444) | `top` = the LAST levels.def row's test_march; with the arm64 row last, `top` = armv8-a and the x86 host's cell finds no w16/w32 helper | `top` = the widest level OF THE HOST FAMILY; the cell loops over the host family's levels only; levels.def's ORDER and memfn.h:2050 say "ascending width within a family"; **a V-only level's needs suffice** iff V's block text for the level, rendered by G2-V's unit generator at the level's test_march, compiles with `-march=<test_march>` and nothing else enabled (g2_simd_gen renders vrun/mfind only) | N0 (rule), N2 (cell) |
| `check_targets.sh` admission (:362-366) | arm64 has one target and one level: refused stays 0, "both must be >= 1" never holds | a one-target family's REFUSING cell is synthetic: the level's test text compiled under `-march=<test_march>+no<need>` (gcc's `+nosimd` for NEON) must FAIL; it counts as the refused side | N0 |
| `check_targets.sh` vocabulary (§13 item 6) | aarch64 compared nothing | `neon` -> `__ARM_NEON`; "enable one need" per family (x86 `-m<need>`, aarch64 `-march=<target>+<ext>`, gcc's extension for NEON `simd`) | N0 |
| `run_g2_pres.sh` K38-3 coverage (:80, :802-814) | the arm64 level has no runnable target in `x86-64-v3 x86-64 generic` | coverage per host family: a level of another family is SKIPPED and counted; on the Mac the pass list gains `armv8-a`; `host_has` answers by family | N2 |
| `simd_floor_check.py` (C18) | auto-enrols armv8-a (:445) on every host; stamp regexes `__w(\d+)` (:164-176) blind to an opaque stamp; width->stamp map across families (:573); empty-region `bad()` (:452-454); no FLOORS row (:116); C9 x86 cells (:177); -O0 rule by `pshufb` (:173, :657) | stamp regexes BUILT from the admitted stamps (`__(?P<stamp>w16\|w32\|<s>)(_b)?\(`), never a width parse; the stamp is read, not mapped from a width; cells per host family (armv8-a cells SKIPPED on x86, x86 cells SKIPPED on the Mac, both counted, floors per host); empty-region rule by needs (P1); an armv8-a FLOORS row measured at N2; C9 cells for arm64 (`[]`, `-march=armv8-a`, `-march=armv8.2-a`, `-mcpu=apple-m1`; gcc-16 and Apple clang); the -O0 rule's level instruction per family (x86 `pshufb`, arm64 `tbl`) | N2 |
| stamp literals: `span_vector_identity.py` (:94, :210), `g2_vspan.py` (:220-225, :301, :670), `span_pins.py` (:103), `cards.py` (:794) | `__w32` literals never match `__<s>` | each reads the level's stamp for the target from the dumper | N2 |
| `memfn_arm.py` / run_axes.sh | rev 1 claimed DIFFER at arm64 | ASSERT_ZERO at both layers on every host (§5) | N2 |
| `targets_check.c` :317 | would go red under a refusal | holds under SKIP (§4.7) | N2 |

## 9. Constants register [r209 MEAS-6]

| constant | label | source |
|---|---|---|
| vw 16 | DERIVED: the Q register | §3.4 |
| B 16 | CHOSEN: B = vw; wider unrolled blocks measured faster at K >= 64 pass and declined for the K 31 sites | §3.4 |
| K >= 16 (`WF_VBLK_MIN`) | DERIVED safety floor | block_span.md §4.2 |
| the reduction `vminvq_u8` | MEASURED-EQUAL to `shrn` on M1 Max (per call and whole-search); CHOSEN as one intrinsic | §3.2, §13 item 2 |
| the bitmap form over the nibble form | MEASURED, directional, pass regime only (14-20 %) | §3.1, §13 item 2 |
| the table loads hoisted into `__<s>` | MEASURED, directional (pass: K 1000 -7 to -22 %, K 31 -3 to -12 % over four harness shapes; equal at fail0) | §3.3, §13 items 7-8 |
| the loop shape, 1 block per trip | MEASURED as a form, directional; CANDIDATE until C6-N | §3.4 |
| the NEON row's range = the wrap bounds, both roles | UNMEASURED ON arm64, CANDIDATE until C6-N (the scan role's whole-search loss is the named risk) | §4.4, §6.3 |
| the real-site trigger ratio 1.05 | CHOSEN (r209 MEAS-1's example; above the A/A spread the probes show, < 1 %) | §6.3 |
| `guarded_max` for `span-vector-<s>` | CHOSEN at N2, UNMEASURED DEFAULT, a cap by construction | §8.3 |
| C6-N's Darwin warm-up (300 ms), quiet thresholds, the 0.7x spin-rate floor | CHOSEN in `c6n_rule.md` before data | §6.5 |

## 10. The three standing questions

1. **The measurement regime (RELEVANT).** Probes: M1 Max, gcc-16 -O2 -march=armv8-a, one process, no pin
   (macOS), box load average 3.2-3.9 (`uptime` in each output file). Two kinds, both directional (D144 add. 1):
   (a) PER-CALL latency of independent calls at successive positions (rev 1's bench, rev 2's `f0.c`): decides
   FORM choices that hold in every regime (bitmap vs nibble in the pass regime, the reduction, the hoist), but its
   fail-fast numbers are HARNESS-BOUND (§13 item 7: the fail0 delta spans +0.035 to +0.53 ns over four harness
   shapes), so no acceptance or risk number comes from it; (b) WHOLE-SEARCH throughput (r209's driver, find-first
   over 1 MiB) at a real site: decides the RISK. What could flip a decision: (i) the scan-site composition: at
   `\d{32}` the `random`/plain-text cells lose 12-13 % and the `dlog`/`nmi_short` cells win 8-13 %, so the
   card's regime mix decides the sign, and the rule's 15 % floor cannot see the loss (§6.3: the trigger and the
   printed ratios exist for this); (ii) another arm64 core (none in the bench fleet); (iii) Apple clang instead of
   gcc-16 (reported, §6.2); (iv) the official verdict is pcrec-bench on the Mac (D144 add. 4), accepting only under
   D147 add. 8 (Q-7).
2. **The independent control (RELEVANT).** §8: answers against python `re` (G2-V at arm64) and against a
   blinded author's own predicate space, scalar loop and compile surface (G2-N, D27); the population from pcrec's
   diff against the change's own deny, never the kit's `moved`; the identity gate against the merge base, modulo
   its declared abi mask; F2-N against the bench's own command line (not cards.py's); the probe's correctness
   check against pcrec's extracted scalar body at every position and the exhaustive lane check against direct
   membership (§13 items 3-4, 7), neither sharing the kit's table code. Populations are counted: the checks' other
   family cells are SKIPPED AND COUNTED (§8.4), never silently absent.
3. **What moves when the data is regenerated (RELEVANT).** No data file prices NEON V (a rule row, as x86 V).
   A C6-N re-measure that narrows the NEON row (k range or scan role) moves emitted bytes at arm64 SIMD-on only
   (program text: the selector calls `__body` instead of the block there), program-only under D207 (no abi step;
   re-pin what it moves). `kit-grid` is append-only; the NEON form id `span-vector-<s>`'s hash stales C6-N, and
   only C6-N, on any change to §3.3's text; x86 C6's `kit:form.span-vector` does not move. Re-running a probe moves
   nothing.

## 11. The build units, in order [r209 PREM-11, SLOT-5, and the §8.4 checks]

| unit | what | moves bytes? | gates |
|---|---|---|---|
| **N0** | The arm64 table check: `check_targets.sh` gains the aarch64 vocabulary, the per-family "enable one need", the one-target-family refusing cell (`+nosimd`), the per-host-family `top` and the needs-suffice rule for a V-only level (§8.4) | no | `make test-memfn-targets` green on the Mac and on the dev box |
| **N1** | ARV-6 + ARV-11 (§4.3: levels_c.def, `kit_level_c(lv, b, op)`), the V level table with its x86 row (§4.2), the shared `vs_span_fn` and `vs_set_bitmap` (§4.1), `vs_nib_b`, `WF_VBLK_MAX` deleted and window_span.c's comment (§3.4); the N1 mech re-aims (§8.3) | no (x86 identity) | identity gate at x86-64 / x86-64-v3 / generic / SIMD-off, both engines: 0 movers; `tables.py` census + the accessor grep (§4.6); `m6read_check_sab_anchors.py`; G-4 (a); G2 (vany, vrun, G2-V) on the dev box OWED to main; `make test` async |
| **P1** | pcrec-side (REQUEST to main): `pcrec_memfn_target_headers` writes the kit's header facts without a region (§3.8), and the two check sites (simd_floor_check.py's empty-region rule, target_text.py's header anchor) | no | identity gate at every target, both engines: 0 movers; C18 green |
| **N2** | The NEON row: levels.def (+ORDER text), fields.def's class (by the row), memfn.h (bit, two contract sentences), includes_c.def, levels_c.def rows, options.def `<deny>` (same commit, D144 item 4) and the `span-vector` doc string, vany's SKIP mask (§4.7), `vs_tbl_b` + its V level table row, formhash.c's `span-vector-<s>`, the kit-grid C6-N row (UNMEASURED) and `c6n_rule.md`, `simd_bounds.tsv`, the §8.4 check amendments, the spec hunks (§7), **the abi package `<abi N+1>`**, `MEMFN_CLASS` rows, registry floor +1 | yes (arm64 SIMD-on only) | identity gate: 0 movers at x86 / generic / SIMD-off and at armv8-a + `<deny>`; movers only at V sites at armv8-a; G-4 (b), (c); C18 green on the Mac AND the dev box; `targets_check.c` green; the suites that count; `make test` on the Mac and the dev box |
| **N3** | G2-V at arm64 (§8.1), G2-N from the D27 cell (§8.2), the NEON sabotage rows with REACH at armv8-a and their C4 rows, G1's manifest and dry run | no | `run_g2_win.sh` section V green on the Mac with re-measured floors; G2-N green; `REACH_ONLY=1` |
| **N4** | cards.py's Darwin box path and layer rows (`on-a64`, `off-a64`, `on-a64-clang`), `cards.py plan`/`dry` green, NO timing | no | `cards.py c6selftest` (drills the verdict incl. the Darwin clause, the real-site trigger and the spin-rate refusal) |
| **timing** | C6-N on the Mac in a window main clears (lock `worktrees/.mac-suite.lock`), the real-site trigger's arms if it fires, then pcrec-bench's run via main | — | G-3's rule; CANDIDATE until the bench verdict AND Q-7 |

N1 may start on its own trigger (it is filed and fired by this note); P1 is main's and may land any time before
N2 (it is inert alone); N2 waits for N0, N1 and P1; N3 and N4 may share a lane after N2. N0..N4 deliver as
separate units, so the card's data (row, rule, hash) is in N2 itself, the unit that moves the bytes (R-48:
"The measurement card ships in the same change").

## 12. Open questions (each with a recommendation)

- **Q-1 (main / bench): does pcrec-bench have, or will it add, an arm64 SIMD-on testee on the Mac?**
  Recommendation: yes, a testee at `-fmemfn-simd=armv8-a` plus the two deny arms, requested through the inbox
  when N2 lands.
- **Q-2 (main): the level's stamp and the deny's name.** Recommendation: a stamp distinct from every other level's
  (MEMFN_FORMS tokens are read across boxes by the bench; `span-vector@w16` would read as x86's w16 level),
  opaque and arch-blind, e.g. `q16`; the table check asserts stamp uniqueness. With §8.4's amendments no check
  parses a width out of a stamp, so the stamp's spelling carries no fact [r209 SLOT-6]. The deny named by main,
  arch-blind.
- **Q-3 (owner): does a repeated LOSS under Apple clang block NEON V?** Recommendation: no, report it (C6c's
  precedent); gcc-16 is the house compiler on the Mac.
- **Q-4 (kit manager): aarch64_be.** Recommendation: keep it admitted (endian-safe by §3.6's construction) and
  say "untested" in `tuning.md`.
- **Q-5 (re-check): the V level table as a plain first-match array or a `kit_walk` table?** Recommendation:
  plain array; revisit with ARV-8's REACH work or §4.8's relation.
- **Q-7 (owner, asked by the kit manager 2026-12-10) [r209 SLOT-4]: does R-48 admit Mac bench readings as
  verdict-grade for NEON V's cells (D147 add. 8)?** Without it G-3 cannot be met by any scheduled measurement.
  Recommendation: yes, for the C6-N cells and the pcrec-bench Mac run named in §6. ANSWER: none in the rulings
  file at handoff (`docs/dev/lanes/neonvd2_rulings.md` holds R-1 only).
- **Q-8 (main) [r209 PREM-11]: the P1 request.** pcrec's header writer stops keying on "a region was placed"
  (§3.8): one line in src/gen/memfn_targets.c plus its comment, zero movers. Recommendation: land it as its own
  commit before N2, the kit filing it as a responses.md notice.
- Withdrawn: rev 1's Q-6 (the axes class per host family; r209 PREM-4: the sweep is x86-64-v3 everywhere).

## 13. TODAY NUMBERS and probe evidence (each with its command)

Probes are evidence for the design, not the card run (D144 add. 1). Sources are committed in `$E` (r209 C-1;
`$E/CLAUDE.md` names each file); build them into `$S`, never into `$E`. Every number here: **MEASURED,
directional (Mac M1 Max, gcc-16 16.2 `-O2 -march=armv8-a` unless stated)**.

1. **The scalar text under test is pcrec's own.** `make -j8 CC=gcc-16 build/pcrec` in the rev 1 tree
   (363235e87); for n in 17 25 32 33 65 257 1001: `build/pcrec -p rx -fmemfn-simd=armv8-a
   --window-search-width=4095 -o $S/hex$n.c --pattern '[0-9a-f]{n}'`, and `[0-9A-Za-z_]{32}`, `{257}` as `word`;
   `python3 -I $E/extract.py OUT PRE ART K ...` lifts each artifact's `rx_mf1_vs0__body` (K = n - 1; K <= 64 all
   inline, K 256 and 1000 a 64-head plus a loop) into `$E/bodies_hex.h` / `bodies_word.h`. Tables: `python3 -I
   $E/gentab.py $E/tables.h`.
2. **Per-call timing, rev 1's harness** (lane neonvd): `gcc-16 -O2 -march=armv8-a -I$E -o $S/bench $E/bench.c`;
   `$S/bench pass|uniform|fail0` (output `$E/run1.tsv`; pass re-run `$E/run2_pass.tsv`). ns per call, median of
   7 x 20 ms; regimes: `pass` every byte in the set, `uniform` a non-member every K bytes, `fail0` every byte a
   non-member. **HARNESS-BOUND in the fail0 column (item 7); the bm16 long-K cells time the hoisted shape, which
   is rev 2's text (rev 1's text was 7-22 % slower there, item 7).**

   | set, K | scalar (pass) | bm16 (pass) | nib16 (pass) | bm32 (pass) | bm64 (pass) | scalar (uniform) | bm16 (uniform) | scalar (fail0) | bm16 (fail0) | bm32 (fail0) | bm64 (fail0) |
   |---|---|---|---|---|---|---|---|---|---|---|---|
   | hex 16 | 7.18 | 0.98 | 1.18 | 1.01 | 1.01 | 3.92 | 0.98 | 0.73 | 0.97 | 1.02 | 1.01 |
   | hex 24 | 10.50 | 1.87 | 2.14 | 1.81 | 1.84 | 6.30 | 1.45 | 0.74 | 1.30 | 1.30 | 1.29 |
   | hex 31 | 12.92 | 1.81 | 2.16 | 1.82 | 1.83 | 7.61 | 1.55 | 0.74 | 1.30 | 1.29 | 1.30 |
   | hex 32 | 13.28 | 1.89 | 2.14 | 1.61 | 1.63 | 7.95 | 1.59 | 0.74 | 1.30 | 1.61 | 1.63 |
   | hex 64 | 26.25 | 3.95 | 4.44 | 3.34 | 2.97 | 16.64 | 2.69 | 0.74 | 1.30 | 1.93 | 2.97 |
   | hex 256 | 147.37 | 15.62 | 17.77 | 13.34 | 11.52 | 71.19 | 9.24 | 0.74 | 1.63 | 1.93 | 3.15 |
   | hex 1000 | 639.28 | 61.62 | 68.92 | 52.90 | 46.40 | 320.02 | 33.48 | 0.74 | 1.30 | 2.06 | 3.21 |
   | word 31 | 75.64 | 1.84 | 2.16 | 1.84 | 1.84 | 31.66 | 1.52 | 0.65 | 1.29 | 1.30 | 1.30 |
   | word 256 | 315.25 | 15.66 | 17.72 | 13.06 | 11.90 | 209.16 | 9.16 | 0.66 | 1.30 | 1.96 | 3.31 |

   `bm16`/`bm32`/`bm64`: the bitmap form, 1/2/4 registers per block, `vminvq_u8`; `nib16`: the nibble form ported.
   `shrn` columns are in `run1.tsv`, equal to `minv` within noise.
3. **Correctness of the probe kernels against the scalar body:** `$S/bench pass check`, `uniform check`, `fail0
   check`, `random check`: "all variants agree with the scalar body at every position" (4096 positions x 9 (set,
   K) x 6 variants, each regime).
4. **Exhaustive lane check:** `gcc-16 -O2 -march=armv8-a -I$E -o $S/exh $E/exh.c && $S/exh`: `cells 1064960
   mismatches 0` (260 sets x 256 bytes x 16 lanes; bitmap with `minv` and `shrn`, nibble with `minv`).
5. **Rev 1's emitted-shape fidelity** (lane neonvd): `gcc-16 -O2 -march=armv8-a -S $E/emitted.c` (rev 1's §3.3,
   hex, K 31) vs `$E/one.c`'s `v31`: the same mnemonic stream except two `mov`; Apple clang 21 `-O2 -Wall
   -Wextra`, gcc-16 `-O0 -Wall -Wextra`: no diagnostic. (At K >= 33 rev 1's text re-loads the 32-entry table each
   trip under gcc-16: r209 SOUND-1; item 8.)
6. **The target table check is RED on this Mac today:** `(cd $W && TARGETS_GCC=gcc-16 bash
   memfn/tests/check_targets.sh)` prints `MISMATCH the host family MF_FAM_AARCH64 compared no target against
   gcc-16 -march`, `MISMATCH the features control compared no target`, `MISMATCH level admission compared 0
   admitted and 0 refused (both must be >= 1)`. Pre-existing; N0's item (r209: held).
7. **MEAS-2 re-run: per call, every arm built the same way** (lane neonvd2, load 3.51 -> 3.85):
   `for v in "1 1 i1" "0 1 n1" "1 2 i2" "0 2 n2"; do set -- $v; gcc-16 -O2 -march=armv8-a -DARM_INL=$1 -DHARN=$2
   -I$E -o $S/f0_$3 $E/f0.c; done; $S/f0_<b> pass|uniform|fail0|random` (bash; output `$E/f0_run.txt`).
   `ARM_INL=1` wraps every arm `always_inline`, `0` every arm `noinline`; `HARN=1` is rev 1's opaque-position
   shape (`asm volatile("" : "+r"(c))`), `HARN=2` the r209 critic's (`asm volatile("" :: "r"(c) : "memory")`).
   Each arm is checked against the scalar body at all 4096 positions first (0 mismatches). hex, ns/call, median:

   | build | regime, K | scalar | rev 1 §3.3 | rev 2 §3.3 | delta (rev 2 - scalar) |
   |---|---|---|---|---|---|
   | i1 (inlined, rev 1 harness) | fail0, 31 | 0.630 | 0.935 | 0.935 | +0.305 |
   | n1 (noinline, rev 1 harness) | fail0, 31 | 1.250 | 1.554 | 1.556 | +0.306 |
   | i2 (inlined, critic harness) | fail0, 31 | 0.630 | 0.665 | 0.665 | +0.035 |
   | n2 (noinline, critic harness) | fail0, 31 | 1.249 | 1.555 | 1.555 | +0.306 |
   | i1 | random, 31 | 1.147 | 0.935 | 0.935 | -0.212 |
   | i1 | pass, 31 | 12.346 | 1.245 | 1.097 | |
   | i1 | pass, 1000 | 568.4 | 44.21 | 34.28 | |
   | n1 | pass, 1000 | 568.8 | 37.29 | 34.55 | |
   | i1 | uniform, 1000 | 291.0 | 25.44 | 21.17 | |

   And rev 1's bench itself, rebuilt and re-run: `gcc-16 -O2 -march=armv8-a -I$E -o $S/bench1 $E/bench.c &&
   $S/bench1 fail0`: hex 31 scalar 0.711, bm16-minv 1.245 (rev 1 recorded 0.74 / 1.30); inlining:
   `gcc-16 -O2 -march=armv8-a -I$E -S -o $S/bench1.s $E/bench.c; grep -E '^\s+bl\s' $S/bench1.s | sort | uniq -c`
   lists only `clock_gettime`, `exit`, `fill`, `malloc`, `memset`, `now`, `printf`, `qsort`, `rand`, `srand`,
   `strcmp`: every kernel arm is inlined. **Reading:** mixed inlining (r209's SUSPECTED cause) is refuted; with
   every arm built the same way the fail0 delta is +0.31 ns in three of four shapes and +0.035 in the fourth, and
   rev 1's own binary shows +0.53: the per-call fail-fast number is harness-bound and decides nothing (§10 (a)).
   The hoist never loses: pass K 1000 -22 % inlined (44.2 -> 34.3) and -7 % noinline (37.3 -> 34.6), K 31 -3 to
   -12 %, equal at fail0 and random K 31, in all four shapes.
8. **SOUND-1's shape check:** `gcc-16 -O2 -march=armv8-a -I$E -S -o $S/hoist_s.s $E/hoist_s.c`; the loop of `e1`
   (rev 1 text, K 1000) carries `ldr q30, [x4, #lC5@PAGEOFF]` and `movi v31.4s, 0` per trip (15 instructions per
   trip with loop control), `e2` (rev 2 text) keeps `q30`/`q31`/`q29` live across the loop (13 per trip: the 10
   block instructions + `add`, `cmp`, `beq`). Compiles: `gcc -O2 -Wall -Wextra -c -I$E $E/hoist_s.c` (Apple clang
   21.0.0) and `gcc-16 -O0 -march=armv8-a -Wall -Wextra -c -I$E $E/hoist_s.c`: 0 diagnostics;
   `gcc-16 -O2 -march=armv8-a+nosimd -c -I$E $E/hoist_s.c`: `error: inlining failed in call to 'always_inline'
   'vminvq_u8': target specific option mismatch` (§7's contract).
9. **MEAS-1 re-run: whole search at the `\d{32}` scan site** (lane neonvd2, load 3.17-3.85): `cp $E/dig_neon.c
   $S/ && python3 -I $E/splice.py $S`; for a in on neon neon2 neonpre neonni: `gcc-16 -O2 -march=armv8-a
   -Dmain=genmain -c -o $S/g_$a.o $S/dig_$a.c && gcc-16 -O2 -march=armv8-a -o $S/d_$a $E/drv.c $S/g_$a.o`
   (`dig_on.c`/`dig_on.h` from `$E`); `$S/d_$a rand|eng|dlog|nmi_short`, two rounds (outputs `$E/ws_run.txt`,
   `$E/ws_run2.txt`). ns/B, median of 7 x >= 30 ms, round 1 / round 2:

   | arm | rand | eng | dlog | nmi_short |
   |---|---|---|---|---|
   | on (V-body, today) | 0.6394 / 0.6394 | 0.7323 / 0.7319 | 2.535 / 2.534 | 4.072 / 4.074 |
   | neon (rev 1 §3.3) | 0.7516 / 0.7220 | 0.8237 / 0.8218 | 2.211 / 2.213 | 3.760 / 3.750 |
   | neon2 (rev 2 §3.3) | 0.7207 / 0.7206 | 0.8242 / 0.8241 | 2.214 / 2.209 | 3.758 / 3.753 |
   | neonpre (+ first-byte pre-test) | 0.7219 / 0.7217 | 0.8278 / 0.8279 | 2.506 / 2.525 | 4.277 / 4.277 |
   | neonni (`__q` noinline; `ws_run2.txt`) | 0.6885 / 0.6867 | 0.8004 / 0.8010 | 2.512 / 2.518 | 4.064 / 4.028 |

   Ratios to `on`: neon2 rand 1.127, eng 1.126, dlog 0.871, nmi_short 0.922; neonpre 1.129 / 1.131 / 0.99 / 1.05;
   neonni 1.075 / 1.094 / 0.99 / 0.99. r209's numbers reproduce (V10: +13 %). The pre-test arm never enters the
   block on a first-byte miss and still loses 13 %: the block's first-byte path is not the cause. Asm
   (`gcc-16 -O2 -march=armv8-a -Dmain=genmain -S` of `dig_on.c` and `dig_neonpre.c`, function `rx__search`): `on`'s
   skip loop is `ldrb; sub; and; cmp; bls; add; cmp; bcc` on one induction variable; with the NEON block inlined
   the skip loop keeps two (`x2`, `x4`) and runs `add; add; cmp; bls; ldrb; sub; and; cmp; bhi` per skipped byte.
   SUSPECTED as the cause (the scan loop is pcrec's text; its shape is gcc's response to the inlined block).

The probe's two block tests are in `$E/kern.h`; the bench calls each V variant through `B = largest of {64, 32,
16} <= K allowed by the variant`, the loop `for (i = 0; i + B < K; i += B) if (!blk(p + i)) return 0; return
blk(p + K - B);`, at positions c = 0..4095 with an empty `asm volatile` on `c` per call, summing results.

## 14. Findings for other owners

- **F-1 (kit / main):** `check_targets.sh` is red on an arm64 host (§13 item 6); `make` only warns, `make strict`
  fails. N0 fixes it; until then a Mac `make strict` is red on this check regardless of NEON V.
- **F-2 (kit):** G2-V's drivers call `__builtin_cpu_supports("ssse3")` unguarded, so `g2_vspan_drv.c` and
  `g2_vwhole_drv.c` do not compile on aarch64; on the Mac G2-V cannot run today. N3's item.
- **F-3 (kit):** cards.py is Linux-only (`taskset`, `/proc/stat`); no kit card can be timed on the Mac until N4.
- **F-4 (kit, x86 V on the dev box) [r209 SLOT-7]:** x86 V has no SIMD-layer deny of its own (only `span-vector`,
  scalar layer, which also un-wraps); its 16-byte block at the real K 31 sites has no control that keeps the
  wrapper. Trigger: the dev box's x86 V development (R-48's filed item).
- **F-5 (main) [r209 MEAS-1, ARGUED]:** at a scan-site V stretch, inlining the vector block changes gcc-16's skip
  loop (two induction variables, one more instruction per skipped byte; §13 item 9), which costs 7-13 % in
  scan-dominated regimes. The skip loop is pcrec's text; if C6-N's trigger fires, the composition (the selector
  call's placement or the scan loop's shape) is a candidate fix on pcrec's side beside §6.3's two kit arms.
- **F-6 (kit, PLAN) [r209 PREM-6]:** `tables.py` keys tables by bare name and blanks `->member`; key by (file,
  name) at the next D204 census use.
