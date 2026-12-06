# pinregenfix2 report (r179b G1-G4)

## Summary
All four closure findings fixed in one commit on lane/pinregenfix2 (58e344d76, cut from lane/pinregenfix 9b96f7fce): scripts/regen_pins.py, the C3 measure line in tests/rxtsource/run_rxtsource_tests.sh, docs/testing.md.

## Fixes by finding id
- G1: C3_CRASHED_HEADBEARING tier `pop` -> `health`; a move is a finding (bad, rc 1, never written, not covered by --accept-loss).
- G2: a manifest with a LOST row on a refused run is left unwritten whole (no gained rows, no duplicate (id, options)); testing.md reworded (count pins stay red; manifests/name losses are reported only by regen's exit 1; RECON_OK is the control).
- G3: apply_d3: a records fall is a LOSS (restored unless --accept-loss); a moved failed-compile count is health (restored always, problems+1).
- G4: rxt_names counts only `+` pattern lines in .rxt files (tracks `+++ b/`); untracked new .rxt files' pattern lines are counted as adds.

## Plants
Parked at /var/tmp/pcrec-pcrec/scratch/pinregenfix2/plants/ (README; plants.py = one synthetic plant per G id, seconds; earlier/ = the pinregenfix plants retargeted + all.sh). Premise: G1-G4 all FAIL on 9b96f7fce (old/ copy), all PASS on the fix.

## Validation
- plants.py: G1-G4 PASS. Earlier plants runF5, runC, runB, f6, f7 (new rc 2), f3 (rc 130, no leftover): all as r179b expects; rxtsource 300/0 after each accept run. (f7's OLD comparison file missing in the retarget: irrelevant, new rc 2 shown.)
- `--check` on the tree: no diff, lost=0 problems=0, rc 0.
- make strict, make -s test-plan-lint, make test-rxtsource, make test-startset: all rc 0.
- No stray process: `grep -l pinregenfix2 /proc/[0-9]*/environ` printed none.
- G5 nits not touched (not in ruling 2).

## STATE AT HANDOFF
Rulings file empty at launch; last R-n applied: none. Branch lane/pinregenfix2 committed; no owed runs.
OWED: none
