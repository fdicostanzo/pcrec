# adm1221fix -- the r267 findings on lane/adm1221

## Summary

Every disposition of docs/dev/reviews/2026-12-21-r267-adm1221.md is carried out. No product code (src/, cli/, lib/, memfn/) changed. CHECKS-1 and CHECKS-7 reproduced in the scratch area before the fix; CHECKS-4 and CHECKS-5 are confirmed by re-planting. One thing the review did not know: `make testscripts` is red on main too, so the Checks line naming it is only partly met (see Checks).

## Fixes by finding

- CHECKS-1 FIXED: `--no-renames` in scripts/hooks/pre-commit block (7), with the case "a summary RENAMED out of docs/summary/". Repro before: commit rc=0, then summary_lint RED on INDEX.md.
- CHECKS-2 DOC: hook header says a clean merge and a source-side break are not seen, and that the hook needs `make hooks HOOKS=pre-commit` again after a change. Not reinstalled (the manager's act).
- CHECKS-3 PLAN: row [SUMLINT-ADDENDA], not-started, Backlog.
- CHECKS-4 FIXED: self-test 42 -> 50 cases (six mutations plus the rename). Each plant run against a copy of the scripts:

| plant | red cases of 50 | caught by |
|---|---|---|
| M1 MERGE_HEAD dropped from is_ancestor | 1 | --staged accepts a resolved merge's verified sha |
| M2 plan_row ignores the index | 1 | staged plan-row removal |
| M3 kind() reads the working tree | 1 | staged path deletion |
| M4 listdir() reads the working tree | 1 | staged review deletion |
| M5 changed_since() drops `diff --cached` (falls to `status`) | 1 | --staged ignores an unstaged source change |
| M5b changed_since() staged change set empty | 1 | --staged sees a staged-only source change |
| M6 addendum() ignores the rulings TSV | 1 | the rulings file bounds the cited addendum |
| C1 read() ignores the index (already caught) | 2 | both broken-index cases |
| C2 unlocatable treated as unmoved (already caught) | 2 | both not-located cases |
| H1 hook without `--no-renames` | 1 | the rename case |

- CHECKS-5 FIXED: the machine stamp is `repin <text> [/repin]`; only text after the token is a hand note, and the token is stripped from the free text. Rows written before this change carry no token and are read by the old pattern. All four real d3_floor.tsv rows were put through two planted moves: each hand note survives, marked once. The d3_floor.tsv header says where to write a note. The test covers free text on a first and a second move.
- CHECKS-6(a) FIXED: scripts/tests/regen_pins.py.test calls regen_pins.apply_d3 on a planted tree. With the two report lines deleted it fails; with the stamp fix reverted 8 cases fail. To import the module, scripts/regen_pins.py got an `if __name__ == "__main__":` guard.
- CHECKS-6(b), CHECKS-7 DOC: K191 says where the test runs and lists tests/ci/cloud_plan.py with `grep -nE 'r\[3\] = ' tests/ci/*.py`. Repro of the sibling: `cloud_plan.py --write` on a copy replaced hand ESTIMATE text on test-memfn-g2n and test-memfn-d27frame. Siblings not fixed.
- CHECKS-8 DOC: one ledger line. CHECKS-9: noted, nothing done.

## Checks

- `python3 -I scripts/summary_lint.py --selftest`: 50 cases, 0 failed.
- `make -s test-plan-lint`: rc=0. `make test-doc-lint`: rc=0 (2 drifting summaries are warnings, not from this lane).
- `make test-memfn-d3floor`: rc=0, `cells=4 failed_cells=0 failed_plants=0`.
- `make -C scripts tests/regen_pins.py.testreport tests/hooks.testreport`: both green.
- `make testscripts`: RED, pre-existing on main (`make -n -C scripts test` on the main tree gives the same error): `No rule to make target 'tests/docs_subdir.testreport'`. scripts/tests/docs_subdir.test has no script of that name (the script is check_docs_subdir.sh), and the pattern rule needs one. make stops there, so tests sorted after it (regen_pins.py.test among them) are not reached. A `-k` run hit my 580 s limit inside emit_sweep.py.test, so the other script tests were not all run. Likely fix, not made (outside the dispositions): rename the test to check_docs_subdir.sh.test and follow the one comment naming it in docs_subdir_allow.txt.

## Cloud runs

`make test` dispatched on 7044f838b0a37dcd6f3fb3955e1eac482a62f082, not waited for. Proof (`git ls-remote origin 'refs/heads/cloud/main/*/adm1221fix*'`):

    7044f838b0a37dcd6f3fb3955e1eac482a62f082	refs/heads/cloud/main/test/adm1221fix

The verdict arrives as CLOUD-DONE via queuewatch. Commits after that sha are this report only.

## STATE AT HANDOFF

Branch lane/adm1221, committed; only this report commit is past the cloud sha. Rulings applied through the last entry of adm1221fix_rulings.md (the dispositions table; nothing added since). Open: the cloud verdict; the pre-existing `make testscripts` breakage; reinstalling the pre-commit hook after merge. The lane branch was not pushed by this lane (the first author's earlier push of lane/adm1221 stands).
