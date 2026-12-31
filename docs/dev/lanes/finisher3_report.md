# Lane finisher3: the finisher design's text after r433

Text only, on lane/finisher. Edited: `docs/design/dfa_engine/finisher_design.md`; one phrase of its line in `docs/design/dfa_engine/CLAUDE.md` ("no build go" was no longer true). Review: r433, `docs/dev/reviews/2026-12-30-r433-finisher2-design.md` (on main).

## Findings

| finding | section | sentence |
|---|---|---|
| F1 | 8, unit C's files | "`tests/ci/cloud_mech_shards.tsv`, planned again from the merged tree by `tests/ci/cloud_units_plan.py mech`"; S6011 to S6013 are in the planted table |
| F2 | 8, the gate | "The gate is the sweeps below AND `make strict`, the full suite and the sabotage rows above. A split struck by the size term is seen by `vmfree` alone." |
| F3 | 2, row 4 and `fills` | row 4 asks "the VM has a prefilter"; the walk half is gone |
| F3 | 3, last sentence of the order | the attach "keeps its test for "the machines admit no match"" |
| F3 | 5, T3's row | "`(a+)\b(b+)` with `-fprefilter` is on the same list" |
| F3 | 6, reader table; 8, S5933 | the attach keeps the test and is S5933's site; plant and anchor written again, suite run again |
| F4 | 8, unit A | "so step 6's second copy of the fit to the job comes here" |
| F5 | 6 | `mark_finish.c` cited by function, without line numbers |
| F6 | 8, unit C's files | "comments ... of the fields it changes (internal.h: ...)" |
| F7 | 2, `fills` | "live: no row of the DFA" |
| F8 | 5, what T3 finds | "one retry a run is enough ... (up to 6 seen, lowered limits)" |

## Notes

- The design now differs from `trial2.diff` in row 4, the attach and the `live` check; its status line says so. The sweeps and plants quoted are of the trial; S5933's plant in the new form has NOT been run.
- Size: 23551 bytes (23482 before). Shortened by wording and by dropping the trial's added/deleted line counts, which `finisher2_report.md` holds. I found no script that limits this file; I held it under 23 KiB.
- Line cites of compile.c and emit_vm.c are unchanged: r433 (F5) read them as holding on lane/k283.

## Validation

`make -s test-doc-lint`: checks failed 0, doc_census 0 problems. No build, no suite, no sweep.

## STATE AT HANDOFF

- Last ruling applied: none (`finisher3_rulings.md` empty). Committed, not pushed. Owed runs: none. Queued jobs: none.
