# process — round u2stack (r165), coordinator
- 08:05 freeze: SUBJECT lane/u2efix e6703aced; BASE main 8d5ea09b5; rulings freeze = main 8d5ea09b5 (decisions/plan last touched db7610d54).
- 08:06-08:07 builds (subject, base, u2e, u2dfix, m1, m2a, u2c2fix2, asan+poison): all rc 0, ~1 min (ccache-warm). m1's product_check.c does not compile (merge-1 semantic conflict, fixed in f3b061cf1).
- 08:08 alloc-injected lib + alloc_check, scope_check plain/asan, asan product_check (heapcap): built; baselines scope 0 failed (both), W5 2 passed, subject pc 724/66 = pins.
- 08:09-08:10 plants: 99 listed (75 subject-text rows changed vs main + 24 distinct pre-merge parent shapes); 92 BUILT, 7 PLANT-FAIL (pre-merge anchors gone).
- 08:10-08:12 identity sweeps base vs subject: C uniq 6120 SAME / 434 ERR-BOTH, C look 1593/57, facts uniq 6142/412, facts look 1593/57; 0 DIFF, 0 ERR-A/ERR-B. ERR-BOTH sampled = genuine pattern errors.
- 08:13 launched merge, memory, identity (opus, unnamed). The Agent calls returned SYNCHRONOUSLY at end (no SubagentHandback report; files are the delivery): merge ~11 min, memory ~13.5 min, identity ~30 min; all three files complete (CRITIC COMPLETE) and lanecheck .done present. No resends, no nudges.
- Findings: merge 3 + standing (all doc/design; 0 merge losses); memory 3 (1 doc shared with merge, 1 latent dark answer, 1 latent robustness); identity 5 (check/tooling). All CONFIRMED; verified inline by the coordinator (.coord/verify/verify.md).
- 08:45 draft review.md written; worktree pruned next.

## Process observations
- Setup was fast (~8 min to brief): ccache-warm builds ~1 min, 99 plants ~2 min at -P4, 16k-compare sweeps ~2 min at 6 shards. A merge round's pre-merge-shape plants were mostly source-identical to the subject plants (17/17 built ones): the row text differed only in headers/REACH; dedupe by PLANTED SOURCE, not row text, would have saved 17 builds.
- The two-lens overlap (R-1) was productive: the merge lens saw the enumeration, the memory lens re-derived the proof.
- The identity lens took 30 min (75 plants through 3 detectors + perf); the plant work could be its own sonnet lens on a heavier round.

## Proposed changes
- Skill §3 merge profile: "re-check every proof/precondition comment's enumeration in a merged file against the other parent's additions" (R-1).
- Skill §5: "dedupe pre-merge plants by planted source (diff of the applied tree), not by row text".
- COMMON template: "a census check gets the REVERT plant: the exact defect it was built for" (R-5).
- Mech lint for REACH_POP hitting only printf/comment lines (R-8; third recurrence).

## Framework notes
- Coordinator pattern fit well for a merge round: the coordinator's builds of every parent plus a tri command let the merge lens answer "did anything get lost" by data (line survival, case survival) instead of by reading 8k diff lines.
