# r436: one writer for a DFA written as code, the re-check (design round)

**Subject:** docs/design/dfa_engine/one_writer_design.md, revision 2, at 57c382d3d (lane/onewriter). Read against 569c3ecb8; the build would land after lane/capu4d4, lane/jitsteps and the finisher's units A, B, C. The former version was r434. **Dispositions are RULED (main, 2026-12-30): every proposal accepted; G3 by the review's own form (the 13 VM cells by name, one limit of 1.5 cycles on their median over the twin's). G7 by the other way (R-2: the words follow the trial, since the review's way moves 19 timed patterns). All are text; lane onewriter3 makes them, no further round: main checks the result against this list.** Critic texts beside this file.

**In short.** The rules now give right answers: a model written from the words alone agrees with today's code on 792,803 calls, and no critic found a wrong match. What is left is text, and no new timing is needed. Unit A is ready after one sentence, unit B after two corrections, unit C not yet: its list of readers misses five test suites, and the exception main proposes for its gate cannot be run as worded. The price told to the owner is too low: the 13 VM patterns that lose do so by 0.6 to 1.2 cycles over five runs, not 0.6.

| unit | ready? | what is missing |
|---|---|---|
| A | after text fixes | G9 |
| B | after text fixes | G1 (else its gate, 0 movers, goes red), G8; G2's row of ties (G6) |
| C | no | G2 (readers), G3 (the gate) |
| the owner's question | no | G4, G5 |

## Lenses
| lens | model | question | caught |
|---|---|---|---|
| fix-induced, with closure of F1 to F10, F14, F15, F18, F24 to F26 | opus | would code built from the words of sections 2, 3 and 5 be right | G1, G6, G7, G10 |
| readiness, with closure of F11 to F13, F16, F17, F19, F21 to F23 | opus | can each unit be built and landed; is each figure and each sentence to the owner supported | G2 to G5, G8, G9, G11, G12 |

Two critics, as the launch asked. The coordinator checked every finding below itself; how is said in each.

## Findings: a rule is wrong or missing

- **G1 The group step's end does not say what an unset reading is. FIX-NOW (B).** `read[]` holds -1 where no match can end. Section 2's row says "the one reading, where all of `read[]` agree" and "`end_way` = `read[class]`". Today's code leaves the -1 out of the agreement, gives `'\n'`'s class `read[ncls]` where it has none, writes `end_nl` only where both are set, and sends a -1 that is still chosen to the trap. Built to the letter, 135 of the corpus's 438 artifacts with a group step move, and unit B's gate asks for 0. No answer changes. Checked: both variants differ from today on `(a+)(b*)(?:\n(c)?)?$`; `write_end`, emit_finish.c:280. Fix: that sentence. (FIX-1)
- **G2 Five suites that read the walker's text are not in section 9. FIX-NOW (C).** Each goes red, or asks nothing, when C lands:
  - `tests/codegen/run_dfa_uniform_fold.sh` knows a DFA by `_byte_class[256]`, which C writes only for a `switch`; the critic counts 203 of the 492 patterns as "no DFA scan".
  - `tests/assertions/run_gstart_diff.sh` greps `(start == search_from)`; its floor is 10 patterns, today 17 of 21, new 9.
  - `tests/codegen/run_prechecks.sh`, [5.12g] and [5.12i]: `(start == search_from) ?`, today 1, new 0.
  - `tests/anchored/match_here.py`, `split_forms`: `__f_seed_state[` and `is_accepting_by_class`; floors 160 each, new 0 in the critic's sample.
  - `tests/codegen/run_fallback_table.sh`: `^(\p{Xwd}{1,3})?$` (utf8, `-fprefilter`) is a witness of a retry for size; the new text fits, so the stamp goes from `size-cap-retry` to `selected`.

  Also unlisted: the help line in cli/main.c ("computed-goto attempt engine"), a comment in compile.c (`goto *targets_K`), APPROACH.md, README.md. Checked: the greps run on both texts, and the stamps. Fix: the rows, each with what the suite reads instead; a new witness for the retry. The lesson is the class: a text that gets SMALLER moves size witnesses. (READY-2)
