# seam

## Findings

### SEAM-1 (CONFIRMED by reading; doc/maintenance; effort XS; blast radius: header, design) the order of the ways
state_code.h says "The ways stand in the order of the first class of each; ties between them are broken by it". The walker breaks it: emit_dfa.c `walk_state` appends the newline's own way after the loop over classes (`pcrec_code_add(o->way, &o->nway, (CodeGo){ s, 0 }, nl);`), so it stands last whatever its class number. Design section 2 says "`'\n'`'s own way is last", the header does not, and `--harness=state-records` holds neither. No answer hangs on it, ties (and so bytes) do. Fix: put the design's clause in the header.

### SEAM-2 (CONFIRMED; doc, a contract sentence; XS; docs/spec only) tuning.md 2.66¶2 says something the loop does not do
"The last byte of the text is left to the steps where what stands at the text's end, or a newline there, decides an end." The loop passes the last byte: `kit.py emit subj '^[^,]*$'` gives in `s1:` `while (at < end && rx__walk_set0[subject[at]]) at++;` (bound `end`, no `end - 1`). What leaves the loop is the byte '\n', EVERY '\n' and not only the last, where the state has a last-newline view (`walk_state`: `if (eol >= 0 && pcrec_code_meet(o->stay, nl))`). Fix: "A newline is left to the steps where a last newline of the text decides an end."

### SEAM-3 (CONFIRMED by reading; doc/design; XS; header, design section 2) a promise of state_code.h that the walker does not keep and the check does not hold
state_code.h: "'No way on' is a way too, to CODE_DONE where an end may have been passed and to CODE_FAIL where none can have been." The walker has no CODE_FAIL at all (`.fail` is not set) and sends every dead step and dead start to CODE_DONE (`walk_to`: `return to >= 0 ? to : CODE_DONE;`), also from a start state where no end can have been passed: `^a` has `s0: if (at == end) goto done;`. Right in effect, since `done:` tests `last`; but a customer that reads the header as a rule (a combined pass whose `done` part trusts that its registers are written) is misled. `--harness=state-records` cannot see it. Fix, in the header: CODE_DONE says "the registers decide, they may say no match"; CODE_FAIL is the customer's choice where it knows better.

### SEAM-4 (CONFIRMED by reading; design/maintenance; S; state_code.h, both customers) what the writer takes for granted in the customer's function is not in the header
The text needs a variable `at` and an array `subject` in scope, every register of `reg[]` declared and set, and the labels `s<N>` free. The header names `at` (as the position) and `end<v>:` only; `subject`, `s<N>` and the declarations are found by reading state_code.c (`subject[at]` in `write_test`, `write_switch`, `stay_test`, `last_newline`; `s%d` in `label`). On the walker's side the same names stand twice, in `CodeMachine` (`.end = "end"`, `.done = "done"`, `reg[] = { "last" }`) and as literal text in emit_attempt (`size_t at = start, last = (size_t)-1;`, `const size_t end = subject_length;`, `done:`, `emit_search_success(cx, c, "start", "last", ..)`). A rename of one is caught by gcc only. Goal G5: the first combined pass has more registers than `last`, and emit_attempt has nowhere to declare them, while emit_finish.c has its own loop for that. Fix now: one sentence in the header. General form, trigger [ENG-TDFA]'s first combined pass: the writer gives the declarations from `reg[]`, and both customers drop theirs.

### SEAM-5 (CONFIRMED by reading; maintenance; XS) promises of state_code.h that `--harness=state-records` does not hold
Not asked: the order of the ways (SEAM-1), "the record of a state is the same each time it is asked for" (`check_state` runs at each ask and compares nothing with the ask before, although `Step` keeps the first answer and `write_run` trusts it), and SEAM-3. The check of bytes, classes, lists, places, ends and the last newline is there. Fix: say in the header which promises the check holds, or compare `plain`, `end` and `go` with the kept `Step` at a second ask, which is two lines.

### SEAM-6 (CONFIRMED; doc; XS each) stale or wrong words about what was deleted
- src/gen/emit_dfa.c, comment of `find_body_shared`: cites one_writer_design.md "§5"; the 0.43 cycles and 132 KB are in its section 4 (5 is the combined passes).
- src/gen/NOTES.md:52: "`find_body_shared` makes it `noinline` on the attempt route's label-table body". There is no label table; the reason is now a measurement.
- tests/codegen/run_vm_frameless.sh:48-54: in the present tense, "an `ENG_ATTEMPT` scan's STEP IS A COMPUTED GOTO (`goto *<p>_targets_K[class]`)", "`(?m)^(a|b)$` carries SIX `goto *`". The scoping it argues for is now idle on these artifacts.
- tests/startset/startset_checks.py:28: "the attempt engine's label tables" as the reason a row is unread; the engine has no table of its states.
- src/gen/emit_dfa.c:17923 and 18392: "The `\G` dispatch below keeps comparing `start` with `search_from`": the dispatch is written by `walk_write` above and compares `at` (`if (at == search_from)`).
- one_writer_design.md section 2 still gives `pcrec_code_open(machine, scope, out)`; the code has `(m, out)` and the arena. The machine's list there lacks `every_byte`.

