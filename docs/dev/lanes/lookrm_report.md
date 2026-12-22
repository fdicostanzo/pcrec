# Lane lookrm: the necessary run is chosen where the machine is known (unit RM)

Branch lane/lookrm, on lane/k192fix2 56e4670f8. Design: look_locate.md rev 3, section "RM", on lane/looklocdes3. Nothing of PAIR, SPAN or TABLE is built.

## Summary

- Both parts are built. Generated C and `--emit-facts` match the base on 10,195 patterns under 30 option settings: 0 moved artifacts, once the one listing cell the design moves is allowed for (below).
- All six plants of the design's table are caught, and the unplanted tree is green.
- Ten local suites and `make strict` are green. `make test` as a whole and the touched sabotage rows are owed to the cloud.

## What changed

| commit | what |
|---|---|
| 05cf8493d (a) | `PCREC_FIRST_ROW` and the new `PCREC_FIRST_ROW_OR_NONE` (NULL when no row holds) are one walk with two fallback policies. req.c's `RB_ROW_SCAN` is deleted. tests/core/first_row_check.py holds each table walked by the first to a last row that no option denies and whose test always holds. |
| 005247024 (b) | The walk returns both runs it can choose (`RbTops`). `run_choice_rows` in src/facts/facts.c takes one, and refuses if asked before the forward machine is built. `rb_top_back_displaces` and `fwd_reentry` are deleted. `pcrec_job_has_forward_scan` is the one spelling of the driver's build condition for the readers the design names. `--harness=run-choice` prints the row that answered. |
| 2b446957b | Compile fix for (b), and the regenerated cloud mech table. |

**005247024 does not compile on its own**: its accessor sat above the enum it reads. I committed it unbuilt during the box hold, and main saw the failure at 01:17. I added the fix as its own commit because main had already merged the earlier one elsewhere. Squash the two if every commit must build.

New files: tests/core/first_row_check.py, tests/core/run_asked_check.c, sabotage rows S4797 to S4801.

## Design departures

- `facts.def` is in src/facts/, not src/core/ as the design says.
- `--emit-facts` moves in one cell: `req_whole_run`'s last column reads `owner src/facts/facts.c`, was `src/facts/req.c`. That is the owner cell the design tells RM to change; the listing prints it. No spec sentence cites it. The sweep rewrites exactly that cell in the base's listing and compares the rest.
- The design's table has six plants; two of them (guard removed, guard on states only) and the dropped `req_restored`, the LAST-ROW-UNTESTED walk and the real test in a last row had no row, so I used five ids, S4797 to S4801.
- S3677 now reads the engine option in the plant, since `fwd_reentry` is gone. It is the same plant only on its witness's route, `--engine=vm`.
- More files moved than the deliver file lists: also req.c, facts_derive.h, facts.h, facts.def, kset.c, emit_dfa.c, the core tests, two comment lines of tests, sabotage rows, architecture.md, span_arms.md, plan.md (one reference) and two CLAUDE.md files. The design's text names or implies each.

## Checks run

On the dev box, 2026-12-22 from 01:33, at most 4 processes. The suites ran on 2b446957b. The sweep ran on the same source, before that commit was made.

- **Identity sweep** against 56e4670f8: 6,262 corpus patterns, 1,134 generated lookbehind shapes, 2,799 contradicting-assertion patterns (dead.py's generator, seed 275). Settings: byte and utf8, `--engine=vm` in both, `-fprefilter` on the VM, the four `-fno-req-*` options, two analyses, and each of the six `--harness=restore=` arms in byte, utf8 and vm. C, exit code, stderr and listing: 0 differences, 0 internal errors, 0 timeouts in all 30.
- **Commit (a) alone**: 0 differences over 7 settings, listing unnormalised.
- **The sweep can fail**: with `rb_rep_rows` walked by LAST-ROW-UNTESTED, `restore=rep` moves 752 artifacts and refuses 43 patterns with an internal error; the default setting moves none.
- `make strict`: rc 0.
- rc 0: test-codegen, test-prechecks, test-lookaround, test-core, test-registry, test-compound, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size.
- cloud_population.sh, check_sab_reach_arms.py --selftest, start_readers_check.py, summary_lint.py --drift: green. The last names two summaries as drifted; neither cites a file this lane touched.

Not checked: `make test` as a whole, test-axes, the sanitizers, `make alloc`. The arm of `[facts-choice]` that says the trace moves no byte has no plant of its own.

## Sabotage rows

One local run on 2b446957b, 16 rows, all DETECTED, 0 unreached.

| row | what |
|---|---|
| S3455 | re-aimed: the choice takes the wide run though a landmark is kept |
| S3480, S3484 | re-aimed: the `no-reentry` row loses its `-fprefilter` or its engine clause |
| S3677 | new plant text, header reworded |
| S474, S494, S3683 | re-anchored, intent unchanged |
| S1907, S3382, S3713, S3715 | untouched, run because their functions were edited |
| S4797 | guard removed: tests/core/run_asked_check.c |
| S4798 | guard asks for states only: run_dfa_stamps.sh |
| S4799 | `req_restored` dropped: run_facts_checks.sh |
| S4800 | a req.c table walked by LAST-ROW-UNTESTED: first_row_check.py, and the sweep above |
| S4801 | a table's last row gets a real test: first_row_check.py |

## STATE AT HANDOFF

- Code complete and committed; the last code commit is 2b446957b, and only this report follows it.
- Owed to the cloud, both at 2b446957b: `cloud/main/test/lookrm` (`make test`) and `cloud/main/mechrows/lookrm.rows.*` (the 16 rows above). Not waited for.
- Scratch (sweep script, logs, three builds): /var/tmp/pcrec-pcrec/scratch/lookrm/.
- Rulings read: R-1 (box free) and R-2 (last; `PROCS=4` on every suite make), both followed.
- `scripts/lanecheck` ends rc=1. All nine issues come from the deliver file's `owed:` line, a sentence where the tool wants `none` or box-queue keys (cloud runs are not in that queue). The file is main's, so I left it as it is.
