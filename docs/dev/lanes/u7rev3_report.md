# Lane u7rev3: revision 3 of the exact-span row design (`A & B`, `A & ~B`, [CHECKERS] U7)

2026-12-21, opus. Input: `docs/dev/reviews/2026-12-21-r272-u7span3.md` (H1 to H13), rulings R-1 to R-3. A text pass; nothing under src, cli, lib, memfn or tests changed.

## Summary

- All 13 findings are carried out; none was found wrong.
- The census is recorded as run: `three` 3 of 20, `many` 8 of 13, so STOP until [DFA-WIDE-STATES] reports. Lists, limits and verdict rows are as frozen. The document, checkers.md, the two CLAUDE.md
  files and the summary no longer call it open.
- The reach half is 23 of 38 (15 refused, 11 by the flag row) with the three missing programs; its verdict does not move.
- The observation about the leftmost-search machine is in, marked as made after the data, with the design question it raises. My re-reading of the output adds two limits to it (Open points).

## Findings by id

"Re-run" = I ran it in this lane; "read" = I read the code, the record or the output.

| id | what was done | check |
|---|---|---|
| H1 | row 2 and its note compare at the start of the first operand and at each `&`; `(?i)(?:(?-i)a.&ab)` is in U7b's tests; the plant that drops the rule names both witnesses, and a new plant drops only the first comparison | read `pcrec_modport_optrun` (writes the state in place), core.md line 2814; re-run in libpcre2 on `aB`: left operand matches, `ab` does not |
| H2 | facts about the text from the left operand, facts about which constructs are present from every operand; rows 9 to 11 tested in a filter; one plant | read `forces_captures` (select_engine.c) and facts.def |
| H3 | a bare flag lasts to the end of the enclosing group; the bracketed form shows grouping only; one test in U7b, one in U7d | re-run in libpcre2 on `C`: `(?:(?i)b)\|c` none, `(?i)b\|c` (0,1) |
| H4 | outputs committed under `span/out/rev3/`; result, verdict column and observation written | read every line of `census.txt`; `cells.py tally`: 3 of 20, 8 of 13 |
| H5 | the message says "on each part that needs it, operands included"; both examples in the note | re-run in libpcre2: `ID-blah` (0,7) before, none after; `(?m)^\d+$` (2,4), `^(?m:\d+)$` none, `(?m:^)(?:\d+)(?m:$)` (2,4) |
| H6 | the start state is the one after the leading `(*..)` options (R-1); one test | read mod_ucp.c; re-run: pcrec and libpcre2 both refuse `x(?:(*UCP)\w)` |
| H7 | row 4 gives no "write it out" advice for a recursive call; tested both ways | re-run: `(a(?R)?b)` and `(?:ab)(?R)?` are refused under `--engine=dfa` |
| H8 | row 10 names a lookaround that holds the `&`; both ctxnode.c helpers answer no; two tests | read both helpers |
| H9 | "five lines count to 30 or more", with which three were over | read census_family.txt and the output |
| H10 | three lines added; six compile errors and one constant test named as left out; every count updated | read the lines; a search of both documents for unlisted `&`/`~` programs found no others; `cells.py programs`: 38 programs, 0 of 18 wrong |
| H11 | a hand translation is defined; five of the eleven flag programs can be rewritten today | re-run: those five and the rewritten 2069 give the printed answer in all three arms; 2567 and 2809 do not |
| H12 | `cells.py census` prints a tally line per group; new `cells.py tally FILE` | re-run on the committed output |
| H13 | about 167,000; 17 printed answers and one inferred | arithmetic; read core.md lines 2556 and 2809 |

## Checks run

- `cells.py programs census_programs.tsv`: 38 programs (23 work; refused by row 1: 1, row 2: 11, row 9: 2, row 10: 1); 18 run, 0 wrong. Output in `out/rev3/programs.txt`.
- `cells.py check census_family.txt`: 20, 13 and 6 programs parse. Only its header comment changed since d769ccabd.
- `cells.py tally out/rev3/census.txt`: three 3 of 20, many 8 of 13, report 2 of 6.
- `make -s test-plan-lint`, `test-doc-lint`, `test-spec-history`, `test-claudemd-size`: all green ("checks failed: 0", or 29 passed for the size check).
- `python3 -I scripts/summary_lint.py --drift`: one drift left, `pred_mapping.md` on from_main.md, not this lane's ("drift 1 summaries, 0 fresh expired, 0 red"). `checkers_lookaround.md` updated and re-verified.
- NOT run: the size half again (its committed output is the manager's run; the edited `census` command ran on three small lines only, and prints its tally); `run_all.sh`, since the model did not change.

## Open points

- H12 asked that verdict row 1 also cover a run that does not finish; R-3 says to change no verdict row. The row's outcome is unchanged; the sentence stands in its "what was found" cell.
- The observation holds for the 9 programs in the two deciding groups. JSONL 8, reported without a verdict, passes 32,000 states with no length filter and has a large match-here machine (17,473 states).
  And two of the nine match-here machines (8,649 and 4,542 states built) are past today's 4,096 for that optional machine. Both are in the text.
- After the study: whether the search can run without the leftmost-search machine is listed under "Questions open" as this design's own question. No owner question was decided or added.
- The [CHECKERS] plan row still says "toward U7 AHEAD of further optimization" and does not mention the STOP; that row is the manager's.

## STATE AT HANDOFF

OWED: none

Complete. Branch lane/u7rev3, committed, not pushed. Rulings file: last entry applied R-3. Next: [DFA-WIDE-STATES]'s report.
