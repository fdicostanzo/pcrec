# fix-induced, r436

## Findings

(working: read sections 1-11, both trees, r434; model from the words in progress)
(progress: an independent Python model written from sections 2 and 3 agrees with today's text on 108 walker patterns, 792,803 calls; variants of the group step taken from the words are being compiled)

No wrong answer follows from the words of sections 2, 3 and 5. Three texts would send a builder wrong or mislead him (FIX-1 to FIX-3); FIX-4 is two small gaps.

**FIX-1. The group step's end does not say what an unset reading is.** CONFIRMED. Severity: maintenance (unit B's gate goes red; answers held). Kind: wrong or missing rule. Section 2, "The group step's record": "`end` | the one reading, where all of `read[]` agree; else `read[ncls + 1]` with `end_nl` = `read[ncls]` where it differs from `'\n'`'s, and `end_way` = `read[class]`".
- `read[]` holds -1 where no match can end. Today's `write_end` (emit_finish.c) skips those before it asks whether all agree, sends `'\n'`'s class to `read[ncls]` where it has no reading of its own, writes `end_nl` only where both are set, and turns a chosen -1 into the trap. None of the four is in the text. `CODE_READ - v` with v = -1 is -15, which is no code at all.
- Input: `v/a.c` and `v/b.c` in my scratch are the trial's emit_finish.c with only this row changed to the words, built by gcc against the trial's library; `v/cmp.py` compares whole artifacts with today's, `--engine=dfa`.
- Observed, "all agree" with -1 counted: 135 of the corpus's 438 artifacts with a group step move, 681 of 693 of `family`, 11 of my 17. Example `(a+)(b*)(?:\n(c)?)?$`: `if (at == subject_length) goto end0; goto end0;` for today's `goto end0;`. Expected by unit B's gate: 0 movers.
- Observed, the `end_nl` and `'\n'` part alone: 1 mover, `(?:(a)$|(a)(?!\n))`.
- Answers: 17 patterns with the first variant and 5 with the second, no call differs from today or libpcre2.
- Fix: add "a reading of -1 (no match ends here) is left out: of the agreement, of `end_way`, of `end_nl` (both have to be set); `'\n'`'s class takes `read[ncls]` where it has none; a -1 that is still chosen is `CODE_FAIL`."

**FIX-2. The "uses" column "group step" does not count the group step.** CONFIRMED. Severity: doc. Kind: text. Section 3: "Uses: the walker's 492 patterns / the group step in E's `rows.txt`", and `with-the-way` "219 / 158".
- `with-the-way` needs a way that goes to no state. Every way of a group step goes to a state (`step_go` of finish.inc, `t->tr[cell] >= 0`), so its count there is 0 by construction, not 158.
- Cause: rows.py counts every row line the compiler prints, also from bodies it throws away and from walkers that `--engine=dfa` brings in. `(?:\Aa|b)+` prints 2 `after-writes`, 1 `with-the-way`, 1 `loop`; its artifact (`RX_DFA_SCAN "unanchored"`) holds no such text and no `__groups`.
- Command: `rows2.py`, `labels.py` in my scratch. Corpus, `--engine=dfa`: 4,647 artifacts with neither a walker nor a group step give 2,527 counted states. The 390 with a group step and no walker hold 7,694 group states; the counts say 7,752.
- The walker's column has a little of it too: over the default artifacts with a walker 3,679 states are counted and 3,542 written (repeated corpus patterns included).
- What it misleads: a builder of B looks for a row the group step cannot take, and the use counts of the rare rows (`loop` 531, `tested` 164) are too high: in the 448 artifacts with a group step and another scan (corpus and the three named lists) I count 124 and 7, discarded bodies still included.
- Fix: count rows by customer and only in the text that is shipped, or read them off the artifacts; print the column again, with 0 for `with-the-way`.

**FIX-3. The dropping rule and the trial differ.** CONFIRMED. Severity: size (one line of text). Kind: text. Section 2, "The start": "A case is dropped where it and the next one have one way each and the same go."
- Input `(?m)(?:^|\G)[ab]*$`: "at 0" and "at `search_from`" both go to s1, "elsewhere" has two ways. By the words "at 0" goes. The trial writes `if (at == 0) goto s1; if (at == search_from) goto s1; ..`, because `pcrec_code_start` looks only at the last two cases and stops at the first pair that differs.
- The words are right: a start at 0 means `search_from` is 0, so the second test catches it. My model built from the words drops it and answers as today does on every text asked.
- So the text of section 2 is not quite the text that was timed. Fix: keep the words, say why the drop is safe, and have the build look at every neighbouring pair; or say "the last cases only".

