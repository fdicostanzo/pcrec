# r205 u3ba process record (coordinator)
## Freeze (06:54-07:02)
- SUBJECT lane/u3ba 77f4d6101 (12 commits, no merges); BASE merge-base 1cd28a9ea. main at freeze 1b1c5594f (decisions 8cae7209e, plan 4c73a3dca); unchanged at end of setup (07:01).
- FREEZE NOTE 1: launcher named design REVISION 12.1 "on main"; neither 12.1 nor 12.2 is on main. 12.1 = lane/u3fixd2 8e212cb9a; 12.2 = lane/u3fixd3 f55edacd9 (revised 3d-A A-3..A-5); r201 ruling "3d-C and 3d-A build after 12.2". Critics reviewed against 12.2.
- FREEZE NOTE 2: u3ba_rulings.md (and u3balook/u3batri/u3batri2 rulings) in the u3ba worktree are EMPTY files; the C12 ruling's records are the c12 row + memfn requests.md R-51 (line 1061).
- FREEZE NOTE 3: main moved since BASE: K182 landed (b6f5bf43c) touching src/gen/emit_dfa.c, tests/ci/cloud_mech_shards.tsv, d3_census/d3_floor, rxtsource runner, startset manifest - files this subject also re-pins: the landing merge needs regeneration/re-pins.
- BLINDING LEAK (coordinator only): a `git grep 'SYNC-PRIME|3d-A' main -- docs` while locating the design printed excerpts of the denied r199 review. Critics not exposed; briefs written from the subject + design 12.2 text.
## Setup
- review worktree built (make -j2 nice, ~2 min); denylisted lane reports + r199/r201 reviews deleted from it (dirty: prune with --force).
- BASE git archive built clean; 9 plants (7 rows + V1 sync-fact skips last row, V2 fold-fact k<before) built rc=0.
- SAB_REACH unplanted vs plant: S4092/S4463/S4464/S4465 print on both; S4031/S4091/S4466 differ on the plant (REACH greps the edited bound line).
- cloud_population.sh on review tree: PASS all 4 kinds (1697 mech ids).
- emit_sweep default (c-default, c-vm, facts; 7,972 rows): 0 movers each. Lever (c-default, --harness=product): 367 movers, 0 asymmetric.
- First background build command was BLOCKED by the no_cd_worktree hook (cd in a chain) and never ran; noticed by reading the empty log. Re-run with make -C.
## Agents (launch 07:03)
- 07:03 launched 5 critics (answers opus, emitted opus, check opus, structure sonnet, measure sonnet). All returned IN the launch turn (the Agent tool ran them to completion); every final reply was undeliverable ("ended without SubagentHandback"), as expected; files were the delivery. All five: CRITIC COMPLETE + lanecheck .done. Durations: answers 10.2 min/41 tools, emitted 8.5/59, check 10.8/70, structure 4.4/35, measure 1.9/12 (60 perf runs claimed; batch.tsv confirms).
- No resend, no nudge, no stall. No blinding leak observed in critic files (none cites the denied reports/reviews).
- Findings: answers 1 (doc/design), emitted 4 (size/doc + a pre-existing K candidate), check 4, structure 9 (2 informational), measure 4. Overlaps: C12 direction (emitted+structure), premise population (check+structure), DFABUILD readers (emitted+structure, both held). Answer-level: 0.
- Verification inline by coordinator (quote checks + MEASURE-1 re-run at 1 and 10 iterations: x0.87/x0.86). No verifier agent.
- Review worktree pruned 07:13 (wtprune --force; diff saved under worktrees/.wtprune.force/). Draft 07:20. Rulings no drift (decisions 8cae7209e, plan 4c73a3dca, main 1b1c5594f).
## Process observations
- The launch prompt located the design "on main"; it was on two unmerged lane branches. Locating it cost ~10 min and led to the coordinator's git grep over docs/ that printed denied r199 text (coordinator-only leak).
- The no_cd_worktree hook blocks a background command whose chain contains `cd worktrees/...` (or even the path text after a cd); the first build silently never ran. Use `make -C` from the start.
- Lens sizes fit: 4-11 min each, no duplication beyond two intended overlaps.
## Proposed changes
- Skill §2 (launch): the launcher names the design's BRANCH + COMMIT, not "on main" (r205: 12.1 named on main, was on lane/u3fixd2; 12.2 superseded it).
- Skill §3.1: the coordinator locates a design by `git log --all --format=%h -1 -- <doc>` and `git grep <commit> -- <doc>`, never `git grep` over all of docs/ (it reaches denied reviews: r205 leak).
- Skill §3.2: build with `make -C <tree>` (never a `cd` chain: the hook blocks it and a background command dies silently, r205).
- critics.md lesson: exact-by-construction fast path => check lens asks which per-PR check goes red when its applicability predicate returns false (R-3).
## Framework notes
- A synchronous launch (critics returning in the launch turn) made monitoring trivial; 5 critics in ~11 min wall. The coordinator's inline verification sufficed because no answer-level claim arose; the setup (BASE build, 9 plants, two sweeps, cloud population) took ~10 min and every lens used it.
