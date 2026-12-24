# scratchprune: a clean-up tool for finished scratch that cannot delete too much (D226)

## Summary

`scripts/scratchprune` lists and removes the scratch of finished work; `scripts/saferemove.py` is the only code that removes.
`scripts/tmpdir.sh`'s age prune and `scripts/wtprune --dir` now go through it, and none of the three holds a recursive remove.
Nothing real was deleted, moved or marked by this lane. The first list is `scratchprune_evidence/first_list.txt`:
268 items, 297.2 GB to remove (33 review folders, 87 lane folders, 148 children of `mgr/`), 498 kept.

First real run, after the owner has read the list: `scripts/scratchprune --mark-root` (once), then the `--apply --count N` line a
fresh dry run prints. The space comes back 24 h later, at the next `--apply` or `--purge`.
**Until `--mark-root` is run the age prune does nothing either**; each queue job start says so in one line.

## What was built

- Sizes: scratchprune 663 lines, saferemove.py 324, comments included. That is more than "small"; the rules are one table of ten rows.
  tmpdir.sh lost its shell judge. Test: scratchprune_cases.py 1,122 lines, wipe.py 33.
- Rules, stages, undo, limits, what is not covered: `docs/dev/cleanup/scratchprune.md`. Keep list: `docs/dev/cleanup/scratch_keep.txt`.
- The age prune uses the same two stages, so what it takes can also be undone for a day. It deletes only what age runs held; the big
  deletions wait for a plain run, so no queue job start pays for them.
- Two old behaviours are gone on purpose: the prune no longer opens read-only trees (no chmod: they stay and are said), and
  `--prune 0` is refused (at least 1 day).
- Docs: scripts/INDEX.md, scripts/CLAUDE.md, docs/testing.md, BOILERPLATE.md (evidence is committed), the manager's landing.md, the critic
  skill section 9.

### Against the manager's sketch (est.py): 20 folders it would delete are kept, none the other way

The sketch ran earlier the same day; the comparison is with this tool's 17:14 dry run.

| reason | folders | size |
|---|---|---|
| holds a clone of pcrec (a repository no test made) | crit-keep-design, crit-earlyref, classfold | 35.4 GB |
| changed after its review was filed | crit-altbound-code (31 min), crit-vmreach, crit-lmspine (9 s), crit-fliprev2-sound, four old ones | 5.9 GB |
| read-only directories, or a socket | crit-langtext, crit-u7span, crit-u7span2, toolrowsfix, toolrowsfix2 | 2.1 GB |
| review not named as `rN-topic` in the index or its notes | four crit-memfn-* | under 1 MB |

Also different: a lane whose branch was just made counts as "merged" for git. The sketch would have taken a running lane's scratch
two quiet hours after its start (this lane's own folder is the example); the tool asks for a commit of the branch's own, or a report
on main, and for the worktree to be gone.

### For a ruling

1. **Cited directories: keep them whole (built so).** In the folders to remove, documents on main name 62 files (92 MB) and 12
   directories (1.05 GB; three of them make up 0.94 GB). In all of scratch it is 5.1 GB, not the 17 GB of the sketch. For 0.4% of the
   gain a second rule for directories is not worth its risk. A document that names only a lane's folder does not keep it.
2. **Clones of pcrec: 36 GB stay** (with adm1221fix, 0.7 GB). "Every commit of the clone is also in the main repository" would show
   that nothing is lost. The brief says "else stays", so it is not built.
3. The caps (40 folders or 100 GB; age rule 1000 entries or 100 GB) are my choice, UNMEASURED.

### Not mine: other recursive removes

A search outside docs/ and studies/ finds 291 files; in 261 every target comes from the file's own fresh temporary directory (by a text
rule, not read one by one). Read and found to act on something that lives longer:

- `scripts/boxqueue` (3 places: a job's directory under `running/`, `rm -rf "$rd"` and `"$d"`): live queue data
- `scripts/design_move`: the family directory in the working tree, when an apply fails and it was new
- `scripts/monitor_rehearsal teardown DIR`: whatever DIR the caller names
- `scripts/emit_sweep.py` (3), `scripts/cls_identity.py`, `tools/review/plant.sh`: a fixed name inside the caller's output directory
- `Makefile` clean and two example Makefiles: build output by literal or make-variable names
- `scripts/mk_d27_cell.sh` runs none, but prints `rm -rf 'CELL'` as advice; `scripts/wtprune --apply --dir NAME` is the right advice

Among the rest of the 30, test scripts under tests/, memfn/tests/ and scripts/tests/ clear their own work directories.

## Checks run

| check | result |
|---|---|
| scripts/tests/scratchprune.test | 22 cases, 0 failed; 75 planted faults, 75 caught (15 s) |
| scripts/tests/tmpdir.sh.test | 26 passed, 0 failed |
| scripts/tests/wtprune.test | 80 passed, 0 failed (4 new) |
| scripts/tests/boxqueue.test | 199 passed, 0 failed |
| make strict, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size | rc 0 each |
| make test-codegen | rc 0, 23 of 23 scripts passed |
| make test-gentimeout (temp-file census), sabotage anchors | 25 passed, 0 failed; no stale row |
| dry run on the real root | 70 s on a quiet box, 146 s at load 17 (15.0 million entries, 3 processes) |
| speed on a test root of 111,058 entries (2.0 GB) | hold 1.7 s, purge 2.1 s, list 2.3 MB |

Scaled from the last row, the first real run takes about 4 minutes to hold and 4 to purge, and its lists about 0.3 GB. That is an estimate.

- The planted faults first found 6 rules the test did not cover, and the kill drill found a real fault: a run killed between two `mkdir`
  calls would have stopped every later purge. All fixed.
- The brief places the test in `make test`'s scripts section. There is none: scripts/tests run on change by `make testscripts` (D48), so
  neither `make test` nor the cloud run covers it. The check that refuses `rm -r`, or `rm` on a bare variable, is in the same test.
- Not tested with a real one, only simulated: another owner's file, another device, a mount under the root, being root.
- A folder is kept when any process's command line says its name, so a shell or agent that quotes a list of names keeps those folders
  for that moment. Seen several times while testing. It errs to the safe side.

## STATE AT HANDOFF

- OWED: the cloud test run named `scratchprune`, dispatched as the last act at the branch tip; its verdict goes to the manager.
- The rulings file is empty. No queue jobs. A critic round comes next.
- For the manager: `--mark-root` after the owner has read the list; plan row [TMP-PRUNE-AGE].
