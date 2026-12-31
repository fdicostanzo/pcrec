# CRITIC reachprobe-code (lane/reachprobe 312ad2614)

## F1 HOLDS (mechanism), FIX-NOW: fake trees are built unlocked in the shared _clean
run_sabotage_matrix.sh builds $MECH_SCRATCH/_clean/fake/{true,false} with reach_fake_tree; runs sharing
MECH_SCRATCH (supported: clean-tree REUSE, baseline lock) have no lock. A second builder that started
before .fake-ready does `cp -R -p build` over the first one's fake: the fake becomes the REAL compiler
until B rewrites it. A's rows then pass both -> honest rows get VACUOUS-PROBE ANOMALY.
Call: scratch/crit-reachprobe-code/race.sh (B's copy step replayed by hand): "fake prints [real]".
The concurrent interleaving itself was not run.
Same code, re-entry on a partial tree (killed build): `ln -s "$1/docs" "$2/docs"` follows the old
link and writes docs/docs, studies/studies INTO the clean tree (race.sh shows both).
Fix: build in a mktemp sibling and mv into place, or put the fakes in a per-run directory.

## F2 HOLDS (by grep), FIX-NOW or DOC: no suite notices the runner wiring going away
Only reach_only_selftest.sh checks the runner side (refusal, anomaly count, vacuous= trailer, rc,
false fake exits 1). Nothing runs it: grep over Makefile, tests/, scripts/, .github finds no caller
(test-codegen runs reach_shape_selftest only, which never enters a row). Deleting the
reach_fake_check call or the refusal block in run_one, or passing 0 for the false tree, is silent.
(Judged by reading; the selftest builds a tree with make, so not run.)

## F3 HOLDS, FIX-NOW (small): a narrowed fake glob is unnoticed
Plant '"$2"/build/pcrec*' -> '"$2"/build/pcrec' in lib/reach_fake.sh: reach_shape_selftest rc=0.
pcrec-harness rows would then run the real compiler, leave no mark, and read "not-reached" (silent
pass of the new check). Add a second stand-in binary (build/pcrec-harness) to the selftest.

## F4 HOLDS, NOTED: digit exemption in reach_shape.py is unexercised
Removing ' and not e.strip().isdigit()': selftest rc=0 (stricter only). Also strip() exempts " 1"
while reach_expect_check matches " 1" as a literal substring (no such row found).

## F5 NOTED: what a "one" row means for exit-status probes
S332,S334-S336,S338-S340 expect `echo $?`'s digit, so one fake satisfies each by construction. A
note, not a failure; no change asked.

## Probed and held
- 50 digit-expect rows via reach_fake_all.sh (CLEAN=worktree, PROCS=4): no real-fail, no vacuous,
  whole-line match loses no honest row here; only non-pass is S1160 (declared UNREACHED, prints 0).
  Other-family/Mac-only behaviour not run.
- Plants caught by reach_shape_selftest: mark never written; digit rule dropped; build symlinked;
  vacuous renamed to one; unreached branch removed.
- Probe call vs main: same cwd, env, timeout, redirection; `|| reach_rc=$?` keeps the status.
  set -u: reach_vacuous and fake_* assigned before read. $work is rm -rf'ed per row, so no stale
  marks or fake logs; parallel rows write only under their own $work (read-only use of fake trees).
- VALIDATE_ONLY exits before the probes and builds no fake; REACH_ONLY counts VACUOUS, rc 1.
- bash 3.2: by reading only, nothing found (no Mac).
- 1110 rows with SAB_REACH= all at line start, so the fake-build grep sees each.

CRITIC COMPLETE

## Dispositions (main, 2026-12-31 01:28)

- F1: FIXED. A fake tree is built in a directory of its own and published as a link in one step; the first to publish wins, a partial tree is never entered again. Selftest case added.
- F2: DOC. The runner's selftest builds trees (about 2 minutes) and stays out of `make test`; tests/mech/CLAUDE.md says to run it after a change to the runner's reach code. Run by main on the fixed code.
- F3: FIXED, a second program in the selftest's stand-in tree.
- F4: FIXED, one case. The ` 1` spelling: NOTED, no such row.
- F5: NOTED.
