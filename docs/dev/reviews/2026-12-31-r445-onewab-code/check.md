# Findings of the critic check, round onewab-code

## Findings

(draft: runs after the hold still open: batch without 76, 76 alone, check-more, hand witnesses)
How to read the mutants: `R/plants/check-multi` and `check-more` are SUBJECT with every clause under an environment switch (`CHK=",75,"` turns mutant 75 on; edits in R/check/mk.py and mk2.py; mutant 0 = clean, 0 movers). "core" = state_code_check.py; "moving full" = R/moving.sh with the `make test` populations. No finding below is a wrong answer of SUBJECT.

### CHECK-1 The "one step" test of a run reads `writes` and `end.writes`, and nothing holds either: unit C's answers
CONFIRMED (gap); severity: answer in unit C, none today; effort S; blast radius state_code.c `plain`, tests/core.
src/gen/state_code.c:546 `!t->writes && !t->end.writes && !t->nend_way && !t->has_end_nl &&`
- Mutant 74 (`!t->writes` gone), mutant 75 (`!t->end.writes` gone): core green, moving full green, 0 movers over 6,007 artifacts with a group step. The group step never sets either field, and no hand machine has two such states in a line.
- Two machines added to a copy of state_code_check.c (R/check/wit.c, wit_check.py) show the loss. Three states in line, each `.end = {DONE, last = at}`, i.e. `\A(?s:.{0,2})\Z`: with 75, texts '', 'a', 'b' give -1. Each `.writes = last`, `.end = DONE`, i.e. `\A(?s:.{0,2}(?=.))`: with 74, 'a' gives -1. Clean writer: both right.
- Unit C's walker is the customer that writes `last` this way, and section 3 says such states are rare ("none in the corpus does"), so C's corpus gate would not show it.
Fix: add these two machines to `machines[]` and one sabotage row that drops both clauses.

### CHECK-2 The hand machines do not reach what their comments say, and more clauses are held by nothing
CONFIRMED; severity: answer in unit C for (a) and (b), size for (c), doc for (d); effort S; tests/core/state_code_check.c.
Each of these passes core and moving full, with 0 movers in 6,007 (moving full run as one batch with CHECK-1's and CHECK-4's mutants).
- (a) `end_is_the_way`, state_code.c:490 `return end_alone(s) && s->nway == 1 && !s->way->go.writes && s->way->go.to < 0 &&`: without `nway == 1` (46) the machine for `\Ab` gives -1 on 'b'; without `!way->go.writes` (47) the machine for `\A(?=(?s:.))` gives -1 on 'a'. The table gives this row 174 uses by the walker and 0 by the group step.
- (b) `write_end`, :470 `if (first[i].go.writes)`: always taking the plain `goto` (53) drops the writes of an end at the text's end or before the last newline. By reading only: no machine can show it as they stand, see (d).
- (b2) `write_end_tested`, :522-523: `writes` put before the last-newline step (check-more 211) passes core and moving full. The comment there says neither may see it. SUSPECTED answer loss for C (a last newline whose step writes nothing); a machine with `writes` and a `last_nl` without a list would confirm it.
- (c) Rows `with-the-way` (38) and `after-writes` (39) deleted: green everywhere. Answers are equal, the text is longer; the walker uses them 174 and 2,635 times.
- (d) Comments: :103 "the end by the byte that follows": machine `follows` has no `end_way`, nor has any other. :92 "the rows `after-writes` and `with-the-way`": (c) shows that no check notices either row. All machines have `.end = "end", .text_end = "end"` (:159), so `end_way` could not run, and `fill` cannot set `has_end_nl`. In the writer, `text_end` swapped for `end` (208, 209, 210) is seen by moving only.
Fix: add the machines of (a); give the machines a `text_end` of their own and one an `end_way`, one an `end_nl` with a list.

### CHECK-3 The record check can look at state 0 only and stay green
CONFIRMED; severity: maintenance (the gate section 8 leans on for C); effort XS; blast radius state_code.c `ask`, state_code_check.c, moving_check.py.
src/gen/state_code.c:155 `if (w->checked) check_state(w, s, t);`
Mutants 201 (`&& !s`) and 202 (not on the record a run looks ahead at) TOGETHER: core green, moving (guard declined named) green. Two causes: all nine broken records are one-state machines, so the bad state is always 0; and `STATERECORDS .. states=` prints `nwritten`, the states WRITTEN, not the ones checked, though moving_check.py:338 prints "each held to what the writer promises". S6041 would see 201, but only when the matrix runs that plant.
Fix: count in `check_state` and print that; put one broken record in state 1, and one behind a run.

