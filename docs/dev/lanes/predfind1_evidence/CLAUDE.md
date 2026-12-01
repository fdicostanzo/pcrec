# docs/dev/lanes/predfind1_evidence/ — lane predfind1's evidence (graph-form findings)

Evidence for docs/dev/lanes/predfind1_report.md and docs/dev/pred/graph_form_findings.md (the findings document
main starts its graph-form architecture step from). MEASUREMENT, NOT PRODUCT: nothing under `make` reads it.

## Files

- `lockstep.py` — k-fold `&` of regular filters (the owner: "this is the main form"), k = 1..8, two families
  (JSONL rows: the manager's six E-JSONL rows plus two added here; predblow1's k-fold "contains"). Compares
  (a) one minimal product DFA, (b) k DFAs run in lockstep, (c) a lazy product's visited states on a seeded
  line set; answers checked against a python `re` lookahead spelling. Imports read-only:
  `../predgraph1_evidence/pgraph.py`, `../predblow1_evidence/growth.py`. Checks ANSWERS, POPULATION,
  MIN-INDEP, PREMISE, LAZY, SABOTAGE (5 plants, `LOCKSTEP_SABOTAGE=<name>`, each run in a `quick`
  subprocess). Last line `RESULT: PASS|FAIL`; exit non-zero iff FAIL.
  Run from the worktree root: `timeout 1800 python3 -I -B docs/dev/lanes/predfind1_evidence/lockstep.py`
  (about 1 min; `quick` = k <= 4, no sabotage; `nosab` = full, no sabotage).
- `lockstep.out` — the committed output of the full run.
