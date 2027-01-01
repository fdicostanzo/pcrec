# Findings of the critic seam, round onewab-code

## Findings

Tools (all in R/seam/): `drv.c` writes machines given as numbers through the built library; `m.py` holds an interpreter of the record written from state_code.h's words; `fuzz2.py SEED N` random records; `hand.py`, `hand2.py` records written by hand, judged by python `re`; `edge.c K` one record outside the promises each.

### SEAM-1. The record check refuses a record that the accepted design asks for: a walker state every byte of which stays
CONFIRMED. Severity maintenance (a wrong refusal under `--harness=state-records`, no shipped byte), effort S, blast radius: unit C. Defect of this change (the check is new).
- state_code.c:145-146: `if (!t->nway && (t->has_last_nl || t->writes)) refuse(w, s, "it says what a byte does and has no way for one");`
- `(?s)^a.*` is on the walker today (`kit.py emit subj '(?s)^a.*'`: `RX_DFA_SCAN "attempt"`; so are `(?s)^.*` and `(?s)^\w+,.*`). By the design's "walker's record" its second state is: stay = every byte, no way, `writes` = End(s, plain, 0) = `last = at`, `end` = DONE with the same list.
- `python3 -I R/seam/hand2.py`: with the check on, "REFUSED ... state 1 ...: it says what a byte does and has no way for one". With it off the writer's text is right on 19,531 of 19,531 texts (with `writes` set and with 0).
- Unit C would either fail its own harness arm or grow a line "no `writes` where nothing goes on", which the design's table does not have: a special case for one customer.
- Fix: refuse only `has_last_nl` without a way; `writes` there is idle, say so at the field ("not run where no byte can follow"). Broken record 8 of state_code_check.c then uses `last_nl`; the record above becomes a machine of its own.

### SEAM-2. The starts are held to nothing, and they are the part of the walker the group step has least of
CONFIRMED. Severity maintenance, effort S, blast radius: unit C and any later customer. Defect of this change: the check is new and stops short.
- `pcrec_code_start` (state_code.c:601) never calls `check_go` or `check_ways`; `check_state` is the only caller. internal.h:338 says the lever refuses "a customer's record that breaks state_code.h's promises (a byte with two ways, a jump to no place)"; `CodeStart` is such a record.
- `R/seam/edge K` with the lever on (ASan build), none refused:
  - K=2, no case and no `fail` name (the walker's machine has none by design: dead is CODE_DONE): writes `goto (null);`
  - K=3, CODE_AT_FROM with `from` NULL: writes `if (at == (null))`
  - K=4, a start in state 100000 of 4: `goto s100000;`, a write past `queued[]`
  - K=9, write list 77 of 3: SEGV in write_ops, state_code.c:267
  - K=10, two ways that both hold all bytes: written, the second is dead
- The header promises the first two in words (state_code.h:76-78) and nothing asks.
- Fix: with `w->checked`, at the head of `pcrec_code_start`: `check_ways` over each case, `from` where a case asks it, `fail` where n is 0. `refuse` needs a word for "the start" instead of a state's number. Five broken starts in state_code_check.c.

### SEAM-3. `last_nl` needs '\n' to be in a way; no word says so and no check asks
CONFIRMED. Severity: doc and check now; an ANSWER in unit C if its condition 3 slips. Effort S. BASE had the same writer logic, with one customer that keeps it (`stays_by`); the promise list and the check are new and leave it out.
- The loop runs before the last newline is asked. If '\n' is in `stay`, or in neither `stay` nor a way, the loop may run over the last newline and `last_nl` is never taken. The header's "A byte in no way and not in `stay` cannot come" makes the second case look allowed: the byte does come, through `last_nl`.
- `edge 1` ('\n' in `stay`) and `edge 7` ('\n' in nothing) both write `while (at < end && !(subject[at] == 44)) at++;` in front of `if (at + 1 == end && subject[at] == '\n')`. Not refused. The fuzzer found it by itself: `fuzz.py 1 300`, machine 130, text `,,,\n`: r1 0, by the record's words 1.
- This is the design's condition 3, the one with the plant `^[^,]*$\n`. A record check would name the state instead of waiting for a text that shows it.
- Fix: one line in `check_state`: `has_last_nl` and '\n' in no way: refuse. One sentence in the header.

### SEAM-4. "For a walker, leave a byte out" (design section 8) is not checked, and the machine has no word to ask for it
CONFIRMED that it is not there; design. Effort S. The design puts it under "Checks: Records", without a unit.
- `edge 6`: a walker state with one way, on `a` only. Taken; the text has no test at all, `at++; last = at - 1; goto s1;`, so every byte is taken for an `a`. For the group step this is right (such a byte cannot come); for the walker it is a wrong match.
- The two customers differ here in a fact of the machine, and CodeMachine does not carry it. So unit C needs ONE new field, or a check outside the writer. This is the only place where I found a field missing.
- Fix: `bool any_byte; /* every byte may come: each is in stay or a way */` in CodeMachine, read by `check_state` only, set by the walker. Now or as the first line of unit C; say which in register row 64.

### SEAM-5. An end that goes to a STATE is allowed by the types and the check, and a line writes it wrong
CONFIRMED on a record no customer gives today or in the design. Severity doc / check, effort XS. BASE could not say it (`end` was a reading); the general `CodeGo end` is new.
- `edge 5`: two plain states whose `end` is state 3: `if (end - at < 2) goto s3;` enters s3 with `at` up to one byte short of the range's end; a state alone enters it at the end.
- The same cause, for labels: `at` is not the position behind CODE_FAIL, CODE_DONE or a reading. `write_go` leaves `at++` out (state_code.c:303) and a line leaves out its whole step. The header says "The position is always `at`" (state_code.h:62), and the design's match-here customer "returns a length" at CODE_DONE: it has to take it from `last`.
- Fix: refuse `to >= 0` in `end`, `end_nl` and `end_way`; in the header: "behind a label that is not a state `at` is not the position".

### SEAM-6. The exception "'\n' may be taken out of its class into a way of its own" is wider in the header than in the code, and nobody uses it
CONFIRMED. Severity doc, nit. Effort XS.
- state_code.h:16 states it without a limit; `check_ways` (state_code.c:123) allows it only beside ONE other way, rightly: with three ways the `switch` would hold one `case` twice. `hand2.py`, record 2: refused, "a class takes two ways".
- Neither customer needs it: the group step adds whole classes, and the walker's condition 3 takes '\n' out of a class whose other bytes STAY, so no two ways share one.
- Fix: header: "'\n' may be taken out of a class that stays, into a way"; drop the exception and its line in `check_ways`.

## PROBED-AND-HELD

**The writer against its own words.** 10 seeds of 1,000 random records, each written once with `ptrdiff_t` and once with `size_t` as the position's type (the walker's): 2,672,456 answers compared (place reached and three registers), 0 wrong; no gcc warning under `-Wall -Wextra -Werror`; the record check refused none. In them: loops with and without writes, `end_nl` with writes, `end_way`, `last_nl`, `writes`, CODE_DONE, CODE_FAIL and readings in tests and in `switch`, ways that write and end, lines, '\n' out of its class, starts of 0 to 3 cases with one or several ways and writes. In the first file alone (300 machines): 2,062 states, 282 + 263 + 16 loops, 205 switches (23 at an end), 340 `last_nl`, 204 `end_nl`, 13 lines. Does it see a fault? The library of each of the 17 plants that edit state_code.c, 600 records each: 13 red. The other four: S6039 and S6042 plant the check, not the writer; S5943 turns lines off (same answers by design); S5941 (a line goes on behind a step that writes) is NOT seen by it, so that case rests on the moving suite.

