# finab: units A and B of the finisher table
Branch lane/finab, on lane/finisher 22676c8eb. Design: `docs/design/dfa_engine/finisher_design.md` (build go D253). Unit C is not started.

**Answer: both units are built. Unit A moves nothing: the design's 13 sweeps give 0 movers, 0 asymmetric. Unit B passes every suite, and its
13 sweeps are OWED:** the queue job `300-finab-sweepb2` runs them at 01:20 tonight. Do not land B before that log is green.

| unit | commit | what changed |
|---|---|---|
| A | 5aef610c7 | `pflw_rows[]` is asked in selection by `pcrec_prefilter_language` (compile.c, beside its table), only where the attempt has a forward scan; the row rides on `EngineFit.pflw`. The driver reads it and asks nothing itself |
| B | 7273e457d | `island_refuse()` is `island_refusals[]`: `no-engine`, `groups`, `needs-vm`, `vm-asked`, the same order and texts, asked with a `FinAsk` (compile, fit, the row's answer, `mask`, the two explanations with their places); `fit.caps_verdict` is written before the call |

`src/opt/NOTES.md` follows in dc90552c2. No abi, spec, flag or listing change; no new sabotage id.

## Where the build differs from the trial or the text
- **No design point and code disagreed.**
- B's refusal row holds its message as two texts, before and after the need it names (`says`, `tail`), where the trial had one text with a
  `%s` in it, found by `strstr` and used as a format. Same messages; no format string that the compiler cannot check.
- A's reasons for the language (the default, the safety argument, the nullable decline, `-fprefilter` over it) moved from the driver's
  comment to the header of `pcrec_prefilter_language`, shortened. Comments that named the old names were changed with it.
- `EngineFit.pflw` is NULL where there is no forward scan. The driver's block stands under the same condition, so it never reads NULL.

## For the merge: my hunks in compile.c
Lines are those of 22676c8eb. The first five are at T3's table, the last three in `compile_driver`:

| place | what |
|---|---|
| 2287 to 2291, 2294, 2300, 2318 | comments of `PflwSel` and `pflw_rows[]`; the tag `struct PflwRow` |
| after 2342 | new function `pcrec_prefilter_language` |
| 4375 to 4478, in the block under `if (pcrec_artifact_has_dfa_scan(&cx))` | the driver's own asking (`pfc_*`, `pfls`, `pflw_walk`, the write of `prefilter_lang_why`) goes; two lines read `cx.job->fit.pflw`. The split's test right below it is untouched |

A trial merge with main 626f3c970 (`git merge-tree`) merges compile.c, select_engine.c and internal.h without a conflict; the conflicts are
`docs__dev__lanes.md`, `docs/summary/testing.md` and `cloud_mech_shards.tsv`, all from the branches below mine. The merged tree was not built.
To read there: main must have no new reader of `pfc_*` and no new write to `fit` between selection and that block (at 626f3c970 it has no such reader).

## Checks
| check | unit A | unit B |
|---|---|---|
| the 13 sweeps of the design's section 8, base = the commit before the unit | green: 13 of 13 `DONE rc=0`, all 35 stream lines `movers=0 asymmetric=0` | OWED |
| `make strict` | green | green |
| core, reject | 69 of 69, 723 of 723 (in a copy at A) | 69 of 69, 723 of 723 |
| `make test-codegen` | by B's run | 23 of 23 scripts |
| `run_split.sh` | 7 of 7 | 7 of 7 |
| `run_fixed_captures.sh`, `run_prefilter_collapse.sh` | by B's run | 7 of 7, 72 of 72 |

- **Axes section**, on `tests/utf8/island_illformed.rxt` alone (B): `--engine=vm` 1,325 refusals and `--harness=no-ctx-node` 63, all documented, 0
  undocumented. The `--engine=vm` run ends FAILED, on the floors of the `--engine=dfa` pass it brings along: they count the whole corpus, not one file.
- **Sabotage rows**, each run alone at dc90552c2, all DETECTED: S3035 (aimed again at `ir_vm_asked`), S5413, S5604, S642. All 2,647 rows' anchors
  resolve, and every plant that is meant to compile does (`m6read_check_sab_anchors.py --compile`: 2,616, 0 red).
- **The sweep can see a mover.** Two errors planted in one copy, against the tip: T3's `forced` row made not to collapse gives 448 moved C texts and 8
  moved messages under `-fprefilter-collapse`; the `groups` refusal's test turned round gives 151 moved messages under `-e utf8 --ucp`.
- Plan lint, doc lint, summary drift (0), cloud population: green.
- **The stale pin** for `((ab)+c)+` was not met: the design's commands say `--engine=auto` on the lowered-limits runs, which avoids it.

Not run: the full suite, the sanitizers, the whole axes sweep, any timing.

## STATE AT HANDOFF
STATE: units A and B built and committed; nothing half done.
- OWED: `300-finab-sweepb2`, not before 01:20 and after the kit's timing. Log: `/var/tmp/pcrec-pcrec/scratch/finab/sweepB2.log`; green is the line
  `### ALL DONE sweeps=13 red=0`. It runs in this worktree, so keep the worktree until then. Main queued it, and
  cancelled my own job (`300-finab-sweepb`) at 19:14, to keep the owner's evening free.
- MY ERROR: at 17:04 I ran `bash scripts/m6read_check_sab_anchors.py --help`. bash executed the backquoted `make mech` in its docstring: the full
  sabotage matrix, in the main tree, holding the box lock from 17:20 until main stopped it at 17:33. Nothing in either tree changed. A `.py`
  runs with python3, never with bash.
- OWED: the cloud test of the final tip, branch `cloud/main/test/finab`, dispatched as the last act.
- The queue's `scratchprune` step ran about 15 minutes at the head of the first job, with the box lock held and the box idle. The second job also
  spent its 18 minutes without starting a sweep; I did not look at why.
- `docs/design/dfa_engine/finisher_design.md` is not edited: its status line still says "build go" for A and B.
- Next: unit C, which waits for lane jitsteps' answer. It puts `fit->hosts` for `mask` in `FinAsk` and adds the tree.