- **G3 The exception for unit C's gate cannot be asked as worded. FIX-NOW (C), before the owner reads it.** "The class of section 7 is let through up to 1 cycle a call, on VM artifacts only." The rule asks classes of 20 cells or more; cut to VM artifacts the class has 13, so no such class is ever asked, and the whole class of 27 stays over the mark. The rule's second mark, 2 %, is not mentioned (the class stands at 6.7 %). And one of the five runs has the 13 cells at +1.17, over the proposed limit. Fix: name the 13 cells; one limit on their median over the twin's, no percent mark; the 14 DFA cells under the old marks; the class of 27 not asked; written into `ana.py` with a planted loss it refuses. The limit has to stand above the spread already seen: 1.5 cycles would. (READY-3, READY-1)

## Findings: text

- **G4 The loss is told in four sizes, and the VM cells' at its mildest. FIX-NOW, before the owner reads it.** The head has 0.6 and 0.7, section 7 has +0.64, +0.68 and +0.81 (the form that would ship), section 11 "two thirds of a cycle". By engine, median less the twin's:

  | run | all 27 | 14 DFA | 13 VM |
  |---|---|---|---|
  | the verdict run | +0.64 | -0.17 | **+0.87 (9.5 %)** |
  | ten other placements | +0.70 | -0.05 | **+1.17 (12.0 %)** |
  | front.txt | | -0.37 | +0.62 |
  | front2.txt, two runs | | | +0.75, +0.62 |

  Section 7 quotes front.txt's split beside the verdict run's class. The +0.68 is a plain median, the +0.64 is less the twin's. Checked: recomputed from both cell files. Fix: one statistic everywhere, and to the owner: "13 VM patterns turn a too short text away 0.6 to 1.2 cycles later, on 9 to 13". (READY-1, READY-6)
- **G5 The owner's question shows a mild example of the lost range. FIX-NOW, before the owner reads it.** It names a family that loses 9.7 %. Section 6's worst are N different sets, 1,854 to 979 (47 %), and N different loops, 1,793 to 1,503 (16 %). Name the worst first. (READY-5)
- **G6 The order of the ways, and a start list without a case. FIX-NOW (B).** Ties go to "the second" and "the first", but the order is not stated: the first class of each way, `'\n'`'s own way last. Another order would move bytes in B. A start list without a case is `CODE_FAIL` in both compilers and undefined in the text. (FIX-4; read in `pcrec_code_add`, walker.inc and `start_record`)
- **G7 The dropping rule for start cases and the trial differ. DOC.** `(?m)(?:^|\G)[ab]*$`: by the words the case "at 0" goes; the trial keeps `if (at == 0) goto s1;`, since it looks at the last two cases only. The words are right (at 0, `search_from` is 0 too). Say why, and have the build look at every pair of neighbours. Checked. (FIX-3)
- **G8 Five of unit B's 18 sabotage rows stay in emit_finish.c. FIX-NOW (B).** S5921's and S5926's anchors stand unchanged in the trial's emit_finish.c; the conditions of S5910, S5927 and S5930 are there too, respelled. Two lists. Checked: all 18 anchors counted in both files. (READY-8)
- **G9 Unit A is not in the trial, and the text does not say so. DOC.** `one_way` is also given to A as a reader, though B deletes it: leave it alone in A. (READY-9)
- **G10 The "uses" of the group step are counts of something else. DOC.** `rows.py` counts every row line the compiler prints, also of bodies it throws away and of walkers `--engine=dfa` brings in. `with-the-way` 158 should be 0: a way of a group step always goes to a state. Checked: `(?:\Aa|b)+` prints three end rows, and its artifact holds neither a state in this form nor a group step. Count shipped text, by customer. (FIX-2)
- **G11 "No function is edited by both" is false. DOC.** Unit C takes out the reader of `uncopyable` at compile.c:5080, in `compile_driver`, which the finisher's A and C edit. One line; the order stands on D254. Checked. (READY-7)
- **G12 What the repository cannot give. DOC.** "2,421 of 2,421" has no committed output; the C was respelled after the timed run (`bytes_s` differs from `c_bytes.tsv`) and the proof that the code stayed the same is not committed or named; "an early return" was tried and has no file; the load has none; `front2.py` holds absolute paths. Section 7's table is the arm with every body free to be copied, section 6 the form as decided: say so once (as decided 13.8 and 50.1 for 13.8 and 51.3). (READY-4)