**The walker's records by hand**, judged by python `re` over all texts of up to six of `a b , \n x`, both types, 0 wrong (`hand.py`; two records I had first written wrong were mine, not the writer's): `^[ab]+(?=[ab])` (for `^\w+\B`, condition 2), `^[ab]+(?![ab])` (`\b`), `^[^,]*$\n` and `^[^,]*$` (condition 3), `(?m)^[^b]*` from every start (several ways by the byte before), `^(?:\n(?m:^))*`, `^(?:\n(?!\Z))*` with and without condition 4's `stay_writes`, `^a*(?!\Z)`, `^ab,\nab`, ends one byte back on the ways of two states in a row (`^a(?:b(?=,)|(?=b))`; a distance is only another constant in a list, and constants from -2 to 2 were in the random lists), a way that writes and ends in a `switch`; `\Ga|^b` and `\G\ba|b` over 513,916 (text, search_from, start) triples each. `^abcdef` was done as `^ab,\nab`.
**Section 5.** Both tables: 0 wrong of 19,531 texts each, all registers. The two-register list (`r1 = r0; r0 = at - 1`), a constant (`seen = 2`) and a saved position are PCREC_MO_REG / CONST / POS cells the writer prints; all three kinds were in the random lists. No field is missing.
**Section 2 and 3, row by row.** Records and enums as designed; tables have the designed rows, order, `when`s and ties (test: the second; `switch`: the first). Start folding: from the last case back, both with one way, as designed. "One start, no loop", `start_max`, the candidate jump and the K50 `continue` are around the writer, in the customer's text. Shared matchers: `test_of` is the one place that names a matcher, so a memo there serves both customers without a new record.
**Differences from the design.** `pcrec_code_open` takes no scope: its memory is the attempt's arena's, stated in the header; four arrays of ways and the queue, small; harmless. `run` has no row in `way_forms[]`; the file head says why.
**One text budget.** The customer looks at `b->len` between two `pcrec_code_next` calls; the walker can do the same. `defs` is not in that sum; BASE had the same.
**What crosses the seam.** Down: names of ends, registers and labels, numbers, sets, one callback. Up: `failed`, `done`, the readings, `defs`. No C text of a state. Fixed and only half said: the byte array has to be called `subject` (the header names only `at`), and `s<n>`, `end<v>` are labels of the function, so one function holds one machine. The callback is asked twice for a state a line looks at, so it has to give the same record each time; both customers do; not said. Nits.
**A family of three?** vm_stmt.c's records and these share the control text (label, `goto`), not the question: a VM statement is printed in the order it is built and carries value text; this one is asked by state and chooses a form. Row 63 already records that tie with its trigger, X-0; I would not pull it forward. The table scans answer "which form for a machine" (row 65, [JUMP-TABLE]). The general form that unlocks more is SEAM-4's fact on the machine; trigger: unit C.
**D254, D255.** D254 asks that writes on a step, a position saved past an end and more than one start fit without a remodel: shown above. D255 item 1 (three units, A and B move no byte; C as planned) and item 4 (nothing combined is built): the code agrees. SEAM-1 is the one place where the code as built would make C depart from the accepted table.

## End

CRITIC COMPLETE
