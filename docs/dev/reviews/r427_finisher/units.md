# Critic units, round finisher-design

## Findings

### UNITS-1 Unit B's argument record cannot be written from the text at B's own point
CONFIRMED (by reading; the build of B alone is recorded in PROBED) | severity: design | section 8 "`island_refuse()` becomes `island_refusals[]`, with `FinAsk` as its argument"; "A and B are independent" | select_engine.c:608 (`island_refuse(cx, iv, mask, caps_verdict, ...)`) | small
Section 2 lists what `FinAsk` holds (compile, tree, fit so far, boundary answer, two explanations). `island_refuse` also needs `mask`, the value AFTER the full-move test, and `caps_verdict`. Before C there is no `EngineFit.hosts`, and `fit.caps_verdict` is written only after the call. The trial's third row reads `hosts`, which is C's field.
Fix: say what the third row reads at B (a `mask` in the record that C replaces by hosts), and that `fit.caps_verdict` is written before the call.

### UNITS-2 Sabotage row S5988 breaks with unit C and is in neither list
CONFIRMED | severity: maintenance | section 8, the C row's list "new anchor, same meaning: S40 ... S5933" and "S4481 ... S739 keep their anchors (checked on the trial with `m6read_check_sab_anchors.py`)" | tests/mech/sabotages/S5988_wait_lost_after_a_dropped_split.sh:13; compile.c:3475 | small. **Fix before C's go.**
Its anchor (`fit_row_waits(...)`) survives, so the anchor check is green for it, but its planted text reads `split_denied`, which C deletes. Command: `python3 -I units/plant/run.py TREE OUT` (applies each plant of a row on compile.c, select_engine.c or mark_finish.c and runs `gcc -fsyntax-only`). Base: 241 of 241 compile. Trial: 228 compile, 12 stale (the design's own 12), 1 does not compile: S5988, "'split_denied' undeclared".
Fix: add S5988 to C's list (plant `!finisher_struck &&`) and name the checker's `--compile` mode beside the plain one; the plain mode cannot see this.

### UNITS-3 S40 re-aimed as "delete row 5" does not keep its meaning
CONFIRMED by reading the table (not built) | severity: maintenance | section 8 "new anchor, same meaning: S40 (delete row 5)" | tests/mech/sabotages/S40_vm_capfree_to_vm.sh; select_engine.c:1923 | one line
Today's plant sits in the `default:` arm: only `auto` prefers the VM. With row 5 deleted, `--engine=dfa abc` falls to row 9 and is REFUSED, and a pattern no VM can run with no groups (an `&`, a UCP boundary in utf8) finds no row: internal error. The row still goes red, for more than its description says.
Fix: plant a condition in row 5 instead (`&& engine is dfa, or hosts lacks the VM`).

### UNITS-4 The two new sabotage rows have no plant text, witness or suite
CONFIRMED | severity: maintenance | section 8 "New, 2 ids: the captures row gives no reason; row 4 deleted" | - | small
Both can fail: the design's own plants moved 2,697 and 32 patterns. But the sweep is not a mech suite, and the text names none. By reading, the first is seen by suite `core` (tests/core/run_core_tests.sh, K180 row `capture group` on `a(b|c)+d`), the second by `dfastamps` (run_dfa_stamps.sh pins the bucket of `RX_DFA_SCAN "empty"` artifacts, 16 of them these hybrids) and `partlayout` (`(a)\b(b)` in NEVER_MATCH). Not run: suites are denied to me.
Fix: name plant, reach pattern and suite of each in section 8.

### UNITS-5 The counting line for run_core_tests.sh is not specified, and the trial's own second writer escapes the obvious form
CONFIRMED (by grep) | severity: design (a check) | section 8 "one line in `tests/core/run_core_tests.sh` counts the functions that write `fit.chosen` or `fit.search` (1)" | trial select_engine.c:1849, 1974, 1984 | small. **Fix before C's go.**
A line count is not a function count, and the spelling decides it: the trial writes `fit.chosen = ` and `fit.search = ` in selection and `f->chosen = ...; f->search = ...` in the settle, so a grep for `fit.chosen =` or `fit->chosen =` misses the second writer. Also invisible: a whole-struct copy (`cx->job->fit = fit`, there today), an initializer, another pointer name.
Fix: state the pattern (any `(.|->)(chosen|search) =` under src/, with ksrc.c's two unrelated `p.chosen` writes excused by name), expect the two lines inside `finisher_set`, and plant a write through another pointer as its control.

### UNITS-6 Order rules the trial needs and the text does not state
CONFIRMED by mapping trial.diff to the text | severity: design (text) | section 3's table and section 6 | select_engine.c:1936, 1938; compile.c:4652 to 4713 | text only
1. `fit.dfa_over_limit` is written AFTER the choice today; row 7 reads it (`pd_search_limit`), so it, `hosts` and `caps_verdict` must be written before the first ask.
2. `pcrec_prefilter_language` is called only where the attempt has a forward scan, and only after `cx->job->fit` is written (`pcrec_job_has_forward_scan` reads the job); `fit` is then copied to the job a second time. Unit A needs this too.
3. The settle must run before `pcrec_mark_finish_attach` (compile.c:4713), which loses its own never-matches test. The text says only "where NEVER-MATCH stands today".
4. A DFA answer for match-here also clears `why_pos`, not only `why`; `prefilter_decision` takes `why_pos`.
5. `cx->island_route` must be set before the first ask: row 2 and `pd_island` read it.

### UNITS-7 The text and the trial differ in these rules
CONFIRMED | severity: design (text) | sections 2, 5, 6 | trial select_engine.c, `pcrec_finisher_strike`, `BACK_NONE` | text only
1. "does a standing row say `strike`?" (any entry); the trial asks the search's row alone. Same today; it differs for a T3 row that stands for match-here.
2. `back`: the text gives three values and "0 is unstated, never an answer", yet rows 1, 2, 4 and 9 have a blank. The trial uses a fourth value, `BACK_NONE`. No check is named that refuses 0, nor one that holds "`refuse` is set exactly where `finishes` is 0".
3. `finisher_set` is one writer in the text, two places in the trial (the design says so). The gate's evidence is therefore not of the function to be built.

### UNITS-8 Files and comment readers missing from the units
CONFIRMED by grep | severity: doc | section 8, files column | as listed | small
Unit B lists select_engine.c alone. `island_refuse` is also named at internal.h:4348, tests/core/run_core_tests.sh:891 and :897, tests/axes/run_axes.sh:619, S5413's header, and select_engine.c:90, 453, 466, 594, 1914.
Unit C: run_core_tests.sh, the mech rows, src/opt/CLAUDE.md, NOTES.md and the guide's register are in prose only. The comment at compile.c:1837 ("an attempt that failed before the split was decided is answered as today's is") becomes untrue, since the split is now decided in selection; it is not listed.
"Added" and "Deleted" (section 6) are not divided by unit: A owns `.pflw`, `pcrec_prefilter_language` and the `PflwRow` tag; B owns `island_refusals[]` and `FinAsk`; the rest is C.

### VERDICTS
- **A: ready with text fixes** (UNITS-6.2, UNITS-8 last paragraph).
- **B: ready with text fixes** (UNITS-1, UNITS-8 first paragraph).
- **C: ready with text fixes.** UNITS-2 and UNITS-5 stop C's go until the text is corrected; UNITS-3, 4, 6 and 7 go in the same edit. Nothing found needs a new design.

## PROBED-AND-HELD

- **Unit A alone** (units/pa.diff on af1d06e55, no trial; `borrowtree --keep unita --build`, rc 0): `split_open` and the driver's split test stay, the driver reads `fit.pflw`. emit_sweep.py `--streams c-default,stderr`, default options: 9,633 patterns, 0 movers, 0 asymmetric, rc 0 (sweep_a.log).
- **Unit B alone** (units/pb.diff, `--keep unitb`, rc 0), with a `mask` field in `FinAsk`: the same sweep, 0 movers, 0 asymmetric, rc 0 (sweep_b.log). That default arm hardly reaches B's texts (they need `-e utf8 --ucp`), so for B it is weak evidence; one sweep a tree was granted. The `-e utf8 --ucp` arms are B's real gate at landing. The patches are mine: they show the units CAN be separate.
- `m6read_check_sab_anchors.py` runs read-only. Base rc 0, 2,647 rows. Trial rc 1, 12 stale: exactly the 11 of C's list plus S3035 of B's. The 12 rows said to keep their anchors do.
- Plants NOT compiled by my script: 21 rows (16 on internal.h, 4 on two files, 1 on axes.def).
- Reader greps re-run: every compile.c, mark_finish.c, emit_dfa.c, emit_iter.c, compound.c, internal.h and axes_dump.c (src/dump/) line I checked is right at af1d06e55; eight split tests in emit_vm.c and three in emit_dfa.c counted. Left out of the table, harmless: compile.c:3030 and emit_dfa.c:2274, 2309 (read G).
- "Deleted" names: `EngineFit.engines` has one write and no reader; `dfa_but_captures` one reader (mark_finish.c:48); `split_open` one reader and axes.def:241's comment; `split_denied` the driver, S5604, S5606 and S5988.
- No deny bit, abi bump or spec change: the trial touches no emitter, no flag and nothing in docs/spec; no spec or guide text names a deleted symbol.
- Static checks of tests/core run on base, A, B and trial, all PASS: flag_access, file_calls, alloc_calls, scratch_builder, first_row, scan_asks, tune_return, start_readers, harness_levers.
- The split is known earlier, so a refusal between selection and the build could now take `decline-split` first. 10 patterns (units/probe/p.txt), 9 option sets with kit/cmp.py: 0 differ; no trace reached that window. Not proven unreachable.
- Trace, base against trial without `finisher` records: `(a)b`, `(a){2,3}b`, `(a)$b` identical but for a temporary file name.
- No denied text was opened. A directory listing showed file names under .coord/.

## End
CRITIC COMPLETE
