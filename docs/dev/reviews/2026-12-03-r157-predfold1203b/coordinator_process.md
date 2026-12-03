# r157 crit-predfold1203b — coordinator process notes

## Timeline
- 10:1x setup start (.coord/start); shared clone R/tree at fe46abdd4; model re-run green (9 checks, 0 failed), plants s1..s9 each red on their own check; denied files git-rm'd from the clone (3 present, 3 absent at the freeze); model re-run green again.
- 10:20 setup end; drift check: lane/pred-rev28 53442aea6 -> b9af2b3e7 (journal: "r157 round launched", denied path only).
- 10:2x four critics launched in one message, background, unnamed: rul (opus), ex (sonnet), grid (opus), gen (opus).
- All four returned in the launch turn ("ended without delivering a report through SubagentHandback": expected for nested agents); every findings file complete with CRITIC COMPLETE, every lanecheck .done present. Durations: ex ~4.3 min, rul ~6.2, gen ~8.7, grid ~10.8.
- Verification inline (all quote/sentence claims; grid's mutation outputs read from grid/mut/drive.out). One correction: grid counts Q3 as survived; drive.out says HARNESS (anchor missing), so 23 survived, not 24.
- 10:3x hand-back drift check: none. Draft written.

## Per lens
| lens | raised | verified | severities | overlaps |
|---|---|---|---|---|
| rul | 9 + ruling table | 9 HOLD (RUL-7 a judgement on "symbol") | design 4, doc 4, nit 1 | RUL-3=GRID-1; RUL-4/8=GRID-3; RUL-5~GRID-4 |
| ex | 2 | 2 HOLD | doc 2 | EX-1~GEN-3 |
| grid | 8 | 8 HOLD (GRID-7 Q3 PARTLY) | design 3, maintenance 4, doc 1 | as above |
| gen | 7 | 6 HOLD + GEN-7 analysis NOTED; GEN-3 suspected sub-item unverified | doc 4, design 3 | GEN-6 (b) ~ GRID-6 W4 |

## Process observations
- The four-lens set had no idle lens; the two overlaps (A1, A2) were reached from different sides (ruling pair vs grid cell), useful as confirmation, cheap at these durations.
- ex (sonnet) finished first and clean; its sub-part (b) found nothing in answer lines because the stale `date` programs lived in details PROSE — gen found the same population from the census side. The RECLASSIFICATION rule's "printed line" wording steered ex to answer lines.
- The drill-ownership block in COMMON worked: each lens noted "seen, for <lens>" instead of duplicating (rul flagged GEN-1's population, gen flagged the label-scope cell for grid).
- grid's own copy of the model with ONLY= and MUT_DOC switches made 48 mutants cheap (~11 min total); handing that driver to the fix lane is the obvious acceptance gate.

## Proposed changes
- predicate_rounds.md, three lines (review.md "Lessons" 1-3).
- COMMON template (predicate rounds): the RECLASSIFICATION drill names "printed answer lines AND program text in details readings / parked restated rules" so the examples lens covers prose programs too (motivation: EX-1 vs GEN-3).

## Framework notes
- A design round over a fold whose evidence is a single fast model (~15 s) fits the coordinator pattern at its cheapest: setup ~8 min, critics 4-11 min, inline verification ~5 min; no verifier agent was needed because no finding rests on a crafted run beyond the critic's own recorded outputs.