**FIX-4. Two small gaps.** SUSPECTED, severity: maintenance, kind: text.
- Ties are settled by "the second" and "the first" (`way_forms[]`), but the order of the ways is not stated. It is the order of the first class of each way, with `'\n'`'s own way last (`pcrec_code_add`, walker.inc). Another order swaps the test and the default on a tie and moves bytes in unit B. Would confirm it: a build with the ways reversed.
- A start list with no case is not defined. Today's `write_start` and the trial write a jump to the trap (`CODE_FAIL`). I have no pattern that reaches it. Fix: "a list with no case is `CODE_FAIL`."

## PROBED-AND-HELD
- **The walker from the words** (`model.py`): record, start list and the form tables written from sections 2 and 3 alone, over the classes, targets, accepts and seeds printed in today's C, against that C's own arms. 108 patterns (59 of mine, 49 of hard.py's), 400 states, 792,803 calls, 162,804 matches: 0 differ. Condition 4 used in 7 states, `'\n'`'s own way in 13, `run`, `only`, `tested`, `with-the-way` all taken. The model can fail: without condition 3, 3 of my 59 patterns differ; without condition 4, 4.
- **The trial on my own patterns** (`pats.txt`, 63: `^`, `(?m)^`, `\G`, `\b`, `\B`, `$`, `\Z`, `\z`, lookahead at an end, lookbehind at a start, empty matches): today, trial and libpcre2 equal, at the default and at `--tune=-2`. 4 of the 63 take another scan.
- **utf8**, 12 patterns at both tunings, 7 again with ucp: no answer differs. Refused, so not asked: `^\X*?$` in all three runs, and 3 more with ucp.
- **The group step on my own patterns** (`groups.txt`, 17, several readings at the end, last newline, case folded): equal at both tunings.
- **Section 5 by hand** (`sec5.py`): the two tables, the several-starts step and the saved position, each on 21,845 texts against python `re`, all groups: 712, 5,724, 1,884 and 5,334 matches, 0 wrong. The one-start table's `last_nl` and `at - 2` are right.
- **Readings of the words that move nothing** (all populations of ident.py and my 17): a start's list given as 0 where nothing it writes is read; "differ in state or list" asked after that; the kit told one place for a loop with writes instead of two.
- `stay` from `regs.incell` where `regs.loop` is -1: safe, the arena's memory is zeroed.
- `at++` left out: only where the way writes nothing and goes to no state, so nothing reads the position. `at - 1` in a start: never at 0, "at 0" is only dropped into a case with one way.
- Not probed: find-all as a loop, a compound's walkers, unit B's gate beyond ident.py's populations.

## Closure
| finding | state | the sentence that answers it | what the fix added that is wrong |
|---|---|---|---|
| F1 end has no field | answered | "`end_way` .. by the byte that follows"; "`(?:(a+)\b\|(a+))` needs `end_way`" | the row that fills it does not say what -1 is (FIX-1) |
| F2 "no way on" to the wrong place | answered | "to `CODE_DONE` where an end may have been passed, to `CODE_FAIL` where none can have been" | nothing |
| F3 order, write against step, section 5's ends | answered | "in the order the state is run"; "A step comes before its writes"; the `end` column | nothing |
| F4 one name for two lengths | answered | "two names; the position is always `at`" | nothing |
| F5 `to-the-end` drops writes | answered | rows `all` and `all-writes` | nothing |
| F6 matcher shared by content | answered | "shared where the interval list given to the kit is the same" | nothing |
| F7 `run` and "way" undefined | answered | "'No way on' is a way"; "The end and the last newline are not ways"; *Plain*; row `only` | the uses column (FIX-2) |
| F8 no record for the machine | answered | "**The machine** (`CodeMachine`)"; "a second call with its own list" | a list with no case (FIX-4) |
| F9 witnesses that cannot fail | answered | section 8: condition 2 `^\w+\B`, condition 3 `^[^,]*$\n` | nothing; the round's re-run had all 16 plants red |
| F10 condition 4 never used | answered | condition 4 with `at - dist - 1`; witness `^(?:\n(?m:^))*` | nothing |
| F14 unit C's text never compiled | answered | "Its text was written by a trial compiler for all 492 corpus patterns" | one start list differs from the words (FIX-3) |
| F15 the answers' check | answered | "calls that differ from today's text and from libpcre2, all groups: 0"; check.txt gives calls an arm (8,061,492) and long texts by themselves | nothing |
| F18 one of four is another question | answered | "**stays**: it asks 'back to the chain's head'"; "A **cell** .. not a class" | nothing; the lines are scanedge.c 468, 514, 595 (move) and 613 (stays), and emit_dfa.c has three callers |
| F24 growth | answered | section 6's rows of different sets and loops; section 11 "one table with a mask a set" | nothing |
| F25 order of goals | answered | G3 is the engine, G4 the speed | nothing |
| F26 walks outside, a counting line | answered | section 11's two rows, each with a trigger | nothing |

## End
CRITIC COMPLETE
