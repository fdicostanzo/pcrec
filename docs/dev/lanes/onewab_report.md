# onewab: one writer for a DFA written as code, units A and B

Lane onewab (opus), 2026-12-31. Design: `docs/design/dfa_engine/one_writer_design.md` rev 3, section 8. Go: D255.

## Summary

- Both units are built, and neither moves an emitted byte: 0 movers in every sweep and in every population.
- The question "does this state stay on this byte" has one spelling, and all its readers use it.
- A DFA written as code has one writer now. It gets a record for each state and picks the text from three tables. The walk that finds moving groups is its first customer; its file is 299 lines shorter.
- The writer can be asked to refuse a bad record. That check runs on every artifact the moving-group suite asks.
- Two mistakes of mine were found by the runs and are fixed. One planted bug made the compiler eat all memory, and it killed two cloud runners. Three file counts and three names were not entered where the suites want them.
- All 31 planted bugs that concern this code are caught.
- The `^` walker still has its own printer. That is unit C.

## Unit A

Commit 9ae9465eb. "Does this state stay on this byte" (or on the last-newline cell) is `pcrec_dfa_stays(d, s, cell)`, and with the step's write list `pcrec_dfa_stays_same(d, s, cell, list)`, both in src/core/internal.h. Readers: emit_dfa.c (`dfa_edge_stays` is gone, its three callers ask the new one), scanedge.c (three spellings), mark_regs.c (`stays_by`, once the macro `STAYS`). The test in scanedge.c `collect` that asks "back to the chain's head" stays, with a comment. S4610 is aimed at internal.h; S6037 (the list is ignored) is new. Architecture row 52 is closed.

## Unit B

Commit add8f5d5e.

- **src/gen/state_code.c, .h: the one writer.** The records are the design's section 2; the three first-match tables are its section 3 (`stay_forms[]`, `end_forms[]`, `way_forms[]`), each read by `PCREC_FIRST_ROW`; the line of plain states is asked before them. No row names a compiler. The group step's spelling is kept (a go on its own lines, one kit matcher a place).
- **src/gen/emit_finish.c: a customer.** It fills a record a state (`state_record`, `end_record`, `write_start`), and keeps what is its own: which registers are read, the readings, the function's head, the bound on its text. 299 lines less.
- **Two choices the design leaves open.** The writer's memory is the attempt's arena, not a scope: the scope rule L4 refuses a scope's object in a struct field. `CodeMachine.cls` holds the bytes of each class, not the class of each byte: ways are byte sets, and `pcrec_code_classes` makes the one from the other.
- **The record check.** `pcrec-harness --harness=state-records` refuses a record that breaks a promise of state_code.h (a byte or a class with two ways, a byte that stays and leaves, a jump or a list there is none of, a write behind a loop that is not there) and prints the states written. It changes no byte.
- **What no customer uses yet** (`CODE_DONE`, a write before a byte or at the end, a start at `search_from`, the row `with-the-way`) is run by machines described by hand, tests/core/state_code_check.c, judged by python `re`.

