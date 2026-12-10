# k172fix2 report (lane k172fix2, sonnet, branch lane/k172fix2 at lane/k172fix 312335efc)

Rulings file read at start and before this report: none (empty).

## Premise test
`git grep -n walk_arms -- src/core/compound.c`: line 186 forwarded `emit_in->harness->walk_arms` into `PcrecMeasInherit`; `part_compile` built the emit input with `.harness = NULL` (line 74). True. Probe: `--harness=arm-reach -p rx --pattern '^\s+|\s+$'` stamped reach counters for the shell alone (3 `reach` lines); after the fix also `__f` and `__q` (9).

## Fixes by id
- CHECKS-1: script comment, tests/compound/CLAUDE.md and the K172 FIXED text say 6 K172 witnesses (arm-reach, no-min-width, mfind, product, run-tie-left, span-head=8) + 3 `restore=` walk_arms guards. The pre-fix gate plant (walk_arms only) goes red on exactly those 6 rows (hand-planted here; S3974 owed in mech). SAB_REACH_POP is now `[a-z0-9=-]+ '|9`.
- CHECKS-2: `k172row` deletes a/b/c/d x.c and x.h per row and requires rc 0 on all four compiles; the REFUSED arm is removed (K172's contract: levers are honoured).
- CHECKS-3: the `.rxt` output is cmp'd against `--pattern`'s after `.name` normalisation.
- CORRECT-5/CHECKS-5: 9th row `span-head=8` on `[0-9a-f]{32}` with `--features assertions,classes` (k172row takes a features arg). Red on the pre-fix gate.
- CORRECT-2 (class level): `part_compile` takes the caller's whole `PcrecHarnessOptions`; `walk_part` passes `emit_in->harness` (NULL if none). `PcrecMeasInherit.walk_arms` is DELETED (a redundant parallel channel; `pf_derive_req_walk` reads the one record). Hand lists: 2 before (cli gate, compound parts), 0 after (`git grep -n '\.harness = ' -- src cli`: 5 sites, all hand the record on whole). Witness (5b): `--harness=arm-reach` on `^\s+|\s+$` must stamp `pcrec_harness_reach_rx__f` and `__q`; red with the part's harness NULL (2 FAIL, hand plant); plant S3976. Anchors re-pointed: S1292, S1909 (now the S3976 shape; comment updated), S3654 site 2.
- no-compound on `.rxt`: recorded in the (5) comment and the K172 text: a `.rxt` compile never admits a compound (`"none"` vs `--pattern`'s `"split"`); out of scope per manager ruling; no K, no plan row.
- known_issues K172 FIXED text rewritten (both sites, counts by grep, 6+3, not-witnessed list).

## Gates
make strict clean. run_shell_checks.sh 28 pass 0 fail. Pre-fix gate plant: 6 FAIL, 22 pass. Part plant (NULL harness): 2 FAIL (5b). Default-byte spot: 100 .rxt files x build/pcrec and build/pcrec-harness vs the lane/k172fix binaries (rc + output tree): 0 diffs; compound `--pattern` default bytes identical. `python3 -I scripts/m6read_check_sab_anchors.py` rc 0. `make test-compound` green (no `*** [test-` line). No abi bump: no default byte moved.

## STATE AT HANDOFF
Last ruling applied: none. Commit on lane/k172fix2. OWED queue keys: 252-k172fix2-test (make test via perfrun) and 253-k172fix2-mech (S3974 S3975 S3976 S3797 S3798 S71 plus re-anchored S1292 S1909 S3654), both nice -n 19. Not pushed; no cloudrun.
