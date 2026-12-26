# caretua2: the second run of the one-pass `^` search (unit U-A2, 2026-12-25, opus)

## Summary

- Built as `docs/design/caret_scan_design.md` states it ("When the machines do not fit: the compile runs again"). A compile whose first run is a one-pass run and meets a limit is answered by today's compile, a second whole run.
- No shipped compile makes such a run yet: "is this a one-pass run" is the test lever `--harness=first-run-over` alone. No `abi` step, no spec change, no dump changed (R-1).
- What is in `src/core/`: the `ends_one_pass` column of `fit_rungs[]`, `RUN_ONE_PASS_OVER`, the held artifact in `compile_fitted`, `one_pass_denied` in `CompileRun` and `PcrecEmitIn` (to a compound's parts), `CompileRun.again` split into `notes_said` and `tune_returned`.
- New checks: section (f) of `tests/codegen/run_fallback_table.sh` (20 patterns), W12 and W13 of `tests/core/alloc_check.c`, sabotage rows S5490 to S5502.
- **The corpus-wide comparison, the plants and the cost run are queued, not read.** See "State at handoff"; the unit's bar is not shown until they are green.

## Decisions

- **The ladder is asked in one place**, after `fit_walk`: a row whose cell says ENDS, or HELD where the artifact cannot be held, ends the run. The `unroll-rescue` row is never an arrival (`size_term_choose` picks it), so its two sites ask the same cell.
- **A lost match-here machine that is held says no notes.** Today's compile runs next and says them. A held artifact that ships in U-A3 therefore ships with today's messages, as the design has it.
- **What cannot be held ends instead:** a compound's part (the design's rule), and a compile with a listing beside it (`--emit-facts`, `--list-callouts`, `--emit-ir`), since a listing is appended once and two runs would double it. For U-A3: such a listing of a pattern that would be held then describes today's compile.
- **An internal error or a failed allocation of the first run stays the answer.** Row `nomem` covers both and goes on, so a second run never hides a fault.
- **"Today's match-here is a search too"** is read from the finished compile's decision record (`DFA_MATCH` is `"search-filter"`) through a new reader, `pcrec_dec_is_str` in sb.c. Not from the text, and `emit_dfa.c` is untouched.
- **What the lever prints:** `FIRSTRUN`, the part or `-`, `ended` / `lost-match-here` / `held`, then the row or the outcome, on stderr. The trace build has the same as a `one-pass` record.
- **`cli/CLAUDE.md`** was at its size limit: two retired options moved to a new `cli/NOTES.md`.

**Left for U-A3, as the design says:** the bound's note before the first NFA and its clearing at the fork; `to_ladder`'s "moved" question; the column in `--list-axes`; the rows "held always ships", "held never ships", "the bit does not reach a part", "the bound's answer not noted before the fork". Under this lever the two artifacts of a held compile are equal, so `held dropped` cannot be reached.

**Overlaps.** lane/caretrm: compile.c, compound.c, internal.h, and the design document (three table rows here, other text there). lane/k262: internal.h. `scan_choice.*`, `startanch.*` and `emit_dfa.c` are not touched. Eight existing sabotage rows were re-anchored on moved text with their intent unchanged: S627, S1710, S3654, S4789, S5324, S5325, S5346, S5381. `tests/ci/cloud_mech_shards.tsv` is generated: after another lane's rows land, run `make cloud-reweight KIND=mech` again.

## Checks run

| check | result |
|---|---|
| `make`, `make strict` | green |
| section (f) alone, on its own trace builds | green: 20 patterns and the 4 builds: every row of the column that ends a run, both ways of losing the machine, a compound's parts, the `--tune` return; each equal to the default in exit code, artifact and messages |
| W12, W13 alone, single and sustained | green. W12: all 194 allocations. W13: 200 of 6,992, spread evenly; 185 of them fail in the kit's window ask and are the known K222 text, with nothing left live |
| comparison sweep, a sample (160 patterns, both encodings, with `--emit-facts` and `--emit-ir`) | 0 differences without the lever, 0 with it |
| cost, a sample (17 patterns per encoding) | without the lever: median 1.0001 of the old instructions, most 1.0021, peak memory equal within 1 MB. With it a compile that is ended or held costs up to 2.0 times, peak memory up to 1.5 MB more |
| sabotage anchors, field validation of the 13 rows, reach arms, cloud population, `harness_levers_check` | green |

**A rule missed:** the two samples were about 2,500 short compiles, about a minute in all, run outside the box lock; the sweep rule sends anything over 50 through it. Everything after them is queued.

## State at handoff

Built, committed, not merged. Last ruling applied: R-1.