### CHECK-4 12 of the 25 clauses of the record check can be deleted unseen
CONFIRMED; severity: maintenance; effort XS (one line of `broken[]` each); tests/core/state_code_check.c:119.
Green in core and in moving full: check_go's `m->fail != NULL` (2) and `m->done != NULL` (3), and the list of a jump (6); check_list's `l < 0` (7); the whole test "a class takes two ways" (10) and each of the three conditions of its newline exception (11, 12, 13); the jump of `end_nl` (19) and of `last_nl` (20); the list of `stay_writes` (22); `last_nl` with no way (24). The other 13 are red, each by its own reason. "a class takes two ways" is a refusal with no broken record at all.
Mostly loud without the check (a class in two ways of a `switch` is a duplicate `case`; a missing label does not compile). A bad list number is not: `write_ops` reads past `opoff`.
Fix: a broken record for each, and one good machine that uses the newline exception.

### CHECK-5 S5906 no longer plants on its own pattern, and its REACH does not say so
CONFIRMED; severity: maintenance / doc; effort XS; tests/mech/sabotages/S5906_*.sh.
Header: "Meant for `(a)(?1)(b)*`", and REACH asks that pattern for `__groups(const`. The BASE plant covered both loop forms (`n ? test : ""`); now it edits `write_loop_writes` alone, and that pattern goes through `write_all_writes`. `kit.py emit subj` and `emit plant:S5906` on it: the SAME artifact. The row is still red, through `(?:.b|(a))*(a)` and others. The all-writes half is held by S6038. Of the 14 rows with a "Meant for" pattern besides this one, all 14 plants move theirs.
Fix: name `(?:.b|(a))*(a)`, and let REACH grep `do at++; while`.

### CHECK-6 S5912 now plants two faults
CONFIRMED by reading the plant, and by mutant 52; severity: maintenance; effort XS.
BASE's plant changed the text-end test and left the last newline's. The new one REPLACES the `end_nl` entry, so the last newline's reading is lost too. That loss alone is red (52: `a(?:$()|)` on 'a\n'), so the row would stay DETECTED if its own fault went dead. Today it is red for its own reason as well (`(a+)(\s*$)?` on 'a'). Header and SAB_DESC name one fault.
Fix: a third entry in `first[]`, keeping the `end_nl` line.

