# landu4b: landing of captures step 2 (U4b, lane/capu4b c93b8c815)

## Summary
`lane/capu4b` is merged into `lane/landu4b` (merge 21d1fe2ac). One conflict, `tests/ci/cloud_mech_shards.tsv`:
took one side, regenerated with `make cloud-reweight KIND=mech`. Added the ledger line (minor), plan row
[ENG-TDFA] `next:` (U4c next; U4d waits for one small critic round), and `docs/summary/captures_tdfa.md`.

## Decisions
- Ledger level minor: a new listing option only; no emitted string, no abi event.
- Drift left in three summaries (checkers_lookaround, pred_mapping, search_kit): their anchors
  ([CLASS-RUN-SKIP], D208, D221, from_main.md) are not changed by this landing.

## Checks run
On the merge: `make CC=gcc` rc 0; `make strict` rc 0; `run_facts_checks.sh` 25 passed, 0 failed; S5431 through
the matrix DETECTED (unexpected 0, anomalies 0); cloud population rc 0; spec-history, plan, doc and
CLAUDE.md-size lints, `doc_census.py --check` rc 0; `summary_lint.py` 220 passed, 0 failed.

## State at handoff
OWED: `make test` on the branch tip (queue job `landu4b-test`), queued as the last act.
Seen, not mine: landu4a's queued make test ended RED (rc=2) on `test-memfn-simdfloor`; perfrun marked it
LOAD-SUSPECT and contaminated. Last ruling applied: none (rulings file holds the deliver block only).
