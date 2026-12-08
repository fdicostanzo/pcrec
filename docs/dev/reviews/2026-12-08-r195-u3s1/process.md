# r195 u3s1 process log
- 05:15 setup start; SUBJECT c09586018 (rev-parsed), BASE dac817945 (lane parent = merge-base). main ff928ec66 = BASE + journal only.
- review tree built -j8 (~2 min); base,c1..c4 archive builds (~30 s); trace (-DPCREC_CAND_TRACE) build.
- 29 plants built (21 rows + 8 generated), all apply OK, build rc 0. REACH: S219/S476/S487/S490 reach.sh need runner env (raw dump fails); S4412/S4413/S4414 discriminate.
- identity sweep launched under boxlock: 6,168 patterns x 6 trees x 3 arms.
- 05:25 critics launched: r1 (opus), equiv (opus), newchecks (opus), respelled (sonnet). Agent tool synchronous here (no background).
- 05:25 critics launched (synchronous Agent tool here: all four returned together at ~06:30). r1 11 min, newchecks 8 min, respelled 6 min, equiv 65 min (it polled 60 min for the sweep file).
- DELIVERY: all four final replies were "ended without SubagentHandback"; all four files complete with CRITIC COMPLETE (the file is the delivery, as designed).
- BRIEF DEFECT (mine): COMMON promised equiv the sweep result at equiv/sweep_result.txt, but the Agent tool was synchronous, so the coordinator could not copy it mid-round; equiv burned ~55 min polling. Sweep finished ~06:28 (0 DIFF everywhere) and is reported in the draft by the coordinator.
- KIT DEFECT (mine): kit/run.sh search/match pass the subject via $(printf %b), which strips trailing newlines (rev-end's `xxa\n` read `-`); two critics caught and declared it, no false finding resulted. kit `cmp` prints DIFFER when both sides refuse.
- Verification inline (no verifier agent): EQUIV-1 grep 0 hits; EQUIV-2 lines quoted; NEWCHECKS-1 lines quoted; R1-1 re-timed at 32k/64k (+0.45 s, +2.25 s); NEWCHECKS-3 settled by plant V1 (~90 compiles, 0 moves); RESPELLED-1 settled by plant V2 at BASE (33 compiles, 0 moves -> pre-existing).
- Per lens: r1 2 findings (speed; 1 pre-existing); equiv 4 (2 check/maint FIX-NOW, 2 doc); newchecks 3 (2 FIX-NOW test-only, 1 PLAN); respelled 3 (2 PLAN pre-existing, 1 NOTED). Overlaps: none. 0 answer-level.
- Draft at ~06:40.

## Process observations
- The coordinator's identity sweep (111k compiles, 65 min under the box lock) was the round's strongest identity evidence and needed no critic time; the per-commit trees made "each commit identical" a table, not an argument.
- Synchronous critics: a promise of a mid-round file to a critic cannot be kept; brief accordingly.
- The answer-risk lens (r1) finished in 11 min with a code argument plus 250+ driven runs: a narrow, well-named question.

## Proposed changes
- Skill §5 (kit): "the run kit passes subjects with `printf -v VAR %b` (never `$(printf %b ...)`, which strips trailing newlines), and `cmp` reports BOTH-REFUSED separately" (r195: two critics had to work around it).
- Skill §5: "when the Agent tool runs critics synchronously, never promise a critic a file the coordinator will write mid-round; give it the result at launch or drop the item" (r195: equiv polled 55 min).
- Skill §4 check adequacy: "a trace-build assert named as a binding: grep for the runner that builds the trace binary AND passes the arm that populates it; a zero population is a finding" (EQUIV-1).

## Framework notes
- Coordinator-owned corpus sweep + per-commit trees + prebuilt plants let three of four critics finish in under 12 minutes; the one long critic was waiting on a coordinator promise, not working.
