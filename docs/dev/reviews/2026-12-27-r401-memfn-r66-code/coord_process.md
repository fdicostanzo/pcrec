freeze: SUBJECT=61713c02e BASE=6a337a2e9 main=feb75f7a464855bf94aefa4944bf6afe9ed25f49 origin/main=6a337a2e94e14d6208a2233a559f5568b0f059f5 at Sun Dec 27 13:20:49 EST 2026
- 13:29 critics launched: reach opus, bounds opus, checks sonnet, genform sonnet
- 13:29 launched 4 critics in one message, background, unnamed. All four returned in the launch turn (nested final replies undeliverable, as expected); files complete with CRITIC COMPLETE:
  - genform (sonnet): ~3 min, 4 findings.
  - bounds (opus): ~8.5 min, 1 finding (doc), large PROBED-AND-HELD (435,708 searches, 0 diffs, 0 faults).
  - reach (opus): ~10 min, 3 findings (REACH-1/2 CONFIRMED, REACH-3 SUSPECTED); built its own 450-pattern sample because the movers sweep had not landed (it was queued behind mech).
  - checks (sonnet): ~41 min (polled STATUS 40 min for mech), 4 findings; ended with mech S99xx and sweeps PENDING.
- Job order lesson: mech's `harness` arm on S9901-S9903 dominated (45+ min); the movers sweep queued behind it reached no critic. Should have run the 2-min movers sweep FIRST (it feeds the reach lens's population) and mech second.
- Inline verification (coordinator): REACH-1 `a+` forward table read (state 0 never a target: HOLDS); GENFORM-1 witnesses `(?<=ab)q` precheck loop and `(?s).{3}q[0-9]{2}z` window B-memchr emitted bare inside re-entering loops (HOLDS). CHECKS-3's premise ("a `lo < n` block would answer a hit at n-1 the range excludes") REFUTED by reading: the bounded row's miss text is `len - 1` (emit_dfa.c find_hooks), so a hit at n-1 and the miss store the same value, and the moved hook compares result > skip_from = n-1: false either way. The coverage half (no arms pin / G2 subject for NOP+one-member+bounded) stands.
- SC-47 trial merge with lane/r62fix (lands first): conflicts in docs/dev/history/claude_md/docs__dev__lanes.md, tests/ci/cloud_axes_shards.tsv, tests/ci/cloud_mech_shards.tsv; registry.md auto-merges to floor 21 with 22 rows (both lanes raised 20->21).
- 14:14 mech's harness arm (S9901-S9903, 3 in parallel) writes its compile scratch under /var/folders/... (the harness's own mktemp ignores the jobs' TMPDIR?): outside the temp root; a mandate note for the manager, not acted on (killing it would lose the rows).
- 14:45 mech done (rc=0, 6/6 DETECTED; harness arm NO-LOG on S9901/S9902 after the 3600 s timeout). 14:47-15:10: coordinator follow-ups, all done:
  - movers classification: 979 distinct, 978 differ by the own-byte line only, 1 by the engine_why size figure (COORD-1);
  - G2 `--units gcc` on plant S5800 and on SUBJECT (CHECKS-1 settled);
  - compile census diff (+3 rows, no new red);
  - cloud population, run early.
- Lead's mid-round note (15:0x): do not idle on a Monitor; poll in the foreground. Followed from then on. The 2 Monitors I had armed expired unused.
- Freeze drift at hand-back: origin/main still 6a337a2e9 (not fetched); SUBJECT still 61713c02e; decisions.md and requests.md unchanged since BASE. No drift.
- 15:22 draft complete; HANDBACK-PENDING: the full g2 BASE/SUBJECT diff (jobs.sh still running, holding or taking the suite lock per stage).
- Per lens: reach 3 findings (2 confirmed, ruling-level; the round's main result), bounds 1 (doc; its PROBED is the round's answer evidence), checks 4 (1 confirmed by the coordinator's plant run, 1 premise partly refuted), genform 4 (1 design/ruling-level: siblings). Overlap: GENFORM-4 and REACH-1 both touch own_byte_test's header (merged in one FIX-NOW). BOUNDS-1 sits on the GENFORM topic but was filed by bounds with the reason stated (fine).
- Blinding: no leaks noticed. Critics never cited r66build files. The checks critic read jobs/mech per-row dirs (allowed).

## Process observations
- Job ORDER cost the most. Mech with the `harness` (corpus) arm on 3 plants in parallel took 79 min and 2 of the 3 timed out. Every sweep was queued behind it, so no critic saw the movers list: reach built its own sample, and checks waited 40 min and still ended PENDING.
- A harness arm on an answer-silent plant (a prefilter candidate that is later verified) is ~1 h of box time for a predictably empty result. The checks lens showed the silence with 5 findall probes in seconds.
- The reach lens's static DFA reachability classifier, backed by counters, settled the round's main question in 10 min. A narrow opus lens with one question beat reading.
- The SC-47 trial merge found a real merge defect (MERGE-1) that no critic was positioned to see. It should run at setup, not at drafting.

## Proposed changes
- setup_code.md, beside SC-60: "Queue the movers/identity sweeps (minutes) BEFORE mech when any lens's population is the movers list. Give answer-silent plants (prefilter candidates later verified; checked first with a findall probe) no `harness` arm in a coordinator row, or one plant at a time: three parallel harness runs hit the 3600 s timeout (r401)."
- SC-47: "Run the trial merge with every lane that lands first AT SETUP, and re-derive every count floor (registry section floors, DIFFER_PINS, MEMFN_CLASS) on it. A `>=` floor check hides two lanes that each raised the floor by one (r401 MERGE-1)."
- Lens table, site census row (D/C): "A claim that a statement is 'reached again' is a reachability claim about its GUARD, not about the loop around it. Decide it from the guard's state reachability (for a DFA prefilter: a path back to the start state through non-accepting states) and confirm it with an execution counter (r401 REACH-1: 23% of sites ran once a search inside `for (;;)`)."
- COMMON template: "Coordinator jobs a lens depends on carry an ETA. A lens whose input is not there by its 20-minute mark builds a stated sample, as reach did, rather than polling."

## Framework notes
- The coordinator pattern held: 4 critics in 3-41 min, one ruling-level and one merge-level finding, no answer finding, and the answer evidence is strong (435k searches across two guard sides, plus deny identity over the whole corpus).
- The weak point is the coordinator's own long jobs. They outlive the critics and push the hand-back past the draft. Splitting the "critic inputs" jobs (short, first) from the "verdict" jobs (long, may be pending at hand-back) would make the pending part explicit from the start.
