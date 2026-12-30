# Lane r64u3 — R-64 U3: the walk's vector level rows

Lane r64u3 (opus), 2026-12-30, on the Mac. Branch lane/memfn-r64u3, cut from c18bf8e29. The design is docs/design/memfn/walk_vector.md REVISION 4.1 (§6 U3 row, §3.4 with §3.4.4, §0.5, §9). The rulings file is docs/dev/lanes/r64u3_rulings.md; R-1 to R-4 are applied.

## Summary

The window search's byte walk gets vector level bodies behind the walk macro `<UP>_MF<h>_WV(S,N,C)`.
- At `-fmemfn-simd=T` the walk adds bracket A (`<H>wv__body`), the level blocks, and bracket B. Bracket B is the always_inline selector `<H>wv` with the file-scope pair `#undef NAME` / `#define NAME(s,n,c) c = <H>wv(s,n,c);`.
- Three level rows, one per family level:
  - **walk-vector-w32** (x86-64-v3): truffle, or eq-OR at 3 members or fewer; its rung is w16.
  - **walk-vector-w16** (x86-64 and the v3 rung): eq-OR at 3 members or fewer, or ranges at 4 or fewer.
  - **walk-vector-q16** (armv8-a): the bitmap `tbl` body.
- The MEMFN_FORMS tokens are `walk-vector@w16`, `@w32`, `@w32+w16` and `@q16`. The denies are `--memfn=no-walk-vector-w32|-w16|-q16`.
- **The default output does not move by a byte** (0 movers against the c18bf8e29 export with only the abi changed; "Default unmoved" below).
- **The deny arms** are byte-identical to the base at each target.
- **G2-WV:** 0 mismatches at both layers. That is 52,827,390 cells per level, each comparing both layers with the reference.
- **abi:** 121 → 122. The MEMFN_FORMS values are new and the pair is new scaffolding (D76/D94).
- **Timing:** written as a DRAFT rule (docs/dev/lanes/u3time_rule.md), with its job `300-kit-u3time`. The rule and the run are OWED.

- **Checks:**
  - `make` and `make strict` are clean.
  - test-codegen's reds are base reds.
  - Every touched section was run alone. Its reds are proven at c18bf8e29, or are by design (the render guard).
  - The (B) identity gate is 15/0.
