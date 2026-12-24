# process r332
- 23:04 launch; trees OLD NEW PARK copied from the architect scratch; OLD/src == T, NEW/src == T + committed feature_patch.py (diffed).
- 23:07 drills re-run (PYTHONHASHSEED 7): byte and utf8 tsv identical to committed. price (seed 11): headline lines same.
- COORD-1 (blind to critics): price.py drops texts today reads under 20,000 instructions. With them back: (?<=key=)[a-z]+[^#]*d(?:$|^) on `d\n` x 262144 bytes: 24,774 -> 6,291,511 (254x). Not near-matches. Next worst among low texts: 1.32 (per-call constant).
- 23:08 launching fix (opus), unit (opus), owner (opus).
- 23:08-23:16 critics: fix 38 tool uses / 6 min, unit 31 / 8, owner 17 / 4. All CRITIC COMPLETE, .done present, no nudge. No final reply arrived (BR-25).
- Raised: fix 8, unit 7, owner 5, coordinator 1. None refuted. Verified inline; cures built once (coord/V) and run on corpus + the unit critic's limit lists.
- FIX-1's stated cause corrected: the oracle alphabet alone does not explain the miss (re-run with `=` still 0 different); text length does.
## Process observations
- The largest number defect was found by reading a filter line in the price script and re-running without it.
- Building the two cures took two minutes and turned "revise and re-check" into "text fixes".
## Proposed changes
1. arch_mode.md, Evidence: "Read every filter in a cost script (a floor, a skip, a cap) and re-run with it removed." (G4)
2. arch_mode.md, Evidence: "An oracle script may set a known bug apart only by its witness, never by the artifact's shape; texts include the pattern's own matches." (G1)
3. arch_mode.md, first unit: "A gate that says 'no pattern goes from X to Y' is run near every limit and under every public forcing option, on patterns made for it; a corpus count of 0 is no evidence." (G2)
