# neonn3 report: NEON V unit N3 (R-48), G2-V at arm64, NEON mech rows, checks

## Summary

Lane neonn3 (opus), branch lane/neonn3 cut from lane/memfn-neonv at bc98f6507. It builds unit N3 of
docs/design/memfn/neon_v.md (§11's N3 row, §8.1, §8.2 extract only, §8.3) plus the r224 PLAN items.
N3 moves no emitted byte. The base-vs-N3 identity sweeps read 0 movers at default, -fno-memfn-simd,
x86-64, x86-64-v3, generic and armv8-a (numbers under Validation).

- Extract committed first, on its own (43d49e4bb).
- G2-V now runs at arm64 on the Mac, green: 2,837 passed, 0 failed.
  - TARGET is a per-family fact.
  - The drivers' CPU probe is amd64-only.
  - The arm64 (row, B) floors were measured on the Mac.
  - vw is a per-family literal that fails when the dumper differs (CHECK-4).
  - One host-family probe now serves the runners (SLOT-4).
- Seven NEON mech rows, S4500-S4506, all with `SAB_FAMILY=arm64`. On the Mac all seven are DETECTED: six as
  DETECTED, and S4504 as DETECTED-BUILD (a designed compile catch).
- The matrix has a new `other-family` skip class. S3104 now carries `SAB_FAMILY=amd64` and reads
  SKIPPED-other-family on the Mac.
- C4 allowlist rows added. C4_ALLOW_FLOOR reviewed: 26 -> 149.
- Check items:
  - `region_placed` dropped (0 movers).
  - `make strict` refuses a stale build. This is the targets.check finding, drilled.
  - d27.py re-aimed (SLOT-6).
  - G1 manifest and dry run for `span-vector-q16`.
  - CHECK-5 verified as already closed by n2r224.

## Extract

- `docs/design/memfn/neon_v_d27_extract.md`, commit 43d49e4bb. The manager was messaged "extract committed".
- It holds:
  - §0, cut: the checkable-form column's script names, source lines and intrinsics; and the non-goals'
    block-size clause, which hints at the block width. Every cut is marked `[cut]`.
  - The contract sentence.
  - The CLI flags.
  - The guard-page method's interface: LOW/HIGH placement, fault = failure, the self-witness, counting by
    address.
  - The compile surface, with the spec's own sentences (match_api §6.3.10¶15 IFF, §10.7¶4, §6.3.10¶4) and
    what MUST refuse.
  - The REACH observable: a `span-vector@` token, floored, with the K35 rule.
  - Where G2-N lands.
- It carries nothing of §3-§4, memfn/src or tests/, and says nothing about which patterns reach V.
- R1 applied: the flag is `--list-cpu-targets` (the extract said `--list-targets`), and the MEMFN_FORMS stamp is
  stated to be a `#define` in the generated `.c` (match_api §6.3.10¶1), not in the `.h`.
- Two judgement calls for the manager's review:
  - It names `span-vector@q16`, the value the spec itself prints (§6.3.10¶4).
  - It lists `--window-search-width` neutrally, as a documented caller flag with no values suggested.

## G2-V at arm64

- **TARGET per host family** (memfn/tests/g2_vspan.py): `V_TARGET = {amd64: x86-64-v3, arm64: armv8-a}`.
  The family comes from the one host probe. `--target` still overrides.
- **Drivers' host test is a family fact** (g2/g2_vspan_drv.c, g2/g2_vwhole_drv.c): the
  `__builtin_cpu_supports` probe sits inside `#if defined(__x86_64__) || defined(__i386__)`. On aarch64 there
  is no probe. The docstring, memfn/tests/CLAUDE.md and run_g2_win.sh's section V comment are corrected
  (r224 CHECK-3).
- **Premise test reproduced**: before the fix, the Mac run failed at `__builtin_cpu_init` (an implicit
  declaration on aarch64 gcc-16) and on the missing arm64 floors.
- **Floors** (K35, measured on the Mac at seed 20261122, less ~10%, keyed (row, B); arm64 has b16 keys only):
  - unit: vwin/b16 691 (768 measured), vscan/b16 403 (448 measured);
  - whole: vwin/b16 49 (55), vscan/b16 28 (32).
  - The family-free floors (windows, kinds, subjects, runs) are the dev box's literals. The Mac read every one
    above its literal, e.g. 1,277,731 windows against a floor of 1,060,000.
- **Unit check**: the `__<s>` stamp is read from the level table, and the `_b(p + i, t, b)` trailing args and the
  level's B rule were already N2's (verified in code). N3 adds CHECK-4:
  - g2_vspan.py has a literal `VW = {amd64: 32, arm64: 16}`, and span_vector_identity.py has `BLOCK[family]["vw"]`.
  - Each FAILS when the dumper's vw differs.
  - DRILL: levels.def q16 vw 16 -> 32, lib rebuilt. g2_vspan printed "the dumper's vw 32 is not this file's
    literal 16 (VW)", and span_vector_identity's Level() exited 1. Restored and rebuilt.
- **Gate**: `LIB=build/libpcrec.a CC=gcc-16 bash memfn/tests/run_g2_win.sh --v` on the Mac: checks passed 2837,
  failed 0. It reports "G2V level LV_A64_Q16 at armv8-a: family arm64 stamp q16 vw 16".

## Mech rows

Ids used: S4500-S4506 (S4507-S4519 unused). Every row has `SAB_FAMILY=arm64` and its own REACH. The row prose
is arch-free, as C4 requires. Results on the Mac (CC=gcc-16, at a6df9b505, then 89442eeb3 for S4504):

| row | plant | suites | Mac verdict |
|---|---|---|---|
| S4500 | vs_tbl_b `>> 3` -> `>> 4` | g2v | DETECTED (g2v 2444 fail) |
| S4501 | table halves swapped `{ m + 16, m }` | g2v | DETECTED (2444 fail) |
| S4502 | `== 255` -> `== 0` | g2v | DETECTED (2444 fail) |
| S4503 | `vld1q_u8(m + 16)` -> `m + 8` | g2v | DETECTED (2216 fail) |
| S4504 | P1 undone: `if (!pcrec_memfn_target_has_region(cx)) return "";` | memfntargets simdfloor | DETECTED-BUILD (COMPILE-CATCH; simdfloor 257 fail) |
| S4505 | levels.def arm64 needs `"neon"` -> `""` | memfntargets | DETECTED (1 fail) |
| S4506 | COND-B V2: q16 deny column NULL | simdfloor | DETECTED (1 fail: the span_pins a64 cell) |
| S3104 | (existing) now `SAB_FAMILY=amd64` | g2pres | SKIPPED-other-family on the Mac (counted) |

- G2-N is named as the second detector in S4500-S4503's headers. It lands later.
- The `vandq` constant has no row: it is an equivalent mutant.
- S4504 first read ANOMALY under DETECTED, because its catch IS a compile failure (the vector types become
  undeclared). Its expectation is now `SAB_EXPECT=COMPILE-CATCH`, and its re-run reads DETECTED-BUILD.
  - The row is written against `pcrec_memfn_target_has_region`, because `region_placed` was dropped (Check
    items).
- S4505 is caught by needs-suffice. Drilled by hand: `check_targets.sh` printed "MISMATCH level LV_A64_Q16
  (stamp q16, needs ''): its rendered text does not compile at -march=armv8-a+nosimd, so the needs are too weak
  ... vminvq_u8". The admission control is red too ("compared 2 admitted and 0 refused"). The needs-suffice
  line is red on its own, so the row does not rely on admission.
- S4506 has `SAB_FAMILY=arm64` as the brief orders. Its detector, the span_pins armv8-a cells, is TEXT-ONLY and
  host-independent, so the tag gives up a dev-box catch. The manager may want to drop the tag for this one row.
- **The other-family class** (tests/mech/run_sabotage_matrix.sh):
  - `SAB_FAMILY` is validated against the kit's families (`pcrec --list-cpu-targets`).
  - The host family is the kit's `host`-marked family row, read once.
  - On another family's host, the row runs its reach, runs no suite, and reads
    `SKIPPED-other-family:<id> (row family F, host H)`.
  - The trailer counts these rows as `other-family-skipped: N`. They are never counted as undetected.
  - docs/testing.md's trailer text is updated.
- **C4**: 21 new allowlist rows (the SAB_FAMILY token, the reach flag, the emitted intrinsic/header lines, and
  S4505's levels.def anchor). S3104's class-6 count went from 2 to 3. `bash tests/memfn/run_arch_blind.sh`:
  checks failed 0, allowlist total 149.
  - C4_ALLOW_FLOOR review: the floor had fallen far below the list (26 against 124 hits). It is set to the exact
    total, 149, so a deleted or lowered row goes red, as the script's header intends.
- `python3 scripts/m6read_check_sab_anchors.py`: rc 0, 1715 sabotages, "all anchors resolve".
- `bash tests/ci/cloud_population.sh`: PASS. `python3 scripts/check_sab_reach_arms.py --selftest`: green.
- tests/ci/cloud_mech_shards.tsv was regenerated (`cloud_units_plan.py mech --measured tests/ci/measured_mech.tsv
  --setup 35 --slots 30 --waves 3 --write`). `cloud_mech_check.sh`: PASS, 90 shards hold the 1715 ids.
  - The NEON rows read SKIPPED-other-family on the x86 cloud runners.

## Check items

- **CHECK-5**: already closed by n2r224 (verified: run_g2_pres.sh's `want_passes`, amd64 3 / arm64 2). No
  change.
- **targets.check / strict**:
  - The finding: `make strict` runs `check_targets.sh` live against `build/libpcrec.a` and never makes it, so
    after a merge that added a level it read the OLD library's levels.
  - The fix: strict first runs `$(MAKE) -q build/libpcrec.a build/targets.check` and refuses a stale build by
    name ("STALE ... run a plain `make CC=gcc-16` first"). strict still writes nothing.
  - The stamp also gains memfn/include/memfn.h and memfn/tests/g2/g2_simd.h as deps (the generators compile
    against them).
  - DRILL: `touch memfn/src/levels.def`, then strict exits 2 with the STALE line. After `make`, strict is
    green. After `touch memfn.h`, `make -q build/targets.check` returns 1.
- **region_placed**:
  - It was write-only since P1 (r220 EMIT-1); `git grep` found the field and one store. Both were dropped, and
    the comment points at `pcrec_memfn_target_has_region`.
  - Identity, before/after binaries: 150 patterns x 7 settings (default, off, x86-64, x86-64-v3, armv8-a, and
    armv8-a under each deny) x byte/utf8 x engine default/vm x widths 32/4095 = 8,400 compiles, 0 movers.
- **SLOT-4, implemented (~70 lines)**:
  - The dumper (tests/memfn/simd_levels.c) prints a last `host FAMILY` row from `mf_host_family()`.
  - `target_text.host_family(dumper)` returns it and holds it once to the machine (MACHINE_FAMILY). A
    disagreement is a SystemExit naming both. `target_text.py host-family DUMPER` serves shell callers.
  - Readers: g2_vspan.py, run_g2_pres.sh (its `uname -m` case removed; `HOST_FAMILY` is set by level_table),
    simd_floor_check.py (HOST_FAMILY_OF removed), and libc_census.py (`_ARM` removed; ON_FLAG and MOVERS_FLOOR
    per family). The matrix reads the same fact through `--list-cpu-targets`.
  - Left on purpose:
    - run_targets.sh and targets_check.c: they are the probe's independent control (they hold the kit's host
      list to `uname -m`).
    - run_g2_any.py, run_g2_mfind.py, run_g2_simd.py: their `platform.machine()` is an x86 ISA-probe gate, not
      a family read. Moving them is a ~30-line follow-on.
- **SLOT-2 / SLOT-9, the choice (design paragraph, not built)**:
  - I recommend deriving "which levels does form F serve" from the kit, through the dumper: one `serves FORM
    LEVEL` row per (form, level) the kit's tables hold (V level table, vrun's decl rows, vany's mask).
  - Every test reads that row (run_g2_pres's regex over vrun.c, span_vector_identity's "widest admitted",
    simd_floor_check's hand lists).
  - Making `vrun_levels` the control instead would add a second spelling of what the decl rows already say.
  - The dumper route is §4.8's unified relation, read from one place. Its trigger is the same as §4.8's: a new
    level a form does not serve.
- **d27.py (SLOT-6)**:
  - tests/memfn/d27_region/lib/d27.py's other-family check now reads match_api §6.3.10¶4 as amended: FORMS is
    "none" or `span-vector@q16` tokens only.
  - The guarded bound is re-derived from limits §8.3¶3's per-token list, and an unlisted token fails.
  - A `/proc/cpuinfo` read is guarded, because it crashed the suite on Darwin.
  - On the Mac the re-aimed checks read 196 PASS. 28 artifacts read `span-vector@q16`, which the old
    `forms == 'none'` assertion would have failed (§7 expected it to stay green; on the Mac it would not).
  - The suite's other 248 Mac FAILs come from its Darwin port: libc-census symbol spelling
    (`___stack_chk_*`, leading `_`), compile cells and gcc-mx32. They pre-exist this change, and the suite's
    host is Linux.
  - **Process flag**: §7 says this re-aim belongs to a D27 author ("never the build lane's edit"); the brief
    ordered it here. I derived it from the spec text only, but the manager should know a non-blind author
    touched a blinded file.
- **G1 (§8.3), dry run only**:
  - `tests/memfn/g1_span_vector.py` gains `--row span-vector-q16` (on = `-fmemfn-simd=armv8-a`, deny
    `--memfn=no-span-vector-q16`).
  - A SIMD-layer row's SIMD-off population is EMPTY BY CONSTRUCTION, and dry FAILS on any SIMD-off mover.
    DRILL: one off-layer row planted, and dry read FAIL.
  - `--bench` is optional: this box has no pcrec-bench checkout, so the design's 3 real sites are compiled
    inline.
  - Manifest (the Mac): 6,227 patterns, 49,816 cells: moved 48, same 45,382, both-fail 4,386, default-fail 0,
    deny-fail 0, timeout 0.
  - Dry: off movers 0 (checked). On: 28 movers = 3 real (the inline bench sites) + 25 SPAN-SEED-only. The one
    bin (scan, 1-9) has 3, UNREACHED (n < 8). `g1 dry: OK`. No timing.
  - The (op, length) labels are x86-shaped (the `_c + N` offsets), so the q16 bins are a label only.
- **Parallelism review (owner 11-23)**:
  - g2_vspan.py's artifact compile pool is sized to nproc (G2V_JOBS overrides).
  - Control: `whole` with G2V_JOBS=1 and with the default printed identical output; 67.6 s serial against 24.6 s
    at nproc (the Mac, with mech running).
  - g1_span_vector.py already pools (`--jobs`, default nproc). The matrix runner is not this lane's.

## Validation

All on the Mac (M1 Max, gcc-16), lane tip unless noted:
- `make CC=gcc-16`: rc 0. `make CC=gcc-16 strict`: "whole tree compiles clean ...; the kit's target table check
  passes".
- `make CC=gcc-16 test-memfn-targets`: checks passed 4, failed 0.
- `run_g2_win.sh --v`: 2837 passed / 0 failed.
- `bash tests/memfn/run_arch_blind.sh`: checks failed: 0.
- New rows: S4500-S4503, S4505 and S4506 DETECTED, S4504 DETECTED-BUILD, S3104 SKIPPED-other-family. Logs:
  $PCREC_TMPDIR/scratch/neonn3/mech_rows.log and mech_s4504.log.
- REACH_ONLY=1 (all 1715 rows, at 89442eeb3): 940 reached, 50 unreached, 16 declared-unreached, 0 now-reached,
  709 no-probe (`mech-reach-only: DONE rc=1`).
  - All 8 rows N3 touched read REACHED (S4500-S4506, S3104).
  - Every one of the 50 unreached probes pipes into `grep -P`. The matrix's bash on the Mac resolves
    /usr/bin/grep (BSD), which has no `-P`, so each probe exits 2 (e.g. S3365's `grep -qP`). This is a Mac
    environment gap unrelated to N3; none of the 50 is a row N3 touched.
  - The dev box's REACH_ONLY is the verdict (Linux legs). Log: $PCREC_TMPDIR/scratch/neonn3/reach_only.log.
- Identity (N3 moves no byte):
  - base bc98f6507's build vs the lane's, every 2nd distinct corpus pattern (3,114 of 6,227) x {default,
    -fno-memfn-simd, x86-64, x86-64-v3, generic, armv8-a} x byte/utf8 x engine default/vm, plus span_seed at
    width 4095: 74,982 compiles compared (stdout, stderr, rc), 0 movers in every layer. The script is
    docs/dev/lanes/neonn3_ident_full.py;
  - the region_placed sweep: 8,400 compiles, 0 movers.
- `scripts/m6read_check_sab_anchors.py` rc 0. `tests/ci/cloud_population.sh` PASS. `check_sab_reach_arms.py
  --selftest` green. `cloud_mech_check.sh` PASS.

## Linux legs

Exact commands for main to queue on the dev box, at the lane tip:
1. The mech matrix's skip accounting. Expect S4500-S4506 SKIPPED-other-family (row family arm64, host amd64),
   counted `other-family-skipped: 7`, never undetected; and S3104 DETECTED:
   `CC=gcc bash tests/mech/run_sabotage_matrix.sh S4500 S4501 S4502 S4503 S4504 S4505 S4506 S3104`
2. `make test` (async, the house's usual job).
3. The identity gate (base bc98f6507 build as the reference):
   `python3 tests/memfn/span_vector_identity.py --ref-bin <base>/build/pcrec --ref-abi <N> --bin build/pcrec --abi <N> --levels <dumper> --ref-deny`
   (expect: deny arm 0 differences; its default arm's movers as at N2). Also, as the base-vs-N3 sweep:
   `python3 -I docs/dev/lanes/neonn3_ident_full.py "$PWD" <base>/build/pcrec build/pcrec 1` (0 movers; the
   base is a build of bc98f6507).
4. `bash tests/memfn/run_arch_blind.sh` (checks failed: 0).
4a. `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` (the Mac's 50 unreached are its BSD grep; expect
   them reached on Linux).
5. Recommended also, because these were touched or re-aimed:
   - `bash memfn/tests/run_g2_pres.sh`: the host-probe change; expect amd64 passes RUN 3.
   - `make test-memfn-simdfloor` and `make test-memfn-stamps`: the probe in simd_floor_check and libc_census.
   - `bash tests/memfn/run_d27_region.sh`: the d27.py re-aim.
   - `bash memfn/tests/run_g2_win.sh --v`: G2-V on amd64 with V_TARGET and the VW literal.

## Charter vs committed

- (1) Extract: done, its own first commit.
- (2) G2-V at arm64: done.
- (3) Rows: S4500-S4506 done, plus the other-family class and S3104. The deviations:
  - S4504 needed COMPILE-CATCH.
  - S4506 is tagged arm64 though its detector is host-free (flagged above).
- (4) Checks:
  - CHECK-5 verified, no change.
  - targets.check finding fixed and drilled. The missing piece was strict's lack of a freshness check, not
    only a stamp dep.
  - region_placed dropped, 0 movers.
  - SLOT-4 implemented.
  - SLOT-2/9 written as a paragraph.
  - d27.py re-aimed, with the D27 process flag.
- (5) G1 manifest and dry run: done, no timing.
- (6) Parallelism: G2-V pool to nproc, with the serial control.
- Not done: G2-N (the blinded author's, by design). No Linux run (no boxqueue here).
- Files outside the brief's list:
  - Makefile (strict guard and stamp deps).
  - src/core/internal.h and src/gen/memfn_targets.c (region_placed).
  - docs/testing.md (trailer).
  - tests/ci/cloud_mech_shards.tsv (regenerated).
  - tests/memfn/d27_region/lib/d27.py.
  - The four SLOT-4 readers.
- No abi bump, no D/K/R numbers, no deny rows.
- One pre-existing Mac nit seen: run_targets.sh's armconsumer cells write under `/var/folders/.../T`
  (`mktemp` without the temp root) when the matrix runs them. Not fixed here.

## STATE AT HANDOFF

STATE: delivered. Branch lane/neonn3, tip = the commit adding this report, on top of 89442eeb3 (not pushed, not merged); Mac suite lock released.
Rulings file docs/dev/lanes/neonn3_rulings.md: empty until the report checkpoint; then R1 (manager, 2026-12-12: two extract text fixes found by g2n, `--list-cpu-targets` and the MEMFN_FORMS stamp living in the generated .c) applied in the extract. Last entry applied: R1.
OWED: none (the Linux legs above are main's to queue, as the brief states).
