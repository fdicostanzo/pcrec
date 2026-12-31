# readiness (r434 onewriter-design)

## Findings

Ranked by consequence. BASE = 569c3ecb8, line numbers are BASE's. "Trial S" = TRIAL with `OW_FORM=S`.

**Verdicts.**
- **Unit A: buildable as a no-mover after two sentences are added** (READINESS-4, -5). One inline function can answer the readers.
- **Unit D: not buildable as written.** Its effect arrives in unit C, not in D; a fourth reader is missed; it has no witness (READINESS-1, -2).
- **Section 6: not complete.** Missing: 13 to 18 sabotage rows of unit B, S4090, S4610, `find_body_shared`, the whole of `tests/partlayout`, `facts_listing.md` 4.4, two source-census checks, the harness lever files (READINESS-1, -2, -3, -4, -6).

### READINESS-1 CONFIRMED, design (order of C and D) / speed: copying starts in unit C; keeping `uncopyable` "by a plain statement" makes the layout suite red there
Section 6: "`uncopyable` ... kept through unit C by a plain statement, removed in unit D". Section 8, D: "text moves by layout only; timed on its own. If copying loses, the row stays and says so".
What stops a copy today is gcc, because the body saves label addresses in a static table. The flag and row P2 only report that. Row P2 is read only when a caller sets a layout control (part_layout.c:233-250, rows T0/T3; every preset cell is 0, tune.c:84-125; `--emit-facts` on `^(a)b` shows `K,T0`). So:
- *Default output, unit C already copies.* `^(a)b`, `--features all`, gcc -O2, `nm -S`: BASE has a local `rx_prefilter` (0xdf) and 0x15-byte `rx_search` and `rx_search_in`; trial S has NO `rx_prefilter`, and `rx_search` is 0x58, `rx_search_in` 0x61. `^\w+$`: `rx_search` and `rx_search_in` go from 9 bytes each to 0x8c and 0x88 (a copy of the search each). The flag was still set in the trial (trial.diff leaves emit_dfa.c:18161).
- *Unit D has nothing to time by default.* With no control set, removing the flag and P2 moves no byte of C. "Timed on its own" would compare equal texts, and "the row stays" would not bring the old layout back.
- *The suite is red in unit C.* tests/partlayout/evaluator.py asks gcc itself whether the body copies (`gcc_copies`). Run on its own witness `^(a)b` (BASE all OK; trial S with only `-Werror` dropped, so the trial's unused class table does not hide it): `--part-layout=prefilter:inline` MISMATCH "stamp: expected 'prefilter=inline', artifact 'prefilter=inline/held'"; `prefilter:shared` and `--part-residual=shared` MISMATCH "expected shared (one local symbol), absent"; on `^\s+|\s+$`, `compound:inline` MISMATCH "rx__f_search: expected inline (no symbol), present". (`--part-inline-rank=R2` and `find:inline` stay OK.) The suite's `gcc` section also requires the refusal "can never be copied" on this prefilter (run_partlayout.py, `sec_gcc`, H1): with `always_inline` planted, BASE is refused with that text, trial S compiles.
Fix: remove the flag and P2 IN unit C, with the partlayout edits of READINESS-2. (D cannot come first either: while the address tables stand, an `inline` control on this body does not compile, S1112.) Then unit C's timing is the timing of the copies too, and section 8 should say so. If a shared body is wanted, that is an attribute (`noinline`), a different change from "the row stays".

### READINESS-2 CONFIRMED, maintenance / speed: the find body has its own "may not be copied" test, by role the fourth reader; and unit D's reader list misses most of its readers
Section 4: "`PcrecPl.uncopyable`, `part_copyable`, layout row P2 | nothing (unit D)". Section 8: "a body without label addresses may be copied into its callers".
- `find_body_shared` (emit_dfa.c:2394, read at :2447) writes `noinline` on `<p>__find` and `<p>__span` for every artifact on the attempt route, "a body that keeps label addresses in a static table ... which gcc refuses to duplicate". It tests the ROUTE, not the flag, so a grep for `uncopyable` does not find it. Seen: `--engine=dfa` on `^(a+)b(c+)` prints `static __attribute__((noinline)) int rx__span(`. After C the reason is false and the bodies stay out of line. state_code_arch.md S26 already names it ("the writer's two other tests (there are states; this is not the find body)").
- Not in section 6: tests/partlayout/writers.tsv:35 (I1), fixtures.tsv:28 `constraint-copy` and :32 `held-compound` (`comp_a=P2`), run_partlayout.py `p2` section (floor 35 artifacts whose every part is P2), `ROW_FLOORS["P2"] = 300`, `sec_gcc` H1, evaluator.py:254-263; docs/spec/facts_listing.md 4.4 (column `copyable`, "as-emitted (row P2 ..."), registry.md:215 (the name list), tuning.md 2.51 P1a and P2a beside the P2 row; `PcrecPartFacts.copyable` (internal.h, compile.c:5080) and `PcrecPlPart.copyable`; src/gen/NOTES.md. A deleted column of a listing is a contract change (D80).
- S1112 and S1125 are the rows that watch P2, and both go with it. Section 8 names no witness for D in their place.
Fix: list these in section 6; state D's decision on `find_body_shared` (drop with timing, or keep with a new stated reason); witness for D: evaluator's `^(a)b` under `prefilter:inline` expects `inline`, no symbol, and a row that puts `uncopyable`'s effect back.

### READINESS-3 CONFIRMED, maintenance: section 6 names no sabotage row for unit B, and unit B moves the anchors of at least 13; S4090 is missing for unit C
Section 6: "sabotage rows anchored in the old writer: S82, S235, S5274, S5294 (all in the part that stays), S4120".
- *Unit B.* By scripts/anchor_map.py on src/gen/emit_finish.c (24 rows in the file): in functions section 4 moves: S5904 (`write_jump`); S5941, S5942, S5943 (`write_run`); S5908, S5909, S5923 (`write_start`); S5905, S5906, S5911, S5925, S5927, S5930 (`write_state`). All 13 have `SAB_FILE="src/gen/emit_finish.c"`; S5904, S5930 and S5941 have a second edit pair that stays behind or moves. A row whose file no longer holds its anchor plants nothing.
- Section 4 does not say where `write_end`, `test_of`, `choose`, `intervals`, `add_move`, `write_ops` go. The writer cannot do without a test of a set and a write list. If they move, S5915 (`intervals`) and S5910, S5912, S5921, S5926 (`write_end`) move too: 18 rows.
- *Unit C.* S4090 is anchored on the `dist` row of `acc_value_kinds[]` with `avk_att_wide_dist` (emit_dfa.c:4744-4746), a column section 4 deletes, and its reach test greps `last_accept_position = scan_position - (accept_cell - 1);`. It guards condition 2's sibling (a distance read from the next byte's class: `^(?:abcd\b|ab(?=cd))` on `abcde`, 0,2), which none of the design's new rows covers. S4120's reach text also changes with the spelling.
Held: S82, S235, S5274, S5294 are in `emit_attempt` and in text that stays. S4801 and S4001 (same table) keep their anchors.
Fix: name the 18 under unit B and S4090 beside S4120.

