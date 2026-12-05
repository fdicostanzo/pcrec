# land1204 report

## Merges
1. `git merge --no-ff lane/wclassfix`: premise true (rxtcomp2 and u2e2b1fix are ancestors of wclassfix). One conflict, docs/dev/plan.md Backlog: HEAD added [LOOK-MERGE]/[LABEL-GROUP-PROPER]/[GROUP0]/[GROUP-NUMBERS]/[END-MARK-SURFACE] rows, wclassfix added [SAB-WITNESS-LINE]/[STRICT-HARNESS]; purely additive plan rows, kept both, deleted the three marker lines (0 markers left), committed 61128301c. (The expected docs__dev__lanes.md conflict did not occur.)
2. `git merge --no-ff lane/suitefix`: clean, no conflicts. Merge commit e716b870a.

## Pins
FILEPIN in tests/codegen/run_recursion_identity.sh: 354daf172 -> e716b870a (the suitefix merge, the last src commit of the landing tree; git diff 354daf172..HEAD -- src is non-empty, 20 files, abi 113 moved emitted text). A history clause is prepended to the pin's comment per the gate's convention (suitefix_report.md "Re-pin"). ABASEPIN left at 8f1cdbe10: whether (A) program region stays 0 differing under abi 113 is for the cloud recid verdict to say; if it reads red on (A), ABASEPIN must move.

## Local gates
- make -j2 rc 0
- make strict rc 0: "whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes"
- make -s test-plan-lint rc 0: checks passed 2, failed 0
- make test-codegen rc 0: checks passed 5, failed 0; run_group 22/22 scripts passed
- scripts/m6read_check_sab_anchors.py rc 0: "all runner plants apply, every shared id is an equal declared twin..."
Recid gate not run locally (cloud).

## Cloud runs
Names: land1204-test, land1204-recid, land1204-mech (the full `mech` kind: it is the sharded table matrix, parallel, so it covers S888 and every row the merged branches added or re-anchored). Refs and ls-remote proof: see the SendMessage / final section below.

## STATE AT HANDOFF
Branch lane/land1204. Rulings file empty (no R-n). ledger line appended to docs/dev/full_suite_ledger.md; plan.md STATE unchanged. Main untouched, nothing pushed to main. OWED: none (the three cloud runs are the verdict, read by the manager).
Awaiting cloud verdicts; manager fast-forwards main only if all three read green.

## Cloud runs (proof)
Ref f183e9023d5f94c35c61d6af5e3dfc03571cc36d; kinds test, recidentity, mech (full sharded matrix). git ls-remote origin 'refs/heads/cloud/main/*/land1204*':
```
f183e9023d5f94c35c61d6af5e3dfc03571cc36d	refs/heads/cloud/main/mech/land1204-mech
f183e9023d5f94c35c61d6af5e3dfc03571cc36d	refs/heads/cloud/main/recidentity/land1204-recid
f183e9023d5f94c35c61d6af5e3dfc03571cc36d	refs/heads/cloud/main/test/land1204-test
```