**Queued, verdicts not read** (`worktrees/.boxqueue/`; scripts in the lane's `docs/dev/lanes/caretua2_evidence/`). A red one is this unit's to explain.

| job | what it answers |
|---|---|
| `210-caretua2-corpus` | the bar: corpus and realistic patterns, byte and utf8, by default, `--engine=dfa`, `--engine=vm`, `--no-captures`, and with the listings; without the lever against main, and under it. Each `SWEEP COMPLETE` line must read `plain=0 lever=0` |
| `211-caretua2-genbyte`, `212-caretua2-genutf8`, `213-caretua2-genutf8b` | the same over 6,000 generated patterns: all of them in byte by all four settings and in utf8 by default; in utf8 every 6th by the other settings and every 10th with the listings |
| `214-caretua2-lowcaps` | the same with the lowered limits of `run_fallback_table.sh`: the size-cap and rescue cases |
| `215-caretua2-plants` | S5490 to S5502 planted one by one, each against the part that should see it. `PLANT none` lines must have 0 failures, every other line at least 1 |
| `216-caretua2-cost` | instructions and peak memory over every 6th pattern, three arms |
| `220-caretua2-sections` | codegen, registry, core, spec, cli, compound, resource, library and census sections; not before 02:50 |
| `221-caretua2-identity` | the identity gate; not before 02:50 |
| `222-caretua2-san`, `223-caretua2-sansuites` | ASan, LSan and UBSan: the compiler under the lever over every 4th pattern, and three suites; not before 02:50 |

Jobs 210 to 216 do not start between 00:30 and 02:50. Jobs 210 to 213 compare binaries built from ec2568bfb, whose `src/` is the delivered one; no job touches the `build/` of another lane.

**Owed by main:** the cloud suite; the `mechrows` run of S5490 to S5502 and the eight re-anchored rows at the final commit (more than three rows, so not on this box). The code critic round has not been held.

## Corrections of r382

Lane caretua2fix (sonnet, 2026-12-25), branch lane/caretua2fix. `src/` is as delivered, merged with main.

**The merge** (main at c2fcd2801, lane/caretrm on it). `src/core/compile.c`, `compound.c`, `internal.h`, the design document and the lanes history note merged without a conflict, so both sides' text stands; `make strict` is green. The one conflict, `tests/ci/cloud_mech_shards.tsv`, is generated: made again by `make cloud-reweight KIND=mech`.

| r382 | correction |
|---|---|
| 1 | `2-note` asks under `-e utf8`; under the lever exactly one message must match `analysis 'default'`. S5498 planted: that case is red |
| 2 (a), (b) | `2-compound` (`^\p{Greek}+\|\p{Greek}+$`) and `2-endmark` (`\p{Sc}+\s*$`), both utf8 on the low-size build, expect `(none)` and exactly one drop note of their row. S5503 carries the two plants (`SAB_FILE2`), one class |
| 2 (c) | `2-listing`: `[ab]*a[ab]{12}c` with `--emit-facts`, `- ended match-here-limit`, the listing equal to the default's. S5504 |
| 3 (and 4) | four lines in the design under U-A3: "moved" is asked where it is used; a message belongs to the artifact that ships |
| 5 (a note asked beside the row) | a comment at `2-part` |

- Section (f) alone, in a borrowed copy of 013ebd6bb with its three trace compilers: 23 checks, 0 failed. Planted one at a time (S5498, each half of S5503, S5504): 22 passed, 1 failed each, the case named for it. The rows themselves were not run through the matrix (box lock held); their fields validate.
- `srccli_files` is 175: main's 174 and this branch's `cli/NOTES.md`. `run_arch_blind.sh` 32 passed, 0 failed.
- Also green: `make strict`, cloud population, reach arms, sabotage anchors, field validation of S5490 to S5504. `docs/testing.md` and its summary updated.
- `summary_lint --drift` still names `checkers_lookaround.md` and `pred_mapping.md`: not this branch's anchors.
- **Owed: the 0-mover proof**, queue job `200-caretua2fix-movers` (`emit_sweep.py` against c2fcd2801, default options, byte then utf8, one process; not between 01:00 less its cap and 02:50). Green is two lines `emit_sweep: DONE rc=0`; movers in `$PCREC_TMPDIR/scratch/caretua2fix/movers-{byte,utf8}.tsv`. It reads this worktree and its `build/`.
- Jobs 220 to 223 of the first lane show as cancelled in the queue log; this lane did not cancel them.
- Owed by main: the cloud suite and the `mechrows` run, now of S5490 to S5504 and the eight re-anchored rows.
