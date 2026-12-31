# readiness, r436

## Findings

### READY-1 CONFIRMED (speed; text): section 7 and the proposed exception understate the losing cells; the design's own second timing is over the exception's limit
Section 7: "The 13 cells on VM artifacts ... carry it, +0.62; the 14 on the DFA read -0.37", "+0.64 cycles (6.7 %), and +0.68 with ten other placements". Section 8: "let through up to 1 cycle a call, on VM artifacts only". Section 11: "About two thirds of a cycle".
Command: `python3 R/readiness/fig.py R/run/docs/dev/lanes/onewriter2_evidence` (ana.py's own statistic, median s - t less median u - t, the class cut by engine).
| run | all 27 | 14 DFA | 13 VM |
|---|---|---|---|
| the verdict run, cells.tsv | +0.64 (6.7 %) | -0.17 | **+0.87 (9.5 %)** |
| ten other placements, cells_again.tsv | +0.70 (6.9 %) | -0.05 | **+1.17 (12.0 %)** |
| front.txt, a third run | | -0.37 | +0.62 |
| front2.txt, two more | | | +0.75, +0.62 |
The split by engine quotes only the third run, the mildest of the three that time both halves, beside a class figure from the first. +0.64 is the average of a VM loss and DFA cells that lose nothing. On the cells the exception is about, five runs read +0.62 to +1.17, and one of the five is over "1 cycle": the same build could be refused by its own exception.
Fix: give the VM cells' figure from every run (0.6 to 1.2 cycles, up to 12 %) in sections 7, 8 and 11; set the exception's limit knowing that spread.

### READY-2 CONFIRMED (maintenance; wrong or missing rule): five suites that read the walker's text are not in section 9; each goes red, or asks nothing, at unit C
Section 9: the table of "Who reads the old form". Section 8: unit C "lands alone". The checks' own greps and readers were applied to the trial's text (OW_FORM=S, abi unchanged); no suite was run.
| reader, not in section 9 | what it looks for | today | new text |
|---|---|---|---|
| `tests/codegen/run_dfa_uniform_fold.sh` (`read_art`; its header calls `_byte_class[256]` "emitted unconditionally by every DFA scan of either engine") | `_byte_class[256]`, else "no DFA scan", and then the stamp is an error | the table is always there | 203 of the 492 walker patterns become `BAD: RX_DFA_UNIFORM_FOLDS on an artifact with no DFA scan` (the reader's two DFA tests repeated on every pattern) |
| `tests/assertions/run_gstart_diff.sh`:225 | `(start == search_from)` or `start_max = search_from`; floor 10 patterns | 17 of its 21 `\G` patterns | 9: its population check fails. The new text is `at == search_from` |
| `tests/codegen/run_prechecks.sh`:1922 and :1952 ([5.12g], [5.12i]) | `(start == search_from) ?` | 1 (`(?:\G\|x)cat`) | 0 |
| `tests/anchored/match_here.py` `split_forms`, `FLOORS` (seeded 160, next-byte 160) | `__f_seed_state[`, `is_accepting_by_class` after `__f_byte_class[` | sample of 161 of its patterns, 83 splits: 12 and 12 | 0 and 0 |
| `tests/codegen/run_fallback_table.sh`:392, :660, :894 | `^(\p{Xwd}{1,3})?$ -e utf8 -fprefilter` has to reach `prefilter-collapse@size` | `RX_ENGINE_SEL "size-cap-retry"` | `"selected"`, language `"exact"`: the text is under the limit now, so no retry |
Also `cli/main.c`:430 (help: "the computed-goto attempt engine"), `src/core/compile.c`:4638 (comment: "its states are LABELS and a step is `goto *targets_K[..]`"), APPROACH.md (lines 69, 88, 261, 331) and README.md:46: not listed.
Fix: add these rows; name what each reads instead (for the fold reader: another text of the walker that every such scan has; for the retry rows: a new witness, since the old one fits). Say that size-dependent witnesses need a new look: `tests/codegen/one_pass_caret_check.py`'s `(?:^|\s)(\p{L}{2,5})\d\p{L}+` (`-e utf8`) also changes from `size-cap-retry` to `selected`.

### READY-3 CONFIRMED (design; wrong or missing rule): the exception for unit C's gate cannot be asked as written
Section 8: "the class of section 7 is let through up to 1 cycle a call, on VM artifacts only, its cause being gcc's layout; every other class keeps the frozen mark."
The frozen rule asks classes of 20 cells or more. The losing class cut to VM artifacts has 13 (`fig.py`), so no class of the rule is "the class of section 7 on VM artifacts"; the 27-cell class stays over the 0.5 mark whatever the 13 do. The rule also has a second mark, 2 % (the class is at 6.7 %, the VM cells at 9.5 and 12 %), which the exception does not mention. `ana.py` has no exception.
Fix: write it as a rule: the 13 VM cells by name, their median over the twin's under X cycles, no percent mark; the 14 DFA cells of the class under the old marks; the class of 27 itself not asked. Put it in `ana.py` with a planted loss it must refuse.

### READY-4 CONFIRMED (doc; text): figures that the repository cannot give, or that come from another arm
1. Section 8: "(the trial: 2,421 of 2,421)". `samecode.py` prints it; no output of it is committed (grep over E: only the script).
2. The head's "`trial.diff` is the compiler that wrote the text" is not literally so: of 31 patterns sampled, the trial's C has the timed run's size (`bytes_s`) for 0, and `c_bytes.tsv`'s for 29; object size equals `obj_s` for 31. The text was respelled after the run. `samecode.py walker` is the proof that the code is the same, and its result is not committed or mentioned.
3. Section 7: "no C spelling tried (`unlikely`, an early return) changes it": `unlikely` is in `front.txt` (+0.64 against +0.62); the early return has no file. (I wrote one: gcc still jumps to the reject path, with more instructions. The claim looks right, the evidence is missing.)
4. Section 10: "load 7 to 13 ... two cores timed at once": in no committed file.
5. `front2.py` holds absolute paths of the lane's worktree and scratch; it cannot be run from the repository.
6. Section 7's table and verdict (1,369 to 1; 13.8; 51.3) are the arm with every body free to be copied. Section 6 uses the arms as decided in section 4. As decided: 1,367 to 1, 13.8, 50.1; late failures without a stay 16.8, not 16.3. Section 7 says so for the losing class only.
Fix: commit the two outputs and the load line, drop or show the early return, and say once above section 7's table which arm it is.

### READY-5 CONFIRMED (doc; text): the owner's question shows a mild example of the lost range
Section 11: "for example `^(?:\d*[a-z]){N}` from N = 2,660 instead of 2,947" is a loss of 9.7 %. Section 6's worst two are N different sets, 1,854 to 979 (47 % less), and N different loops, 1,793 to 1,503 (16 %).
Fix: name the worst first: "a row of different sets from 980 instead of 1,855".

### READY-6 CONFIRMED (doc; text): the loss has four sizes in the document
Head: "by 0.6 cycles", then "loses 0.7 cycles a call". Section 7: +0.64, +0.68, "+0.81" as decided. Section 11: "about two thirds of a cycle". What would ship is the form as decided, +0.81 (`as_decided.py`); the owner is told less. "+0.68" is also another statistic than "+0.64": the plain median (0.66 and 0.68 in the two runs), where +0.64 is less the twin's (0.64 and 0.70).
Fix: one statistic and the shipped arm in the head, sections 7 and 11.

### READY-7 CONFIRMED (doc; text): "No function is edited by both" is false
Section 4, Order. The finisher's units A and C edit `compile_driver` (compile.c:4441, 4669, 4713, 4801). Unit C here deletes `uncopyable`, whose reader is compile.c:5080, in the same function (it runs from 3090 to 5136). Both also edit internal.h and architecture.md.
Fix: "one function, `compile_driver`, by one line here". The order stands on D254 anyway.

### READY-8 CONFIRMED (maintenance; text): five of unit B's 18 sabotage rows do not move to state_code.c
Section 9: "S5904 ... S5943: anchors move to state_code.c". S5921 and S5926 are still found, unchanged, in the trial's emit_finish.c (`end_record`). The conditions of S5910, S5927 and S5930 are there too, spelled differently (`has_end_nl`, `has_last_nl`, the settled test of `state_record`); state_code.c has no such text. They belong to the customer's record, not to the writer.
Fix: two lists: 13 that move, 5 whose anchors are written again in emit_finish.c.

### READY-9 CONFIRMED (doc; text): unit A was never tried, and one of its readers lives for one unit
`trial.diff` has no `pcrec_dfa_stays` and does not touch scanedge.c or mark_regs.c. The document does not say so, while B's row cites the trial. Section 2 has `one_way` read the new function; section 4 deletes `one_way` in B.
Fix: say "not in the trial" in A's row; leave `one_way` alone in A. The gate (0 movers) is still the right one.

## PROBED-AND-HELD
- Figures of sections 4, 6 and 7 against `verdict.txt`, `as_decided.py`, `rows.txt`, `study.txt`, `worse.txt`, `check.txt`, `plants.txt`: equal, but for what READY-1, 4 and 6 name. Section 3's uses: every number equals `rows.txt`.
- Section 6's largest counts: for all 21 families, today's and new count N taken and N + 1 refused, asked of both compilers again: 21 ok. Six lose, 14 gain, one never.
- The cause (one taken jump): front2.py changes one instruction, `ja` to the reject path, into `jbe` over a new `ret`; everything else is gcc's own assembly for the same text. That shifts the code behind it by a few bytes, over ten placements a run. Read on `^(a)(b)(?-1)$`: today the reject returns by falling through, the new text jumps (`ja .L1`). The claim holds: -0.22 in both runs, 12 of 13 cells (cell 1025 does not lose in those runs).
- "Keeping them apart moves 0.1 to 0.2 cycles": 0.13 and 0.19. A median only: single cells move by a whole cycle in one run and not in the other (5865: 9.16 and 10.12).
- 1,589 of 1,664: 1,664 less 75.
- Unit A: the cites in emit_dfa.c (three callers), scanedge.c (`collect`, four tests), mark_regs.c (`STAYS`, class and last-newline cell), S4610's anchor: hold at the build tree.
- Unit B's 18 rows: every anchor is in emit_finish.c once. S5907, S5913, S5914, S5928, S5929, S5935 are rightly not listed: their anchors stand in the trial.
- S82, S235, S5274, S5294: anchors outside what C deletes. S4001 and S4801 name columns that stay.
- `tests/memfn/run_presence.sh`, `run_dfa_stamps.sh`, `emit_sweep.py`, `check_parts.py` read `for (start = ` or `start_max` on patterns that keep both.
- 174 pattern lines with options from five shell suites and 94 from one_pass_caret_check.py, stamps today against new: three patterns change a decision's stamp or are in READY-2; the other movers only change a byte count inside a message.

### trial.diff against sections 4 and 8
| hunks | row |
|---|---|
| emit_finish.c, all four | B, `state_code.h/.c` with `unit_c` false; with it true, C's spelling and shared matchers |
| emit_dfa.c: `find_body_shared` false under S; `noinline` prefilter under N | the two arms of section 4; NEITHER writes what was decided (find body out of line, prefilter free) in one compiler: the DFA artifacts of N and the VM artifacts of S together do |
| emit_dfa.c: `walk_*`, `emit_attempt` | C, the walker's record, "One start, no loop" |
In the trial, not in the text: a limit of 512 shared matchers a machine, silently one a place above it; a class legend comment ("Byte class of every possible input byte ...") above a table that is no longer written. In the text, not in the trial: all of unit A; the deletions of C; `walker-loops`; the list of label printers; the record checks.

## Closure
| finding | state | sentence; what the fix got wrong |
|---|---|---|
| F11 | answered | "By the rule frozen before the run: the find body stays out of line ... a VM artifact's prefilter may be copied". Unit D is gone. The layout suite's readers are listed |
| F12 | answered | "No corpus pattern moves to the VM" and the table of section 6, all 21 counts confirmed. The owner's question picks a mild example (READY-5) |
| F13 | answered | the rule by class, frozen first, and it said no. The proposed exception does not fit the rule (READY-3) |
| F16 | partly | one run for the verdict and medians. New mixes: the VM and DFA halves from a third run (READY-1), two arms (READY-4.6), a text respelled after the run (READY-4.2) |
| F17 | partly | the r434 list is in; five suites that read emitted text or size are missing (READY-2), five rows sit in the wrong file (READY-8) |
| F19 | answered | "a list of every line under src/gen that prints a label, by file and function"; I did not count the printers |
| F21 | answered | "this is the noted deviation of the architecture register's row 61" |
| F22 | partly | "because D254 says so" is right; the sentence after it is false (READY-7) |
| F23 | partly | gain, price and copies are there; the price is told too low (READY-1, 5, 6) |

## Units
- **A: ready with listed text fixes** (READY-9).
- **B: ready with listed text fixes** (READY-8).
- **C: not ready.** READY-2 (readers) and READY-3 (the gate's exception) first; both are text in this document, no new timing is needed. READY-1, 5 and 6 before the owner reads the question.

## End
CRITIC COMPLETE