### READINESS-4 CONFIRMED, answer or hang if built from the text: "three places in scanedge.c" are four comparisons, and one is another question
Section 3: "Its readers: `dfa_edge_stays` (which goes), three places in scanedge.c, `STAYS` in mark_regs.c, `one_way` in emit_finish.c, and the walker's record." Each one's exact question:

| place | asks | same question? |
|---|---|---|
| emit_dfa.c:6091 `dfa_edge_stays` (3 callers, :5291, :6068, :6100) | `tr[s][class] == s`; a dead cell is -1, so no | yes |
| scanedge.c:468 | `t == p`, `t = tr[p][cls]`, after `t < 0 \|\| t >= n` | yes |
| scanedge.c:514 | `t == s`, `t = tr[s][cls]` | yes |
| scanedge.c:595 | `nx == s`, `nx = tr[s][cls]` | yes |
| scanedge.c:613 | `t == s`, `t = tr[cur][cls]`, `cur` walking down the chain | **no: "does the chain come back to its HEAD"** |
| mark_regs.c:695 `STAYS` | the step AND its list `L`; for the newline class, also the last-newline cell `ncls`, with the same list | yes, asked twice: on `C` and on cell `ncls` |
| emit_finish.c:335 | `tr[c] == s` over all `ncell` cells, whatever the list; -1 cells skipped before | yes, without the list |
| the walker's record (trial `ow_state`) | the step, not the newline where there is a last-newline view, not where this class ends here | the step is; conditions 2 and 3 are the walker's |

The code's own comment at emit_dfa.c:6084 names `nx == s`, `t == p`, `t == s`; a grep for `t == s` finds two lines. Written as `pcrec_dfa_stays(d, cur, cls)` at :613 the guard asks another question (`cur` onto itself), and a chain that leads back to its head is stopped only by the neighbours `same_shape` and `indeg`. I did not find a pattern that reaches it (SUSPECTED for the hang, CONFIRMED for the different question); 0 movers would not show it.
So one inline function can answer all the others with 0 movers, if: `pcrec_dfa_stays(d, s, cell)` is `d->st[s].tr[cell] == s` with a CELL (0 to `pcrec_dfa_ncell`), not a class, as `one_way` and `STAYS` pass `ncls`; `pcrec_dfa_stays_same(d, s, cell, list)` adds `pcrec_dfa_step_op(..) == list` on the raw list id. The newline conjunct stays in mark_regs.c as a second call. The effective list (`writes(w, l) ? l : 0`) must not enter it: `STAYS` compares raw ids.
Fix: name :468, :514, :595 as the three and :613 as staying; say "cell".

