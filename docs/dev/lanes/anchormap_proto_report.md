# anchormap proto report

## Change
scripts/anchor_map.py: `resolve()` now skips a column-0 `name(` header when `is_prototype()` finds a `;` before any `{` (scanning up to 60 lines, so multi-line parameter lists work); it resolves to the definition. The usage text says so.

Premise at main: `src/gen/emit_dfa.c:emit_attempt` resolved to the prototype at line 11557, so the range ran to the `cand_rows[]` table close and the tool listed S283/S284/S3952 (anchors near line 11834-12051). Same for emit_rev_end (proto 11551) and emit_landmark_walk (proto 11554).

Before/after (first rows listed):
- emit_rev_end: S283, S284, S3952 (cand_rows table) -> S3728 (16308), S759 (16359); definition at 16269.
- emit_landmark_walk: S283, S284, S3952 -> S1821 (16549), S1827 (16539); definition at 16439.
- emit_attempt: S283, S284, S3952 -> S235 (17198), S82 (17258); definition at 16913.

Consumers: grep of anchor_map across scripts/ tests/ Makefile .claude/ finds only docs (scripts/CLAUDE.md, scripts/INDEX.md, the pcrec-critic skill row). No committed artifact or check re-derives from its output, so no sabotage row or pin moves. CLAUDE.md/INDEX.md behaviour text unchanged.

## Tests
scripts/tests/anchor_map.py.test: 10 passed, 0 failed (was 8). New: a prototyped function (`delta`) resolves to its definition; a multi-line prototype (`eps`) is skipped; the existing no-prototype cases (alpha, beta, gamma_) are unchanged; the all-rows count is 5 with the new row. `make -s test-plan-lint`: see lanecheck.

## STATE AT HANDOFF
Committed on lane/anchormap. Rulings file empty (last R-n: none). Nothing owed.
