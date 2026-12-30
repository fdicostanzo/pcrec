# worth: findings

## Findings

### WORTH-1 (design; CONFIRMED by reading) Unit 1 is part of phase 3, and the owner has not granted phase 3
`decisions.md` D234 addendum 3: "**Not granted:** phases 3, 4 and 6, and the character DFA's build. Phase 3 is asked for with that DFA." The ORDER block of `choice_join_plan.md` says the same: "phase 3 rides with the character DFA (D235), its first customer, since it mends nothing today (D77: build at a need)". The design's header calls itself "Phase 3 of choice_join_plan.md", its section 8 puts unit 1 "with unit 0 or right after it", and it quotes neither sentence. It argues against the ORDER's REASON (section 4: one hole exists), which is fair, but the hole goes with unit 0 without any table.
Change: section 8 says that units 1 to 3 need the owner's go and that D234 addendum 3 ties that question to D235's build. Effort: 2 lines. Blast radius: the build order.

### WORTH-2 (design; CONFIRMED) A test with no table finds the hole; the table adds no known find to it
**Recommendation: unit 0 now; in place of unit 1 a small "asked again" test; the table waits for the build that needs it.** If units 2 and 3 never come, unit 1 must not be built at all: it would stay a second statement of the rows' conditions (WORTH-3).

The test: one compiler with lowered limits, a sample of patterns that hold a counted repeat, each compiled by default and in three other forms (`-fno-prefilter`, `--engine=vm`, `--unroll=1`), the limit put 400 bytes above the smallest, and a line for each default still refused. Ran as `worth/small.py`:

| run | compiles, time (one process) | found |
|---|---|---|
| `small.py ask_L1 130 1` (400-element DFA budget) | 641, 13.2 s | the K278 hole in 11 refused cells (6 patterns); 4 cells of `--unroll=1`, by design (`limits.md` §8a¶5) |
| `small.py ask_L0 60 2` (byte limits only) | 288, 4.9 s | the hole in 2 cells (1 pattern); 4 cells of `--unroll=1` |
| `small.py both_L1 60 1` (with `trial.diff`) | 294, 11.5 s | 0 |

| candidate | K177 | K179 | K207 | K278 | lines (estimate, or as run) | run time | what it leaves open that the table closes |
|---|---|---|---|---|---|---|---|
| **A. the asked-again test alone** | yes | yes, if a default that is refused is asked too (WORTH-4) | seven nested `{7}`: yes, same condition; five: no, the `--unroll=1` excuse hides it (its old refusal named the option); `run_size_term.sh` 3d holds it | yes | about 60 | about 10 s of build and 13 s of one process; less in parallel | a cell nobody filled is seen by a run and not by the build; it names a pattern and not the row |
| B. ask every row again at `refuse` as if no other had fired (`worth/askagain.diff`) | no: the row was absent | no | no | yes, all 13 cells, and it names `drop-prefilter` | 16, run | none beyond the traced runs | an absent row; an exclusion that is not about history |
| C. a sentence in `src/core/NOTES.md` for whoever adds a row | no | no | no | no | 2 | 0 | everything; it holds nobody |
| D. nothing until [CHAR-DFA] | no | no | no | unit 0's own tests | 0 | 0 | a new hole of the class until then |
| E. unit 1 as designed | by the design's claim | needs unit 3's column, by reading (WORTH-4) | the same | yes, by its claim | 190 | not stated | |

A is chosen over B because it shares nothing with the rows. B is a cheap addition if a name for the row is wanted; it is not needed for the verdict. A's home is `tests/codegen/run_fallback_table.sh`, which already builds lowered-limit compilers. One excuse is needed: a cell whose smallest form is `--unroll=1` and whose refusal names that option (seen on `b+(?:(?>(k?))(?:\1)+){2}\1`). Floors: number of tight cells asked (121 here), and K177's, K179's and K278's patterns by name.
Effort: small. Blast radius: one test script.
Not tested: other holes than these four. The sample holds counted repeats only; 45 patterns of the whole population gave 23 tight cells and no hole. A sample over lookarounds would also meet the design's group of 975 cells (`decline-product` first, by design) and need an excuse for it.

