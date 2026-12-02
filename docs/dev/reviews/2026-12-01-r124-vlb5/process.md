# process.md — round r124 vlb5 (design, stage 2 readiness re-check)
- setup start 2026-12-01 10:02:15; subject a1488f59d (design), pieces a96aaffc4; build/ruling freeze 2930c53ba (main HEAD = decisions/plan freeze).
- review tree worktrees/crit-vlb5 at 2930c53ba; denied lane/review files git-rm'd from it (first attempt with one multi-pathspec git rm failed atomically on a non-matching pathspec; per-path find -exec git rm worked). Build ~1 min, nice -j2, rc 0.
- Coordinator could NOT list docs/dev/lanes/vlbrev5*_evidence (harness classifier refused: denylisted). Evidence re-run (skill §3.3) therefore NOT done; FREEZE NOTE: the design's committed evidence lives inside the launcher's denylist. Critics re-derive cells with kit/ora.py + kit/pc.sh.
- Pre-check: core stage-2 sites (callgraph.c, mrl.c, postresolve.c, mod_lookaround.c, mod_recursion.c, rxt_compose.c, atomic.c, facts/endwin|startanch|widths|kinds) unchanged a1488f59d..HEAD; compile.c/internal.h/emit_vm/select_engine/possessify/nfa/facts kset,req + tests/lookaround,reject + docs/spec changed.
- Register row 4 (architecture.md:614) names "[VLOOKBEHIND] stage 2's architecture note" as its event; stage 2 has no arch note (it predates [ARCH-STEP]) -> given to aggregation.
- setup end 2026-12-01 10:04:35
## Agents
| agent | model | launched | ended | state |
|---|---|---|---|---|
| readiness-v12 | opus | ~10:05 | ~10:13 | file complete, lanecheck DONE; final reply undelivered (expected) |
| readiness-v3 | opus | ~10:05 | ~10:13 | same |
| readiness-tests | opus | ~10:05 | ~10:12 | same |
| aggregation | opus | ~10:05 | ~10:13 | same |
| complexity | opus | ~10:05 | ~10:18 | same |
- All five ran with run_in_background but returned in the launch turn (as §6.1 foresees); no nudges, no resends, no stalls. No brief confusions reported. No blinding leaks noticed (critics cite no denied file).
- Per lens findings raised / verified inline: V12 8/8 (key ones re-run), V3 7 (V3-1, V3-6 re-run), TESTS 4 (TESTS-1,-2,-3 re-run), AGG 8 (register/quote claims read), COMPLEXITY 7 (C-1 text re-read; C-2 premise re-grepped). Overlaps: clamp (V12-3/AGG-2), G17 label (V3-6/TESTS-2), possessify recite (V12-5/AGG-7), describe path (V3-1/V3-2/C-5/AGG-4).
- No verifier agent: every CONFIRMED was a quote/grep or one-call repro; coordinator re-ran 9 checks inline.
- Draft at ~10:30; about 30 min setup, 13 min critics, 15 min draft.

## Process observations
- The only NOT-READY item came from the complexity lens, which no earlier vlb round (r3..r6, 6 rounds) staffed: the judging walk was reviewed five times for ANSWERS and never for COST. The owner's 2026-11-22 o(n^2) item postdates rev 5.2; a re-check after a standing-item addition should run the new lens.
- The design's committed evidence sat under the launcher's denylist, so the §3.3 evidence re-run could not be done; re-deriving cells with a two-script kit cost the critics little (247 cells in one lens).
- Readiness-per-unit staffing worked; the four reader-list lenses found K35 gaps that predated the design (role sentences, not symbols): greps by SYMBOL miss sentences naming a ROLE ("its one consumer", "the parse hook").
- The register-disposition gap (AGG-1) is structural: the design froze 2026-11-10, the register row naming it as its event was written 2026-11-17. A design older than the register needs the register lens on re-check.

## Proposed changes
- Skill §4, the **complexity** row: add "On a RE-CHECK of a design whose last round predates the owner's standing complexity item (2026-11-22), staff the complexity lens regardless of the previous rounds' set; a walk reviewed only for answers is unreviewed for cost (r124: an exponential judging walk after five answer rounds)." And to its question: "a DFS that enters a shared node per reference with no visited mark is exponential in the DAG: name the memo or the cap."
- Skill §4 readiness row: "Re-derive readers by ROLE as well as by symbol: grep the sentences that name the changed function's role ('consumer', 'caller', 'only reader') (r124 V12-1: 8 unlisted role sentences)."
- Skill §4 (design mode): "When a design predates a ride-along register row that names it as its event, the register question (architecture-mode lens) runs on the re-check (r124 AGG-1)."
- Skill §3.3: "When the design's committed evidence is inside the launcher's denylist, record a FREEZE NOTE and give the critics a two-script oracle/pcrec kit instead of a re-run (r124)."

## Framework notes
- Coordinator pattern held well for a re-check: 5 parallel opus critics, 7-13 min each, every file complete with no intervention; the coordinator's inline verification (9 calls) replaced a verifier agent. The pattern's leverage on a re-check is the FRESH LENS (complexity) more than re-running prior lenses.