## The earlier findings
| state | ids |
|---|---|
| answered | F1 (its row lacks G1), F2 to F10, F11, F12 (G5), F13 (G3), F14, F15, F18, F19, F21, F24, F25, F26 |
| partly | F16 (new mixes: G4, G12), F17 (G2, G8), F22 (G11), F23 (G4, G5) |
| open on purpose | F20: the text leaves it open and says what a row for one state would need, as ruled |

By id: FIX-1 G1, FIX-2 G10, FIX-3 G7, FIX-4 G6; READY-1 G4 and G3, READY-2 G2, READY-3 G3, READY-4 G12, READY-5 G5, READY-6 G4, READY-7 G11, READY-8 G8, READY-9 G9.

## Probed and held
- The walker built from the words alone: 108 patterns, 400 states, 792,803 calls, 0 differ. It can fail: without condition 3 or 4, 3 and 4 patterns do.
- The trial on 92 patterns of the critic's own (walker, group step, utf8), default and `--tune=-2`: equal to today and libpcre2.
- Section 5's two tables, the several-starts step and the saved position, by hand on 21,845 texts each: right.
- The cause of the loss. `front2.py` turns one jump round and changes nothing else; that takes the loss away in both runs (-0.22), in 12 of the 13 cells (the other did not lose there).
- Every figure of sections 4, 6 and 7 not named above, from the committed rows; all 21 families' largest counts, asked of both compilers again.
- The round's own re-runs: verdict.txt byte for byte, as_decided.py, `--selftest` (4 refusals), hard.py (116 lines), 16 plants red, ident.py (0 movers).
- Compound artifacts, which neither critic asked: 252 compiles of 126 split patterns with the new text, all accepted by gcc, never two walkers in one. Their answers were not compared; `match_here.py` is the suite for that, once G2 is fixed.
- **Not probed:** find-all as a loop on new patterns; the one-writer check's list was not counted out.

## Freeze notes
- lane/onewriter, main (2b3b0969f) and the rulings did not move during the round.
- 569c3ecb8 is lane/jitsteps' tip, holds lane/capu4d4, and is not on main. Main has gained K283 and K284 since they parted. The trial still applies to main's source by a dry run, and emit_finish.c is the same in both.
- onewriter2_rulings.md is ignored by git and stands only in the worktree, not on the branch as the launch says. The design rests on R-2: quote it in the review or the plan row before the worktree goes.

## For the guide
- An exception proposed to a frozen rule is run through the rule's own program before it is offered (G3).
- A change that makes emitted text smaller re-asks every witness that exists because a text was too big (G2).
- A loss is told by the group that carries it, from every run there is, not from the mildest (G4).

## The rulings revision 2 rests on (main, quoted: the file is not on the branch)
> R-2 (2026-12-30), review r434 (docs/dev/reviews/2026-12-30-r434-onewriter-design.md on main, critic texts beside it): every finding accepted. For the revision (lane onewriter2):
>  - F1 to F15, F17 to F19, F21 to F25 and F24's gate families: fixed in the design. F26 and the rest of F24: a line each under "waits", with the trigger.
>  - F20: leave open whether "table or code" is asked of a machine or of a state. Say in two or three lines what a row for one state would need of the records. Do not decide it.
>  - F11: unit D goes; copying belongs to unit C, with `find_body_shared` decided there.
>  - F12: G4 becomes: no corpus pattern moves to the VM; the largest count of each family before and after is printed; the range that is lost goes to the owner in plain numbers. Goals 3 and 4 change places (F25).
>  - F14: the short spelling becomes a real compiler output in the trial, compiled, run against today's answers and libpcre2, and timed. A design may not rest on a text nobody ran.
>  - F16: one run, one text, named, for every figure in the document; that run has new placement seeds. Its raw rows are committed, or a table of them from which each figure can be computed.
>  - k285c reported load on core 4 from about 13:37 to 14:07 today: say which of the earlier runs that touches; the new run stands on its own.
