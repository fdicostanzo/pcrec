# u4merge: landing preparation for [FLIP-LOSSES] unit 4

## Summary

lane/u4merge holds the merge of lane/u4verdict (with lane/u4tri3 and all of unit 4) into main's
617c0c606, re-pinned and green on the local checks. abi 116 -> 117. Cloud test and recidentity are
dispatched on 455de1d65; no verdict read. Nothing was merged to main and main was not pushed. No source
change beyond the merge, the pins and the text below.

## Merge

- faca4d8bb = `git merge --no-ff lane/u4verdict`. The one conflict was the expected one,
  docs/dev/history/claude_md/docs__dev__lanes.md (append-only, both sides' lines kept).
- Premise test: `git merge-base --is-ancestor lane/u4tri3 lane/u4verdict` rc 0.
- `git diff 617861ab6 faca4d8bb -- src cli lib memfn/src Makefile` is empty: the merged product is the
  tree unit4fix self-pinned.

## Re-pins

- tests/codegen/run_recursion_identity.sh: FILEPIN and ABASEPIN 617861ab6 -> faca4d8bb.
- tests/memfn/simd_floor_check.py: "r251 B" added beside the P4 cite.
- Abi readers: grep of the live tree for 116 (as a word; history, lane and review files aside) found no
  reader still to move, and nothing main gained since unit 4 branched. The list in unit4_report.md "Abi
  readers" agrees. The remaining hits are history (comments, plan status lines, design measurements) or
  unrelated numbers; S693's AFTER value is 116 on purpose.
- docs/dev/plan.md [FLIP-LOSSES]: status says "landing", the `(?<=é)x` utf8 loss PERMANENT (D212 add. 6),
  cure = the user's --analysis. No other live text calls the loss temporary or says [LOOK-LOCATE] removes
  it; K189 says neither and is unchanged. D212 add. 5 keeps its wording (add. 6 corrects it).
- docs/dev/full_suite_ledger.md: landing line, class major, sha written MERGE-SHA. The counter header above
  the list is not recounted here (lane adm1221's recount is separate).
- docs/summary/checkers_lookaround.md and search_kit.md: drifted by this landing, updated and re-verified.
  pred_mapping.md still drifts on docs/dev/pred/from_main.md, which this branch does not touch.

## Checks

On 455de1d65, local, all `DONE rc=0`: `make strict`; `make test-codegen` (run_group 23/23);
`make -s test-plan-lint`; `make -s test-doc-lint`; `make -s test-spec-history`;
`make test-registry test-rxtsource` (rxtsource: 365 files / 8128 blocks / 120580 expectation lines).
Logs: /var/tmp/pcrec-pcrec/scratch/u4merge/. The full `make test` was not run locally (cloud).

## Cloud runs

Both `scripts/cloudrun --owner main --name u4merge --ref 455de1d65...`, kinds test and recidentity,
`cloudrun: DONE rc=0`. `git ls-remote origin 'refs/heads/cloud/main/*/u4merge*'`:

```
455de1d65116513650033ce32de1e0c9e9a01cc3	refs/heads/cloud/main/recidentity/u4merge
455de1d65116513650033ce32de1e0c9e9a01cc3	refs/heads/cloud/main/test/u4merge
```

The commit after 455de1d65 adds only docs/dev/lanes/ and docs/dev/history/ files (this report).

## STATE AT HANDOFF

- Branch lane/u4merge, committed. Rulings file u4merge_rulings.md: empty; none applied.
- Manager owes: read the two cloud verdicts; read the reach-dense timing (main-unit4-retime,
  2026-12-22); merge to main; write the landing sha over MERGE-SHA; `scripts/cloudrun --suite` on it.
  Keep faca4d8bb reachable from main (a merge or fast-forward, not a squash): the two pins name it.

OWED: none
