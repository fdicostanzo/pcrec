# r64u1fix — R-64 U1's fixes from code review r391 and U1's cloud reds

Lane r64u1fix (opus), 2026-12-27, branch `lane/r64u1fix` from `lane/memfn-r64` @ b24a8bf1e (U1 + the filed review r391). Box: the Mac (gcc-16 = GNU gcc; BASE = a `git archive b24a8bf1e` export under the lane scratch, built clean with `make -j4 CC=gcc-16`).

## Summary

Every FIX-NOW of review r391 (`docs/dev/reviews/2026-12-27-r391-memfn-r64u1-code.md`) is fixed as dispositioned, the two DOC items are written, and U1's two cloud reds (run 52092814777) are fixed. No byte of pcrec's output moves: the render diff is empty over 96 files (each side's 96 counted against the new floor), and the identity sweep TIP vs BASE gives 0 movers and 0 asymmetric at default, x86-64-v3, armv8-a and x86-64 (__SWEEP__). The kit's API edge moved where the review said (EMIT-1, EMIT-2), with no emitted byte on any success path.

Fixed: COORD-1, CHECKS-1, PAR-1, PAR-2, CHECKS-2, CHECKS-4, EMIT-1, EMIT-2, STRUCT-1, STRUCT-3, STRUCT-4, STRUCT-5, STRUCT-6 (13 FIX-NOW), and CHECKS-3 and STRUCT-2 as text (DOC). R1's `run_finder.sh` sed line rides in its own commit (c74df1848).

CHECKS-2's last clause, decided from R1's re-run of the anomaly rows: __CHECKS2__

## Disposition by finding

- **COORD-1** (S794's AFTER reads `x->p`): FIXED, 9240db92b. S794's AFTER reads `x->lv.p->rank_n` / `x->lv.p->rank_pos[i]`. Compiled (`-fsyntax-only` through the compile pass's own `compile_rows`, gcc-16): ok. Sibling count `x->p->` in tests/mech/sabotages + memfn/tests = 0 after the fix.
- **CHECKS-1 / PAR-1 / PAR-2** (the render diff could pass vacuously): FIXED, f4601a044. `memfn/tests/g2_gen_render.sh` collects every failed unit (`any-<tg>`, `simd-<tg>`, `mfind-<tg>-<lever>`, `v/w<i>-<tg>`) and exits 1 naming them (2 on a generator build failure, as before). `memfn/tests/run_g2_render.sh` runs each side under `pipefail`, reads its rc, holds each side's rendered-file count to `RENDER_FILES_FLOOR=96` (a literal sharing no source with the renderer, K35), fails setup (rc 2) on either, and counts `Only in` lines as moved (BSD-sed-safe `sed -E`). Failing direction, run: with `CC=/usr/bin/false` both sides fail identically; the old runner gave an empty diff and PASS, the fixed one prints `the ref rendering failed (rc 2 ...)`, `... has 0 file(s), under the floor 96` for both sides and `g2-render: DONE rc=2` (`r64u1fix_evidence/render_vacuous.log`). PAR-1's repro (REF has a, b; TREE has a) now yields the moved line `v/b (only in ref)`.
- **CHECKS-2** (S3002 and S3004 the same plant): FIXED, 1a8c7cd03. S3002 stays on the shared OR line in `kit_level_block` (g2simd). S3004 is re-anchored at vany's own call (`vany_level`'s `return kit_level_block(o, includes, row->level, vany_blk_text, &c);`), S9903's form (a scratch word for `includes`), under memfntargets; its header and SAB_DESC now say "the find-any kernel alone". r391's mech measured that edit as S9903: memfntargets 1 fail, DETECTED. The V row: __VROW__
- **EMIT-1** (generic.c narrowed `long` to `int32_t` at `wf_at`): FIXED, b24b19a59. `wf_at` takes `long long` and prints `%lld`; generic.c's three casts are gone, so `off + len` and `off + j` (a `long`) reach the writer unnarrowed. Same bytes for every value that fits in int32_t (every caller but generic.c passes an `int`/`int32_t`). The one test reader of the old line, `tests/memfn/run_proof.sh`'s S1408 plant, is updated; `run_proof.sh --plant S1408` RED (detected), and the clean `run_proof.sh` 888 passed / 0 failed.
- **EMIT-2** (V's failure path left the bracket open): FIXED, b24b19a59. `kit_level_block` closes the bracket on failure too (no blank line on failure), one rule for FUNC, V and vany; kit.h's sentence is corrected. Note for the kit manager: on pcrec's sink a close after a text that failed MID-LINE is the sink's own `internal error: SIMD bracket: a bracket closed mid-line`; no such failure is reachable from pcrec today (r391: the kit's refusal is raised first), so the success path and pcrec's bytes are unchanged.
- **CHECKS-3** (no standing check holds the kit-text bytes): DOC, 32b90ed83. walk_vector.md §6 names the render diff as a PER-UNIT check (its host, who runs it, at which commits, its new setup rules); §8 carries the PLAN item, a committed per-file fingerprint compared by a standing section, trigger U3's build. The plan.md row itself is the kit manager's to file (no ids in this lane).
- **CHECKS-4** (the formlevels parsers skipped an indented row): FIXED, 52276517c. `simd_guarded_check.py`'s `formlv_rows` reads `^\s*MF_FORMLV\(`, `run_g2_pres.sh` reads `^[ \t]*MF_FORMLV\(`. Failing direction, run over a copy of memfn/src (`r64u1fix_evidence/census_t.py`): an indented invented row is now counted (rows 9, and red in the walker census as unnamed).
- **STRUCT-1** (vany's whole-table scans): FIXED, b24b19a59 + 52276517c. vany names its rows by `vany_rows[] = { FLV_VANY_W16, FLV_VANY_W32 }` in walker order, as V does; `VANY_FORM` and both scans are deleted (render diff: 0 of 96 files). The census "every FLV row is named by exactly one walker file" is in `simd_guarded_check.py` (`formlv_walkers`, levels.c excluded as the table's home; the file is the unit, which it says it cannot see past). Failing direction, run: dropping `FLV_VANY_W32` from `vany_rows` reds VANY_W32; naming `FLV_V_W32` in vany.c too reds V_W32; clean: 8 rows, 0 red.
- **STRUCT-2** (`insn` has no reader): DOC, b24b19a59 + 32b90ed83. kit.h's column comment and walk_vector.md §3.2's cell say "UNREAD today"; U3's design names the check that reads it, or the column goes.
- **STRUCT-3** (`lv` first member unasserted): FIXED, b24b19a59. `_Static_assert(offsetof(fn_in, lv) == 0, ...)` after `fn_in` in kit.h.
- **STRUCT-4** (near-clone cell fetchers; vany asked twice): FIXED, b24b19a59. One `kit_level_cells(art, lv, b, ops, n, c)` in levels.c (declared in kit.h) is the fetch for `vrun_ops_of`, `vany_ops_of` and V's `vs_nib_b`/`vs_tbl_b` (same op order, so the same first-missing-cell diagnostic). vany fetches once per served level in `mf_kernel_find_any`'s validation and hands the spellings to `vany_blk_text` through its context, so its unreachable empty-`err` failure path is gone.
- **STRUCT-5** (detached comments, stale role lines, over-width lines): FIXED, b24b19a59. kit.h's fit-test header now sits above `ofs_fn_fits` (and the "function's pieces" header above `ofs_verify_chain`, the same class); vany.c's helper header sits above `vany_blk_text` with its context struct; window_vform.c's `wf_span_v_define` header sits above that function; `vs_writer`'s role line names `vs_span_fn`; memfn/src/CLAUDE.md's vrun.c line no longer says it holds the rows; vany.c's two 116-column lines are rewrapped.
- **STRUCT-6** (`kit_lvl_text` cast const away): FIXED, b24b19a59. `kit_lvl_text` and `kit_level_block` take `void *ctx`; V's `vs_blk_text` needs no cast.
- STRUCT-7, PAR-3, PAR-4: NOTED by the review; nothing to do.

After every memfn/src edit the OLD lines were grepped across tests/, memfn/tests/ and scripts/ (r392): 19 patterns, 0 hits after the run_proof.sh update. `python3 -I scripts/m6read_check_sab_anchors.py`: 2488 rows, all anchors resolve; 117 runner plants apply. The 89 ledger rows whose SAB_FILE is a file this lane edited (vany.c, levels.c, window_vform.c, vrun.c, generic.c, ofsskip.c, window_text.c, kit.h) all compile at tip through the compile pass's own `compile_rows` (`r64u1fix_evidence/rowcompile.py`; 89 rows, 0 red).

## Cloud red items

- **(a) test-codegen [SABCOMPILE] S794**: COORD-1 above. __CODEGEN__
- **(b) test-memfn-arch (C4)**: S4502's re-aim comment is reworded arch-free (it points at SAB_REACH/SAB_REACH_EXPECT instead of quoting the target and the intrinsics), so its rows stay 1/1; S4506's `tests/memfn/c4_allowlist.tsv` row goes 2 -> 1 (the list only descends; total still over C4_ALLOW_FLOOR 148). `bash tests/memfn/run_arch_blind.sh` in-lane: checks passed 32, failed 0.

## Identity

- **Render diff** (`memfn/tests/run_g2_render.sh BASE TIP`, the runner as fixed): ref 96 files, tree 96 files, `0 file(s) differ, diff 0 line(s)`, PASS, rc 0. The vacuous-pass control (CC=false): rc 2, as above.
- **Identity sweep** (`scripts/emit_sweep.py --ref-bin BASE/build/pcrec --bin TIP/build/pcrec`, streams c-default, c-vm, composition, `--jobs 3`, `PCREC_BOXLOCK=0`; non-default arms `--extra=-fmemfn-simd=<t> --no-differ-floor`): __SWEEPTABLE__

## Base vs tip

__BASEVSTIP__

## Cloud runs

__CLOUD__

## Charter vs committed

- FIX-NOW list (COORD-1, CHECKS-1, PAR-1, PAR-2, EMIT-1, EMIT-2, CHECKS-2, CHECKS-4, STRUCT-1, -3, -4, -5, -6): all committed (above).
- DOC (CHECKS-3, STRUCT-2): committed as text.
- Cloud reds (a) and (b): committed; run_arch_blind.sh passes in-lane.
- CHECKS-2's last clause from the mech run: __CHARTERMECH__
- 0 bytes: render diff empty, sweep 0/0 at four arms. No abi, no D/K/R ids, no new sabotage id used.
- Every touched sabotage row compiled: S794, S3004, S4502 (and the 89 rows of the edited files). REACH-run: __REACH__
- Not done: the render diff's REACH plant was not re-run against the fixed runner (it needs a planted, built copy; the fix touches only the moved-file list and the setup rules, and the vacuous control exercises the new paths).

## STATE AT HANDOFF

__STATE__
