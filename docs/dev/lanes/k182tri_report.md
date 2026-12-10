# k182tri report

## Summary
The RED `make test` of lane/k182fix (job 200-main-k182fix-test, rc=2, 4073 s) had ONE red stage, a stale population table.
Fixed by the table's own regeneration tool; re-run queued.

## Red stages
`make[1]: *** [Makefile:595: test-cloud-population] Error 1` (the only `*** [... test-...]` line in job.log.make).
Check output: kind mech, DROPPED (in no shard): S4443, S4444.

## Cause
STALE PIN, not a regression. K182's two new sabotage rows S4443/S4444 were added without regenerating
tests/ci/cloud_mech_shards.tsv. No answer, identity-gate (B) pin or corpus count was involved. No allowlist row added.

## Fix
c4d5f09da: `make cloud-reweight KIND=mech` (the table's own tool; whole-table rewrite, hence the large diff). 
Population now 90 shards / 1695 ids exactly once.

## Validation
- `make test-cloud-population`: all four kinds PASS. `make strict`: clean.
- All other test sections ran green in the failed job (population: sections ran=89 declared=89).
- OWED: queued 200-main-k182tri-test (make test on lane/k182fix) and 300-main-k182tri-mech (S4443 S4444, --ready after the test key).
  Logs: worktrees/.boxqueue/{running,done,failed}/*k182tri*/job.log.make. Stuck 300-main-k182fix-mech cancelled.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/k182fix tip = report commit after c4d5f09da.
