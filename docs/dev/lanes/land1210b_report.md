# land1210b report — landing of lane/u3ba (U3 step 3d-A) onto main b1225a8f0

## Summary
Merged lane/u3ba (tip 8a3673b11) over main (3d-C, abi 115). Default output unchanged (lever only), abi 115 unchanged. Merge commit 5eec0ed43; tip with all code changes 1261c2080; ledger line committed after it.

## Merge
`git merge --no-ff lane/u3ba` conflicted in 7 files; src/gen/emit_dfa.c, src/core/internal.h, src/ir/dfa.c merged automatically (both 3d-C and 3d-A kept; `make -j4` and `make strict` clean).
- docs/dev/known_issues.md, docs/dev/history/claude_md/docs__dev__lanes.md: kept both sides; K182, K183, K184, K185 in number order.
- tests/ci/cloud_mech_shards.tsv, tests/memfn/d3_census.tsv, d3_floor.tsv, tests/rxtsource/run_rxtsource_tests.sh, tests/startset/manifests/manifest_s2_vm_forced.tsv: took main's side, then recounted by `scripts/regen_pins.py` (one added .rxt, tests/lookaround/product_walk.rxt; result lost=0 problems=0) rather than picking a side; mech shard table by `make cloud-reweight KIND=mech`.
- `make test-plan-lint` PASS.

## Landing steps
1. Merge 5eec0ed43; regen_pins diff committed in the merge.
2. `make cloud-reweight KIND=mech` (predicted wall 2586 s, floor 2586 s) committed; `make cloud-check` 17 passed, 0 failed.
3. FILEPIN in tests/codegen/run_recursion_identity.sh re-pinned d08620c56 -> 5eec0ed43 (comment chain kept); ABASEPIN unchanged (default output unchanged; the cloud recidentity run is the check).
4. Local sections (niced, sequential, background chain /var/tmp/pcrec-pcrec/scratch/land1210b/run4.sh): test-codegen, test-lookaround, test-startset, test-core. OWED: verdicts. Logs: /var/tmp/pcrec-pcrec/scratch/land1210b/<section>.log, completion lines in done.log (`<section> rc=N`, then ALLDONE). Read verdicts by `grep -E '\*\*\* \[(Makefile:[0-9]+: )?test-'` on each log.
5. Ledger line added to docs/dev/full_suite_ledger.md: minor (no D177 row fires).

## Cloud runs
Dispatched on explicit sha 1261c2080d72addab6e419901be8744b15c146f0, owner main; not waited on:
- cloud/main/test/land1210b
- cloud/main/recidentity/land1210b
- cloud/main/mechrows/land1210b.rows.S4031_S4064_S4091_S4092_S4093_S4463_S4464_S4465_S4466
(proof: `git ls-remote origin 'refs/heads/cloud/*/*land1210b*'` lists all three at 1261c2080.)

## STATE AT HANDOFF
Merge, reweight, re-pin, cloud dispatch, ledger: done and committed. OWED: the four local section verdicts (done.log, logs above); the three cloud verdicts (CLOUD-DONE via queuewatch). If a section is red, the tip moves and the cloud runs must be re-dispatched on the new sha.
