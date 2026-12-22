# landstack: two landings prepared as a stack (the K192 fix, then the early size refusals)

## Summary

Branch lane/landstack, cut from main 2f2724980. Two `--no-ff` merges, each followed by one bookkeeping commit; each
pair was checked by itself, so main can take them one at a time. No product code was written here. Main was not
touched or pushed.

| step | merge | tip to take | what |
|---|---|---|---|
| 1 | 01ced3599 (lane/k192fix2 56e4670f8) | 07aed391a | K192, the kept gates |
| 2 | fc26015de (lane/earlyrefuse2 e6ad54b8e) | 1a20f21d7, or the branch tip (this report on top) | K151, K154, K194, early size refusals |

Take them by merge or fast-forward, never a squash: the identity pins name 01ced3599, which must be in main's history.

## Merge 1

- Premise test: the product tree (src, lib, cli, memfn/src) equals lane/k192fix2's own, byte for byte (that lane
  already held unit 4), so its diff against main is the lane's.
- FILEPIN and ABASEPIN: 13a73e135 to 01ced3599. main's five units and unit 4's pin history are kept.
- known_issues.md: K192 names its merge in place of "pending merge"; K195 no longer cites a lane branch for
  gate_growth.py. Ledger line (minor: a fix, abi 117 unchanged); index lines for the two K192 reports.

## Merge 2

- Premise test: the changed product lines are the same 1,908 as in the lane's own diff.
- No emitted byte moves. `scripts/emit_sweep.py`, step 1's compiler against step 2's, byte mode, 8,140 patterns:
  0 movers in the default, `--engine=vm`, IR, facts, composition and dump streams, and no pattern changed between accepted
  and refused. The run exits 1 on 5 patterns of tests/known_fail/vlb2_chain_emit_size.rxt, whose refusal now says "at
  least N bytes": the 5 the lane had reported. So (A)/(B) stay at 01ced3599.
- K151, K154 and K194 are FIXED and name the merge. [EARLY-REFUSE-CHECKS] gains item (4), the four retry rows never
  reached after an early stop (decline-product, drop-compound, drop-end-mark, drop-landmark-walk). plan_completed.md
  merged without a conflict. Ledger line (minor).

## Conflicts and how each was resolved

| file | merge | resolution |
|---|---|---|
| docs/dev/full_suite_ledger.md | 1 | main's text (the lane held unit 4's line with its old placeholder) |
| docs/dev/known_issues.md | 1 | main's K196 to K199 kept; the lane had nothing there |
| tests/ci/cloud_mech_shards.tsv | 1, 2 | regenerated, `tests/ci/cloud_reweight.sh mech` |
| tests/rxtsource/run_rxtsource_tests.sh | 1, 2 | regenerated, `scripts/regen_pins.py`: 366 files, 8138 then 8140 blocks, 121333 then 121354 lines |
| tests/startset/manifests/manifest_s2_vm_forced.tsv | 1, 2 | regenerated from main's copy: +9 rows, 1 re-keyed; then 4 re-keyed |
| tests/memfn/d3_census.tsv, d3_floor.tsv | 1, 2 | regenerated: census 90 / 272 / 135 / 348 unchanged; hand notes re-read, each landing's movement added |

regen_pins reported lost=0, problems=0 both times. docs/summary/checkers_lookaround.md did not conflict.

One trap in merge 1: git had already merged 11 unit 4 rows of the start-set manifest cleanly beside the conflict, so
keeping main's side of the conflict left them twice, and regen_pins does not report duplicate rows. I restarted from
main's whole file; both final manifests have no duplicate.

## Checks run

Local, PROCS=4, `nice`, pinned to 4 CPUs, on 07aed391a and again on 1a20f21d7 (logs
`/var/tmp/pcrec-pcrec/scratch/landstack/chk1`, `chk2`), all rc 0: `make strict`; test-codegen, test-registry,
test-rxtsource, test-startset, test-memfn-d3floor, test-doc-lint, test-plan-lint, test-spec-history,
test-claudemd-size, test-cloud-population. On each merge before its commit: sabotage anchors, reach-arm lint, start
readers, clean. `summary_lint.py --drift`: one line both times, pred_mapping.md on docs/dev/pred/from_main.md, on main
before this landing and not caused by it.

Not run locally: the full `make test`, the identity gate, the sabotage matrix.

## Cloud runs

No verdict read. Each sha below is from `git ls-remote`.

```
1a20f21d7bf7be6b4884723c3b5ffd51cc0f3bf4	refs/heads/cloud/main/recidentity/landearly
07aed391a588cc7731766e345bf3609babe39a16	refs/heads/cloud/main/recidentity/landk192
1a20f21d7bf7be6b4884723c3b5ffd51cc0f3bf4	refs/heads/cloud/main/test/landearly
07aed391a588cc7731766e345bf3609babe39a16	refs/heads/cloud/main/test/landk192
```

## STATE AT HANDOFF

- landstack_rulings.md is empty: no ruling to apply.
- main has moved by one docs commit since the cut (98791ce75); a trial merge of it with this branch has no conflict.
- Manager owes: read the four verdicts, then take step 1 and step 2.

OWED: none in the box queue; the four cloud verdicts above.