### SEAM-7 (CONFIRMED; doc, BASE had it, the change passed by it; S) under `-fcomments` an artifact of the walker explains tables it has not
`kit.py emit subj -fcomments '^a(?:b|c)\b'`: "moving between numbered states by table lookup", "3. REVERSE SCAN .. a SECOND set of tables", "READING THE TABLES. Each scanner uses three arrays" (emit_dfa.c:18546 on). BASE prints the same words and there they were half true; now no such table exists. The new block also says "only the states an attempt can reach are written", and the state legend under it lists all of the machine's states, six of ten as "no path through the transitions above" on `(?m)^[^,]*$\n|\Gab`, with no transitions above. Since the scaffolding moves with abi 125 anyway this is the cheap moment: choose the guide's text by the scan.

### SEAM-8 (SUSPECTED, not this repository's defect; doc; XS) the bench holds a copy of the deleted listing
pcrec-bench/testees/pcrec/list_axes.tsv:440 has row `P2 not-copyable`, lines 419 and 422 the old words, and adapter.py:2694 explains `rx_targets_7`. I did not run its checks; if one compares the snapshot with a new pin it goes red. Fix: name the row, the facts column and abi 125 in the inbox note at landing.

### SEAM-9 (nits)
- `STATERECORDS` and every `internal error: the record of ..` print the placeholder prefix, an unprintable byte (`STATERECORDS \x01q__walk states=3`). BASE has it for `__groups`.
- `.start = "start"` of the walker's machine reaches nobody: no list of `walk_write` has an operation of kind PCREC_MO_START.

## PROBED-AND-HELD

- **P2's reason is gone.** Artifacts compiled with gcc -O2 -Wall -Wextra -Werror, kept where the scan is "attempt" or the compound is split: 13 VM-leaning corpus patterns at three layouts; 160 corpus patterns with `|` at `prefilter:inline,compound:inline` (87 compiled), `--part-inline-rank=R0` (87), the same with utf8 and ucp (82), `--engine=dfa` with and without `--part-residual=inline` (69 each): 0 gcc failures. 18 large walkers (40 to 1,400 repeats, three of them split compounds) at up to four layouts, including `^(?:[a-f]\d){1400}(x)` stamped `prefilter=inline`: 0 failures, none over 120 s. `/held` for `compound:inline` on `^ab|c$` is the same in BASE (row P3, one caller for the second part).
- **Names.** One walker and one group step have different stems (`__walk`, `__groups`), the parts of a split have their own (`rx__f__walk`, `rx__q__walk`), an artifact has one encoding, the table pool shares by content: no collision in any of the compiles above.
- **The record check** over 660 patterns at three flag sets (1,980 compiles, 1,634 artifacts): 1,422 walker machines with 125,775 states and 162 group steps with 61,024 states held, 0 internal errors. 76 machines have more states checked than written: those a line of steps (`write_run`) asked ahead.
- **Deleted symbols.** Every identifier of the removed lines counted in code without comments, both trees: `att_record`, `att_wide`, the four `avk_att_*`, `emit_target`, `copyable`, `uncopyable`, `pr_not_copyable` and the emitted names are at 0. `dfa_has_clsacc`, `emit_acc_cls_table` and `pcrec_dfa_gseed_varies` keep a reader. No test, script or tool still searches an artifact for `_targets_`, the walker's `_seed_state` or `is_accepting_by_class`; the hits left are the table scan's own.
- **Design against code.** Section 2's walker table, its four conditions, the start list and its dropping rule, section 3's three tables in their order, the spelling: as designed (the exceptions are above). `tests/core/label_printers.tsv` and `start_readers.tsv` name the new homes.
- **Both customers, field by field.** `cx, nstate, ncls, cls, op, opoff, nlist, reg, end, text_end, stem, state, who`: both. `nreading, fail, end_nl, end_way`: the group step alone. `from, done, every_byte`: the walker alone, `every_byte` read by the lever alone, which the header says. `CodeOut.failed` and `nreading`: the group step reads them; the walker reads nothing back and need not, every state's `end` goes to `done`.
- **`walk_gseed` in two places** (the start cases, the skip's lower bound): one function, two questions of it; BOUND's `one` carries the third. No second copy of the rule.
- **Goal G5.** Section 5's two machines can be written in today's records without a new field; only the frame around them is missing (SEAM-4).
- **Standing questions.** A sibling with a general form: none; "does this state stay" is already `pcrec_dfa_stays`. What a general form would unlock: SEAM-4's declarations, at [ENG-TDFA]'s first combined pass; dropping a start's case at every pair of neighbours, whose trigger in section 11 ("unit C has landed") comes true with this landing and needs a plan row.

## End

CRITIC COMPLETE