### WORTH-3 (design, maintenance; CONFIRMED by reading) Unit 1 alone is the second mechanism the plan forbids, and a second home for a column the accepted STATE-CODE note already places
1. Plan section 7, R6: "every phase deletes what it replaces in the same change". R5: "no second walk is written". Unit 1 is 190 new / **0** deleted, says "The rows' own conditions stay", and its check "walks the table once more". Fourteen things get a "present" and an "off already" test beside the same tests in `fit_*_applies` (compile.c 1537 to 1849). Until unit 2 they can drift, and the design's section 12 says that a wrong "present" blinds the check.
2. D124: "with ONE table/record per question for the whole artifact". `docs/design/state_code_arch.md` (accepted, r419) puts the same question elsewhere: "a late 'no' strikes the row and names its way back: a column, stated beside the condition. That is phase 3 of the ties." Its unit R (no build go yet; the plan row names it as next on [STATE-CODE], before [ENG-TDFA] T3) has that column ("a late 'no' goes to") for six rows of who finishes. The design does not mention the note, STATE-CODE or unit R (0 hits). Two of its things, the DFA engine and the split, and its moving-groups line are rows there.
3. The two documents also disagree on the customer: the note says "Phase 3 can take the group step as its first customer"; the design's section 7 says it is no reason to build. The design argues it better (the row for it exists), but one of the two texts must change.
4. Collision: lane K278 is editing the prefilter's condition now, and unit R will rewrite the split's condition. Unit 1 written between them restates both and is edited twice (D153: a row on a site under remodel waits for the remodel).
Change: section 5 names unit R's column and says which of the two tables holds the DFA engine, the split and the group step. Blast radius: which file the next engine's builder edits. Effort: a paragraph now, a double table later if not done.

### WORTH-4 (design; CONFIRMED by run) The design's own lowered-limit sweep does not find K179, nor K207 by its cause
`ways.py`'s `one()` on the compilers from before each fix (`worth/old.py`):

| compiler, pattern | result |
|---|---|
| `pre_k177_L0`, `[ab]*a[ab]{13}c?d?e?f?` | HOLE, `--engine=vm` 28,562 bytes: found |
| `pre_k179_L0`, `a\|b` in six nested `{41}` | `NODEFAULT`: dropped from the count |
| `pre_k207_L0`, `ab\|c` in seven nested `{7}` | `NODEFAULT`: dropped |
| `pre_k207_L0`, the same in five | HOLE, but for `--engine=vm` at 14 MB after `sel1-collapse`; `--unroll=1`, the form that fits (37,485 bytes), is never asked |

Cause: a default refused even with the size limits out of the way is returned as `NODEFAULT` and nothing more is asked, and the list `UNR` (`--unroll=1`) is defined and never used. The design's runs put 527 and 547 patterns in that bin and section 6 does not say so. The plan's `holes.py` asked exactly those. So section 9's test, as described, guards only the byte limits. K179 arrives with the label `other` (kit `rows pre_k179`), and in unit 1 the limits' column that would say otherwise is missing; by reading, check 2 is then silent as well.
Change, whichever form is built: a default refused for a limit is asked again in the other forms too. Effort: about 5 lines. Blast radius: the test.

### WORTH-5 (design; CONFIRMED by run for the refusals, SUSPECTED for the table) Check 2 as written goes red on patterns that compile, form (b) of unit 0 included
Section 6: check 2 "runs on every refusal of every traced run". A compile refused at one dial position goes on to the next, and each position ends in its own `refuse`. `(\p{L}{1,160}) \p{Lu}` and `\b\p{L}{1,160}\b\p{P}` (`-e utf8 --features all`, limits 1,000,000 / 500,000) reach `refuse` with the prefilter present after a DFA overflow, and then compile at `--tune=min-size` (rc 0). The rule of check 2 (thing present, cell a row, no excuse true) holds there. `askagain.diff`, which asks the same moment, prints `way-left drop-prefilter` on both. Form (b) keeps these inner refusals on purpose, since it offers the row only after every dial position. So unit 0 and unit 1 contradict each other unless the check runs at the LAST refusal only, as G1 says ("the final `refuse` row"), or an excuse "a later run will ask" is added, which is close to the sentence section 5 says cannot be written.
What would confirm it for the table: building it (lens simulate).
Change: section 6 says "at the refusal that ends the compile". Effort: one flag. Blast radius: the traced suites.

