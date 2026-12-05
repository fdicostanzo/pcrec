# land1205b report

## Merges
`git merge --no-ff lane/u2e2b5pin` (a98c2cb8c) into lane/land1205b (cut from main 3932fa5d1): clean, no conflicts, merge commit 250287db0. Premise: main is not an ancestor of u2e2b5pin; main is ahead by docs, reviews and the land1205 FILEPIN edit only (no src/lib/cli/memfn/shared change). lane/u2e2b6 and u2e2b6fix not merged.

## Pins
- abi 113 confirmed (PCREC_ARTIFACT_ABI, src/gen/emit_dfa.c:55).
- FILEPIN (tests/codegen/run_recursion_identity.sh) e4220e813 -> 250287db0, the merge; src/lib/cli/memfn/shared tree identical to the last src commit 5c283fbfb (`git diff 5c283fbfb HEAD -- src lib cli memfn shared` is empty, 0 bytes).
- ABASEPIN stays 354daf172: both steps were lever-only, no default emitted byte moved (branch reports: byte-identical default and lever); the cloud recid run is the verdict.

## Local gates
Niced, -j2, logs under /var/tmp/pcrec-pcrec/scratch/land1205b/.
- make -j2: rc=0
- make strict: rc=0
- make test-codegen: rc=0 (22/22 scripts passed)
- make test-lookaround: rc=0 (l2_check PASS=469)
- make test-core: rc=0 (checks failed 0)
- make test-rxtsource: rc=0 (INV-COMPAT holds, 351 files)
- make test-startset: rc=0 (checks failed 0)
- make -s test-plan-lint: rc=0 (passed 2, failed 0)
No `*** [test-` lines in any log.

## Cloud runs
At 5292bce1893bf29e6254da58c7cbed6195723001: land1205b-test (kind test), land1205b-recid (kind recidentity), land1205b-mech (kind mech, full run covering S4120-S4232 rows the steps added). Each cloudrun printed DONE rc=0. Verdicts owed to the manager.

## STATE AT HANDOFF
Branch lane/land1205b committed. Last ruling applied: none (rulings file absent/empty at every checkpoint).
OWED: land1205b-test land1205b-recid land1205b-mech (cloud verdicts).
Proof (git ls-remote origin 'refs/heads/cloud/main/*/land1205b*'):
5292bce1893bf29e6254da58c7cbed6195723001 refs/heads/cloud/main/mech/land1205b-mech
5292bce1893bf29e6254da58c7cbed6195723001 refs/heads/cloud/main/recidentity/land1205b-recid
5292bce1893bf29e6254da58c7cbed6195723001 refs/heads/cloud/main/test/land1205b-test
