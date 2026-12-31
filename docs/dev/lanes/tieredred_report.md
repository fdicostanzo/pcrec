# tieredred: `make test-tiered-entry` red on main

STATE: done

Both causes are a STALE CHECK. No compiler defect; nothing under src/, cli/, lib/, memfn/ changed.
Premise reproduced on the lane base (acf6062ff): 14 passed, 3 failed.

## Causes (each run at the culprit commit and its parent, `scripts/borrowtree`, that tree's own check)
| failure | red from | cause |
|---|---|---|
| §2 partial tier code (565 artifacts), and §2 "no tiered artifact" (its consequence) | 38a439e25 [FINDALL-NEXT] I1; parent 17/0 | the classifier demanded exactly 3 `_deep` statics; the iterator step `rx__step_own` is a 4th tiered entry |
| §3(b) n=12,13 escalate, predicted not | ebcc10aa1, K134 trail compaction (f18317611 F5); parent 29efe73cd passes §3 | the fast tier never compacts its trail; the predictor, `_in` at the fast capacities, does |

§3(b) is documented behaviour: limits.md §4 ¶3 says the first attempt never compacts, its `PCREC_ERR_FRAMES`
escalates. match_api.md §10.9 ¶1 and ¶3 hold (answers and spans equal at every depth).

## Mend (tests/codegen/run_tiered_entry.sh)
- §2 expects 3 entries, plus `rx__step_own` where defined; each needs its `_deep`, buffer, escalation call and, on a
  compacting artifact only, the no-compaction line. Floor A 250 -> 500 (565 measured).
- §3/§6 take the boundary and the `pred` column from a twin whose `_in` binding does not compact; answers, spans,
  escalations and the default boundary stay the real artifact's. The fast boundary is 8, not 13.
- §2's corpus sweep runs PROCS ways (default 4), with a count check that every pattern was classified.

## Planted mistakes, each shown red (mech, committed HEAD a3b97ce18; clean arm green)
- S5970: fast tier compacts -> `tieredentry:2fail/15pass`, DETECTED, reach ok.
- S5971: iterator step single-tier -> `tieredentry:2fail/15pass`, DETECTED, reach ok. The old 3-entry classifier
  would have accepted this shape.

## Home
Time: 156 s at PROCS=1, 32 s at PROCS=5 (same counts, 17/0). Under 2 minutes, so wired into `make test`
(`TEST_SECTIONS`, trailer line), with rows in cloud_test_shards.tsv and cloud_mech_shards.tsv. Both tables' new rows
are hand-added ESTIMATEs on the lightest shard (a `cloud-reweight` rewrites about 1,860 lines of the mech table).

## Validation
`make test-ci-shards test-tiered-entry` green (17/0); cloud_population.sh, cloud_check.sh (17/0),
check_sab_reach_arms.py --selftest, m6read_check_sab_anchors.py green. A whole `make test` was NOT run here.
Sanitizers: the script stays `DEFER-PLAIN` in tests/lib/san_excluded.txt.

## Patterns for the suite
None new: the two witnesses (`^(a(?1)?b)$`, `((a)|(aa))+b`) answer correctly and are in the check.
