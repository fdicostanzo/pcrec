# r434: one writer for a DFA written as code (design round)

**Subject:** docs/design/dfa_engine/one_writer_design.md at 63975dfab (lane/onewriter). Read against 569c3ecb8; the build would land after lane/capu4d4, lane/jitsteps and the finisher's units. **Dispositions are RULED (main, 2026-12-30): every proposal accepted as written. F20: left OPEN; the design says what a row for one state would need ([JUMP-TABLE] follows this work, the owner agreed 2026-12-30). F16 is done before the owner reads the design; main has told him the mixed figures and corrects them.** Critic texts beside this file.

**In short.** The direction holds: the new text is much faster, its trial code gave the right answer everywhere it was asked at the default tuning, and the four machines of section 5 do run from the records. The TEXT is not ready to build from. Read literally it gives wrong matches in five places (F2 to F6), the records lack a field that today's group step needs (F1), and what unit C would write is not what was timed (F14). One revision and one re-check, no new study of whether the form is worth it.

| unit | ready? | why | its witness |
|---|---|---|---|
| A | yes, after F18 | separable; 0 movers is possible | byte identity; S4610 has to be aimed again; none for the form with lists |
| B | no | F1, F3 to F5, F7, F8: the records and rows do not give today's text | byte identity, but the corpus hardly holds the hard states: add the patterns named below |
| C | no | F2, F3, F6, F9 to F15 | two of the named sabotage witnesses cannot fail |
| D | no; fold it into C | F11: its effect arrives in C, and alone it moves nothing by default | none named |

## Lenses
| lens | model | question | caught |
|---|---|---|---|
| records | opus | do the records carry the group step, the walker, section 5 | F1 to F5, F7, F8 |
| soundness | opus | do the rules as written keep the answers; can the witnesses fail | F2, F3, F5, F9, F10 |
| evidence | opus | on which text was each number measured; can the rule say no | F12 to F16 |
| readiness | opus | units A and D, readers, order, rulings | F11, F17 to F19, F21 to F23 |
| tables | sonnet | the two form tables on every real state; growth; siblings | F5 to F7, F10, F12, F16, F20, F24 to F26 |

## Findings: the records and rows (answers)
- **F1 The group step's end has no field. FIX-NOW.** At the match's end it chooses the reading by the text's end, a last newline, or the class of the byte AFTER the match. `at_end` is one way with its bytes unread. `(?:(a+)\b|(a+))` needs two readings. Fix: the end is a small record: at the text's end, at a last newline, ways by the byte that follows. G5's "no new field" then holds for section 5's machines, not for today's. (RECORDS-1)
- **F2 "No way on" goes to the wrong target. FIX-NOW.** Section 2 sends it to `CODE_FAIL`, "no match from here on". Today dead and done are one place, and an end already passed counts. Built as written `^ab?` loses 38 of 40 matches. Fix: `CODE_DONE`; `CODE_FAIL` only where no end can have been passed. (RECORDS-4, SOUNDNESS-1)
- **F3 The order inside a state, and a write against its step, are not stated. FIX-NOW.** The end on a way is `at - 1 - k`, since the group step's writes run after the step; as `last = at`, `^a+\b` gets 18 of 22 wrong. State one order: loop, `stay_writes`, `at_end`, `at_last_nl`, `writes`, ways. `writes` before the end tests is wrong for `(?m)^[^c]*`. Say which view and which next-byte class fills `at_end` and `at_last_nl`, and give section 5's tables their end column. (RECORDS-3, -7, SOUNDNESS-2, -7)
- **F4 One name for two lengths. FIX-NOW.** The group step's loop asks the end of the range, its last newline the end of the text. Three names: position, range end, text end. (RECORDS-2)
- **F5 `to-the-end` stands before `loop-writes` and drops the writes. FIX-NOW.** `(?s)^x(?:(.))*$` needs both; its group would stay unset. (RECORDS-5, SOUNDNESS-6, TABLES-1)
- **F6 "One matcher a set, by content" can give a wrong match. FIX-NOW.** The trial shares by the bytes that must pass, but the matcher is built with don't-cares, which differ from place to place. With `--tune=-2` the trial lost 4 of 6 matches of TABLES-2's pattern. The default tuning picks exact tables, so 32 million calls did not see it. Fix: share by what the matcher accepts; a `--tune=-2` row and a sabotage row. (TABLES-2)
- **F7 `run` and "way" are not defined. FIX-NOW.** Today's runs take states that may end alike; the row says "no end", so B would move bytes. No walker state can take the row. Say whether fail, the end and the last newline count as ways: it decides 2,417 of 3,308 states. A row for no way at all is missing. (RECORDS-6, TABLES-3)
- **F8 The machine itself has no record. FIX-NOW.** Missing: class map, write lists, start list, the retry's second start list. (RECORDS-8)
- **F9 Two sabotage witnesses cannot fail. FIX-NOW.** Condition 2 on `^\w+\b` and condition 3 on `^[^,]*$` stay equal; `^\w+\B` and `^[^,]*$\n` go red. SOUNDNESS-3 has a witness for each other row, except condition 4. (SOUNDNESS-3)
- **F10 Condition 4 was never used. FIX-NOW (text).** No state of the 492 patterns has a loop that writes. Keep the condition, with the distance (`at - 1 - k`), say that no witness is known, and add patterns that reach it (`^a+(?:$\n)?`). Not the critic's invariant "the end view of an accepting state accepts": `(?m)^[^c]*` has a state where it is false. (SOUNDNESS-4, -5, TABLES-4)