### CHECK-7 The label list misses labels written whole in one literal
CONFIRMED (R/check/lp.py, `judge` on planted sources); severity: maintenance; effort XS; tests/core/label_printers_check.py:22.
The docstring says it cannot see only a label "put together from pieces" and one outside src/gen. Also unseen: `"q%d: if (%s) {\n"`, `"q%d: while (at < end)\n"`, `"q%d: %s"`, `"\tq%d:\n"`, `"} q%d:\n"`, `"q%02d:\n"`, `"%*sq%d:\n"`, and adjacent literals `"q%d" ":\n"`. The first is a natural way to write a state. Seen: plain, file-level format table, macro, `%s:`, `%zu`, a label with its statement, an attribute before or after. No label printed today is missed (grep of src/gen).
Nit: a function with a leading `__attribute__((..))` is filed under the name `__attribute__` (S6040's own red line says so), so two of them in a file share a row.
Fix: let the label be followed by any blank, allow a tab, `}` and digits in `%02d`, join adjacent literals; add the first form to the self-test.

### CHECK-8 Nits
- tests/base/eol_scan_avoidance.rxt:362 still says "emit_dfa.c `dfa_edge_stays`"; the function is gone.
- S4610: outside the start state the plant now says only "does not stay". For the readers unit A added (scanedge.c, mark_regs.c) that costs a form, not an answer; a wrong "stays" is planted at the start state alone. The header is right about this, its "every reader is wrong together" is generous.

## PROBED-AND-HELD

- 94 mutants in two builds. Clause deletions of the record check: 25. Of the writer: 64 (a few change the text only), over `stay_forms`, `end_forms`, `way_forms`, `write_end`, `write_run`/`plain`, `write_go`, `pcrec_code_start`, `intervals`, `same_go`. Of unit A's readers: 5 (scanedge.c 3, mark_regs.c 2). Sweeps with --engine=dfa: 6,007 artifacts with a group step for each of the 55 writer mutants of check-multi. The survivors among them ran moving full as ONE batch (exit 0), so each of them passes alone too, short of two hiding each other.
- Held by core: the test of equal writes in `end_alone`, `all`/`all-writes` without "no way on", `loop-writes`, `write_go`'s two conditions, `intervals`' two edges, `from` against 0.
- Held by `named`: `all` without the write condition, `end_alone` without `has_last_nl`, `write_end`'s two conditions, `plain`'s last-newline condition and its list, `text_end` against `end`. S5923, S5941, S5942, S5943 hold their clauses.
- Held only by a few generated patterns of `make test`, not by the mech arm's populations: `plain` without `!nend_way` (76: one pattern of `empties`; `(?:a(?!c)|a())(?:b(?:d(e*))?)?` on 'ac' loses group 1), `end_alone` without `!nend_way` (40: `(?:(a)\b|a)b?` on 'aa'), the bound `n < nstate` (80: the compiler does not end on `(?:(ab))*(?m:^)\w`; one `utf8` pattern ran out of time). Those three patterns would be cheap additions to finish_pops.NAMED.
- `stays_by` without its last-newline clause (225): `([^a]*)(?:$\n|aba)` on 'bb\n' ends in the trap; moving full is green, finish_check.py (also in `make test`) has 1 failure. The clause is BASE's.
- Not held, no witness found (0 movers in 13,386 patterns): the LIST of the last newline's step in `stays_by` (226), green in moving full and finish_check. BASE's clause.
- Green everywhere, 0 movers, no witness tried: `end_alone` without `!has_end_nl` (41), `end_is_the_way` without `to < 0` (48) or the equal place (49), `write_end` without `!has_end_nl` (51), `plain` without `to >= 0` (71), `to != s` (72) or `!has_end_nl` (77); in pcrec_code_start the test that the earlier case has one way (92), and the `while` as an `if` (96). 92 matters once a customer hands a middle case with several ways (unit C has three cases).
- Deleted with no effect on answers by construction: rows `all-writes`, `one`, `test`; the tie and the `step` spelling.
- Sabotage rows (verdicts: R/STATUS-rows.txt, plants/ROW/moving.log; core rows by R/core.sh; S4610 by two subjects and the table count, its codegen and harness arms NOT run):

| row | same class as BASE | red for its reason |
|---|---|---|
| S4610 | yes at the start state, weaker elsewhere (CHECK-8) | yes: `.*=.*` on "x\na=b" nomatch; stay tables 3 to 0 |
| S5904 | yes; now any state with no way on, not only a settled one | yes: `(a+)(\s*$)?` group end -1000 |
| S5905 | yes, both loop forms | yes |
| S5906 | half (CHECK-5) | yes, by other patterns |
| S5908 | yes | yes: `(?:^(a)?\|(b)*)$` on 'a'; the guard lines are its driver dying |
| S5909 | yes | yes |
| S5911 | yes | yes |
| S5912 | two faults (CHECK-6) | yes |
| S5915 | yes | yes, by a trap |
| S5923 | yes | yes |
| S5925 | yes | yes |
| S5930 | yes | yes, by the text pin alone |
| S5941, S5942 | yes | yes |
| S5943 | yes | yes, by the text pin alone |
| S6037 | new | yes: `(?m)^(.*),(.*)$` on ',,' |
| S6038 | new | yes: `(a)(?1)(b)*` on 'aa' |
| S6039 | new | red because the reason changes to "a class takes two ways"; the record is still refused |
| S6040 | new | yes: the label list |
| S6041 | new | yes: "a byte stays and takes a way" |
| S6042 | new | yes, in core and in moving |
| S6043 | new | yes: machines `behind` and `follows` |

- Every new row is in a cloud shard (S6037 90, S6038 82, S6039 89, S6040 77, S6041 86, S6042 91, S6043 96). The `core` arm runs run_core_tests.sh, which runs both new scripts; `moving` runs moving_check.py on `guard declined named`.
- tune_return_check.py READERS: exact set comparison both ways, so a reader left in emit_finish.c or gone from state_code.c is red. It cannot see a second use of the position inside a listed file; so at BASE. limits_check's three names are entered as sentinels; not run. populations.tsv: counted by find, 115 .c, 137 .c/.h, 32 in gen and enc: right.
- `by_records` compares whole artifacts byte for byte and needs a `__groups` line; it cannot see a walk of another name, which matters when C adds its machine.


## End

CRITIC COMPLETE
