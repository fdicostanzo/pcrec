# docs/dev/lanes/predfold1203_evidence/ — lane predfold1203's evidence

Evidence for docs/dev/lanes/predfold1203_report.md: the predicate manager's three direct folds of 2026-12-03
(named-group-binding-name, then reversed by one-label-rule; bare-name-in-hole) given a successor evidence model; the
manager's readings of one-label-rule and bare-name-in-hole tested and folded; the four 2026-12-03 record entries
cited at every tag they name; the sweep of printed programs for labels named like bindings. Design evidence only;
nothing here rules and no check under `make` reads it. The model here is the predicate evidence CHAIN HEAD,
successor of ../predfix151_evidence/predfix151_model.py.

## Files

- `fold.py` (the readings' verdicts, the base restatements, the citations, the two printed hole lines) and
  `fold2.py` (the sweep sentence restated to the run's count), through `details_fold_lib.py` (copied from
  predfix151_evidence). Each run once at the cut f6015320e, in that order.
- `predfold1203_model.py`: 9 checks (its docstring says each); plants s1..s9, one per check,
  `PREDFOLD1203_SABOTAGE=sN`. Run: `timeout 900 python3 -I -B <this dir>/predfold1203_model.py` (any cwd). It
  re-runs predfix151_model once (which re-runs the chain below it) and checks the tracked tree is unchanged.
- `predfold1203_succ_decl.tsv`: predfix151_model's FAIL lines and last line, by their own text, with reasons.
- `predfold1203_model.out`, `predfold1203_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- Runs use python3 re with match ends enumerated (the condition per candidate), the regex built by a small
  translator from the printed program's text (the grammar the grid and the hole lines use, nothing more); the
  two hole lines are also run in libpcre2 by their printed PCRE spelling. Compile-error cells are not run (no build).
- The sweep reads label settings by regex on single lines; a setting split across a line break is not seen.

Lane files are historical after merge; never edited then.
