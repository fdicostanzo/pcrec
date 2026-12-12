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
