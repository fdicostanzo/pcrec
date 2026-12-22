# quadwalk: two compile steps whose cost grew with the square of the pattern

Lane quadwalk (opus), 2026-12-22, branch lane/quadwalk cut from lane/landrm 7308e92ac. Plan rows [COVER-WALK-QUAD] and [KSET-QUAD].

## Summary

Both steps are fixed. The cover walk and the byte-width walk now expand each state once on the rows' witnesses, and the whole compile executes 4.0 to 5.6 times fewer instructions at the rows' sizes. No emitted byte, refusal text or facts line moved. The answers come from the same definitions; only the order and number of visits changed.

## The census

Taken on 7308e92ac before any edit, with `census.py` (`perf stat` and `perf record` on `instructions:u`; dev box 7700X). Every line at n, 2n and 4n is in `quadwalk_evidence/census_before.txt` and `census_after.txt`. The plan rows' seconds are from a slower tree; the table is today's.

| witness | size | step's share before | whole compile before (Minstr, user s) | after | factor |
|---|---|---|---|---|---|
| `.*a` repeated | 2048 | `cc_width` 76% | 25,567, 1.03 s | 5,735, 0.29 s | 4.5 |
| `a*b` repeated | 2048 | `cc_width` 71% | 10,135, 0.52 s | 2,513, 0.14 s | 4.0 |
| `[0-9]*[a-z]` repeated | 4000 | `cc_width` 78% | 43,057, 1.94 s | 7,671, 0.40 s | 5.6 |
| `(?:get\|post\|put\|delete\|patch){1,k}` | 2000 | `wdrain`+`wclose`+`pcrec_width_walk` 76% | 19,234, 1.41 s | 4,510, 0.24 s | 4.3 |
| `(?:[^"]\|\\"){1,n}` | 4000 | the same three 78% | 2,636, 0.15 s | 600, 0.03 s | 4.4 |

Next-slowest step once each is gone: `make_state_plain` (subset construction, 46-64%) on the cover witnesses; `refine_by` (13-25%) on the width ones. With `--engine=dfa` the word alternation is refused at k = 1000 and 2000 for emitted size (over 1,000,000 bytes), before and after alike.

## COVER-WALK-QUAD

- **Before**: `kn_walk` (src/gen/known.c) expanded every row it held at every depth, 256 byte steps each. With a loop at the entry the rows only accumulate, so n depths cost n(n+1)/2 rows: 524,800 for `.*a` x 1024.
- **After** (src/gen/known.c:211 `kn_walk`): once every row of a depth is also a row of the next one (`kn_rows_kept`, line 254), every later depth keeps them, because the step is monotone. From there only new rows are expanded, and a new row is compared with the old rows' agreed set. A byte class is stepped once instead of once per byte.
- **Bound**: at most `nv` expansions of `ncls` steps after the rows are kept, plus one depth's rows per depth before that.
- **Steps per doubling**: 513, 1,025, 2,049 rows at n = 512, 1024, 2048 (x2.00).
- **What stays quadratic in rows**: a loop of period 2 or more, `(?:..)*a` repeated, never keeps its rows (20,100, 80,200, 320,400, 1,280,800 rows at 200 to 1600 copies). The class step makes it cheap: at 1600 copies the whole compile went from 20,891 to 9,029 Minstr, and `cc_width` is no longer among the profile's top five symbols, where `make_state_plain` has 57%. No further change proposed.

## KSET-QUAD

- **Before**: `pcrec_width_walk` (src/facts/kset.c) stepped the whole frontier at every depth, the sum of the frontiers. K159's repeated-frontier stop cut that for loops only; a counted alternation has no repeat.
- **After**: `bmin` is the shortest path to accept, from a visit that keeps its marks across depths (`wvisit`, src/facts/kset.c:223); `bmax` is the longest path, read off the strongly connected components, successors first (`width_max`, :482), and unbounded exactly where a reachable cycle consumes. The repeated-frontier stop is deleted: nothing repeats.
- **Bound**: linear in the NFA's states and edges.
- **Steps per doubling**: words 24,002, 48,002, 96,002 at k = 500, 1000, 2000 (x2.00); `(?:[^"]|\\"){1,n}` 10,002, 20,002, 40,002 at n = 1000, 2000, 4000 (x2.00).
- **Shared primitive**: the components come from the iterative Tarjan that was private to src/opt/callgraph.c. It moved unchanged to src/ir/scc.c as `pcrec_scc`; both files call it.
- The k-set walk and the one-character fact keep their own stepping (`wclose`, `wadvance`); both are bounded in depth and neither showed in the profile.

