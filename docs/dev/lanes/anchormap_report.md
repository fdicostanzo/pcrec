# anchormap report

## Summary
Promoted the sabotage anchor map to `scripts/anchor_map.py` and applied r210's three accepted skill lessons.

## Changes
- scripts/anchor_map.py: `[--tree DIR] [FILE:FUNC | FILE:A-B | FILE]...` in, sabotage rows/pairs anchored inside out (no target = all rows; count 0 = stale); `--help`.
- scripts/INDEX.md "when:" line, scripts/CLAUDE.md Instruments entry, scripts/tests/anchor_map.py.test (synthetic tree; control: alpha vs beta targets give different rows, unrelated function gives none).
- pcrec-critic SKILL: first-unit row names `scripts/anchor_map.py` (was "anchors.py") plus lesson 2; aggregation row lesson 1.
- pcrec-architect SKILL: lesson 3 in the VOCABULARY step.

## Checks
- anchor_map.py.test: 8 passed, 0 failed. Real tree: 1778 rows with no target; `src/gen/emit_dfa.c:pick_skip_states` gives S01 and S78.
- `entry --lint-scripts`: see run output (light run only; no make test).

## STATE AT HANDOFF
Committed on lane/anchormap. Nothing owed.
