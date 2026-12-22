# CRITIC checks: lookrm-code (r281)

## Findings

Scripts: `R/checks/feed.py` (in-memory plants), `mut.py` (clause mutants), `cells.py` (`[facts-look]` + `[facts-choice]` cells by hand), `reach.sh` (REACH probes).

### CHECKS-1 CONFIRMED: first_row_check.py passes a last row it cannot read (maintenance; effort XS; tests/core/first_row_check.py:140-157)
The header promises "a walk this file cannot read is a FAIL, never a skip". `member_value` strips the first and last character of whatever `rows[-1]` is and never checks that it is a `{...}` initializer. The tested member then reads as absent, which `always` takes for NULL ("never asked").
Command: `python3 -I R/checks/feed.py R/subject`. Every plant gives `run_choice_rows` the same faulty last row (`rs_landmark_free`, a real test). Control, written plainly: RED. All of these are GREEN:
- plants 1, 15: the row inside `#if 1 .. #endif`, with and without a trailing comma (the "last row" read is the text `#endif`); plant 12: `#if/#else/#endif` with a bad first branch;
- plant 2: the row written as a macro call `RC_ROW("consumed", rs_landmark_free, ..)`;
- plant 3: the rows from `#include "run_choice.def"` (the `.def` is not read either).
Expected: RED "cannot read". Fix: raise `Unread` unless the row starts with `{`, and when the table's body holds a `#` line; one self-test plant for each. No such row exists in the tree today.

