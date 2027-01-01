# onewriter3: review r436 answered in the one-writer design

Lane onewriter3, 2026-12-30, on lane/onewriter, base 57c382d3d. Nothing under `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed; nothing was timed. Design: `docs/design/dfa_engine/one_writer_design.md`, revision 3, PROPOSED, no build go. Evidence: E2 = `onewriter2_evidence/`, E3 = `onewriter3_evidence/`.

## Answer
G1 to G12 are answered in the text, and no fix changes the text the trial wrote (G7 would have; R-2 ruled the words follow the trial). The sweep for G2 found three more suites that would go red, and G1's check found a condition the review did not name.

| id | where | how checked |
|---|---|---|
| G1 | 2, the group step's record | a second compiler whose record is written from the words alone (`mk_words.py`, `words.diff`): 0 texts moved in 12 populations at both tunings, the corpus also by default. Controls move: revision 2's row 135 of 438 (the critic's count), ways reversed 228 (`words.txt`) |
| G2 | 9 | below |
| G3 | 8 | `ana.py gate`: the committed rows pass (13 cells +0.87, limit 1.5; 14 cells -0.12); 2 cycles planted on the 13 and 1 on the 14 are each refused (E2 `gate.txt`). The frozen verdict still comes out byte for byte |
| G4 | head, 7 | one statistic, the table by engine; the two full runs recomputed from the cells (E2 `by_engine.txt`) |
| G5 | 11 | the worst range first; the loss in the brief's words |
| G6 | 2 | the order reversed moves 228 corpus texts; a list without a case is `goto` `CODE_FAIL` |
| G7 | 2, 11 | R-2 (a): unit C's text from the words, 0 of 492 moved; every pair of neighbours would move 19, all with `\G` (`words.txt`) |
| G8 | 9 | two lists, 13 and 5, as the review counted the anchors |
| G9 | 3, 8 | text |
| G10 | 3 | rows counted in shipped text, by customer (`shipped_rows.txt`); `with-the-way` is 0 for the group step. One utf8 artifact differs from the trial's, because the counting marks themselves cross a size limit |
| G11 | 4 | text |
| G12 | head, 7, 10 | `samecode.txt` (984 of 984 walker artifacts and 2,421 of 2,421 group steps: object code the same), `load.txt`; "an early return" struck; `front2.py` takes its paths from arguments (parsed, not run: it times) |

## G2: what was asked
`readers.py` compiled 12,440 strings of 3,858 files under tests/ and scripts/ on both texts and asked every search string of a file on its own patterns (`readers.txt`). A script that builds its pattern at run time is seen only through the corpus; the corpus's stamps do not move.

- **New, not in the review:** the size witnesses in `run_prefilter_tests.sh` (T2 forced-on), `run_core_tests.sh` (r418 F2) and `run_compound_unit.sh` (`walk-faults`); also `one_pass_caret_check.py`, and two shapes of `moving_check.py` that would find fewer.
- **New witnesses, run on both texts** (`witness.txt`): `^(\p{Xwd}{1,12})?$`, `(?:^|\s)(\p{L}{2,12})\d\p{L}+`, 21 groups, `{11}`. The last two have no room: one count more or fewer fails. They are to be asked again at the build.
- **What the suites read instead** (`read_instead.txt`): the fold check finds the same artifacts as today, 0 disagree; gstart 17 patterns, as today; `match_here.py` needs lower floors for one form (112, today 168).
- `fallback_forms.py` with lowered limits, on both texts: no refused default (118 limits asked, floor 115). Close to its floor.

## Not done, and worth knowing
- The document grew: 338 to 360 lines, 15 % more words, from the reader rows, the table of runs and the group step's end. I cut what I could of my own text; more would take out what r436 asked for.
- The replacement greps were run by my script, not inside the suites.
- `onewriter3_rulings.md` is git-ignored and stands only in the worktree.

## Patterns for the suite
`^(\p{Xwd}{1,12})?$` and `(?:^|\s)(\p{L}{2,12})\d\p{L}+` (utf8), as size witnesses in unit C.

## STATE AT HANDOFF
Rulings read to R-2. Both borrowed trees returned. No process left. Next: main checks the design against r436 and puts `walker-build` to the owner.

OWED: none
