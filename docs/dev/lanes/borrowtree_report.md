# borrowtree: a copy of the source for one test, gone when the test ends (D230)

## Summary
`scripts/borrowtree --lane NAME [--ref SHA] [--patch FILE] [--paths PATHSPEC] [--build] [--keep WORD] -- COMMAND` makes
`scratch/NAME/borrow.XXXXXXXX`, runs COMMAND in it, hands its exit code back and removes the copy. Results go to `$BORROW_OUT`,
a directory of the run beside the copy. `--list`, `--return NAME WORD`; `--left` is lanecheck's one line. No C changed.

**Architecture.** One remover, `scripts/saferemove.py`, not changed but for a line of its docstring; borrowtree is a new user of it (scan, written
list, compare, remove). The root check and the process list are scratchprune's own, imported, not copied; `World.held()` got one
argument, `but`, so that borrowtree does not see its own open directory as somebody's use. borrowtree itself has no removing call,
and `no_rm` of `scratchprune.test` now reads its text too.

**How copies are made today** (read and counted 2026-12-24)

| who | how | cleans up itself |
|---|---|---|
| mech matrix, identity gates, cpset, `g2*`, `run_proof` | `git archive` or `cp` into a mktemp directory, with a trap or per row | yes: not converted |
| `emit_sweep.py`, `memgate.py` | reference tree in a directory the caller names | no, reused by the next run: not converted |
| `tools/review/plant.sh` | `OUTDIR/tree` with copied objects | no, and it has an `rm -rf "$T"` (against D226; not touched, see handoff) |
| lanes and critics by hand | `git archive SHA \| tar -x`, then make | no: 737 built copies stand in scratch now; `crit-notknown` alone 42, 16.1 GB |

The command serves the last row: BASE trees, plants, suites in an export.

**What one copy costs** (this box, HEAD 594af78e5)

| | disk | time |
|---|---|---|
| source, all | 348 MB (130 MB without docs/dev and studies) | made and removed again 2.8 s |
| source without docs and studies (it builds) | 61 MB | 0.7 to 0.9 s |
| build/ | 57 MB | 11.5 s at -j3 |

**Sharing build files, measured only.** Hard links (`cp -al` of build/): 57 MB and 11.5 s become 0 MB and 0.003 s; after a one-file
plant make runs 3 gcc lines, 2.5 s, and 4 files become its own. gcc and ar replaced their outputs, so the original's files did not change
(sha256 of all, before and after). But a test that writes INTO a linked file (`>`, `touch`, `strip`) changes the original and
every other copy, and nothing would say so. Reflinks: ext4 here refuses them. ccache is not installed.
**Recommendation:** do not build sharing. The build is 57 of 405 MB; leaving out docs and studies saves 287 MB (71 %) without risk
and is there as `--paths`. If the 11.5 s matter, copy build/ (57 MB), never link it.

## Decisions
- **What is asked before anything goes**, in order: name and full path are still the directory held open since it was made (device,
  inode); no mount; no process with cwd, program or open file in it (asked for 3 s, the last children of a make are still going). Then
  the list is written and synced, and from it: nothing odd or foreign, no `.git`, no repository, no link that points out, top entry
  is the held inode. Then all of it is compared with the list once more, then processes, mount and place again, then the removal.
- **New files of the test** are on the list, since it is made after COMMAND ended. **New, changed or gone between the list and the
  comparison:** nothing goes. **New while the listed files go:** it stays with the directories above it, the rest is gone, and that is said.
- **What is left behind:** signal (TERM, INT, HUP), outer `timeout`, failed patch or build, a disk that fills: nothing but `$BORROW_OUT`. COMMAND's group
  gets TERM, after 10 s KILL. 4 MB are reserved in the record at the start, so that the list can be written on a disk the copy filled.
  SIGKILL of the runner: COMMAND goes on, the copy stays, the next run of the lane names it, scratchprune takes it with the folder.
- **Exit code** is COMMAND's also when the copy stays (a line says so); 125 when COMMAND did not run.
- **Kept copies** are returned by word only; the record's device and inode must be those at its place. No word, no return.
- **For main to rule: a copy with a repository in it stays**, as the brief says. The critic skill's SC-2 does `git init` and `git add`
  in an export before a whole suite, so those copies stay until scratchprune. D226 lets a repository without anybody's commit go; the
  same rule here is one line (`R.repository`). I recommend it.
- **D48 addendum 1** applies (it deletes): `borrowtree.test` is in `make test-remover`; the addendum's list does not name it yet.

## Checks run
- `scripts/tests/borrowtree.test`: 26 cases, 43 planted faults, all caught, about 20 s.
- `make test-remover`: rc 0: wtprune.test, tmpdir.sh.test 26, scratchprune.test 47 cases and 169 faults, borrowtree.test. 0 failed.
- `scripts/tests/lanecheck.test`: 40 passed. `scripts/entry --lint-scripts`: 0 failures. `make test-claudemd-size`, `test-plan-lint`,
  `test-doc-lint`, `test-spec-history`: rc 0. `tests/lib/scan_bare_tmp.py`: rc 0. Full `make test`: not run (no C changed).
- For real: `test-cli`, `test-registry`, `test-examples`, `test-plan-lint` in one borrowed built copy: all rc 0, copy gone after, 1 min 47 s in all.
- Not tested for real, played by a hook: a mount, a full disk (both need root). Another owner's file: only through saferemove's own test.
- Not covered: on macOS (no `/proc`) every copy stays. A process that ignores TERM and outlives COMMAND's first process keeps the copy.

## State at handoff
Branch lane/borrowtree, committed. OWED: none. The rulings file has no entry.
`tools/review/plant.sh` still has its `rm -rf "$T"`; `borrowtree --patch` can take its place, main's call.
Summary drift that is not mine: checkers_lookaround.md, search_kit.md ([CLASS-RUN-SKIP], D221).
My measuring trees m1 to m4 (made by hand, before the command was there) are still in `scratch/borrowtree/`: scratchprune's.
`cloud_test_shards.tsv` has test-remover at an estimate of 215 s; the new test adds about 20 s, not re-weighted.
