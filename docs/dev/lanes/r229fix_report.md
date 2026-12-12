# r229fix report: FIX-NOW and DOC items of review r229 (neonv)

STATE: done

## Summary
Branch lane/r229fix on lane/memfn-neonv 29002f4ba. Tests/docs only; no src/, cli/, lib/, memfn/src edit. F1, F2a, F2b, F3, F4, F9 fixed; F6, F8, F16 documented. Premise confirmed first (below). All drills and validation run on the Mac under the lock (released). Nothing owed.

## Fixes by id
- F1: run_sabotage_matrix.sh: the SAB_FAMILY gate now decides DETECTION only (counted SKIPPED-other-family after the reach block, reach shown in the results cell). New optional field SAB_REACH_FAMILY (documented beside SAB_FAMILY; must equal SAB_FAMILY): only that row's reach is family-gated, in both modes. S4505 declares it; S4500-S4504 do not. Commit ccc8d0fe9 (shared with F2a, F3: same code blocks).
- F2a: an empty host family, or one outside the vocabulary, is a FATAL (rc 2). Vocabulary is read from memfn/src/targets.def MF_FAMILY rows (one source, no binary).
- F2b: reach_only_selftest.sh. Sx5 is the own-family control (failing probe must read UNREACHED, never SKIPPED); the expected family comes from `uname -m` mapped, and the test asserts the runner's "host family (kit)" equals it. Added Sx6 (other-family failing text probe reads UNREACHED), Sx7 (reaching probe reads REACHED, then SKIPPED-other-family in a normal run); Sx4 now uses SAB_REACH_FAMILY. Commit 8191779e5.
- F3: the vocabulary check (both fields, and the same-family rule) sits before the VALIDATE_ONLY exit; VALIDATE_ONLY no longer reads a host binary.
- F4: S4506 reach probe has `--memfn=no-span-vector-q16`, expects `RX_MEMFN_FORMS "none"`. Commit 85d77fd51.
- F9: the g2n arm calls skip_arm (class tool-missing, or host-skip for the SKIP trailer) instead of scoring a count. Commit 175218414.
- Pins: tests/memfn/c4_allowlist.tsv (S4505 class 6: 3 to 4; new row for the selftest's uname probe, 3 hits). Runner comments reworded arch-free.

## Drills
- PREMISE (base 29002f4ba): a scratch copy of S4500 with SAB_FAMILY=amd64 on this arm64 host, REACH_ONLY: read `SKIPPED-other-family`, other-family-skipped=1 (F1's hole). After the fix, the selftest Sx6/Sx7 cover this path.
- F1/F2b: reach_only_selftest.sh, all ok, DONE rc=0 (twice, before and after the allowlist commit).
- F2a: clean tree's build/pcrec replaced by a stub that blanks the `host` column: `FATAL: ... names no host family among the kit's (amd64 arm64 ): every family row would read SKIPPED-other-family`, rc=2.
- F3: fresh `git archive` extract (no build/), VALIDATE_ONLY S4500 S4505 S3104: 3 definitions valid. SAB_FAMILY=aarch64 typo: `FATAL ... is no kit family`. SAB_REACH_FAMILY differing from SAB_FAMILY: FATAL.
- F4: probe REACHED (REACH_ONLY below); plant S4506 DETECTED (simdfloor:1fail/37525pass).
- F9: run_g2n.sh alone with PATH lacking gcc-16 prints `g2n: FAIL missing tools:` + `DONE rc=1 patterns=0`. Through the matrix, a scratch row (S9999, plant makes run_g2n.sh not find gcc-16) reads `g2n:SKIPPED-tool-missing` / `INCONCLUSIVE`, never DETECTED. (I simulated the missing tool by a plant, since a PATH without gcc-16 also breaks the tree build; I did not re-run the old runner to show the old DETECTED, that reading is from the review and the code.)

## Docs
- F6: neon_v.md section 8.3 P1 sentence now bracket-notes that region_placed was dropped and S4504 plants against `pcrec_memfn_target_has_region(cx)`.
- F8: Makefile test-memfn-g2n comment and run_g2n.sh header now say the skip is LOUD in the log and NOT counted by make test (the plan row below owns the general count).
- F16: tests/lib/populations.tsv rows kit_src_c and srccli_ch state that rows_check.py / form_checks.py c13 walk recursively and agree today. Counts unchanged.

## Plan rows
(kit backlog; manager files)
- F2c: pin the expected per-host skip set of family-gated rows (like D209 item 4's walk pins) so a mis-tagged row turns red instead of growing the count. TRIGGER: the next family-tagged row, or the first mis-tag.
- F5: an amd64 text / aarch64-syntax detector for the arm64 rows (wire tests/memfn/span_vector_identity.py's arm64 BLOCK table, or an armv8-a consumer cell `clang --target=aarch64-linux-gnu -fsyntax-only -ffreestanding` in run_targets.sh, or a "level L helper implies L's header line" rule in simd_floor_check.py). TRIGGER: the first arm64 regression found late, the next family-tagged COMPILE-CATCH row, or a Mac gap longer than one landing. UNLOCK: S4504 and the text shape of S4500-S4503 judged on the dev box, leaving only answer bugs to G2-V/G2-N on arm64.
- F7: route tests/memfn/run_targets.sh:100's `uname -m` case through `target_text.py host-family`. TRIGGER: a third family. (run_g2n.sh's uname gate: NOTED, say so in G2-N's wiring note.)
- F10: G2-N worker death: name the missing indices; write result files via temp + rename (kit, diagnosis only). TRIGGER: the first worker death on a real run.
- F14: list_files' git path counts tracked-but-deleted-unstaged files; drop the `-d` entries. TRIGGER: next pin edit, or a false green.
- F15: kit_files_c16 and srccli_files count ignored files (.DS_Store, .swp, .orig); route both through list_files with F14. TRIGGER: the first false red.
- F17: tests/memfn/run_wreply.sh:104 bare `git ls-files -z`; run_purity_reach.sh:56 copies unpinned .h/.def. Reconcile the "29 walks in 17 files" count (critic: 31 in 19). TRIGGER: next kit pin pass.
- F8 general form (from the review): a trailer-visible skip count for every skipping make-test section (`.skipped` marker). TRIGGER: the next skip-reads-as-pass finding, or when G2-N's x86 unexercised state matters.

## Validation
All Mac (arm64, gcc-16), at 5d39d6460 (docs commit; later commit touches only a comment, the allowlist and the selftest re-ran green after it).
- reach_only_selftest.sh: DONE rc=0 (17 ok).
- nocompile_selftest.sh (ruling R1): RED, and RED IDENTICALLY AT BASE. Mine: `nocompile_selftest: DONE rc=1`, FAIL lines: "the run counts exactly the one anomaly", "Sy2 reads DETECTED", "Sy4 ... UNEXPECTED and exits 1 (rc=0)", "Sy5 ... DETECTED by the checks, exit 0 (rc=0)". Base 29002f4ba (git archive extract, own build): `DONE rc=1`, the same four FAIL lines. Pre-existing, not touched by this lane; its cause was not investigated (Sy5's plant log shows `'sq_subst_info' undeclared` in the subst arm).
- Matrix pass of the 8 rows (one clean run, rc 0, unexpected 0, undetected 0, anomalies 0): S4500 g2v:2444fail g2n:151fail DETECTED; S4501 DETECTED; S4502 DETECTED; S4503 DETECTED; S4504 DETECTED-BUILD (memfntargets:2fail, simdfloor:257fail); S4505 memfntargets:1fail DETECTED; S4506 simdfloor:1fail DETECTED; S3104 `SKIPPED-other-family ... reach probed here` (reach:ok). Trailer other-family-skipped: 1.
- REACH_ONLY for the 8: DONE rc=0 rows=8 reached=8 unreached=0 other-family-skipped=0 (S3104's reach also runs on arm64 and reads REACHED, so it needs no SAB_REACH_FAMILY).
- m6read_check_sab_anchors.py: 1715 rows, 1795 anchor sites, all resolve (0 stale). check_sab_reach_arms.py --selftest green.
- run_arch_blind.sh: checks passed 32, failed 0 (first run 4 new-vocabulary FAILs, fixed by the allowlist and comment rewording above).
- Not run: make test, make strict (no src/ change; brief did not list them).

## Linux legs
On the dev box (amd64), main re-queues at the fix sha:
- k1: `bash tests/mech/run_sabotage_matrix.sh S4500 S4501 S4502 S4503 S4504 S4505 S4506 S3104`. Expect S4500-S4505 `SKIPPED-other-family` for detection (S4500-S4504 with `reach:ok` in the results cell; S4505 with `NOT-RUN (family)` and no reach), S4506 DETECTED, S3104 DETECTED; other-family-skipped: 6.
- k4: `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` (full matrix). Expect unreached=0, with S4505 the only family-gated reach (other-family-skipped=1).
- selftest: `bash tests/mech/reach_only_selftest.sh` (expects DONE rc=0; on amd64 host_fam=amd64, other=arm64).
Watch: S3104's reach on amd64 is its own family (unchanged); S4504's detection on amd64 is skipped, as designed.

## STATE AT HANDOFF
OWED: none
Branch lane/r229fix, all committed. Last rulings entry applied: R1 (nocompile_selftest run, reported above). Mac suite lock released. Scratch under /var/tmp/pcrec-claude/scratch/r229fix/.
