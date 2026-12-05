# land1205 report

## Merges
`git merge --no-ff lane/u2e2b3cfix` into lane/land1205 (cut from main ef9493a3a): clean, no conflicts, merge commit e4220e813. Premises: u2e2b3c ancestor of u2e2b3cfix true; lane/land1204b ancestor of main true.

## Pins
- abi 113 confirmed (PCREC_ARTIFACT_ABI in src/gen/emit_dfa.c:55); the branch report states no default emitted change.
- FILEPIN (tests/codegen/run_recursion_identity.sh) f3538fcc4 -> e4220e813, the merge; src/lib/cli/memfn/shared tree identical to the last src commit 91f36fb9d (empty git diff).
- ABASEPIN stays 354daf172: no default emitted change, so (A)'s refusal check needs no move; the cloud recid run is the verdict.
- Ledger line appended to docs/dev/full_suite_ledger.md (class major).

## Local gates
Niced, -j2, logs under /var/tmp/pcrec-pcrec/scratch/land1205/.
- make -j2: rc=0
- make strict: rc=0
- make -s test-plan-lint: rc=0 (passed 2, failed 0)
- make test-codegen: rc=0 (22/22 scripts passed)
- make test-core: rc=0 (passed 24, failed 0)
- make test-memfn-arch: rc=0 (passed 32, failed 0)
- make test-compound: rc=0 (PASS)
- make test-lookaround: rc=0 (l2_check PASS=469)
- python3 scripts/m6read_check_sab_anchors.py: rc=0 (all runner plants apply)
No `*** [test-` lines in any log.

## Cloud runs
land1205-test (kind test), land1205-recid (kind recidentity), land1205-mech (kind mech), on the HEAD sha named in the handback. Ref proof in the handback.

## STATE AT HANDOFF
Branch lane/land1205 committed. Last ruling applied: none (rulings file empty at every checkpoint). OWED: none (cloud verdicts are the manager's to read).

Cloud proof (git ls-remote origin 'refs/heads/cloud/main/*/land1205*'), all at 1303d9ef1d4506d7e581f1525a91b2764ec86d19: cloud/main/test/land1205-test, cloud/main/recidentity/land1205-recid, cloud/main/mech/land1205-mech. Each cloudrun printed DONE rc=0.
