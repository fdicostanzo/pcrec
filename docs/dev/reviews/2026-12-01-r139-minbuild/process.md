# r139 minbuild process record
- start 2026-12-01T15:09:13-05:00; SUBJECT a94006015ddd8242dac3904eb2aa850e82dc4eff BASE 5c9038e9eabff29f472091fc374cccaa3ca3711d; rulings freeze main 8ff7e28c9 (decisions/plan)
- review tree worktrees/crit-minbuild built nice -j2 (~2 min); BASE archive built clean; 5 plants (S3663 S3664 S3665 S3595 S3599) applied exact-count, bins deleted+rebuilt, all rc=0
- coordinator-built DUAL tree: subject + BASE's Moore run beside the primitive per minimize call, abort on partition mismatch (reaches calls the emit sweep cannot: abandoned machines)
- smoke: pcheck subject 14/0; plant S3663 12/2 FAIL; S3665 11/3 FAIL; S3664 (?:a|b){1,31000} 16.0 s vs subject 0.05 s; S3595/S3599 refuse with internal error
- 15:28:06 coordinator: S3663 harness repro on base+assertions+captures (PROCS=3, nice, watchdog 2400 s) -> .coord/h3663/h.log
- 15:28:40 soundness critic's corpus sweep died with the agent (waited on box lock, no verdict); coordinator relaunched base vs dual c-default,composition under boxlock -> .coord/sweep/sweep.log
- 15:30:07 C-1 harness repro done: 17939 pass / 915 fail / 0 compile errors
- critics launched ~15:13 in one message, opus x3, unnamed, background. soundness file complete ~10 min (1 finding + corpus sweep NOT RUN: died with the agent while waiting on boxlock); checks ~13 min (4 findings; used ~1,495 of 1,500 compiles); complexity ~13 min (4 findings). All three lanecheck .done present; all three final replies undeliverable (expected).
- verification inline (no verifier agent): every CONFIRMED is a quote/grep claim or a one-call repro; coordinator re-ran CHECKS-2 grep, CHECKS-3 pcheck plant:S3664, SOUNDNESS-1 quote; COMPLEXITY-4 checked by reading canon.
- blinding: no leak noticed; plant/base/dual trees had denylisted lane files removed (minbuild_evidence needed -depth).
## Process observations
- A critic-run corpus sweep that takes the box lock dies with the critic; the coordinator should own any boxlock-bound sweep.
- The DUAL instrument (old algorithm beside new, abort on mismatch) took ~5 min and was used by two lenses (soundness, complexity reach checks).
- The checks lens hit its compile cap (1,495/1,500) chasing CHECKS-1; a claim that rests on a denied report's measurement should be handed to the critic as a quoted claim with its failing pattern, or the coordinator should reproduce it first.
## Proposed changes
- SKILL §3.2: "For a subject that REPLACES an algorithm under an identity claim, build a DUAL tree (old beside new, abort on disagreement) and run the corpus through it as the coordinator's own job." (r139)
- SKILL §5: "A sweep that waits on boxlock is the coordinator's job, launched at setup; a critic never owns one." (r139 soundness sweep lost)
## Framework notes
- Three narrow opus critics finished in 10-13 min; the coordinator's setup (build, plants, dual tree, kit) was ~15 min and paid for itself.
- 23:32:00 C-2 sweep done (movers 0 asym 0, self-check passed); draft copied to docs/dev/reviews/2026-12-01-r139-minbuild.md (uncommitted)