### READINESS-5 CONFIRMED, maintenance: unit A's one witness is not named, and it moves
S4610 is anchored at `return d->st[st].tr[cl] == st;` (emit_dfa.c:6091, `dfa_edge_stays`, "which goes"). The design does not mention it. It must be aimed at src/core/internal.h, and it is then planted for the scan-edge pass and the group step too, which its text (suites `codegen harness`, one target file) does not cover. No row watches `pcrec_dfa_stays_same`; plant: it ignores the list (S5855 is near but anchors `loop_of`'s choice).
Also row 52 of architecture.md lists `dfa_reseed_exact`, `dfa_s0_reentered` and known.c. Read: they ask for an edge into a seed or into `s0` (emit_dfa.c:9626, :11156), or walk edges (known.c:85, :133), so leaving them out is right. The design should say so, since it closes the row.

### READINESS-6 CONFIRMED, maintenance: more readers section 6 lacks
| reader | what moves | unit |
|---|---|---|
| tests/core/tune_return_check.py:43 `READERS` | every file under src/ that reads `opt->tune`, by name; the class kit's choice reads it (`choose`, emit_finish.c:85). state_code.c is a new reader, and emit_finish.c may stop being one | B |
| tests/core/start_readers.tsv:61 | `emit_attempt`, role EMIT, reads `s0,s1g,s1u`. The start list takes those reads to the record function: red on a missing reader and on a stale row (S3949, S3952 use this check) | C |
| src/core/harness_levers.def, harness_levers_check.py, docs/testing.md, tests/axes/run_axes.sh | the lever `walker-loops`: section 6 says only "swept by `test-axes`". A sweep needs a count that the lever moved something | C |
| docs/spec/tuning.md:1348 (`<PREFIX>_DFA_SCAN`, "the per-start compute...") | the same wording as match_api.md:2202. The design names tuning.md only for P2 | C |
| docs/spec/limits.md 8.1 P3 (:353), src/core/limits.h | "a computed-goto jump-table entry about 8.7 us" as the reason for two limits: no such entry is written by this scan any more. limits.md needs two places (:110 and :353), not one | C |
| comments that state the old form: emit_dfa.c:13, :2391, :4655, :17917-17940, sb.c:109, :136; part_layout.c:307; internal.h:4197, :4866; src/gen/CLAUDE.md:3, NOTES.md; tests/assertions/wordb_engattempt.rxt:2, :27; docs/testing.md:2631 (analyzer note) | wording | C, D |
| architecture.md rows 52, 63, 64, 65 | 52 and 64 close; 63 names emit_finish.c; 65 names `pl.uncopyable` | A to D |

### READINESS-7 CONFIRMED, design: the "one writer" check, as worded, is red at once or counts spelling
Section 8: "under `src/gen`, outside `emit_vm.c`, only state_code.c prints a state label; a count of its callers (2) guards against an empty search."
Label printers under src/gen outside emit_vm.c today: vm_stmt.c:183 (`%s_L%d:`, the VM's records, which also write the word tree of `vm_isl_emit`), :1398, :1411; emit_iter.c:293; emit_dfa.c:15977, :16028 (the table walk's scan-edge labels), :18590, :18591 (`_dead`, `_done`, which may stay); emit_finish.c:487, :617 (`end%d`, `lost`, the readings, which section 4 leaves with the group step). A check on "prints a label" is red on vm_stmt.c. A check on the two spellings `%s_s%d:` and `s%d:` is green, but a new writer that spells `q%d:` passes. The count of callers does not help there.
G2's measure "functions outside the VM that print a DFA state as code: 1" has the same gap.
Fix: list every label-printing line under src/gen by file and function, as tests/core/start_readers.tsv does for starts: a new one is red until it is entered. The plant: a second state printer under another label name.
The "records" check can fail and counts the right thing for the two customers; it needs a count of states walked, for each customer, or it is green on none.

### READINESS-8 CONFIRMED, doc: the reason given for "after the finisher" is not true
Section 4: "Both edit emit_finish.c's callers and mark_finish.c, hence the order."
The finisher edits compile.c, select_engine.c, mark_finish.c/.h, internal.h and one line of emit_vm.c. It lists emit_dfa.c under "no change" and does not name emit_finish.c. This design's units edit emit_finish.c, emit_dfa.c, mark_regs.c, scanedge.c, internal.h, compile.c:5080, part_layout.c, and nothing in mark_finish.c. The callers of `pcrec_emit_finish` and `_call` (emit_dfa.c:2216, :19846, :19880) read `job->finish`, which the finisher leaves. No function is edited by both, and no sabotage row of the finisher's list is anchored in a function this design moves. The units A and B would build on BASE without the finisher. D254 orders the BUILD after it, which is reason enough; give that one.
"written where a standing row says `fills: walk`" is right in effect: the attach builds `job->finish` there, and the emitter reads `job->finish`.
What will have moved: line cites into compile.c, internal.h (`FinisherRow` fields) and emit_vm.c. Section 6 cites two of those kinds by line only once (sb.c:137, emit_dfa.c:57), both untouched. lane/capu4d4 and lane/jitsteps are ancestors of BASE. main has moved since in src/ir/dfa.c, src/ir/nfa.c, frame.c, dfamemo.c and mark_finish.c, none a site here.

### READINESS-9 CONFIRMED, design (ruling D240): a compiler function is not what D240 asks for
Section 3: "Each row is a function of its own (D240)." D240 (2): "each planned search step is written as its own function; an exception needs a measurement", read by main as "the emitter writes the function; scalar, table and vector are bodies of that one function". It speaks of the GENERATED text. The run loop here is written open in each state (`while (at < end && T) at++;`). The group step does the same today, so it is the noted deviation (architecture.md row 61), but the design now adds a second customer.
Fix: say that the loops are open text, that this is the noted deviation, and give the measurement (or time the macro form), instead of citing D240 as met.

### READINESS-10 CONFIRMED, doc: the question to the owner has the price but not the gain, and leaves out the copies
Section 10: "What he should know: a very large pattern close to the size limit may cross it ... and gcc needs up to twice as long".
The gain (23 to 15 and 78 to 39 cycles a matching call) is only in "In short", not beside the price. He is asked for unit D without a word on what it does; by READINESS-1, gcc may write the search twice (`rx_search` and `rx_search_in`) once unit C lands. "after the finisher's table" is his own order (D254). The sentence "none is known in the corpus" agrees with section 7.
Fix: one line of gain, one on the copies.

## PROBED-AND-HELD
- **0 movers for unit A** is possible: all readers but :613 reduce to `tr[s][cell] == s`; dead cells (-1) never equal a state; the DFA searches carry no lists (`op` NULL, read as 0), so the list form is safe on them too.
- **The abi list** (section 6): grep for the number 121 as a whole word in src, tests, scripts, docs/spec, lib, cli, memfn: emit_dfa.c:57, match_api.md:211, :212, :215, :1691 (four), run_codegen_tests.sh:3404, S693, the pins of run_recursion_identity.sh. Other hits are history notes or requests of the kit. Complete.
- **tests/memfn/run_presence.sh** reads `for (start = ` on attempt artifacts. Its three patterns are `(?m)^..`, where more than one start matches, so the loop over starts stays. run_dfa_stamps.sh:238 and run_premul_table.sh:286 read `const size_t start_max = `, which the design keeps. run_codegen_tests.sh:285 asks only that the loop is absent elsewhere. run_gstart_diff.sh:226 and check_parts.py:210 read `start_max = search_from`, kept.
- **tests/codegen/manifests/m5_stage1_stamps.tsv** has no attempt artifact among its 13 patterns.
- **docs/guide** has no sentence on the attempt scan's form.
- **"Compounds: none, a part is a compile of its own"** holds for the text; not for `copyable` (READINESS-1).
- **Rulings kept.** D254's requirement, sentence by sentence: a write on a step (`CodeWay.writes`), a position saved when the walk goes on (`s0 = r0; last = at`), more than one start (two registers in order), "its records can carry it" (left to lens records), "builds none of it" (section 5 and 10). D252: no row of the two tables names a compiler; the loop-over-starts rule cites gcc as its reason, but the text and the row are the same for all. D210: no vector code. D212 addendum 1: the hold is lifted for this piece by D254, and the units stay inside it. D77: no field without a customer today, except `stay_not_nl`, which the walker needs. D233: section 8 asks for the cause of every worse cell and stops on a class.
- **Runs:** 5 patterns compiled by BASE and trial S with their symbols read; the partlayout evaluator on 2 witnesses, 7 control settings, both compilers; about 60 pcrec compiles.

## For another lens
- soundness: two of the named witnesses look unable to fail. `^[^,]*$` on `ab\n` (condition 3): greedy, so both the right walk and one that loops over the newline answer 0,3; try the lazy `^[^,]*?$`. `^\w+\b` (condition 2): no class that stays is due an end; try `^\w+\B`. By reading only, not run.
- evidence: the trial's `s` artifacts contain gcc's copies of the search in its callers (READINESS-1); whether a timed cell sees them depends on the entry the driver calls. Not checked.

## End
CRITIC COMPLETE
