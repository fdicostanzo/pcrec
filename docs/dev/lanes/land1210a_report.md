# land1210a report: landing branch for U3 step 3d-C (lane/u3bc)

## Summary
lane/land1210a = main 1b1c5594f + merge of lane/u3bc (tip 01c77649a) + CHECK-5 reweight (in the merge commit) +
LANDING-3 re-pin + ledger line. Tip 0598dbfee. Local: `nice make -j4`, `make strict`, `make -s test-plan-lint` clean.
`make test-codegen` was started in the background (log below) and is OWED. Cloud test/recidentity/mech dispatched.

## Merge
Merge commit d08620c56 (`git merge --no-ff lane/u3bc`, run alone). Conflicts, all resolved:
- docs/dev/known_issues.md: add-add, both sides' entries kept.
- docs/dev/history/claude_md/docs__dev__lanes.md: both bullets (k182fix_report, u3bc_report) kept.
- tests/codegen/run_recursion_identity.sh FILEPIN: see LANDING-3 below.
- tests/ci/cloud_mech_shards.tsv: ~170 hunks (generated table); took main's side then regenerated (CHECK-5).
docs/dev/plan.md auto-merged; plan-lint 488 rows, 0 violations.

## Landing steps
- CHECK-5: `make cloud-reweight KIND=mech` on the merged tree (predicted wall 2586s, floor = S221); `make cloud-check`
  17 passed 0 failed; table committed in the merge commit; `tests/ci/cloud_mech_check.sh` no longer lists S4453 dropped.
- LANDING-3 (commit ade973c4e): FILEPIN re-pinned to the landing merge d08620c56. Both comment chains kept verbatim:
  the lane's chain (u3bc self-pin, d5bf65ea0 ...) and main's (K182 e948c3bb1 ... 4a3d0c632). ABASEPIN untouched.
- abi readers: grep of src/gen/emit_dfa.c (PCREC_ARTIFACT_ABI 115), docs/spec/match_api.md (115 x4), S693 (BEFORE 115, AFTER 114
  by design); remaining 114 mentions are history comments. No 114 pin kept by the merge.
- Ledger: docs/dev/full_suite_ledger.md line added, class major (abi event, D177 row 3). Journal not touched.
- LANDING-2 (static-arm cost record doc) is NOT part of this brief and was not done.

## Cloud runs
Dispatched on 0598dbfeeda08a54345ed66b3cbe1ee73d3cc7c0, verdicts OWED (arrive as CLOUD-DONE to owner land1210a):
```
0598dbfe...  refs/heads/cloud/land1210a/mech/land1210a-mech
0598dbfe...  refs/heads/cloud/land1210a/recidentity/land1210a-recidentity
0598dbfe...  refs/heads/cloud/land1210a/test/land1210a-test
```

## STATE AT HANDOFF
OWED: (1) `make test-codegen` result, log /var/tmp/pcrec-pcrec/scratch/land1210a/codegen.log (completion line `rc=N` at the
end; verdict = make `*** [...test-` lines, none expected). (2) the three cloud verdicts above. Branch ready for the manager to
fast-forward/merge into main once those read green. If the main tip moved, the FILEPIN pin to d08620c56 stays valid only
if this branch is merged as-is (ff), not re-merged.