### CHECKS-2 CONFIRMED: four more shapes of "the last row can decline" are green (maintenance; effort S; first_row_check.py:37, :162-195, :259)
Same command.
- Plants 5, 6: the walk's test has a second conjunct on the row, a data column (`&& r->takes != ..`) or a second function (`&& dsr_->fits(sel)`). `tested_member` reads the first member call only. The DFA_SELECT comment (emit_dfa.c, "with them the route mask") says such a column existed in that walk.
- Plant 4: designated rows whose textual order is not their index order. `prime_walk_rows` (src/ir/dfa.c:1807) is indexed by enum, and its `_Static_assert` holds only the count: reordering the enum moves the runtime last row, while the check still reads the textual one.
- Plant 7: a deny through an alias macro (`EDGE_OFF` = `PCREC_NO_SCAN_EDGE`). The real spellings (option bits, `PCREC_XKEY(`, `PCREC_WALK_ARM(`, `yields_to`'s FORCE bit) are all covered; plant 11 (`xdeny`) is RED.
- Plant 9: a walk through `PCREC_ROW_INDEX_` directly, which skips the check. It leaves 16 tables, exactly the floor, so the floor is silent; so does plant 13 (a table moved to a hand loop). The tree has 17 tables and `TABLE_FLOOR` is 16.
Fix with the most reach: read every `row->member` in the walk's test and fail on any that is neither a known deny column nor the one tested function; compute the last row by index where rows are designated; floor 17.

### CHECKS-3 CONFIRMED: the guard lets the EARLIEST ask through (design; no answer or byte moves today; effort XS-S; src/facts/facts.c `pf_choose_req_run`, tests/core/run_asked_check.c)
The comment says "ASKED ONLY WHERE THE MACHINE IS KNOWN, and that is checked". `pcrec_job_has_forward_scan` is "meaningful once `Job.fit` is written" (its own comment); before that `fit.chosen` is 0, it answers false, and the guard does not fire.
Repro: run_asked_check.c with one case that leaves `Job.fit` untouched (seals E1 and E2, then asks). Observed: `run_asked_check: the run answered, 3 byte(s)`. Expected: the guard's words. So an ask made after E2 and before the engine is selected is answered, and the answer is memoised for every later, correct ask. The delivered check has no such case: its "no forward scan" control sets `ENGM_VM`.
Harmless today, since the three rows read options and the walk only. It bites the row the guard exists for (`primed`, or any row reading `Job`).
Disputes the contract sentence: "Two controls: with `fit.chosen` not set the same ask answers". That control pins the hole. The delivered control (VM chosen) is the better one.
Fix: refuse when `fit.chosen` is 0 as well, and add the case.
Doc half: the new constraint is written at the function only. facts.def still lists the fact as plain E2, facts.h:705 speaks of the private group, and src/facts/CLAUDE.md states "asked only once `Job.machines_final`" for `never_matches` but nothing for `req_whole_run` or the facts that ask it (`req_byte`, `req_landmark_maxoff`, `run_pin`, `landmark_ctx`), which now inherit it.

### CHECKS-4 CONFIRMED: the self-test leaves half of the check's clauses unheld, and hides one real defect's name (maintenance; effort S; first_row_check.py:274-315)
`python3 R/checks/mut.py R/subject`, 20 one-clause mutants. These 9 still print PASS with "5 self-test plants red": floor off; the direct population control off; the wrapper population control off; "macro walks a non-parameter" off; deny without FORCE; deny without `PCREC_XKEY`; `always` accepting a body that only ENDS in `return true;`; the `[i] =` strip off; `.member =` designators ignored. (The last two are not exercised in a way that shows; the first three are the controls the header calls "THE POPULATION'S CONTROL".) The header says the self-test "plants each fault"; it plants five.
Masking: with the real defect at a plant's own site (`{ "no-rep", pflw_rep,` in src/core/compile.c, tree `R/checks/t1`) the output is only `FAIL: first_row self-test: the anchor .. is in src/core/compile.c 0 times, want 1: re-aim the plant`, rc 1. The finding computed before it ("pflw_rep can fail") is never printed, so the message sends the reader to edit the check. Fix: print `bad` before the plants run.
The `continue` that skips a plant when the tree is already red is safe: `bad` is non-empty there, so rc is 1.

### CHECKS-5 CONFIRMED: "the walk runs once per attempt" has no witness (speed of the compiler only; effort XS; src/facts/facts.c:322, :410)
Plant `R/plants/checks_rewalk` (`pf->req_walked = false`): the walk, both `rb_top` runs included, is repeated on the run's ask. 0 of 119 `[facts-look]` cells and none of `[facts-choice]`'s three move, and no check in this change counts walks. Accepting it is reasonable; the comment should then not read as a held property.

### CHECKS-6 CONFIRMED: text the change makes stale or ambiguous (doc; effort XS)
- cli/CLAUDE.md:30 numbers the harness options one by one, (1) to (12); `run-choice` is not added.
- Headers and SAB_DESC of S3481, S3482, S3483 and the comment at tests/codegen/run_facts_checks.sh:1033 still speak of "BACK's `displaces`" cell or column, which is now NULL. The rows' anchors and REACH are fine.
- Two tables one word apart: `rn_choice_rows` (req.c, compares two runs) and `run_choice_rows` (facts.c, takes a candidate). facts.c:289 was reworded to "the run comparison", but req.c still calls `rn_cmp` "the run choice" (e.g. :545, :557, :1672, :1866), S474 is named "run choice prefers bounded", and the lever is `run-choice`. Rename the new one after what it picks between, or finish the rewording in req.c.
- internal.h:289 says the trace prints "once per ask"; the fact is memoised, so it is once per attempt (run_facts_checks.sh says "per choice").
- `docs/design/memfn/look_locate.md` is cited by the new code and tests but is not in commit a4c0a93f2 (only `look_locate_arch.md` is). Dangling unless the contract lands with it.

### CHECKS-7 SUSPECTED (design): the guard is one of a family; the general form is an epoch
`pcrec_never_matches` (kset.c) and `pf_choose_req_run` now each hand-write "refuse until the machines are known", for facts whose facts.def epoch says E2. General form: a fourth seal (machines settled) in facts.def's epoch column, checked once in `pf_enter`.
Unlocks: CHECKS-3 closes by construction, the listing's `epoch` column says the truth, and dependents are covered without prose. Obstacle to check first: a compile with no forward scan must still be allowed to ask, which today's `pf_route_unsealed` answers as `absent` for E3 and would have to answer differently.
Trigger: a third fact of this kind, or the first `run_choice_rows` row that reads `Job` (`primed`). Not a blocker for this landing.
What would confirm it: a list of the first ask of `req_whole_run` per route against the point where `machines_final` is set.

## PROBED-AND-HELD

- REACH: 18 rows probed on the subject (S3455 S3480 S3484 S3677 S3683 S474 S494 S3713 S3715 S3675 S3481-S3483 S4797-S4801): every anchor count is 1 of 1, every SAB_REACH prints its expected word, every REACH_POP is at or over its floor. S4797's and S4798's REACH_POP regexes also match comment lines, so they do not show that the detector is invoked.
- Unplanted: 0 of 119 `[facts-look]` cells red, 3 of 3 `[facts-choice]` rows by name, run_asked_check 4 of 4, first_row_check PASS (17 tables, 18 walks).
- Planted, 79-cell subset: S3455 14 red, S3480 3, S3484 14, S3677 6, S4799 4 (the `harness:look` cells). S3455 and S3484 also turn `[facts-choice]` red.
- S4797: run_asked_check red on both refused cases. S4798: `^\B\b` refused (rc 1, rc 0 on the subject) and run_asked_check's fourth case red too, so it has a second detector. S4800, S4801: red on the named table's own line.
- S474: `ab.*xyzw` lists `6162`, not `78797a77`. S3683: every compile tried refuses with the internal error its header names. S494: `(ab)\1` is refused, though by a "spliced subroutine call nested" internal error rather than the assertion its header names; I had no BASE plant, so whether that predates the change is not known.
- Re-aimed rows keep their defect class by reading BASE's text against the new one: S3480/S3484 are the same clause negated; S3677 is the same plant on its `--engine=vm` route (it no longer covers `-fno-req-handoff`, which its witness never used); S3455 no longer passes over AHEAD's cell, which S3675 holds.
- Contract's plant table: all six are caught. One differs from the text: "a req.c table walks by LAST-ROW-UNTESTED" is held by first_row_check.py, not by the identity sweep, which is not a standing check. That is stronger (no lever needed), subject to CHECKS-1 and CHECKS-2.
- Own plants: listing floor dropped for the wide candidate only (`checks_floor`), 4 cells red, through `why` alone; PCREC_FIRST_ROW_OR_NONE never testing its last row (`checks_none_short`), 3 cells red; `rb_arm_on` dropped from the zero table (`checks_zero_arm`), caught by run_facts_checks.sh:850's `req_whole_run` 78797a (observed 78797a61626364).
- `keeps` read from the wrong candidate: no separate plant. BACK is the first row, so the judged run is `root->best` on both calls.
- `[facts-choice]` prints the row's name, not what it `takes`; a wrong `takes` cell is `[facts-look]`'s to catch, and S3455 (the same effect) shows it does.
- Structure: no duplicate spelling of the forward-scan condition is left in src/ code; `takes` and `req_top` are indexed by one enum with a static assert; register rows 19 and 46 and the plan ref are updated.

## End

CRITIC COMPLETE
