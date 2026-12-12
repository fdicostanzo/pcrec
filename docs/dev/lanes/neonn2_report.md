# Lane neonn2 — NEON V unit N2 (the NEON row, abi event), report

## Summary

N2 of `docs/design/memfn/neon_v.md` rev 2.2 (§11's N2 row), cut from lane/memfn-neonv @ a290cb1b5,
under rulings R-1..R-11 (`docs/dev/lanes/neonn2_rulings.md`). The kit gains its first arm64 level,
q16 (armv8-a, `<arm_neon.h>`), served by the vector span only. Bytes move ONLY at the vector span's
sites at `-fmemfn-simd=armv8-a`, stamped `span-vector@q16`. The new SIMD-layer deny
`--memfn=no-span-vector-q16` restores the base bytes, and the existing `span-vector` deny still
denies every level (R-2 (a)).

- Kit:
  - `levels.def` gets the q16 row and its ORDER text ("ascending width within a family", "the top admitted level the form serves").
  - `levels_c.def` gets the arm64 cells and six new ops: TYPE2, SHR, TBL2, TBL1, TST, MINV.
  - `includes_c.def` adds `MF_INC_LEVEL_Q16`.
  - `memfn.h`: the bit, plus the five contract sentences ("admits a level the kernel serves").
  - `vany.c`: a SKIP mask `vany_levels` (w16|w32), and the refusal now tests every spelling.
  - `vrun.c`: a declared `vrun_levels` (w16|w32), with a refusal at any other level.
  - `window_vform.c`: `vs_tbl_b`, the NEON bitmap block test (§3.3: the `_b` helper takes the two hoisted tables), and its V level table row `{ LV_A64_Q16, vs_tbl_b, "span-vector-q16" }`.
  - `options.def`: the deny row, plus the level-neutral `span-vector` doc string.
  - `formhash.c`: the `span-vector-q16` instance.
- abi 115 -> 116 (D76/D94/D207): the readers are listed under STATE AT HANDOFF. The identity gate's (B) FILEPIN is SELF-PINNED.
- Spec (D80, §7):
  - `registry.md` §6: the `span-vector` row rewritten, a new `span-vector-q16` row, ¶8a's layer note, and ¶8b's floor 15 -> 16.
  - `tuning.md` §2.43 ¶3a/¶3b/¶3d/¶4.
  - `match_api.md` §6.3.10 ¶4/¶8/¶15 (gfa-1) and §10.7¶4.
  - `limits.md` §8.3 ¶2/¶3.
- Checks (§8.4):
  - C18 runs per HOST family, with P1's check half and the dumper's `needs` column.
  - gfa-2: `target_text.py` `aside()` is keyed on the region.
  - C11 gets a per-family ON arm and floor.
  - `run_targets.sh`: armv8-a consumer cells in their own host branch.
  - `run_g2_pres.sh`: cells by STAMP, population = admitted AND served (vrun_levels).
  - The block-shape tools (`span_vector_identity.py`, `g2_vspan.py`, `span_pins.py`, `cards.py`) are per family.
  - `check_targets.sh`: the aarch64 needs floor is 1.
  - `finder_check.py`'s three literals; MEMFN_CLASS rows in `tests/axes/memfn_arm.py`.
- Card: kit-grid@9 gets the C6-N row `span_vector_neon` (UNMEASURED), plus `memfn/tests/span_forms/c6n_rule.md` with the P-core reference left UNFILLED for N4.

## Premise

- Base: lane/memfn-neonv @ a290cb1b5 (matches the brief). Design: neon_v.md rev 2.2, ACCEPTED.
- The §11 N2 site map held. Line numbers had drifted, but every site was present; no stop condition fired.
- Pre-existing at base, not this lane's:
  - `scripts/check_claudemd_size.sh --all` is red on `docs/design/memfn/CLAUDE.md` (12,345 B; N1's report records the same).
  - run_arch_blind was red at base on P1's comment in `src/gen/memfn_targets.c` (R-8). Main fixed it (R-9), and the fix is merged here.
- abi reference: a `git archive` of a290cb1b5 with only `PCREC_ARTIFACT_ABI` set to 116, built in scratch (`/var/tmp/pcrec-claude/scratch/neonn2/refabi/build/pcrec`). Every identity arm below is that binary vs the lane's, so "0 movers" is exact modulo nothing.

## Commits

- `7d6c6240e` memfn NEON V N2 (R-48): the ONE commit. It carries the byte move, abi 115 -> 116, the re-pins, stamps, spec hunks, the deny row, checks and card. The WIP commits f079f6e6a and 318d5531f were squashed into it and are gone.
- `519c13cc5` is the merge of lane/memfn-neonv acc98ced1 (R-9, R-11). It resolves tests/memfn/CLAUDE.md by taking main's short form (heading only touched) and keeps the N2 role detail in tests/memfn/NOTES.md.
- `420569f04` neonn2: identity gate (B) SELF-PIN to 519c13cc5 (the self-pin convention: a commit cannot name itself; the manager re-pins to the landing merge).
- `dcc289ca4` the self-pin comment made arch-blind (C4).
- `a4292a9ae` tests/ci/cloud_axes_shards.tsv regenerated (`make cloud-reweight KIND=axes`) for the two span-vector-q16 arm cells.
- (this report's commit, with the lanes history index line)

## Gates

All runs are on the Mac (M1 Max, gcc-16) under the suite lock, with TMPDIR under scratch. Logs are in `/var/tmp/pcrec-claude/scratch/neonn2/`. Each verdict is make's `*** [test-X]` line or the check's own last line.

**Identity (emit_sweep vs base+abi116, full corpus, both engines, `--dumps-declared-rows=--list-axes:span-vector --dumps-declared-new=--list-axes:span-vector-q16`):**

| arm | verdict | log |
|---|---|---|
| default (SIMD-off) | rc 0, every stream `movers=0` | ident_default.log |
| x86-64 | rc 0, `movers=0` | ident_x86-64.log |
| x86-64-v3 | rc 0, `movers=0` | ident_x86-64-v3.log |
| generic | streams all `movers=0`; rc 1 from the arm-sweep control only (Deviations 6(i)) | ident_generic.log |
| armv8-a + `--memfn=no-span-vector-q16` | rc 0, `movers=0` (reference via `refdeny/` wrapper, Deviations 6(ii)) | ident_armdeny2.log |
| armv8-a + `--memfn=no-span-vector` (R-2 (a)) | rc 0, `movers=0` | ident_armnosv.log |
| armv8-a | c-default `movers=28`, all `tests/memfn/span_seed.rxt` (V sites); every other stream 0 | ident_armv8a.log |

agC's `span_vector_identity.py` (all 4 layers, a64 included) ends `span_vector_identity: PASS` (`compiled=91024 failures=0`, mover_not_vsite 0). Log: agC/svi_full.log.

**G-4** (at the tip): (a) `2 = 2`; (b) `0`; (c) `0 / 1`.

**Kit/memfn gates, run individually after the merge:**

| gate | verdict |
|---|---|
| `make CC=gcc-16 strict` | rc 0 `strict: whole tree compiles clean` |
| `make CC=gcc-16 test-memfn-simdfloor` (C18 MAC COLUMN) | `checks passed: 37523` / `checks failed: 0`; floors held: `armv8-a ... (32, 32, {'q16': 32})`, `arm64 ... {'C9 cells': 230, '(b) cells': 29}` |
| `make CC=gcc-16 test-memfn-guarded` | `checks failed: 0` (21 passed) |
| `make CC=gcc-16 test-memfn-targets` (targets_check.c + armv8-a consumer cells) | `checks failed: 0` |
| `make CC=gcc-16 test-memfn-stamps` (C11) | `checks failed: 0` |
| `make CC=gcc-16 test-memfn-finder` | rc 0, every block `checks failed: 0` |
| `make CC=gcc-16 test-registry` | rc 0, `checks failed: 0` |
| `bash tests/memfn/run_arch_blind.sh` (C4) | `checks failed: 0`, after the self-pin comment was made arch-blind (dcc289ca4); R-8's line is gone with the R-9 merge |
| `bash memfn/tests/run_g2_pres.sh` (agD, Mac) | rc 0, `checks failed: 0` (5,623,798 passed); every cells line `family=arm64 q16=0,0,0`, armv8-a.0/1 included |
| `run_g2_pres.sh --plant-check` | `34 plants, 40 edits, 0 bad` |
| `python3 scripts/m6read_check_sab_anchors.py` | `all runner plants apply, ...` |
| `make CC=gcc-16 test-cloud-population` | rc 0 after the regenerated shard table (a4292a9ae). It was red on the q16 arm cells first. |
| `scripts/check_claudemd_size.sh --all` | red ONLY on docs/design/memfn/CLAUDE.md (12,345 B, pre-existing at base) |

agD's R-6 control: `HEAD 318d5531f` was the lane's own WIP (the NEON row and abi in, the OLD run_g2_pres checker), exported to scratch. It read `checks failed: 77`, and that red is expected: the old checker ran the x86-64 target on the Mac (text that cannot compile on arm64), counted the x86-64-v3 skip as a failure, and printed `level w32/q16 has no runnable target`. Its generic passes were green.

**`make CC=gcc-16 test` (Mac):**

The serial run (g_maketest.log) hit its own 9000 s cap during test-memfn-g2, so the sections after it were run as `make -k -j4` (g_maketest2.log). Red sections:
- serial run: test-cli, test-codegen, test-island, test-lookaround, test-resource, test-rxtsource, test-uprops, test-callouts, test-code, test-ucp;
- remainder: test-memfn-rows, test-memfn-d27region, test-memfn-d27frame, test-spec-history, test-doc-lint, test-claudemd-size, test-partlayout, test-subst, test-findall, test-alloc, test-compound, test-memfn-g2, test-subst-d27, test-cloud-population.

Every red section except test-memfn-rows, test-cloud-population, test-claudemd-size and test-subst-d27 was re-run at the BASE: a290cb1b5 archived to scratch with only the abi patched, `make -C refabi CC=gcc-16 <section>`, logs base_test-*.log. Each was red there too. I took the `FAIL` lines of both runs, normalized paths, and diffed them as sets.
- Serial-run sections: **0 lane-only FAIL lines**. All are the Mac's environment: BSD sed `-i`, python 3.9 `re`, Mach-O objdump `.text`, the host libpcre2's Unicode tables, no `malloc.h`.
- Remainder: the only lane-only lines are:
  - test-memfn-d27frame: the same `rc=1 ... failed=0` line with a different pass count.
  - test-findall: the same RUNFAIL watchdog class with different rss numbers. These are load-induced; base findall shows the same lines.
  - test-cloud-population: FIXED, see above.
  - test-claudemd-size: pre-existing.
  - **test-memfn-rows: `FAIL: simd_accept.tsv: SIMD row span-vector-q16 lacks a line per level x {zen1, zen4} (has [])`.** N2's, and OPEN. Base reads `checks failed: 0`.
- test-memfn-g2's V lines are the same as base. The unit driver does not compile, and the whole artifact is x86 text on the Mac. Per R-5 these are N3's (the arm64 g2 drivers and floors).
- test-subst-d27 was not base-controlled: it hit its own 3000 s cap. N2 touches no subst file, and the default-layer identity arm reads 0 movers.

**OPEN, for a ruling (STOP RULE, not widened):** rows_check.py check F requires every simd-layer row to have a `simd_accept.tsv` line per level x {zen1, zen4}. Those are x86's official CPU classes. q16 never runs on zen, and its acceptance machine is the Mac (neon_v.md G-3; D147 add. 8.1). Neither fix keeps the check's meaning, so I left it red:
- zen1/zen4 CANDIDATE lines for q16 would record something false;
- per-family classes in check F (amd64: zen1, zen4; arm64: the Mac's class) would change what the check means.
Fix shape: read the class set per level family from one declared table in rows_check.py (or the tsv header), give the arm64 class a name, and add `span-vector-q16 q16 <mac-class> CANDIDATE ...`. 1 site; no sibling rows (q16 is the only non-amd64 level).

## Linux legs owed

Each runs on the dev box from the lane tree's root (or main after landing), with `make` built first.

- N2's legs:
  - `make test-memfn-simdfloor`: C18 dev-box column. Expect the amd64 toolchain legs to run against the DERIVED TOOL_FLOORS 1253/179, and the arm64 cells plus armv8-a's -O0 control to be SKIPPED and counted. The amd64 TOOL_FLOORS is a derived figure, and its measure is owed here.
  - `make test-memfn-guarded`.
  - `make test-memfn-stamps` (C11, the x86 ON arm unchanged: bare `-fmemfn-simd`, R-3).
  - `make test-memfn-targets`.
  - `make strict`.
  - `bash memfn/tests/run_g2_pres.sh` (expect `family=amd64 w16=.. w32=..` floored at x86-64-v3/x86-64, 0 at generic, armv8-a and q16 SKIPPED, `checks failed: 0`).
  - `bash memfn/tests/run_g2_pres.sh --plant S3102`.
  - `bash memfn/tests/run_g2_pres.sh --plant S3103`.
  - `bash tests/mech/run_sabotage_matrix.sh S3104`.
  - `CC=gcc python3 -I memfn/tests/g2_vspan.py both --root . --lib build/libpcrec.a --work $PCREC_TMPDIR/scratch/neonn2/g2v` (or `run_g2_win.sh --v`).
  - `python3 -I memfn/tests/span_forms/cards.py c6selftest $PCREC_TMPDIR/scratch/neonn2/c6rd` (its reach build compiles x86 intrinsics, so it cannot run on the Mac).
  - `python3 -I tests/memfn/span_vector_identity.py --ref-bin <a290cb1b5 build>/pcrec --ref-abi 115 --bin build/pcrec --abi 116 --levels <simd_levels built against build/libpcrec.a> --ref-deny --jobs 8`.
  - `make test-memfn-finder`.
  - `make test-recursion-identity` (the (B) self-pin; not run on the Mac).
  - `make test`.
- N1's owed legs (wake): `make test-memfn-targets test-memfn-g2 test-memfn-simdfloor`; `bash memfn/tests/run_g2_win.sh --v`; `bash tests/mech/run_sabotage_matrix.sh S3535 S3534 S3515 S3525 S3526 S3536 S2996`; `make test`.
- N0's owed legs: neonn0_report.md §Gates 1-6.
- OWED to a D27 author (not a Linux leg): d27.py's re-aim (§11 N2 row: "filed OWED").

## Deviations

1. **gfa-1: wording, not a dedup.** match_api §6.3.10¶15 now says what the code does. At a target with no region, headers sit "at the place it would open" and nothing is moved, so a compound part's own header line can be written there a second time (a second inclusion of a standard header changes nothing). A dedup would edit `src/gen/memfn_targets.c` (main's P1 site, outside N2's map) and would move bytes at region-less targets.
2. **gfa-2**: `aside()` has an explicit region-less branch (`has_region(t)` reads the dumper's `needs` column). At a region-less target it cuts the guard and drops the stamps only. `<arm_neon.h>` there is set aside by nothing and rides a mover. `read_table` tolerates a missing `needs` column (None, which C18 FAILs on), so emit_sweep's base-tree dumper does not crash.
3. `tests/memfn/arm_fixtures.c` (outside §2's map) gains `span-vector-q16` in its hash ids and a `hash_edits` row (`i += 16` -> `i += 15`). finder_check needs both; without them `mf_form_hash(span-vector-q16) does not resolve`.
4. **vrun at a level outside `vrun_levels`** now refuses (`vrun: no form at level %s`). The test reads the declared mask, not a `kit_level(...)->` field, so the accessor count stays 7 (ceiling 10).
5. **vany's refusal text** now reads "admits a level the kernel serves" (memfn.h's sentence). S3003's anchor line is unchanged.
6. **Identity arms, two tool limits**, neither a mover:
   - (i) emit_sweep's `=`-arm control refuses a target that writes no target text. `-fmemfn-simd=generic` writes none at base or tip (checked by hand on `a`), so the generic arm's extra arm-sweep exits rc 1 AFTER its streams. Every stream reads `movers=0`.
   - (ii) The reference binary has no `span-vector-q16` row, so the first armdeny run was asymmetric on every pattern. It was re-run with a scratch wrapper (`refdeny/pcrec`) that drops that one argv word before exec'ing the reference: rc 0, 0 movers.
7. **C18 (agB)**:
   - The arm64 -O0 control stands in BOTH `vqtbl2q_u8` and `vqtbl1q_u8` (each emits `tbl`; replacing one alone leaves the rule green, drilled).
   - Batch-1 NAMED witnesses are x86 targets only, since no arm64 level serves vrun or vany.
   - The arm64 C9 compilers are the literal tuple (gcc-16, /usr/bin/clang).
   - FLOORS['armv8-a'] = (32, 32, {q16: 32}), pinned AT the measure as x86's rows are. TOOL_FLOORS['arm64'] = 230/29, the measure 256/32 less ~10%.
8. **simd_bounds.tsv `span-vector-q16` 1300**: a cap by construction (1,225) that also covers the measured population worst (1,110 B/site over 59 q16 sites; scratch `agB/measure_q16.py`, log `c2_measure_q16.log`).
9. **libc_census.py** (R-3): x86 keeps the bare `-fmemfn-simd`. arm64 uses `-fmemfn-simd=armv8-a` with MOVERS_FLOOR 4 (measured 6 of 1,606 artifacts, margin 2). The Mac read RED before N2 (`0 SIMD-on movers < floor 1`).
10. **run_g2_pres.sh (agD)**:
    - armv8-a is on the pass list on every host; an x86 host skips it as another family.
    - SIMD_FLOORS gains `armv8-a:0:0:0`.
    - `--reach`'s `wc -l` goes through `tr -d " "` (BSD wc pads its count; a bug from before N2).
11. **span_vector_identity.py** gains `--ref-deny`: the base already has the w32 span, so the reference runs under the same deny.
12. **card (agA, R-4)**:
    - LOADAVG_MAX 2.0 and NIVCSW_MAX 20 are labelled `UNMEASURED DEFAULT:` in place; N4 measures them.
    - A `#c6n` first-line tag sits in the RECORD header.
    - The form id is the concrete `span-vector-q16`.
13. **Merge resolution (R-11)**: tests/memfn/CLAUDE.md takes main's short form. Its "C9-x86" heading now reads "C9 (R-13; per host family since NEON V N2: NOTES.md)". The N2 detail is in tests/memfn/NOTES.md "NEON V N2". memfn/tests/NOTES.md gains "The presence family's cells by STAMP" (R-6).
14. **`make test` on the Mac**: see Gates. No section was weakened to turn green (R-5).

## STATE AT HANDOFF

- Last rulings entry applied: **R-11** (R-1..R-11 all applied).
- gfa-1 choice: **wording** (match_api §6.3.10¶15), no dedup; reason in Deviations 1.
- abi **115 -> 116**:
  - Code and spec readers, found by `git grep -w 115` (unfiltered: 2,667 hits tree-wide; the abi readers among them are below):
    - `src/gen/emit_dfa.c` PCREC_ARTIFACT_ABI
    - `tests/codegen/run_codegen_tests.sh` ABI_EXPECT
    - `tests/mech/sabotages/S693_abi_not_bumped.sh` (BEFORE/AFTER)
    - `docs/spec/match_api.md` (5 sites)
    - `docs/dev/history/abi_changelog.md`
  - The (B) FILEPIN in `tests/codegen/run_recursion_identity.sh` is self-pinned to 519c13cc5.
  - Readers that cite "abi 115" as history (NOTES, comments of 3d-C) were left as history.
- Movers by site, emit_sweep vs the abi-116 base reference, full corpus (8,088 argv, 6,227 patterns), both engines:
  - 0 at the default, x86-64, x86-64-v3 and generic arms.
  - 0 at armv8-a + `--memfn=no-span-vector-q16`.
  - 0 at armv8-a + `--memfn=no-span-vector` (R-2 (a)).
  - **28 at armv8-a**, all `tests/memfn/span_seed.rxt` V sites in stream c-default, every other stream 0. agC's span_vector_identity (a64 layer) read mover_not_vsite 0.
  - The registry dumps moved only on the declared rows (`--list-axes:span-vector` row, `--list-axes:span-vector-q16` new).
- Gate verdict lines: see Gates.
- Sabotage ids S4500-S4519: none used.
- The Mac suite lock is released; nothing of this lane is running.
- OPEN for a ruling: test-memfn-rows check F (simd_accept.tsv class set per family), see Gates.
- OWED: none (the Linux legs above are commands for the kit manager to send main, not queued jobs of this lane).