- **Sabotage:** every U3 row of rev 4.1 §6 is written, with S5660 excepted (R-62's row; below). The matrix ran each of them on this Mac.
  - The first runs found four row defects, all fixed in this change: three plants that did not compile and one control that was too loose.
  - S5653 and S5656 are judged by cloud mechrows, and their witnesses also went red here under Rosetta.

## What was built

- **Kit code** (memfn/src; 30209f809, d4d81d3e0):
  - The (form, level) rows go in formlevels.def and levels_c.def, the level denies in options.def.
  - window_find.c holds the walk-table rows, the fit test, the two brackets and the selector. kit_selector's top is NULL: the selector has no floor call to replace.
  - The shared writers are generalised over the table: kit_kern_text (vany.c), kit_rungs (ofsskip.c) and vs_tbl_member/vs_tbl_setup/vs_nib_member (window_vform.c).
  - The bodies use only the kernels V and vany already render. There is no CPU `#if` and no `#include` in kit text.
- **The narrow C18 amendment** and the walk's per-writer -O0 control: see "The C18 amendment".
- **Spec hunks (D80):**
  - limits.md §8.3¶1: the walk's text among the whole lines, and the one replaced call line, which the walk's selector does not have.
  - match_api.md: the token values (¶4), the accounting paragraph (¶9, which the design calls ¶8), and the file-scope redefinition pair (¶15).
  - tuning.md §2.43¶4: the qualification and the CANDIDATE sentence.
  - registry.md §6¶8a: the three rows (layer simd, budget any). §6¶8b: the floor goes from 22 to 25.
- **ABI ritual 121 → 122**, every reader found by grep:
  - `PCREC_ARTIFACT_ABI` (src/gen/emit_dfa.c), match_api.md, run_codegen_tests.sh and docs/dev/history/abi_changelog.md;
  - S693's BEFORE/AFTER, re-aimed to 122;
  - the (B) identity pin `FILEPIN`, self-pinned to d4d81d3e0, the last src commit. ABASEPIN stays de44e34dc.
- **Classes and floors:**
  - tests/axes/memfn_arm.py: walk-vector-q16 is ASSERT_ZERO at both layers.
  - walk-vector-w16 is simd DIFFER with floors byte c-default 308, utf8 120 and c-vm 0. walk-vector-w32 is 416/127/0.
  - The default layer is ASSERT_ZERO. The witness is `\d{8}` (7378 distinct patterns measured).
- **Rows and decider census:**
  - simd_accept.tsv gets CANDIDATE lines for w32 and w16 (zen1, zen4) and for q16 (m1max-p).
  - rows_check.py: GRANT_OPEN holds walk-vector-q16 at CANDIDATE and prints it as OPEN (R-2, R-3). A lifted line goes red, and I checked that it does.
  - decider_census adds members wv_define and wv_table (HITS 84, MEMBER_COUNT 89).
- **C4 allowlist:** 33 rows for the new sabotage rows, memfn_arm.py and the matrix arm.
- **Cloud shard tables:** cloud_mech_shards.tsv and cloud_axes_shards.tsv are regenerated, and cloud_population passes.
- **Design erratum (R-4):** walk_vector.md row 49 and the U3.1 file list. The form's hash entry is OWED to U3.5.

## The C18 amendment

- **The narrow C18 amendment (option (P)), in tests/memfn/simd_floor_check.py and routing_shape.py:**
  - The walk's pair is the only text a SIMD function may add outside the whole lines, and its selector replaces no floor call (legs (a)-(d) per §9).
  - The -O0 rule (leg (2)) reads the walk row's mapped mnemonics (O0_MAP via wv_row_insn), not V's pshufb/tbl cell.
  - Nothing wider than the accepted pair was changed.
- **The walk's per-writer -O0 control** (§9.3, mech S5670; f60ce2100, 2c441384d):
  - It covers each WV writer: x86-64 eq-OR and ranges, x86-64-v3 eq-OR and truffle, and the armv8-a bitmap.
  - Every mapped intrinsic in a witness artifact is replaced by a scalar stand-in of the same signature, and the result is compiled at -O0.
  - Leg (2) must go red for the right reason alone. The mnemonics it must name are WRITTEN in the control, never read from WV_INSN.
  - On the Mac it is 6/6: arm64 under gcc-16 and clang, and the four amd64 writers via `clang -target x86_64` (r64u3_evidence/o0control/). In `make test-memfn-simdfloor` the arm64 cells run and the amd64 cells read SKIPPED on this host.

## Answers and G2

### G2-WV (R-1: cells per level and layer)

memfn/tests/run_g2_wv.py, `run_g2_win.sh --wv` with G2WV_ROSETTA=1 (r64u3_evidence/g2wv/g2wv_batch1.log), checks 3170 passed, 0 failed:

| level (target) | cases compared | writers rendered | cells (each OFF and ON vs the reference) | entry-clause cells | mismatches |
|---|---|---|---|---|---|
| q16 (armv8-a, gcc-16 native) | 363 (d>0 112) | bitmap 363 | 52,827,390 | 485,820 | 0 |
| w16 (x86-64, clang -target, Rosetta) | 363 | eqor 44, ranges 191 | 52,827,390 | 485,820 | 0 |
| w32 + w16 rung (x86-64-v3, clang -target, Rosetta) | 363 | eqor 44, truffle 319 | 52,827,390 | 485,820 | 0 |

- Per layer: every cell runs the OFF step (the default layer, the walk macro) AND the ON step (the SIMD layer, the redefinition, selector and level ladder) against the reference. That makes 52,827,390 cells per layer per target, 158,482,170 per layer in all.
- The case set includes 59 sets at R_MAX + 1 ranges, 22 at k = 3 members and 19 at k = 4.
- 277 generated cases are LISTED, not compared: their OFF artifact has no walk macro.

### Default unmoved, and the deny arms

- **The reference.** The proof compares against `refabi`: the c18bf8e29 export with only `PCREC_ARTIFACT_ABI` set to 122, so an abi event is not counted as a mover (neonn2's method).
- **emit_sweep default arms:** `--ref-bin refabi/build/pcrec --bin build/pcrec`, PCREC_BOXLOCK=0, --jobs 4, with the three new `--list-axes` rows declared new. **0 movers and 0 asymmetric on every stream** (r64u3_evidence/sweep/emit_sweep_default.log):
  - c-default 8944 compared, c-vm 8944, emit-ir-vm 8968, facts 8962;
  - emit-ir-auto ×4 and stderr, 9625 each;
  - composition 40 producing of 533;
  - dumps 7, with the three declared new rows.
  - SELF-CHECK passed, and every tag floor held.
- **The deny arms** (r64u3_evidence/deny_identity.py, its log in r64u3_evidence/deny/). For each target with a walk level, over the distinct corpus patterns at byte and utf8, default engine and VM: REF `-fmemfn-simd=T` against TIP `-fmemfn-simd=T --memfn=<the level denies T admits>`. A control arm (TIP with no deny) must DIFFER. **PASS, 0 movers in all 12 cells** (r64u3_evidence/deny/deny_identity.log), over 7378 patterns. The control differs where the levels render: x86-64 byte 308 and utf8 120; x86-64-v3 416/127; armv8-a 416/127. At c-vm it differs in 0 cells, which is the c-vm floor.
- **The render diff** (`make test-memfn-render RENDER_REF=refabi`, r64u3_evidence/render/) moves 6 of 96 files.
  - The 6 are exactly the V witnesses w1 and w3 at the three SIMD targets, whose walk now renders its levels.
  - Their only removed lines are the two stamps: `RX_MEMFN_FORMS` gains `walk-vector@q16`, `@w32+w16` or `@w16`, and `RX_SIMD_GUARDED_BYTES` grows.
  - Every `-default` render and every `.h` is byte-identical.
  - The check is U1's 0-byte guard. It goes red here by design, because U3 is the unit that moves SIMD-target bytes.
  - Against the abi-121 parent it moves 32 files: the 6 above plus the abi line of every `.c`/`.h` (render_vs_abi121_parent.log).

## Pins and identity

- **The abi 122 readers**, found by grep for the number:
  - `PCREC_ARTIFACT_ABI` (src/gen/emit_dfa.c);
  - match_api.md;
  - run_codegen_tests.sh's expectation;
  - docs/dev/history/abi_changelog.md;
  - S693's BEFORE/AFTER;
  - the (B) identity pin `FILEPIN` (tests/codegen/run_recursion_identity.sh), self-pinned to d4d81d3e0, the last src commit (ABASEPIN stays de44e34dc).
  - The suites that count were run (D94 addendum): registry green, codegen and rxtsource red as base (Checks run).
- **The (B) gate** at the self-pin gives **15 passed, 0 failed** (r64u3_evidence/identity/). The first whole-gate run hit my 3600 s bound after units default and vm (6/0); units 3 to 5 then ran alone through `RECURSION_IDENTITY_SHARD=K/5`, 3/0 each. The whole-file (B) identity holds over 6315 call-free patterns in every axis.
- **C18's readers:** wrap_shape_check.py (18/0) and span_vector_identity.py both ride `make test-memfn-simdfloor`, which is 44,583 passed and 0 failed. That includes the per-writer control's arm64 cells.
- **The re-aimed sabotage rows,** each because its site moved into a shared kit writer:
  - S3004: kit_kern_level in vany.c.
  - S4500: vs_tbl_member's `ind,` line.
  - S4501 and S4503: vs_tbl_setup's `kb_printf(t_, ... mn, ld, mn)`.
  - S729: kit_rungs's re-ask line.
  - S5657 and S5662 get their AFTER on `wv_rows[i] == FLV_WV_Q16 ?`. Their REACH is hardened to PCREC-FAILED / NO-WALK-MACRO / DENY-IGNORED / DENY-HONOURED, so it discriminates.
- **The u3time job's SHA** is pinned to the tools commit 617f9f629 (that tree's src is d4d81d3e0's). The rule's FREEZE commit re-pins it.

## Sabotage rows (R-1: every U3 row of rev 4.1 §6)

The rows are S5650, S5651, S5653-S5659, S5661, S5662, S5666, S5668-S5670 and S5892-S5898, plus the re-aimed S3004, S4500, S4501, S4503 and S729.
- **S5660 is not planted.** Rev 4.1 §6 marks it as R-62's row, withdrawn in branch 2, not U3's. R-1's range "S5653-S5662" includes it only by span. Planting it would test a branch that was not built.
- **Checked for every row:**
  - `VALIDATE_ONLY` and m6read_check_sab_anchors (anchors, runner plants, `--compile`);
  - `check_sab_after_idents` (2647 rows) and `check_sab_reach_arms` (and `--selftest`) are green;
  - REACH_ONLY on the clean tree (r64u3_evidence/mech/reach_only.log): 27 rows, 25 reached, 0 unreached. S3004 and S729 have no probe, as at base.
- **Matrix runs on this Mac** (`PCREC_BOXLOCK=0 CC=gcc-16 bash tests/mech/run_sabotage_matrix.sh ID..`): the table below.

| row | suites | Mac verdict | how judged |
|---|---|---|---|
| S5650 | g2wv | DETECTED (g2wv 1 fail) | full |
| S5651 | g2wv | DETECTED (g2wv 1) | full |
| S5653 | g2wv g2v | SKIPPED-other-family (reach ok) | Rosetta by hand: 1 red; **witness judged by cloud mechrows** (an amd64 level) |
| S5654 | g2wv g2v | DETECTED (g2wv 1, g2v 2406) | full |
| S5655 | g2wv | DETECTED (g2wv 1) | full |
| S5656 | g2wv | SKIPPED-other-family (reach ok 2/2) | Rosetta by hand: 136 red; **witness judged by cloud mechrows** (an amd64 level) |
| S5657 | axesmemfn | DETECTED (4) | full |
| S5658 | simdfloor | first run ANOMALY (plant did not compile), re-planted: **DETECTED** (simdfloor 20914) | full |
| S5659 | g2wv | DETECTED (1) | full |
| S5661 | simdfloor memfnstamps | DETECTED (simdfloor 1); its second word was `stamps`, an UNKNOWN-SUITE, corrected to `memfnstamps` (red at base on the Mac) | full |
| S5662 | simdfloor | DETECTED (13) | full |
| S5666 | simdfloor | DETECTED (3849) | full |
| S5668 | g2wv | DETECTED (2) | full |
| S5669 | simdfloor | DETECTED (6595) | full |
| S5670 | simdfloor | DETECTED (1: the arm64 per-writer control) | full; the amd64 cells by cloud mechrows |
| S5892 | simdfloor | first run ANOMALY (selector unused, -Werror), re-planted: **DETECTED** (2289) | full |
| S5893 | simdfloor | first run ANOMALY (same), re-planted: **DETECTED** (7187) | full |
| S5894 | simdfloor | DETECTED (3) | full |
| S5895 | simdfloor | DETECTED (3) | full |
| S5896 | simdfloor | first run UNDETECTED (0 fail), the control tightened: **DETECTED** (3) | full |
| S5897 | simdfloor | DETECTED (1) | full |
| S5898 | simdfloor | DETECTED (3) | full |
| S3004 | memfntargets | DETECTED (1) | re-aimed |
| S4500 | g2v g2n | DETECTED (2444, 222) | re-aimed |
| S4501 | g2v g2n | DETECTED (2444, 223) | re-aimed |
| S4503 | g2v g2n | DETECTED (2216, 140) | re-aimed |
| S729 | cli g2simd | DETECTED (g2simd 114; cli red at clean, not counted) | re-aimed |

- **Rosetta (R-1 "the x86 levels under Rosetta").** The matrix reads S5653 and S5656 as SKIPPED-other-family, because SAB_FAMILY=amd64 is right for an arm64 cloud host with no Rosetta. So I ran their witness here by hand (scratch rosetta_plant.sh, log in r64u3_evidence/mech/):
  - HEAD is exported and the row's plant applied by tests/mech/lib/replace.py;
  - then built, and `run_g2_win.sh --wv` run with G2WV_ROSETTA=1, against the same on the clean export.
  - Result: the clean export gives 3170/0. **S5653 plant: 1 red** ("driver: answers differ or faulted"). **S5656 plant: 136 red** (x86-64 sets at R_MAX + 1 now carry `walk-vector@w16`, where G2-WV's own COVERS reading wants none). Both witnesses go red through their plants here. In the matrix they stay "witness judged by cloud mechrows": SAB_FAMILY=amd64 is right for a cloud arm64 host with no Rosetta.
- **Row defects found by the matrix and fixed** (re-runs: r64u3_evidence/mech/mech_stream_c1.log and mech_stream_c2.log, 4 rows, 0 unexpected, 0 anomalies):
  - S5658's first plant admitted every family's level at OFF, so the artifact compiled nowhere. It now admits the host family's walk base level.
  - S5892's and S5893's first plants left the selector unused, which failed C9's `-Werror`. S5892 now adds an extra pair naming `RX_MF999_WV`; S5893's pair calls `(0 ? <H>wv : <H>wv__body)(..)`.
  - S5896 was UNDETECTED because the walk `(c)` control accepted any `(c)` line, and the selector-at-OFF control also shrinks the inserted bytes. The control now requires `(c) SIMD FUNC ... replaced no floor call`.
  - S5661 named an unknown suite word `stamps`, read as UNKNOWN-SUITE. It is corrected to `memfnstamps` and was not re-run here: its simdfloor arm detected it, and memfnstamps is red at base on the Mac. Cloud mechrows reads both arms.
- **S5670** used to be SAB_FAMILY=amd64. The per-writer control now names its own mnemonics, so the plant (leg (2) reading V's `tbl`) is netted on arm64 too: "holds no tbl" where "holds no cmtst/shrn/tbl" is required. I dropped SAB_FAMILY, and its C4 row goes from 4 to 3.

## The timing rule and job

- **The rule:** docs/dev/lanes/u3time_rule.md, STATUS DRAFT.
  - Programs OFF, ON, FUNC and OFF2 (the null), V-L0 arms only.
  - The population is tests/memfn/timing/u3time_pop.tsv, 391 rows: 382 new by stop-set class and window shape, plus u2time's 9 named rows.
  - Natural, made and short-call texts; 35 rounds; VOID above 5% null.
- **Marks per level row:** G1 pooled ≤ 1.00; G2a per cell ≤ 1.10; G2b near-text ≤ 1.02; S (short calls) median ≤ band + 5 cy / 2 ns and per cell ≤ band + 20 / 8; A (answers equal). One verdict line `VERDICT w32=.. w16=.. q16=..`.
- **Boxes:** x86 Zen 4 for w32/w16. The Mac's gcc-16 for q16 is OPEN choice 4, with both readings written (R-3). Apple clang is reported only.
- **Open choices 1-8** are listed in the rule. Its freeze re-pins the job's SHA.
- **The job** `300-kit-u3time`: tests/memfn/timing/u3time_job.sh, SHA 617f9f629, est 14400, cap 21600.
  - It takes U3T_BOX (x86 or mac), U3T_TARGETS and U3T_PER (default 3; the named rows are always kept).
  - `bash -n` is clean. `--dry-run --draft-ok` at U3T_BOX=mac gives 204 rows and 114,240 programs. A plain `--dry-run` refuses the DRAFT rule.
  - The wall at U3T_PER=3 is about 5.3 h (v3) and 3.7 h (x86-64) a window.
- **Tools** (tests/memfn/timing/, its CLAUDE.md): u3time_pop.py, u3time_bundle.py, u3time_census.py (arms O N F P at equal-length paths), u3time_drv.c, u3time_run.sh, and u3time_ana.py (`--selftest` 9/9).
- **OWED:** the freeze and the run (OWED section).

## Checks run

On the Mac, CC=gcc-16 throughout. Each touched section ran ALONE under the FILE lock (r64u3_evidence/sections_summary.txt); the whole make test was not run, per the brief.
- **Build:** `make` and `make strict` are clean.
- **test-codegen:** run_codegen_tests.sh gives 373 passed, 1 failed. The one failure is SABCOMPILE on base rows S-U11 and S3602. The other test-codegen group reds (K100, empty .text on Mach-O) are base reds (r64u3_evidence/codegen/, fails_not_in_base.txt is empty).
- **Green sections:** test-memfn-rows (285/124/1, OPEN line printed), guarded, arms, forms, manifest, link, targets, deleg, finder, reach, registry, simdfloor (44,583/0), arch (C4 32/0), g2wv (3170/0).
- **Red sections, each red at base:**
  - test-memfn-stamps rc=2: the same lines at c18bf8e29, and 272 more artifacts here.
  - test-memfn-d3floor: the Mac ld has no `--wrap`, the same at the c18bf8e29 export.
  - test-rxtsource: C3 and K255, the base FAIL lines. At the c18bf8e29 export the same section has the same two FAIL lines plus two more (C1 legs A/B and B/C), so the tip's reds are a subset of base's (r64u3_evidence/rxtsource/).
  - test-memfn-render: by design (above).
- **Doc and table checks:**
  - `make -s test-plan-lint` 11/0 and `make -s test-spec-history` 2/0.
  - `summary_lint --drift` rc=0. Its one drift (docs/summary/testing.md) is benign and pre-existing.
  - `tests/ci/cloud_population.sh` holds every population, and `check_claudemd_size --all` is within limits.
- **u3time:** `u3time_ana.py --selftest` 9/9. The job passes `bash -n`, and `--dry-run --draft-ok` gives 204 rows and 114,240 programs at armv8-a (U3T_BOX=mac). A plain `--dry-run` refuses the DRAFT rule.
- **Scope slip, cleaned:** an early dry run created a mktemp dir at /var/tmp/pcrec-claude/scratch/u3time-dry.akc6zp, outside the lane's scratch. I listed it and removed it by its literal path. Later runs set PCREC_TMPDIR under scratch/r64u3.
- **Commits during a matrix run:** dc1d9d799 (rows_check, docs) landed while stream A ran. The trailer shows the run measured f60ce2100 throughout, and none of its rows' suites reads rows_check.py.

## For main

- **walk-q16-grant / vector-loop-mac-verdict** (R-2, R-3): whether the Mac P-core may give walk-vector-q16's official verdict. It is the owner's call through main. Until then the row is a declared CANDIDATE: rows_check holds it and prints OPEN.

## OWED

- **The timing rule and its run** (U3's KEEP/DELETE, rev 4.1 §7.2):
  - docs/dev/lanes/u3time_rule.md is DRAFT. Open choices 1-8 are listed there, choice 4 OPEN with both readings.
  - The job is `300-kit-u3time` (tests/memfn/timing/u3time_job.sh, SHA 617f9f629, est 14400, cap 21600). Its dry run refuses a DRAFT rule.
  - Owner: the kit manager, then main, to freeze the rule and re-pin the SHA. Trigger: the freeze, then a window main clears with the owner (x86 Zen 4 for w32/w16, the Mac for q16 under choice 4).
  - The wall at U3T_PER=3 is about 5.3 h for v3 and 3.7 h for x86-64.
- **Cloud mechrows for every U3 row** (R-1): the manager sends it. The amd64 witnesses (S5653, S5656, and the amd64 cells of the S5670 control) are "witness judged by cloud mechrows": an x86 -O0 object and native x86 execution are not on this Mac.
- **The form's hash entry** (R-4): formhash.c, its FORM_IDS row, its class and card. Owner U3.5. Trigger: the first reader that consumes it, the card tools or the timing step. The erratum is dated in walk_vector.md.
- **r390 F26** (R-1): stays PLAN, as walk_vector.md's sabotage table writes it. It is a plant row "the level predicate admits WV-w32 at target x86-64", netted by C18's helper rule at every `--list-cpu-targets` row, and it takes the next free id. Owner: the kit manager. Trigger: the build that next touches the level predicate or C18's per-target loop.
- **The landing:** the manager re-pins the (B) pin to the landing merge.

## STATE AT HANDOFF

OWED: none of the lane's own. Owed to others: the timing rule's freeze and its run, cloud mechrows for every U3 row, the form hash entry (U3.5), r390 F26 (PLAN) and the landing re-pin (above).

- **Tip:** lane/memfn-r64u3, pushed (see the final commit). The last rulings entry applied is **R-4** (R-1 to R-4 all applied).
- **Stops:** none fired.
  - No default byte moved: emit_sweep gives 0 movers on every stream, and deny identity is 0/12 cells.
  - No G2 answer differs: G2-WV has 0 mismatches.
  - The C18 change is the accepted pair and its -O0 reading only.
- **Scratch:** /var/tmp/pcrec-claude/scratch/r64u3 holds refabi/ (c18bf8e29, abi 122, built), parent/ (the c18bf8e29 export), the batch logs (b1/, b2/), the Rosetta and plant trees, and the mech logs. All of it is reproducible from the commits. The Mac suite lock is released.

**Charter against committed:**
- [x] Kit code: `<H>wv` with its bodies, the bracketed pair, kit_selector with top NULL (30209f809, d4d81d3e0).
- [x] The narrow C18 amendment, option (P): simd_floor_check.py and routing_shape.py (d4d81d3e0). The per-writer -O0 control (f60ce2100, 2c441384d), and the (c) control's right reason (a56792d68).
- [x] Sabotage rows: every U3 row of §6 except S5660 (R-62's, explained). The matrix ran on the Mac for all of them, two through Rosetta by hand; shard tables, C4 rows and REACH are in place. Cloud mechrows is OWED to the manager (R-1).
- [x] abi 121 → 122: every reader by grep, S693 re-aimed, (B) self-pinned to d4d81d3e0, and the gate is 15/0.
- [x] G2 at both layers: 52,827,390 cells per level per layer, 0 mismatches (table above).
- [x] Default unmoved: emit_sweep against refabi gives 0 movers on every stream. The deny arms give 0 movers in 12 cells, with a live control.
- [x] Timing rule (DRAFT) and job: u3time_rule.md, with choice 4 OPEN and both readings (R-3), and the `300-kit-u3time` job (dry run clean, refuses a DRAFT rule). The freeze and the run are OWED.
- [x] Checks: make, make strict, test-codegen and each touched section alone, with every red shown at base; plant-lint, spec-history, summary_lint, cloud_population, m6read anchors, check_sab_reach_arms (and --selftest), check_sab_after_idents.
- [x] Report, history-index line, lanes CLAUDE.md line, and lanecheck (below).
- [ ] OWED, not this lane's: the timing freeze and run (kit manager, then main; the trigger is the freeze), cloud mechrows (the manager), the form hash entry (U3.5; the trigger is its first reader), r390 F26 (PLAN), the landing re-pin (the manager).
