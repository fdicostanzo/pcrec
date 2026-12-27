# armtotal: the planted-bug runner reads a suite's first count, not its total

STATE: stopped (the brief's premise failed; nothing but this report changed)

## Summary

The premise does not hold on main at 21b396e95. `tests/memfn/run_finder.sh`
prints exactly ONE line beginning `checks failed:`, and it is the total.
Its `part()` function relabels each section's pair (`finder_check checks
failed: 0`, `proof checks failed: 0`, ...) and adds them into the pair
printed last. The arm `memfnfinder` reads `^checks failed:`, so its
`grep -m1` reads the total.

Measured by one clean run: exit 0; 13 labelled section pairs, then
`checks passed: 29014` / `checks failed: 0` as the only unlabelled pair.
The script's other unlabelled pairs are early exits that print one pair
and stop.

So the kit's S5756 ANOMALY has another cause, or comes from a tree this lane
cannot see: no file `S5756*` is on any branch or in any worktree. Two
candidates, neither checked: a section added to the kit's `run_finder.sh`
that does not go through `part()`; or an ANOMALY of another kind (the arm
stopped early, a compile failure, a clean tree that is red). The row's result
cell and the runner's `unmeasured_arms` name say which. Ask the kit for that
line, or for the row and its sha.

## Decisions

- No helper added and `tests/mech/run_sabotage_matrix.sh` not edited (the
  brief's STOP RULE).
- What a later class fix would meet, from a partial static read of the runner:
  most arms read the first pair (`grep -m1`); `findall`, `subst`, `core` and
  `memfnd27frame` read the last; `spechistory`, `memfnnomem` and `emitsweep`
  SUM several pairs on purpose, so "read the last pair" must not replace
  those three.
- The static read found no other first-pair arm whose script prints a
  sub-total before its total. It is not a proof: it covered each script's
  lines after its last count and the sub-scripts it names, not a clean run of
  each script.

## Checks run

- `make -j16` in the worktree: rc 0.
- `bash tests/memfn/run_finder.sh`: rc 0, one unlabelled pair (above).
  Log (regenerable): /var/tmp/pcrec-pcrec/scratch/armtotal/finder.log
- No self-check written, no cloud mechrows launched.

## State at handoff

Branch lane/armtotal holds this report only. Rulings file: empty at the last
read. No jobs queued, nothing running, nothing owed.

## After the lane (main, 2026-12-27)

The cause: run_finder.sh line 70 relabelled the section counts with `sed -e "s/^checks \(passed\|failed\):/.."`. `\|` in a basic pattern is GNU only; the Mac's BSD sed leaves the lines as they are, so there the
first section's count stands where the total should. Shown with `sed --posix`. Repaired with `sed -E`, and the one sibling in tests/resource/run_resource_tests.sh. Both suites green (29,014 and 192).
