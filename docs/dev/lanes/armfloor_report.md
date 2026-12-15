# armfloor report: the emit_sweep arm DIFFER floors run under the axes tier

## Where it runs
`make test-axes` (last step of its locked recipe) and cloud `axes` shard 1 (`tests/ci/cloud_axes_shard.sh`, after the form census and the D3 floor gate), so a full suite (battery axes stage) and every cloud axes run read the floors. Not per-PR CI (manager ruling 2026-12-15). Premise held at base a244b66ae: `grep -rn 'arms' Makefile tests/ci/*.sh tests/ci/*.tsv | grep -i emit_sweep` printed nothing.

Why shard 1 and not a new unit: the table units are `AXES=` words of `run_axes.sh`; the sweep is no such unit, and shard 1 already carries the no-unit steps (giveup1, oracle, census, D3 floor), so this is the least harness (no new kind, no table or planner change, `cloud_axes_check.sh` population check unaffected). The sweep needs one binary only (`--ref-bin` = `--bin` = build/pcrec, `--no-self-check`), no BASE tree, no second build; both encodings are inside the sweep's arms.

## Changes
- tests/axes/run_arm_floors.sh (new): `emit_sweep.py --arms start --streams c-default,c-vm`, one binary, full corpus, `--jobs` from `tests/lib/procs_default.sh` (PROCS overrides); prints the FLOOR/DIFFER lines and PASS/FAIL; `ARM_FLOORS_SWEEP` / `ARM_FLOORS_SCRATCH` redirect the script and scratch (used by the sabotage proof).
- Makefile `test-axes` recipe: `&& bash tests/axes/run_arm_floors.sh` appended.
- tests/ci/cloud_axes_shard.sh: shard 1 runs it after the D3 floor; header comment updated.
- docs/testing.md (answer-identity section), tests/axes/CLAUDE.md, tests/ci/CLAUDE.md, history index line.

## Sabotage
Scratch copy of emit_sweep.py (with its sibling scripts/ and tests/lib, tests/memfn symlinked, under `$PCREC_TMPDIR/scratch/armfloor/`) with `("byte","-fno-hyb-reseed","c-default")` floor 357 -> 358 (measure is exactly 357), run through `ARM_FLOORS_SWEEP=`: `byte -fno-hyb-reseed c-default differ=357/357 ... floor=358/358 <-- DIFFER FLOOR side a: 357 < 358 ...`, `emit_sweep: DONE rc=1`, `FAIL: run_arm_floors: emit_sweep rc=1`. The real tree's floors: `emit_sweep: DONE rc=0`, 0 FLOOR lines. The planted value is not committed. (Two earlier plant attempts died on ImportError because the copy lacked the sibling modules; those reds were for the wrong reason and are not counted.)

## Timing
Green run: 447.8 s sweep elapsed at `--jobs 8` (765 s wall including the preceding build contention on the box); planted run: 592.6 s at `--jobs 16` (the script's default, nproc 16) while box load average was ~14 from other sessions, so that figure is contention, not the sweep's cost. The sweep is a thread pool over compiles (parallel, output identical to serial; one binary so the mirror side is not recomputed). On a 4-core runner expect roughly 2x the 8-job figure, about 900 s; shard 1 sits at 2691.5 s weight (measured_axes.tsv, second-lightest group is shard 17 at 2103 s) so shard 1 would be about 3.7k s against a 150 min limit (9000 s) and a predicted wall of 3395 s: wall moves by perhaps 300 s. Weigh at the next re-weight (cloud_units_plan.py regenerates the table; the extra step is outside its unit model, like the D3 floor).

## Checks run
- `make -j8` in the worktree: rc 0.
- `bash tests/axes/run_arm_floors.sh`-equivalent direct run (python3 -I scripts/emit_sweep.py --ref-bin build/pcrec --bin build/pcrec --arms start --streams c-default,c-vm --no-self-check --jobs 8): DONE rc=0.
- Planted-floor run: rc=1 as above.
- lanecheck: see STATE AT HANDOFF.

## Cloud runs
Dispatched as the last act on the tip; `git ls-remote origin 'refs/heads/cloud/armfloor/*'` printed: `d60d583e4d9b997546afc7353bee36d74d65f583	refs/heads/cloud/armfloor/axes/d60d583e4d9b997546afc7353bee36d74d65f583-d60d583` (the code tip; this report's own later commit changes no code). The run is the first axes run that executes the step, so the cloud shard-1 time is the real measurement to read.

## STATE AT HANDOFF
Committed on lane/armfloor. Rulings file empty (no R-n applied). No src/, cli/, lib/, memfn/src/ edits.
OWED: none (the cloud axes run is dispatched; read its shard-1 time and verdict when it lands).