## Movers

None. No pattern newly compiles and none is newly refused.

- Generated patterns near the rows' sizes: 2,015 patterns (1,898 distinct; generator `quadwalk_evidence/gen.py`, seed 4821) in six modes (default, `--engine=vm`, `-e utf8`, `--engine=dfa`, `--emit-facts`, `--emit-facts -e utf8`): 12,090 pairs, exit code, stdout and stderr compared, 0 movers, 0 timeouts (`gen_result.txt`).
- Corpus: `scripts/emit_sweep.py` against the 7308e92ac compiler, all default streams: 8,140 corpus patterns and 491 composition files, 0 movers and 0 asymmetric in every stream (`c-default` and `c-vm` 7,470 compiled and 670 refused each, refusal text compared by the `stderr` stream; `emit-ir`, `facts`, `emit-ir-auto` and its three arms, `composition`, `dumps`), rc=0, 210 s. The `-e utf8` (default and VM) and `--engine=dfa` corpus sweeps are OWED (queue keys below).

## Checks run

Complete and green: `make strict`; test-doc-lint, test-plan-lint, test-claudemd-size, test-spec-history, test-cloud-population, test-ci-shards; `m6read_check_sab_anchors.py` (1,849 rows, all anchors resolve); `check_sab_reach_arms.py --selftest`; `scratch_builder_check.py`; `start_readers_check.py`; `run_resource_tests.sh` run directly (53 passed, 0 failed, 0 inconclusive); `run_cover.sh` run directly (258 passed, 0 failed); the default corpus sweep above. These two direct runs and the generated-pattern run came before the last source commit, which reflowed one comment.

Not run yet: test-codegen, test-core, test-registry, test-rxtsource, test-startset, test-resource through make, and the seven new or changed sabotage rows. No plant has been run, so S4821-S4824, S3505, S3541 and S1136 are not yet shown DETECTED.

New or changed checks:

- tests/resource Section 1f: five witnesses count states expanded (`PCREC_WALK_TRACE=1` prints one `WALKWORK` line per finished walk on stderr; unset, nothing changes), no clock. It fails if the walk stops running on them.
- tests/kitproof/cases.tsv: three facts rows on kept rows, values reasoned by hand and equal on the base compiler; floor 21 to 24.
- Sabotage rows: S4821 (rows never kept), S4822 (consuming cycle ignored), S4823 (rows taken as kept unproved), S4824 (a new row not compared with the old ones). S3505 and S3541 re-aimed, because the stop they planted on is deleted; S1136 re-anchored. S4825 and S4826 unused.

## STATE AT HANDOFF

**Superseded (2026-12-22, lane quadwalkfix):** the owed queue runs below were cancelled. Lane quadwalkfix ran them on its merged tree; their results are in quadwalkfix_report.md.

- STATE: stopped. The code, tests and docs are complete; nine queued runs are not finished, because two other lanes hold the box.
- OWED, box queue, owner quadwalk, each waiting for the one before it: `quadwalk-b202612220510333230017.sweep-utf8`, `quadwalk-b202612220510333230017.sweep-dfa`, `quadwalk-b202612220510333230017.codegen`, `quadwalk-b202612220510333230017.core`, `quadwalk-b202612220510333230017.registry`, `quadwalk-b202612220510333230017.rxtsource`, `quadwalk-b202612220510333230017.startset`, `quadwalk-b202612220510333230017.resource`, `quadwalk-b202612220510333230017.mech`. Read them with `scripts/boxqueue status`; a red stops the chain (`scripts/boxqueue retry KEY`). Do not edit `src/` in this worktree while they are pending. When all are green: put the figures under Movers and Checks run, set STATE to done and owed to none, rerun `scripts/lanecheck`.
- Rulings file: empty at launch and at every re-read; last entry applied: none.
- ARCHITECTURE NOTE: the brief's "changes inside two functions" is nearly true. No new decision site, but one function moved to a new file (src/ir/scc.c) so that it is shared instead of written twice.
- Open, not built: `kn_liveness` (src/gen/known.c, inlined into `cc_anchored`) rescans every state for each state it pops, so it is quadratic too: 22% of the remaining compile on `(?:[^"]|\\"){1,4000}` and 6% on `[0-9]*[a-z]` x 4000. The compile it sits in is now 0.03 s and 0.40 s. A reverse edge list would fix it; leaning: file it, by cost.
- Plan rows are STATE:started in Active; they close at landing.