## Findings: units, gate, evidence
- **F11 Copying starts in unit C. FIX-NOW.** What stops gcc from copying the search into its callers is the address tables; the flag only reports it. With the trial `rx_prefilter` is gone from `^(a)b` already. So unit D moves nothing by default, and the layout suite goes red in C (critic's run). Fold D into C. A fourth reader, `find_body_shared`, keeps two bodies out of line for a reason that is no longer true: decide it there. (READINESS-1, -2)
- **F12 Goal G4 cannot be met. FIX-NOW.** It says 0 patterns move; the gate's own list holds one that must. "About 11 %" is one family: `^(?:\d*[a-z]){2937}` grows 23.2 %. Others move the other way: `^\p{L}\p{L}\p{L}` (utf8, ucp) goes from the VM to the DFA. Fix: no corpus pattern moves to the VM; each family's largest count before and after; the lost range told to the owner. (EVID-1, TABLES-7)
- **F13 The speed rule cannot see a class that loses 10 %. FIX-NOW.** Three constructed classes of 438 to 1,008 cells pass with 1 to 3 cells "worse". All three runs also used the same five placements in memory, so a repeat repeats the luck. Fix: a rule by class (median of new less today against the twin's), instructions listed, new placements each run, a worse cell timed again before a cause is asked. The critic's "a class loses 2 cycles" did not survive new placements: median 0, though 22 of the 57 cells it named still lose a cycle or more (the twin: 7). "Slower nowhere it was measured" has to go. (EVID-2, -3, -13)
- **F14 The text of unit C was never compiled as such. FIX-NOW (a named risk with its own tests).** The trial keeps the accept table by class that the design deletes (39 patterns) and the old names; the short spelling was made by a script and only parsed. (EVID-7, RECORDS-7)
- **F15 The answers' check and one kind of text. FIX-NOW, before the night run.** The new form was asked 8,065,628 times, not 32,262,512 (four arms were summed). Groups and the long texts were not compared. The test for "one start" never fires, so 388 of the 492 long-text cells are one short call each; without them the verdict stands (1,396 to 4). (EVID-6, -8)
- **F16 Figures of two runs and two texts are mixed. DOC, before the owner reads it.** 1,607 and 5 are run 3; 23 to 15 and 78 to 39 are run 2, an earlier trial text (run 3: 29 to 19, 100 to 57). The object row is the earlier text's too. "Two complete runs agree in every verdict" is false: 289 cells differ. "The smaller text wins" points the other way: compares are smaller in 66 of the 74 patterns where the two differ. The study timed 200 records, not 4,000. (EVID-4, -5, -9 to -12, -14, TABLES-5)
- **F17 The lists of readers are short. FIX-NOW.** 18 sabotage rows for B, S4610 for A, S4090 for C, the layout suite's files, `start_readers.tsv`, `tune_return_check.py`, the lever's files, spec and comment places, the two reference-build knobs. (READINESS-2, -3, -5, -6, SOUNDNESS-8)
- **F18 Unit A: one of four comparisons is another question. FIX-NOW.** scanedge.c:613 asks "back to the chain's head", not "stays". Name the three that move, and take a cell, not a class. (READINESS-4)
- **F19 The one-writer check. FIX-NOW.** As worded it is red at once on the VM's label printer, or blind to a new spelling. Use a list of label printers by file and function. (READINESS-7)
- **F20 Machine or state? MAIN TO RULE.** The design settles in one sentence that "table or code" is asked of a machine; [JUMP-TABLE]'s row says a state, as rows of this form table, and r419 asked the design to argue it. Leaning: leave it open and say what a row for a state would need. (TABLES-6)
- **F21 to F23 DOC.** D240 is cited as met, but it speaks of generated text; the open loops are the noted deviation (READINESS-9). The reason for "after the finisher" is not true, no file function is shared; D254 is the reason (READINESS-8). The owner's question needs its gain, the possible second copy of the search, and F12's range (READINESS-10).
- **F24 Growth. FIX-NOW in the gate's list; the rest PLAN.** Linear in every family tried. A different byte set in each state makes the object 3 times larger; long rows of different loops cost gcc 2.1 times. Unlock: one shared table with a mask a set; trigger: an artifact with many sets read by table. (TABLES-8)
- **F25 DOC.** Goals 3 and 4 stand in the wrong order: section 7 treats the limit as the harder one. (TABLES-9)
- **F26 PLAN.** Say that the character-stepped, priming and reverse walks stay outside. General form not named: a chain of states that only counts (`^\w{1,500}$`, 500 labels) as one row with a counter; trigger: such a family near a limit. (TABLES-10)

**By id:** RECORDS-9 is in F1, RECORDS-10 in F3; every other id stands above.

**Patterns for unit B's gate:** `(?:(a+)$|(a+)\b|(a+))`, `(?:(a)$|(a))(\n|b)`, `(?s)^x(?:(.))*$`, `(x+)(?:abc(y+)?|(a)|(ab))`, `(x+)y*(?:a(?:b(?:c(?:d(z+)?)?)?)?)?`, `(\w*)(\W?)\b`, and finish_pops.py's.

## Probed and held
- Section 5's four machines, run by hand on up to 21,845 texts each: right, once F2 and F3 are fixed. A harder one with two readings too.
- The trial's walker against libpcre2 on 23 patterns, 194,921 calls: equal, at the default tuning. No fifth loop condition found.
- The win: better in 1,438 and 1,607 cells of 2,074; instructions a call a median 0.69 of today's.
- The rule of step 1 was committed before any timing, and its program computes what it says.
- The abi number's list is complete. D252, D210, D212 addendum 1, D77 and D254's requirement are kept.
- model.py, codesize.py and pop.py gave their recorded counts again; limits.py the same sizes.

## Freeze notes
569c3ecb8 is not on main, the finisher's units are not built. During the round main went from 69551bed2 to c977eea55 (K286 filed; known issues and journal only); the rulings, the plan and lane/onewriter did not move. The evidence critic read the lane's raw timing files in the temp root, which are not committed: the design's figures cannot be recomputed from the repository alone.

## For the guide
A speed run that is repeated to confirm itself needs new placements. A witness named in a design is run once with its plant before the design is offered. A figure in the head names its run.
