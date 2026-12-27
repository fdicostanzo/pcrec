# r390 process record (coordinator)

## Timeline (2026-12-26, EST)
- 18:46: setup started. Subject frozen at 44fc48e95 (doc 03c0d5a0f); build commit 56149479f. Review worktree created; gcc-16 build took about 1 min. The MF_TRACE build went into the round dir. The denied files (r64des_report.md, memfn journal/responses) were deleted from W's working tree.
- 18:50-18:57: evidence re-run (premise, sitemap, stopsets, exact_selftest, vfind_proto NEON/x86/ASan, sse2_ranges): all reproduced. finds_per_call was deferred, since I estimated it as long enough to need the lock (held by r61art).
- About 18:58: 5 critics launched in one message, background and unnamed: sitemap (sonnet), and aggregation, soundness, premise, rulingchecks (opus).
- About 19:07-19:10: all 5 returned in the launch turn ("ended without SubagentHandback" for every one, as expected for nested agents). All files were complete with CRITIC COMPLETE, and all passed lanecheck (DONE rc=0). Durations: 9.2 / 14.6 / 16.1 / 12.8 / 15.2 min.
- About 19:12: finds_per_call re-run, 1m39s (below the lock threshold; my estimate was wrong): byte-identical.
- 19:13: freeze drift check: none. Inline verification of 8 claims (no verifier agent).
- Draft written about 19:25.

## Per lens
| lens | findings | CONFIRMED | answer-level | overlaps |
|---|---|---|---|---|
| sitemap | 8 | 8 | 0 | SITEMAP-1 = AGG-6 (the kit writes the statement); SITEMAP-2 = RULINGCHECKS-5 |
| aggregation | 10 | 9 (+1 argued) | 0 | AGG-1 = RULINGCHECKS-7 (vany / R-53); AGG-1's unmasked final block = RULINGCHECKS-12; AGG-5 is near PREMISE-7; AGG-8b = RULINGCHECKS-6 |
| soundness | 2 | 2 | 1 (SOUNDNESS-1, (C) d < 0, reach unshown) | none |
| premise | 7 | 6 (+1 suspected) | 0 | PREMISE-6 = the coordinator's setup note |
| rulingchecks | 17 | 16 (+1 suspected) | 0 | see above |

## Process observations
- All five briefs were one question plus at most two sub-parts, and each lens stayed in its lane. There was overlap where two lenses reached one fact from different sides (SITEMAP-1/AGG-6, AGG-1/RULINGCHECKS-7/12). That overlap is corroboration, not wasted effort: each finding carries a distinct argument.
- I deferred finds_per_call's re-run on a wrong runtime estimate. The premise critic ran its own instrumented variant in 59 s, so the round lost nothing. Even so, the rule is to re-run BEFORE briefing, and I did not.
- The soundness critic overran the gcc build cap: 188 TUs, which counts as about 1,270 builds if each variant is counted. It disclosed this. The cap was written per-build without saying how a multi-variant TU counts.
- The anchor map over 4 functions took over 2 minutes and returned 4 rows (vs_tbl_b only). It is useful, but too slow to run in the foreground.
- No critic needed the suite lock. No LOCK-REQUEST was written.
- No blinding leak was noticed. The denied files were deleted from W's working tree, and the pathspecs were given.

## Proposed changes
- Skill §3, design mode: "Before re-running an evidence script, TIME a one-row subset; do not defer a re-run on a guessed runtime" (motivation: finds_per_call was deferred and then took 1m39s).
- COMMON template budgets: "a TU holding k spliced variants counts as k builds" (motivation: the soundness overrun).
- Lens table, design mode, a subject that places text inside a host statement: add to the site-map or aggregation question "who writes the statement (pcrec or the kit), by file:line" (motivation: F3. Two lenses found the note's seam cost rested on the wrong owner).
- Lens table, premise row: when a COUNT decides between coverage shapes, re-score it in the unit of work saved (motivation: F4).

## Framework notes
- The coordinator pattern again finished a 5-lens round inside about 40 minutes, with every critic returning in the launch turn. Pre-created files plus lanecheck made delivery certain despite all 5 final replies failing.
- Inline verification was cheaper than a verifier agent here, because the CONFIRMED findings were record quotes, single re-runs and asm reads. The one interlocking claim (redundant guards) re-ran in seconds.
