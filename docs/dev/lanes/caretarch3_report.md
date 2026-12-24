# Lane caretarch3: revision 3 of the `^` architecture note

## Summary

- Note: `docs/design/caret_scan_arch.md`, DRAFT revision 3, still at T = 2445eaca0c3335d18cd9cc05e3d5534e37322da8. G1 to G9 of review r332 are in, and D229. No edit in src/, cli/, lib/ or memfn/src/; the trial compilers were used, not changed.
- The review's figures repeat on its own trial: 254 and 155 times, 1.8 on a CSV, 4.8 on blank lines, median 1.27, 29 and 10 of 54. With its two cures in, which is what the note now describes, K199's pattern costs up to 288 times (171 on prose). The stop rule on numbers did not fire.
- **Three things for main.**
  1. D229's "a pattern that today skips by a fixed text keeps today's search", read as written, covers 20 of the 54, the question's own example `(?:^|\s)foo(?:\s|$)` among them. Only K199's pattern loses heavily; the other 19 cost at most 2.55 times. The note keeps the review's narrower wording ("and would read everything").
  2. That rule may need a new row in the scan-choice table. The note adds none: it is design item 8, as G4 was ruled. The cost comes from the ordinary scan's backward pass, which reads past the place the fixed text gave. The same cost exists today without `^`: `(?<=key=)[a-z]+[^#]*d(?:$|\b)`, 7.8 million instructions on 256 KiB. A nearer floor there might make the row unnecessary; not tried.
     If the rule keeps K199's pattern, 53 patterns move, and that pattern's own quadratic text stays.
  3. The floor in the price script also hid losses in the line-start table under (b), which the review did not re-run. Worst text: 646, 465 and 230 times at the largest, where revision 2 had 8.65, 5.34 and 5.50. It strengthens "line starts stay" and matters for U-B.

## Findings answered

- G1: fixed. The tree-level bound answers `attempt` for a one-attempt compile; three witnesses; "right answers, and cheaper" is gone. The oracle plants the pattern's own matches and sets K243 apart by witness only; it goes red on revision 2's trial and is clean with the cure.
- G2: fixed. The fallback comes before every rung that refuses, changes the engine, declines the look-around DFA or drops a prefilter, whatever option forced the engine. The gate has the three further losses and the witnesses; all hold with the cure.
- G3: fixed. A1 needs its own bit; both controls are in; the note says what the remodels-only run did not test.
- G4: fixed. `price.py` keeps the cheap texts and prints both instruction counts, with revision 2's figure on its own line. Answer 2, P-10 and the owner text use the new run. Design item 8.
- G5: fixed. The corrected text is in, marked answered (D229); no question is open. One figure differs from the review's text: utf8 size median 1.20, not 1.18, because the cure changes K199's artifact.
- G6: fixed. `line-start` asks for the newline. Not run: the trial still tests for one byte, and the corpus has no such pattern.
- G7: fixed. The 18 rows in `fit_rungs[]` re-read with `scripts/anchor_map.py` on T; S1160 is re-aimed; `a1_reads[]` is no longer called a check.
- G8: fixed. The table's inputs are listed, the memo key is site S22, S5 is limited to attempt machines.
- G9: done. The "absent" part goes to the look-around item (D168 addendum 4); both S19 witnesses are in.
- R-2: design item 6 says how a user learns that the switch would help.

## Checks run

| check | result |
|---|---|
| drill, 6,520 patterns, both encodings, cured trial | revision 2's files, but for the line of K199's pattern |
| costs, 54 patterns, both encodings | byte: median 1.27, 29 over 1.25, 10 over 2; utf8: 1.23, 25, 9 (the review: 1.23, 24, 9) |
| libpcre2, `ordinary` | 95 patterns / 444,454 questions (byte), 96 / 443,682 (utf8), 0 different |
| libpcre2, refusal lifted, `(*UCP)` | 96 patterns, 442,622 questions, 0 different |
| control: the same on revision 2's trial, byte | red on K199's pattern, match-here only |
| limit witnesses | cured trial: 0 losses; revision 2's trial: 6 |
| doc lints: plan-lint, spec-history, doc-lint, claudemd-size | all pass |

One cost row in utf8 reads "different", as in revision 2: today's VM gives up on K199's pattern, the trial finds the match.
Not checked: no timing, no test suite. The numbers of P-1, P-3, P-6 and P-8 are revision 1's; the remodels-only drill and the 620 generated patterns are revision 2's and the review's.

## State at handoff

- Branch lane/caretarch, committed, main merged in at aea2c14ee, not pushed. Last ruling applied: R-2. No run is owed and no process of this lane is running.
- Evidence: `docs/dev/lanes/caretarch3_evidence/` (`run.sh` repeats all of it in about three minutes).
- Next: main reads the diff and marks the note ACCEPTED.
