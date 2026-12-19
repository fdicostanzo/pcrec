SUBJECT=0895b55ed3297725a94e05f34fd4d4678a808879 BASE=a244b66ae61e71a54143bfba4ce6b93fb740fbfa FREEZE_MAIN=85e96ba593aa07a44ebbea1bb2f187d3899a0a7e rulings_commit=85e96ba59 started 17:45
18:06 critics contract/checks/rulings/complexity launched ~17:51 (synchronous returns, all files complete + lanecheck .done by 18:06); alloc lens launching 18:07

## Timeline
- 17:45 setup start; round dir absent (ok). Review tree build ~1 min; BASE archive build ~1 min; 7 plants ~1 min total (seeded build/).
- 17:47-17:50 identity sweep (emit_sweep, 220 s, jobs 4); alloc runs both sides (~5 min serial); facts-stream re-compare by coordinator script (7,436 x 2 compiles).
- ~17:51 contract/checks/rulings/complexity launched (opus, unnamed). They ran to completion before the Agent calls returned (synchronous in this harness): contract 8.3 min, checks 7.5 min, rulings 7.5 min, complexity 14.8 min. All files complete with CRITIC COMPLETE and lanecheck DONE (.done markers). Final replies undeliverable (expected).
- 18:07 alloc lens launched after both alloc logs existed: 4.0 min, complete.
- 18:08-18:12 coordinator verification inline (no verifier agent: every CONFIRMED item was a one-call repro, a quote, or settled by coordinator plant V1). Draft 18:12. Worktree pruned 18:13 (wtprune --force, diff saved). All timing finished 18:06, before the 20:00 window.

## Per lens
| lens | findings | verified | top severity | overlaps |
| contract | 2 | 2 HOLD (re-ran witnesses) | doc/design | CONTRACT-1 = CHECKS-2 |
| checks | 5 | CHECKS-1 HOLD (read), CHECKS-3 HOLD via V1 plant, others by reading | maintenance | CHECKS-3 = RULINGS-1 |
| alloc | 2 | HOLD (log counts) | speed(alloc traffic)/doc | - |
| rulings | 6 | 1,4,5 HOLD by grep; 2 SUSPECTED (report denied); 3 PARTLY (latent) | design/maintenance | RULINGS-1 = CHECKS-3; its "same arms held" was contradicted by COMPLEXITY-1 |
| complexity | 4 | 1 HOLD (read go_visit), 2 HOLD (read), 3-4 noted | maintenance | - |

## Process observations
- Budget: the checks brief told the lens to run kit/detect.sh per plant (~900 listing compiles each), which cannot fit COMMON's 600-compile cap; the critic said so. The cap should exempt kit-provided detector runs or the brief should give per-plant detector outputs precomputed (the coordinator had them in .coord/detect already: hand them over in the kit next time).
- Lens contradiction: the rulings lens held "one function, never a copy" by reading the moved switch; the complexity lens (house-rules sub-part) found the caller's second switch. A slot-tracing brief should ask "which decisions does the shared function make, and which does each caller re-make?".
- The §9 sabotage-row list vs landed rows diff is a one-line coordinator setup check that would have given F3 to the checks lens at the start.
- The alloc question was answered fully in 4 min by a lens with gdb + a counting driver; the launcher's "one lens must establish what the move absorbs" was the right framing. The round also surfaced the unrecorded moves of the floor rows, which only a whole-table BASE/SUBJECT compare shows.
- Harness: Agent calls returned synchronously despite run_in_background; the round still worked because files were the delivery.

## Proposed changes
1. Skill §3 code mode: "When the design's unit row lists sabotage rows by number, diff the list against the rows the subject adds at setup and hand the gap to check adequacy" (F3).
2. Skill §4 slot tracing / critics.md: "For a claim 'both walks share one function', list each walk's decisions (descend, stop, collect) and which are made by the shared function vs a local switch" (F4).
3. Skill §3 alloc-injector paragraph: "compare EVERY row's population BASE vs SUBJECT, not only the re-pinned row; a floor row that moved is reported" (F6).
4. COMMON template: precomputed per-plant detector outputs in the kit; the compile cap exempts kit detector runs or states them.

## Framework notes
- Coordinator-run identity sweep + alloc runs + plants at setup (~6 min total) freed every critic from re-proving the no-mover and alloc baselines; the critics spent their time on reading and probing. The coordinator pattern fits well when the expensive shared facts are coordinator jobs and lenses are narrow.
