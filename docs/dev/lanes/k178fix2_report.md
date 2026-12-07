# k178fix2 — r184 fixes on K178 and a land-ready merged tip (2026-12-06, sonnet)

STATE: runs OWED (queued, see Runs); everything else delivered and committed.

## Summary

Applied the "Manager rulings" of review r184 (docs/dev/reviews/2026-12-06-r184-k178fix.md) to lane/k178tri,
merged main 7f240fcf3 (K177, K179/K180 issue entries and later) into lane/k178fix2, re-checked the abi 113 -> 114
readers on the merged tip, regenerated the rxtsource and startset pins there, and queued the d3 pin regen, the
full `make test`, the mech rows and the corpus sweep. Premise test held: before edits the ANSWER-1 comment
(src/ir/dfa.c, `dist_accept_reachable`'s walk comment) still said "every column seed is a start".

## Fixes

- ANSWER-1: src/ir/dfa.c walk comment now says the starts are `s0`, `s1g[]` and the LIVE start-index column
  cells only (`seed_cells_live`), for `dist_accepts`, the never-match fact and `pcrec_dfa_edge_views` alike.
- CHECKS-1: src/core/internal.h declaration comment of `pcrec_dfa_accepts_nowhere`: "no run-reachable view
  accepts" (was "no state accepts").
- CHECKS-3: tests/assertions/never_reach.gen.py (+ regenerated never_reach.rxt, libpcre2 10.46 via p2gen) gains two
  `\z`-only-accept control blocks, `a\z` (5 subjects) and `\z` (3 subjects). Shown red under plant S4402's own edit
  (the `hit |= rd(d, dr_endview(d, s), 0);` line removed, built by hand in this worktree, restored after):
  `bash tests/harness/run.sh tests/assertions/never_reach.rxt` -> 9 failed (log
  /var/tmp/pcrec-pcrec/scratch/k178fix2/plant_run.log), of which 6 are the new blocks:
  `a\z` "a" / "ba" (startpos 0 and 1) expected a match, got nomatch; `\z` on "", "a", "a\n" likewise (the other 3
  are the existing `a$\n` control). Unplanted: 105 passed, 0 failed. Before this the file's only red under S4402 was
  `a$\n`.
- V1 (row 0 stays whole): no witness exists. I re-ran the plant (`memset(live, 1, na)` dropped) over 35 more
  shapes (20 lookbehind / `\b` / `^` / `$` tails and 15 `\b`/`^`/`$`/lookahead shapes with no lookbehind, default and
  `--harness=product --engine=dfa`): 0 byte differences in 70 compiles, on top of r184's 462 + 1,080. The
  kept-clause rationale is now a comment on `seed_cells_live` (why it stays: safe floor for `before == 0` and for a
  reseed reading row 0; under-approximation is the dangerous direction). The plant is a NOTED equivalent mutant.
  CHECKS-2 NOTED per the rulings (no witness, D77).

## Merge

`git merge main` alone: conflicts in docs/dev/history/claude_md/docs__dev__lanes.md (kept both report lines),
docs/dev/known_issues.md (kept K178's FIX paragraph, main's K180, K179 and K177 FIXED; dropped only the stale
`K177 — OPEN` header the branch carried), tests/core/CLAUDE.md (main's text plus the K178 sentence),
tests/memfn/d3_census.tsv, d3_floor.tsv, tests/rxtsource/run_rxtsource_tests.sh,
tests/startset/manifests/manifest_s2_vm_forced.tsv (took main's, then regenerated: pins are derived). No src/
conflict. `make strict` clean; merge commit 3956e78dd.

abi (D94): main is 113 (K177, K179 took no abi event); the lane's 113 -> 114 stands. Grep of the merged tip for
readers of the number: `PCREC_ARTIFACT_ABI 114` (src/gen/emit_dfa.c:55); docs/spec/match_api.md (the `PCREC_RX_ABI_H` guard and the `abi` row of the rx_info table);
tests/codegen/run_codegen_tests.sh `ABI_EXPECT=114`; S693's SAB_BEFORE 114 / AFTER 113. No reader left at 113.
FILEPIN (tests/codegen/run_recursion_identity.sh, the (B) self-pin) was 5acf18fff, the pre-merge last src commit;
re-derived to 3956e78dd (the merge, last src-touching commit; later commits touch tests/docs only). ABASEPIN (the
(A) base, 354daf172, a ruled main commit) is unchanged: K178 only moves call-free artifacts to the empty engine
and the manager rules it at the landing after the recid verdict.

Pins (`scripts/regen_pins.py` on the merged tip): rxtsource CENSUS 352/7945/119802 -> 354/7963/119947, RUNSH
327/7940/119785 -> 329/7958/119930, C3_PASS 41403 -> 41443 (committed); startset manifest_s2_vm_forced +15 rows
(never_reach and product_never blocks), s2_vm_auto and s3_dfa unchanged, 0 lost (committed). One transient: the
first regen run reported 2 size_decline_dfa rows LOST in manifest_s2_vm_auto (refused, not written); a startset-only
re-run on the same tree read 892 -> 892, 0 lost (the first census ran under queue load; the rows are real).
d3: byte/c-default records 553 -> 551 and utf8/c-default 703 -> 700 are the designed K178 never-match movement
(`\zabc`, `a$\nb`, `-+?\Zb` now empty-engine), the same accepted loss as k178tri; census members 0 lost.
Queued as job 489-k178fix2-pins with `--accept-loss` (see Runs); it was not run here because the box was held by
queue jobs for ~40 min and a lane may not idle-wait.

## Runs

OWED, queued via the box queue (job files in /var/tmp/pcrec-pcrec/scratch/k178fix2/jobs/, each `bash -n` and
`--dry-run` clean; 490-492 are chained `after k178fix2-pins`):

| key | what | completion |
|---|---|---|
| 489-k178fix2-pins | `regen_pins.py --only d3 --accept-loss` on the tip; leaves tests/memfn/d3_census.tsv and d3_floor.tsv MODIFIED and UNCOMMITTED in the worktree (a fresh agent commits them, naming the accepted loss: d3 records fall byte/c-default 553->551, utf8/c-default 703->700, K178 designed) | `SUMMARY:` line in the job log |
| 490-k178fix2-test | `make test` (perfrun label k178fix2) | scripts/verdict |
| 491-k178fix2-mech | S4400 S4401 S4402 S3990 S4194 S693 S4300 (7 rows; no new plant, so no S4403+) | `== mech run COMPLETE: 7 rows` |
| 492-k178fix2-sweep | emit_sweep.py vs main 7f240fcf3, candidate = this tree's build made INSIDE the job at the tip; movers to /var/tmp/pcrec-pcrec/scratch/k178fix2/movers.tsv. Expected movers: abi stamp on every artifact, newly proven never-matching patterns (empty engine); list and classify any other | movers.tsv |

Verified by hand here: `make strict` clean (merge); never_reach.rxt 105/105 with the new blocks; plant run above.

## STATE AT HANDOFF

- Branch lane/k178fix2, committed; last R-n applied: R-1.
- Owed: the four queued jobs above, then (fresh agent) commit the d3 tsv pins after reading 489's SUMMARY, read the
  verdicts of 490-492, and file the sweep's mover classification. A d3 tsv commit after the tests run is
  tests-data only; the src/ tip is unchanged by it.
- Not done: nothing from the brief other than the owed runs.
