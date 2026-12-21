# adm1221 -- four carried admin fixes (drift key, pre-commit, ledger recount, K191)

## Summary

All four items done, one commit each, on lane/adm1221 (from main 2c26df114). No edit under src/, cli/, lib/ or memfn/.

- f3695b839 drift key. 694982e66 pre-commit. 9af24b38a ledger. 937e3fd84 K191.
- Premise correction on item 1: most of the keying ALREADY EXISTED (a `D<n> add. <k>` cite compared only that addendum; `PATH §N` only that section). The false drifts at the session 162 close were plain `D186` cites, which the brief keeps whole-item. To stop those, the summary has to cite the addendum (now said in docs/summary/NOTES.md).
- Unrequested push, to tell the manager: I ran `git push origin HEAD`, so `lane/adm1221` (937e3fd84) is on origin. Nothing on main moved. Delete the remote branch if it is not wanted.

## Drift key

Real gaps found and fixed in scripts/summary_lint.py:

- 70 of the 240 addenda in the owner table could not be located by the lint's own regex; it fell back to the whole entry and said nothing.
- 3 addenda were cut short at a sub-heading (D96.a3 8 of 26 lines, D104.a1 3 of 21, D168.a4 11 of 37), so a change below the cut was a LOST drift.
- Fix: one definition of an addendum. The lint now runs scripts/doc_census.py's `derive` on the decisions file and rulings of each side.
- A cited addendum, section, plan row or REFERENCES key that cannot be located on a side is reported: `key (not located at <sha>)` or `now`.
- Selftest: moved cited part fires and moved uncited part is silent (existing cases); new: a change below an addendum's sub-heading fires; an addendum and a section absent at the verified commit are reported.

## Pre-commit

- New `summary_lint.py --staged` judges the index (`git write-tree`), never the working files. In that mode a verified sha may also be an ancestor of MERGE_HEAD (a resolved merge).
- scripts/hooks/pre-commit block (7): runs when anything under docs/summary/ is staged, deletions included. RED blocks, drift only warns. Hook not installed.
- Self-test is in `summary_lint.py --selftest` (test-doc-lint): index-not-working-file both ways, and the real hook in a fixture repo (blocks a broken staged summary, silent when none is staged, catches a deletion).

## Ledger recount

- Missing lines added to docs/dev/full_suite_ledger.md: d8f9ea6b9 (units 2a, 2b), 42f38f2f2 (2c), dfe1e19e5 (2d) as major (refactors of shared mechanisms, byte-identical); 7e62eefe3, 81ef08c3e, a244b66ae, 1e10883ba, 052ba7550 as minor (check tooling only, outside the brief's src/cli/lib/memfn scope but counted by the ledger's own class rule).
- D177 HAS FIRED. Since the 2026-12-13 RUN line: 4 majors, 13 minors. Rows 3, 4 and 5 all fire: a full suite is due.
- The classification of 2a-2d is mine (your brief calls them small refactors); the manager may reclass. 0ee804f35 alone is still a major.
- A cloud run of about 2026-12-14 on the flip (FRESH.md: green except 8 stale mech rows and S3061) has no RUN line. Not counted as a reset; counted from it, rows 3 and 4 still fire.

## K191

- Class: a regenerator that rewrites a hand-annotated pin and drops what a human wrote. No shared writer (three separate ones), so d3 is fixed and the siblings reported.
- Fix: tests/memfn/d3_floor.py `provenance_after`: unmoved row byte for byte; moved row gets the new stamp plus the old note marked `[RE-READ: written at <old counts>]`. regen_pins.py names each marked row.
- Siblings with the defect: 1 certain, tests/ci/shard_rebalance.py (a measured row's `weight_source` is replaced, hand `ESTIMATE ...` notes in cloud_test_shards.tsv included); 1 narrow, `apply_rxtsource` (words typed into a `# pinregen` lead-in are replaced; earlier text is kept). `apply_manifests` only appends. Grep in the K191 entry.

## Checks

- summary_lint --selftest 42 cases 0 failed; real tier 205 checks 0 RED, 0 drift.
- tests/spec_history/run_hook_selftest.sh 11/0; scripts/tests/gestalt.test 105/0.
- scripts/tests/regen_pins.py.test (new, planted note) 0 failed.
- K191 end to end: `regen_pins.py --only d3` under boxlock with a planted stale count and the real notes: rc 0, note kept and marked, row named; planted data then restored.
- `make test-doc-lint test-plan-lint test-spec-history test-claudemd-size` rc 0, no `***` line. m6read_check_sab_anchors.py clean.
- Not run: `make testscripts` as a whole, `make test-memfn-d3floor` as a gate.
- Cloud: test kind dispatched at 937e3fd84, branch `cloud/main/test/adm1221` (ls-remote shows that sha). Not waited for.

## STATE AT HANDOFF

OWED: none

Complete. Rulings file empty at each read; no entry applied. Cloud verdict pending (arrives to main as CLOUD-DONE). Scratch under /var/tmp/pcrec-pcrec/scratch/adm1221/.
