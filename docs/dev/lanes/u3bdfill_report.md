# u3bdfill report: evidence numbers into checkers.md REVISION 12.3 (3d-B / 3d-D)

## Summary
The three queue jobs (`200-u3bdplan-census` "== census DONE 6156", `-drillB`, `-drillD` "== drillD DONE 47") were
read with `summarize.py`; every "OWED (queue job ...)" phrase in `docs/design/checkers.md` 3d-B/3d-D now carries its
figure and cites `docs/dev/lanes/u3bdplan_evidence/out/`. Every pass rule fixed in the text PASSES:
- Census: 0 vm primed; 0 non-primed movers; 0 primed `landing`; sweep-list rule is a build rule (list fixed at 146 fact-HOLDS movers).
- Drill B (g5 0 wrong over 30 legs; g4 0 wrong over 33 legs on its 11 drilled HOLDS rows; gW 0 wrong; controls red on every set; gF red on every row).
- Drill D: KEEP 0 wrong on 32 patched arm-rows; composed B+D 0 wrong on the 15 fact-HOLDS rows; SKIP control red on 8 of 17 composed rows; 62 `n/a` all with a reason.
Named anomalies (below) are reported, not softened.

## Filled
- checkers.md lines 19, 1451, 1452, 1487, 1488, 1495, 1497, 1500, 1501, 1502 and open questions 2, 3; new open question 6 `census-unread`; "Seven" became "Eight".
- NAMED: the 2 "primed NEXT changes with no fact reading" are the SAME 2 as the 2 NOT-PRIMED-OR-UNREAD primed artifacts: `(?<![\s\S]{2})c+` and `(?<=(?s).{3})x` (both K 0, to `handoff`); the bench cell `reach-dense` plain has the same unread signature (candidate explanation: primed seed, no class prime; not verified).
- The 578 compile errors: the identical set in all three arms (checked); all are compile-time diagnostics (module-gated or unimplemented ~95, quantifier without item 74, code points above U+FF under the byte encoding 57, lookbehind-length rules ~100, bad `\p` 21, name syntax 22, `\K` in lookaround 15, ...), no crash/timeout/now-compiles; census blind spots (corpus per-row flags not passed), `out/census_err_classes.txt`.
- Other findings: default arm has one artifact with RECOVER `landing` and a handoff entry, `(?=xy)(?=xz)\w+` (VM hybrid, NEXT `handoff`), so "vacuous" is not claimed; no primed `run-pinned` mover (S-NEW-13 stays unreached); in-scope 3d-D upper bound 38 default / 48 lever (sample estimate was about 2x high).
- Evidence copied to `docs/dev/lanes/u3bdplan_evidence/out/` (summary, cells, drillB/drillD raw rows, 146-row mover list, error-class table, the two analysis scripts); `census.tsv` (1.2 MB) stays in scratch.

## STATE AT HANDOFF
Delivered, committed on lane/u3bdplan. Open for the manager: `census-unread` (question 6) and the earlier questions 1-5. No box runs were made (only 578 single compiles, nice 19, for the error classes). Rulings file: none named.