**Premise test** (section 9's readers for B, on the merged tree before any edit): the 18 sabotage rows and `tune_return_check.py` `READERS` were all where the section says. None had moved.

## Movers

Compiler of 52d0b1999 (before any edit) against each unit's commit. Logs: onewab_evidence/sweeps.txt, ident.txt.

| what | unit A | unit B |
|---|---|---|
| `emit_sweep.py`, every stream, default (9,633 cells a stream) | 0 | 0 |
| the same under `--engine=dfa`, `--engine=dfa --tune=-2`, `--tune=-2`, `-fno-vm-free-search` | 0 | 0 |
| `--emit-facts`, 7,386 patterns, at default, `--engine=dfa`, `--tune=-2`, `-fno-vm-free-search` | 0 | 0 |
| ident.py's populations, `--engine=dfa`, also with `--tune=-2`; the corpus also at the default | | 0 |

In ident.py's populations 2,559 artifacts have a group step at each of the two settings (438 of the corpus, 2,121 of the others). The harness binary wrote each again under `--harness=state-records`: the same bytes, 21,160 states, none refused.

The merge of main (af99e4aae) changes nothing under src, cli, lib or memfn, so these runs hold for the tip.

## Tests

- **The one writer** (tests/core/label_printers_check.py, label_printers.tsv): 12 printed labels of 8 functions of src/gen, each entered with what it is; a new one is red. It plants three cases on itself first. It cannot see a label built from pieces, or one printed outside src/gen.
- **Records** (tests/captures/moving_check.py): each artifact it asks is written again under the lever: same bytes, no refusal, states counted, none is red. `named`: 463 states of 71 artifacts; `big`: 620 of 28.
- **The writer alone** (tests/core/state_code_check.c, .py): five machines on up to 19,531 texts, nine broken records refused, each by its own reason.
- **Sabotage rows** (cloud, mechrows, commit add8f5d5e): 31 rows asked, 31 DETECTED: S4610, S6037 to S6043, and the 23 rows of the group step. Two runs of that kind ended red because a runner died. The cause was S4610: aimed at internal.h it also reaches the scan-edge pass, where "the neighbour state, for every state" makes a plain step an endless loop (`abc`: 2 GB in 1.5 s). It now answers for the neighbour at the start state and "no" elsewhere, which is wrong in both of the row's directions and does not run away (a third of the corpus compiled under a memory limit: none hit it).
  Re-aimed at state_code.c: S5904, S5905, S5906, S5908, S5909, S5911, S5912, S5915, S5923, S5925, S5941, S5942, S5943; respelled in emit_finish.c: S5930; unchanged: S5910, S5913, S5914, S5921, S5926, S5927, S5928, S5929, S5935.
  New: S6037 (unit A), S6038 (`all-writes` without a pass), S6039 (the check lets ways overlap), S6040 (a second state printer), S6041 (a byte stays and leaves), S6042 (the check sees nothing), S6043 (the end writes what a byte's way does).

## Checked

On the box, in the lane's tree:

| run | at | result |
|---|---|---|
| make, test-codegen (23 of 23 scripts), test-registry, tests/core, tests/captures/run_finish.sh | the merged tip 0d6a87c2c | green |
| make strict | the merged tree, before its commit | clean |
| tests/captures/run_split.sh, test-partlayout, test-rxtsource, test-gentimeout, test-plan-lint, test-doc-lint, test-spec-history | unit B, before the merge of main | green |
| `REACH_ONLY=1` over every row | 7e662df17, before the merge | 2,668 rows, 1,625 reached, 0 unreached, 0 vacuous |

**What the first runs found, and is fixed.** test-codegen and test-registry were red on add8f5d5e: three population pins missed the two new files; CODE_FAIL, CODE_DONE and CODE_READ had no entry as sentinels; S6040's plant named a function the tree does not have. All three are in 7e662df17. The first cloud suite (onewab-test, at bfd6dd54a) is red for these three reasons in the shards it had finished when I read it (8 of 18), and is superseded.

## What unit C needs

1. **A machine field "every byte can come".** A walker must give each byte a way; the check that none is left out needs to be told so, since the group step's records rightly leave bytes out.
2. **The start and the states in two buffers.** The writer has one `b`; the walker's `do { .. } while (0)` stands between them. The trial had a call that switches the buffer.
3. **'\n' out of its class beside two other ways.** The design allows it; a `switch` over classes cannot say it. The check here refuses it unless '\n' has only one other way beside it. If a walker's state needs it, the '\n' test must come before the `switch`.
4. **Section 3's spelling**, a go on the line of its `if` or `case`, and kit matchers shared by equal interval list: both in `write_go`, `write_if`, `write_switch` and `test_of`, for both customers at once; it moves every group step's text.
5. `(void)subject; (void)end;` in front, for a machine that reads no byte; the lever `walker-loops`.
6. tests/core/label_printers.tsv loses the row `%s_s%d` of `emit_attempt`, and `%s_dead` if it goes.
7. Its readers in section 9, the abi number, and the gate of section 8 with D255's limits.

Register rows: 64 is half done (the writer exists, `emit_attempt` is still beside it); 63 names state_code.c; 65 is untouched and rides C.

## For the landing

- The identity pins are left alone. No emitted byte, no abi number, no flag, no spec sentence moves: the lever is pcrec-harness's.
- tests/ci/cloud_mech_shards.tsv is rewritten whole by `make cloud-reweight KIND=mech`; on a conflict run it again.
- tests/lib/populations.tsv: six counts go up, for two new files under src/gen.
- **Commits.** Unit A: 9ae9465eb and bfd6dd54a (S4610's plant). Unit B: add8f5d5e and 7e662df17. Below them the merge of lane/onewriter (52d0b1999), above them the merge of main af99e4aae (0d6a87c2c). To land A by itself, take its two commits and re-weigh the shards; A was built and swept at 9ae9465eb, but its suites were not run apart from B's.
- Cloud: from 0d6a87c2c, not waited for: `cloud/onewab/test/onewab-final-test`, `cloud/onewab/recidentity/onewab-final-recidentity`, `cloud/onewab/mechrows/onewab-final-rows.rows.S4610_S6037_...` (22 rows, re-aimed and new).

## STATE AT HANDOFF

- Branch lane/onewab. Code tip 0d6a87c2c; only this report and the two result files come after it.
- Rulings: onewab_rulings.md read to its last entry, R-3 (13:57), and applied: main is merged in, the pins are moved and counted again after the merge. Quiet window 15:00 to 15:40: no run of this lane is left on the box.
- Open: the verdicts of the three cloud runs. Next: the critic round, then unit C by another brief.
- Box runs owed: none.
