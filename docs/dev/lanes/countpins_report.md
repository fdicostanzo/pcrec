# countpins report (D209 item 4: exact population pins)

## Census
Re-derived by grep over scripts/, tests/, memfn/, analyze/, examples/, third_party/, tools/, Makefile:
about 204 walker lines in about 115 files (find -name, for-loops over globs, glob(), os.walk, listdir, rglob;
variable-, cd- and module-rooted ones included). Classes (the census table, a walk that decides pass/fail):

| check | walks | before | count today |
|---|---|---|---|
| tests/codegen/run_stmt_writer.sh (+ stmt_writer_scan.py) | src cli lib .c/.h | floor 60 | 123 |
| tests/core/start_readers_check.py | src .c/.h | floor 60 | 121 |
| tests/core/scratch_builder_check.py (2 walks) | src/{7 layers} .c; src cli lib .c | floor 45 | 95; 105 |
| tests/core/flag_access_check.py | src cli lib .c/.h/.inc/.def | none (site floors) | 144 |
| tests/core/harness_levers_check.py | src .c/.h | none | 121 |
| tests/findings/structural_check.py (S1-S4) | src .c; src .c/.h; src cli lib .c/.h | none | 104; 121; 123 |
| tests/findings/e1_object_check.py (C-E1-5) | src .c | none | 104 |
| tests/codegen/wclass_census.py | src .c/.h | none (switch floor) | 121 |
| tests/codegen/cand_rows_check.py (3 walks) | src cli lib .c/.h | none | 123 |
| tests/rxtsource (find tests -name '*.rxt') | corpus | EXACT already (pin file, regen_pins.py) | 380 |
| tests/ci/cloud_mech_check.sh, cloud_mech_shard.sh, cloud_units_plan.py | mech/sabotages S*.sh | EXACT already (manifest compare) | 1708 |

Not pinned, listed (churn or other owner): scan_bare_exec.py / scan_bare_tmp.py (whole tests/+scripts/, floors 1500/250: every new
script would re-pin; a pin there wants the lister), the *_identity.sh `find tests -name '*.rxt'` sweeps (population = the rxtsource
pin's), tests/harness/run.sh and verify_rxt.py (the same corpus), per-module d27 oracle listdir walks, the sabotage-reader scripts
(m6read_check_sab_anchors.py, check_sab_*.py, count_window_census.py), plan_lint/doc_cites/spec_cites walkers over docs, ucd_wall_check
(whole tree, floor 500), tools/review (not a gate).

KIT'S (memfn/ and tests/memfn/, NOT edited; for the kit): memfn/tests/run_g2*.sh `$src/*.c`; tests/memfn/run_link_checks.sh:251
frames_of "$KITDIR"/src/*.c (FRAME_FLOOR 100 vs ~183 functions of the r223 finding; KIT_SRC_FLOOR 15); run_finder.sh:31,203,211;
run_proof.sh:107; run_purity_reach.sh:57; mk_mftrace_lib.sh:19; run_arm_pins.sh:138,378,472,621; run_deleg_sites.sh:94,141;
form_checks.py:80,137; site_manifest_check.py:206-207; site_census.py:130,278; rows_check.py:250; decider_census.py:288,338,378;
finder_check.py:486,518,583,907; arch_blind_check.py:200,471,738,758; libc_census.py:359; g1_span_vector.py:108.

## Pins
One shape, the existing lister's: tests/lib/list_files.{py,sh} gain an EXACT pin beside the floor
(`list_files ROOT FLOOR ERE EXACT`, `list_files.list_files(root, floor, ere, exact=N)`) plus `pop_pin` / `list_files.pin(label, got, expect)`
for a check that walks for itself. The number sits at the call site; a lost or new file fails naming the walked and pinned counts and "re-pin in the same change".
Pinned: the nine rows above that were floor/none (run_stmt_writer, start_readers, scratch_builder x2, flag_access, harness_levers,
structural x3, e1_object, wclass_census, cand_rows x3).

## Plants
Scratch copy of src/cli/lib + the checks (/var/tmp/pcrec-pcrec/scratch/countpins/plant), src/core/findings.c and src/ir/dfa.c hidden:
flag_access_check red (walked 142, pinned 144, rc 2), structural_check red (walked 102, pinned 104, rc 1), cand_rows_check red
(walked 121, pinned 123, rc 1), scratch_builder_check red (via its stale-allowlist clause for dfa.c). All four green again on restore.

## Owed runs
make test for the final tip as 200-countpins-test, gated not-before 2026-12-12T06:30 and behind 300-classjump-dirtime.

## Round 2 (countpins2, review r225b fixes)
STATE: delivered; make test OWED (key 200-countpins2-test).

One source for the numbers: `tests/lib/populations.tsv` (name, the walk in words, count; hand-maintained, never derived from a walk),
read BY NAME: `list_files.list_files(root, floor, ere, pop=NAME)`, `list_files.pin(NAME, got)`, `list_files.mismatch(NAME, got)` (python);
`list_files ROOT FLOOR ERE NAME`, `pop_pin NAME GOT` (sh). Rows: src_c 104, src_ch 121, srccli_c 105, srccli_ch 123, srccli_all 144, layers_c 95.
An unknown name fails. A new source file = one row edit.
One mechanism: flag_access, harness_levers, scratch_builder (x2) now use `mismatch` on the table; no literal count remains at a call site.
run_stmt_writer: a failed lister walk now prints "the population walk failed (floor or population pin...)" and one FAIL, not "count is 0".

### Missed walkers, judged (no new pin unless stated)
- run_encoding_checks.sh (.rxt, floor 2000), tests/findall + tests/endmark mover_census, b1_mover_answers, reqcube_check (floor 46 masked rows): walk the .rxt corpus,
  whose exact population is already the rxtsource pin (380, moved by regen_pins); a shrink is not silent (that pin goes red in the same make test) and a
  second hand pin there would add a fourth place a .rxt add must edit.
- count_window_census (FLOOR_WINDOWS 7 / FLOOR_REACHING 5), cls_identity (PINS floors): floors on purpose (D110); parsed-row counts.
- check_sab_reach_arms, landing_census, check_sab_after_idents (SABDIR / src ident set): sabotage rows are EXACT-pinned by the cloud manifest (1708); the ident walk only
  grows the "known names" set, so a lost file makes it stricter (red), not weaker.
- ucd_wall_check (whole tree, floor 500, a hygiene scan), alt_census (report tool, bench root), scan_bare_exec/scan_bare_tmp (whole-tree hygiene, floors), spec_cites, doc_cites (docs walkers), emit_sweep, workflow_perms_check: listed, no pin.
- tests/memfn/*, memfn/: the kit's, listed only (list above).

## Plants (round 2, scratch copy of the tip, /var/tmp/pcrec-pcrec/scratch/countpins2/plant)
rc per check (flag_access, harness_levers, scratch_builder, start_readers, structural, cand_rows, wclass_census, run_stmt_writer):
base 0 0 0 0 0 0 0 0; hide src/core/arena.c: 2 1 2 1 1 1 1 1; add src/core/zz_added.c: 2 1 2 1 1 1 1 1; add cli/zz_added.h: 2 0 0 0 1 1 0 1
(src-only and .c-only walkers correctly green); add src/core/zz_added.inc: only flag_access red (2); restored: all 0.
Gates: the touched check files green standalone; make strict and make -s test-plan-lint below. make test OWED: 200-countpins2-test (not before 2026-12-12T06:30, behind 300-classjump-dirtime;
log under worktrees/.boxqueue/done/*-200-countpins2-test; completion line `sections ran: 89/89`). The old 200-countpins-test is cancelled.
