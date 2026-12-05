# land1204b: U2e-2 step 2 landing branch

STATE: landing branch built and locally proven; cloud runs dispatched (see Cloud runs).

## Merges
- `git merge --no-ff lane/u2e2b2tri` into lane/land1204b (cut from main 08621a211): clean, no conflicts, no markers; merge commit f3538fcc4.
  It carries lane/u2e2b2 (step 2 emitter (a) PRIME), u2e2b2fix (r171 fixes, K176), u2e2b2abi, u2e2b2abi2, u2e2b2abi3 (abi back to 113), u2e2b2tri (C4 fixture rename, registry harness-only marker).
- Premise test: lane/u2e2b2abi3 and lane/u2e2b2fix are both ancestors of lane/u2e2b2tri (true, true).
- abi: `PCREC_ARTIFACT_ABI` is 113 (src/gen/emit_dfa.c), `ABI_EXPECT=113` (tests/codegen/run_codegen_tests.sh); a grep of src lib cli tests docs/spec docs/guide Makefile for an abi/114 pairing finds no reader.

## Pins
- FILEPIN (tests/codegen/run_recursion_identity.sh) moved e716b870a -> f3538fcc4, the merge; its src/lib/cli/memfn/shared tree is identical to the last src commit aea1abbc8 (git diff --stat empty), so the merge sha is the pin as in prior landings.
- ABASEPIN stays 354daf172: this landing adds no default emitted change (abi 113 unchanged, K176 default reachability: none), so the (A) refusal check needs no move; the cloud recid run is the verdict.
- Ledger: one line appended to docs/dev/full_suite_ledger.md, class major (a new engine path, dark).

## Local gates
All niced, -j2; logs under /var/tmp/pcrec-pcrec/scratch/land1204b/.
- make -j2: rc=0
- make strict: rc=0 ("whole tree compiles clean with -Werror -Wshadow")
- make -s test-plan-lint: rc=0 (checks passed: 2, failed: 0)
- make test-codegen: rc=0 (run_group: 22/22 scripts passed)
- make test-memfn-arch: rc=0 (checks failed: 0)
- make test-compound: rc=0 (PASS)
- python3 scripts/m6read_check_sab_anchors.py: rc=0 (all runner plants apply)
No `*** [test-` lines in any log.

## Cloud runs
Dispatched with scripts/cloudrun --owner main on the sha named in the handback message (the commit that holds the pins, ledger line and this report): land1204b-test (kind test), land1204b-recid (kind recidentity), land1204b-mech (kind mech). Branch-ref proof is in the handback and the follow-up commit below, if present.

## STATE AT HANDOFF
Branch lane/land1204b committed. Last ruling applied: none (rulings file empty).
OWED: none (the cloud runs are the manager's to read).
 No src, tests or plan changes beyond the merge, the FILEPIN re-pin and the ledger line.

Cloud proof (git ls-remote origin 'refs/heads/cloud/main/*/land1204b*'), all at 5b3d81aefb022a690716ee051e02ecb315915bda:
- refs/heads/cloud/main/test/land1204b-test
- refs/heads/cloud/main/recidentity/land1204b-recid
- refs/heads/cloud/main/mech/land1204b-mech
Each cloudrun printed DONE rc=0. Verdicts arrive via queuewatch (not awaited).