### WORTH-6 (design; CONFIRMED by reading) Goals: unit 1 alone serves G2 in half and G3 not at all
- G4 (nothing moves) is first in the conflict order and holds: unit 1 changes no emitted byte.
- G1 is served by unit 0. Unit 1 only watches it.
- G2, "whoever adds a choice must say what happens when it is too large", is measured as "a thing without a cell for one kind of refusal". Nothing in sections 5 and 6 stops a NEW thing, engine or retry row that has no line in `ways_back.def` at all: check 1 stops on a missing cell and on a cell that names no row, never on a row that no cell names. That is the case the next engine's builder makes. A count tie such as the plan's 2.3, or "every row of `fit_rungs[]` with a label is named by a cell", closes the half for rows.
- G3 is unit 3's. With "the rest with the character-stepping DFA", unit 1 lands without it.
- D135 and D84 agree: the excuse `--size-cap=refuse` keeps fast-or-fail, and no cap becomes deniable. D203 agrees with unit 0 as its own change; it does not carry the table, which is a plan item and stands under D77.
Effort: 3 lines for the row check. Blast radius: trace build self-check.

### WORTH-7 (doc; CONFIRMED) The cost of the test section is not stated
The sweep the design would turn into a section runs 13 to 15 compiles for each of 7,647 patterns and for two compilers: about 200,000 compiles. At the 20 ms a compile measured here (641 in 13.2 s) that is over an hour of one core. Section 8 counts its lines and gives neither a sample nor a run time, and section 11 adds a count floor for each excuse, which ties the sample's size to the rarest excuse. The small sample of WORTH-2 found the only known hole with 641. Change: state the sample and its time. Effort: small. Blast radius: `make test`'s time.

### Standing question 1: is there a sibling where a column would do?
Partly. `fit_rungs[]` answers "what may be dropped next" for the same things, and D124 points there first; but its unit is the row, and the DFA engine has four rows while the moving-groups step has none, so "thing by kind of refusal" does not fit as one column. What does fit is a `drops` column in `fit_rungs[]` naming the thing each row removes, one field on 18 rows, with the grid derived and listed from it and from `.on`. `decline_kinds[]` says why a build stopped, `fit_seq_legal[]` which orders are legal, and `--list-axes` prints; none of them answers this question. `limits.def` is the right home of the kind (unit 3) and `run_fallback_table.sh` of the test. For who finishes, unit R's table is the home (WORTH-3).

### Standing question 2: the general form, what it unlocks, and its trigger
The general form is: each option states, in its own row, what the pattern gets when it fails late, and a late "no" strikes the option. The finisher's table of unit R is the first instance, `drops` in `fit_rungs[]` the second. It unlocks a new engine that arrives with its ways back stated and no edit to the driver, and later the deletion of `fit_seq_legal[]`'s hand upkeep. Trigger: the first option whose late refusal has another form to go to and no row for it. Today that is [CHAR-DFA], by `fit_sel1_eligible`'s refusal of every `island_route`; its architecture note is not started, so designing the cells now means guessing its rows.

## PROBED-AND-HELD

- **The hole is real at the shipped limits.** `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}`: refused at 1,275,719 bytes on kit `now`; 55,308 bytes with `-fno-prefilter`. Unit 0 stands without the table.
- **`trial.diff` closes it on the sample:** 0 of 60 tight cells refused; without it 2 of the same 60 patterns are (`a{200,500}` and `(?:[^,\n]{0,32},){4}[^,\n]{0,32}`). A small control; the design's own run is the full one.
- **"Nothing at shipped limits rests on the corpus" holds:** a lowered compiler is needed. One plain compile of 400 patterns at the limits `run_fallback_table.sh` already uses (31,920 / 60,000 / 3,000 elements) gave 15 refusals, 3 of them the hole: weaker than the tightened limit, so the sweep's own way of setting the limit is worth its lines.
- **The moving-groups step is no reason to build:** the design's section 7 holds by reading; the row `decline-split` answers every label but a broken compile.
- **`fit_seq_legal[]` stays hand-written:** agreed; derived, it would agree with a mistake in the rows.
- **D84, D135, G4:** no conflict found.
- Compiles used in all: about 1,900.

## End

CRITIC COMPLETE
