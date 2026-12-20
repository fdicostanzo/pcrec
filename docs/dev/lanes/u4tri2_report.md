# u4tri2 report: C-PERT noreq-pf/utf8 power 7 < floor 8 (unit4fix cloud red)

STATE: complete

## Summary
Legitimate population move, not a regression. C-PERT's `--every 16` slice is
every 16th entry of the SORTED (file, pattern) list; unit 4's new
`tests/lookaround/landctx_answers.rxt` added 35 patterns, which re-dealt 214
of the 451 slice members. The floor for the thinnest arm (noreq-pf/utf8,
power 7-12) was then crossed by slice luck. Floor re-pinned 8 -> 5.

## Diagnosis
- Cloud run 50656270802, shard 17/18 (job 156308867899): the only FAIL is
  `§15 C-PERT noreq-pf/utf8: power 7 ... under the floor 8` (log line 1305);
  the F-5 witness check passes. The "row-probe cell: a(*ACCEPT)* compiles=1,
  a(*FAIL)* compiles=0" line (log line 1728) is INFORMATIONAL: it is printed by a
  later section's population report, after the test-findings error; not part of the failure.
  (Shard 11's red is the separate SEL-1 pin, already re-pinned in lane u4tri.)
- Premise reproduced on this tree (c_pert.py --every 16): population 453,
  noreq-pf/utf8 consulted-moved 7. Main 96f8bdae3 (git archive build): population
  451, same arm 12 (other arms 87/49/35/51/30 vs ours 85/43/33/48/26).
- Pattern-set diff (emit_sweep.enumerate_corpus): 35 patterns new, 0 gone, all in
  landctx_answers.rxt; main-only slice members 214, ours-only 216.
- Control: main's exact slice (451 patterns) run through THIS tree's build gives
  default/byte 87, default/utf8 49, noreq-pf/byte 35, noreq-pf/utf8 12,
  noreqbyte/byte 51, noreqbyte/utf8 30: identical to main. So every artifact that moved on main
  still moves under unit 4 and its fixes; no perturbation stopped reaching a
  site, no stamp item was dropped (and no FAIL moved/stamp/refusal verdict in any run).
- Class: a check's population pinned by INDEX into a sorted list, with a literal floor
  measured on one deal (learnings §3: populations nobody counts). Siblings: grep
  "enumerate_corpus" under tests/ and scripts/ for other index-sliced consumers.
  Class-level shape (not done here): select the slice by a stable hash of
  (file, pattern) so adding a file moves only its own members, or pin the floor
  against a full `--every 1` measurement.

## Fix
tests/findings/c_pert.py FLOORS[16]["noreq-pf/utf8"] 8 -> 5 (~80% of the
measured 7, rounded down, the check's own rule), with a provenance comment. No prior
c_pert.py edits in 14 days (git log), so no multiple-row defect. Other arms
stay above their floors.

## Checks
- c_pert.py on ours before the fix: FAIL reproduced (scratch cw.out).
- control run above (scratch cx.out), main run (cm.out).
- `make test-findings` under boxlock after the fix: `checks passed: 104, checks
  failed: 0`, C-PERT PASS lines, no `*** [` error lines (log
  /var/tmp/pcrec-pcrec/scratch/u4tri2/tf.log).

## STATE AT HANDOFF
Branch lane/u4tri2, committed. Rulings file empty: no R-n applied. Owed: none.
Main dispatches the cloud re-run. Not run: full make test (cloud's job).
