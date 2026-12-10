# r199 crit-u3fixd process record (coordinator only)
- 11:31 round start. SUBJECT design: docs/design/checkers.md at 2f2cffdc168a (lane/u3fixd tip f70e30c3c = report commit only). BUILD lands on main b8ef92974. Lane base 7393fb645; src/cli/lib/memfn/src/tests diff base->main: only two CLAUDE.md files (no code drift).
- Rulings freeze: decisions.md/plan.md at main b8ef92974 (last change 5ffdd98e5, D207). D207 landed on main AFTER the lane's base (the subject quotes R-2 and cites D207 by name).
- FREEZE NOTE: "u3-fix-first: yes" has its only record in the journal (2026-12-09 12:30 line, denied); quoted from the launch prompt.
- FREEZE NOTE: the four open questions (sync-guard, fresh-fact-seeded, hat-primed, split-name) live in the denied lane report; only `sync-guard` is named in the subject. Lenses read the other three from the subject's sentences (THE CENSUS; HAT_RESEED; the `<prefix>__<entry>_body` name family).
- 11:33-11:35 review tree built (nice make -j2, unlocked), rc 0.
- Evidence re-runs at the review tree (main b8ef92974): F-1 census IDENTICAL (rows 17+ need the `--features all` extra arg, README's "rows after the first block"); F-2 fresh_fact IDENTICAL (12/12 lines); F-3 hazard IDENTICAL (all lines). Verdicts recorded in rerun/.
- 11:36 5 critics launched (soundB opus, primeA opus, entryCD opus, slots opus, measure sonnet); main still b8ef92974
- 11:50 all 5 critic files COMPLETE (final replies lost, as expected). soundB ~13.5 min, primeA ~12.7, entryCD ~12.2, slots ~12.6, measure ~5.6. Findings: soundB 2(+3 addenda), primeA 6, entryCD 7, slots 12, measure 9.
- 11:52 coordinator inline verify: SOUNDB-1 / SLOTS-10 DEFAULT WRONG ANSWER HOLDS: build/pcrec (plain CLI, --features all) on main b8ef92974: '(?<!b)XYZ(?:bXYZ)*c' XYZbXYZc pcrec - vs libpcre2 0 8; '\bAB(?:_AB)*c' AB_ABc - vs 0 6; '(?<![a-z])abc(?:dabc)*e' abcdabce - vs 0 8 (offset-set-bounded / run-pinned-bounded).
- 11:52-11:58 verifier (opus) 6.6 min: 12 items HOLD, 0 REFUTED; file complete, final reply lost (expected).
- 12:00 draft review.md written; critic texts + verify.md copied to review/. Freeze drift at hand-back: none.

## Per agent
| agent | model | launch | end | state |
|---|---|---|---|---|
| soundB | opus | 11:36 | ~11:50 | file complete, reply lost |
| primeA | opus | 11:36 | ~11:49 | file complete, reply lost |
| entryCD | opus | 11:36 | ~11:48 | file complete, reply lost |
| slots | opus | 11:36 | ~11:49 | file complete, reply lost |
| measure | sonnet | 11:36 | ~11:42 | file complete, reply lost |
| verifier | opus | 11:52 | 11:58 | file complete, reply lost |
No resends, no nudges, no blinding leaks noticed. Overlaps: the default wrong answer found twice (soundB, slots) by different routes; the alnum36 re-run rule twice (slots, measure). Agent calls were synchronous in this harness (run_in_background unavailable): all five ran concurrently in one message and returned together.

## Process observations
- The launcher's instruction "a fuzz/drill that provably REACHES the hazard" plus the subject's own deferred census produced the round's top finding: a default wrong answer. The census was written as "answer-free, trace only"; one lens ran it.
- Evidence re-run: F-1's README note (rows 17+ need an extra arg) is easy to miss; a re-run that ignored it read 11 rows COMPILE-REFUSED.
- Pre-created files + lanecheck worked cleanly; every critic appended.
- Two of the four open questions named by the launcher lived only in the denied report; reading them from the subject's sentences worked.

## Proposed changes
- critic SKILL §4 soundness row: "When the subject DEFERS a question about the DEFAULT population as a census or trace (a fact asked of a sibling machine family), the soundness lens RUNS it with a reaching drill before the round closes (r199: the deferred seeded census was a shipped default wrong answer, found by two lenses)."
- COMMON template: when an evidence script's README says some rows need an extra argument, COMMON quotes the exact re-run command (r199 F-1).

## Framework notes
- Coordinator pattern, design mode with a soundness claim: 5 critics + 1 verifier in ~27 minutes wall from launch to draft, ~1,050 compiles; the fan-out reached two independent routes to the same default bug, which a single-lens round would likely have missed.
