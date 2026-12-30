LANE k278b (opus): review r421's fixes to K278, and K281
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it, then docs/dev/guide/README.md and coding.md.
Scope: only /home/pcrec/projects/pcrec (your worktree) and scratch under /var/tmp/pcrec-pcrec/scratch/k278b/. Worktree: /home/pcrec/projects/pcrec/worktrees/k278b (branch lane/k278b, cut from lane/waycmp f9d637ed3, which holds lane/k278's fix and the comparison test). First command there: `git rev-parse --show-toplevel`.

TASK: carry out review r421's dispositions: /home/pcrec/projects/pcrec/docs/dev/reviews/2026-12-30-r421-k278-code.md (main's copy; evidence beside it in r421_k278/). TIER: opus.
RULINGS ALREADY MADE (main, 2026-12-30): every disposition as the review proposes.
1. F1: the waiting row is asked for at EVERY arrival, "waits" where the walk with `dial_spent` takes another row than the one taken (r421_k278/fix_loop2.patch, tried). Judge it yourself before you take it: can a wait recorded early send a refusal that no longer has a waiting row into a second round, and does that cost only time?
2. Its test: lowered-limit cells in tests/codegen/run_fallback_table.sh, AND this shape BY NAME in the comparison's list (tests/codegen/fallback_forms.tsv, waycmp's; its name joins NAMED): it did not see this road, since its patterns are of ordinary size. If no cell of the comparison can reach the shape, say why and leave it to the first. One sabotage row: the ask moved back to the refusal. F7 and F8: take their witness if it comes free with this; else leave them.
3. F2, F4, F5 (docs/spec/limits.md 8.4 para 5a) and F3's and F4's sentences in `esel_of`: text, as the review words them.
4. F6: S5963's REACH on the pattern the suite reds on.
5. K281 (docs/dev/known_issues.md on main): mend it here if ONE condition does it (`fit_premul_applies` and `fit_anchored_applies` ask `!dfa_disabled`, or better) and no corpus artifact moves but for the wrong stamp; a test at a lowered limit; the premise in `esel_of` is then true and says why. If it takes more, stop there and report the shape.
6. recidentity/k278 (run 52683643971), read by main: shards 1 and 4 red on the two newly accepted patterns (cured by the pins). Shard 5, [linkage]: the same two patterns differ under `-fno-splice-calls` in ONE stamp, `RX_VM_PREFILTER_WHY "size cap retry, hybrid 1673495 > 1000000"` against 1673498: the refused text holds `.flags = 8192ULL`, three characters longer. The code is the same. Mend the CHECK as narrowly as it already treats `.flags`: that one number in that one stamp, only where nothing else differs, counted and printed; with a control that a second difference still reds.
7. cloud test/waycmp (run 52686049521, f9d637ed3), read by main, both on the newly accepted patterns (the two of five long branches):
   - shard 13, test-encoding-checks: "DD12a(i) 4 pair(s) differ outside the encoding-owned regions at equal byte rates". Find what differs between the byte and the utf8 artifact. If it is again a size inside a stamp, mend the check as in 6; if it is the search or the program, it is a finding: say what.
   - shard 16, test-prefilter-collapse: "[sel] 2 artifact(s) stamp a route contradicted by their own prefilter stamps". Decide by docs/spec (match_api.md on RX_ENGINE_SEL and RX_VM_PREFILTER*) which side is wrong: a collapsed filter that was dropped later is a combination the check has never seen. See r421 F4 and F10: the stamps' story after round two must be one story.
   Read the rest of that run's reds too before you start (`bash tests/ci/cloud_failures.sh 52686049521`), and of test/k278 (52683560133).
BUILD GO: main, bugs (D203). No new option, no abi step (D207).
IDS: sabotage S5965, S5966 (S5964 is waycmp's); more: S5967 to S5969.
PREMISE TEST: on your base build r421_k278/big_pattern.txt with `-e utf8 --features all --unroll=8 --max-emit-code-bytes=11000000 --max-emit-bytes=11000000` is refused; with `-fno-prefilter` it compiles.
MOVERS: docs/dev/lanes/k278_evidence/movers.py, your build against lane/k278's base (cc77407b5): 0 but for K281's stamp, each named.
STOP RULE: any pattern that compiled before and moves in its code.
THEN merge main into the branch (`git merge` ALONE in its command; the shard table tests/ci/cloud_mech_shards.tsv conflicts and is generated: take a side, regenerate with the command in docs/dev/lanes/capu4d4 style: `python3 -I tests/ci/cloud_units_plan.py mech --slots 30 --waves 4 --measured tests/ci/measured_mech.tsv --write`, then `bash tests/ci/cloud_population.sh`). FILEPIN and ABASEPIN in tests/codegen/run_recursion_identity.sh: self-pin to your last src commit, one line of reason (two patterns newly accepted).
BOX: free after 02:00 until 20:00, shared with one other lane: at most 8 niced processes.
ARCHITECTURE NOTE: none: a fix.
OWED RUNS: as your last act `scripts/cloudrun --owner main --ref lane/k278b` for kinds test, recidentity, and mechrows with every row you or k278 touched; show `git ls-remote origin 'refs/heads/cloud/*/*/k278b*'`.
DELIVER: docs/dev/lanes/k278b_report.md (at most 70 lines, plain words, answer first), the index lines BOILERPLATE.md asks for. `scripts/lanecheck k278b`, commit, report in at most 10 lines, end.
