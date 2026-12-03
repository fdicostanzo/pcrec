# docs/dev/lanes/predfold1203b_evidence/ — lane predfold1203b's evidence

Evidence for docs/dev/lanes/predfold1203b_report.md: the owner's ruling no-shadowing (2026-12-03) folded into the
predicate documents, with a successor evidence model. Design evidence only; nothing here rules and no check under
`make` reads it. The model here is the predicate evidence CHAIN HEAD, successor of
../predfix152_evidence/predfix152_model.py.

## Files

- `rename.py` (the census's renames: `date` to `ymd` in 47 lines, program text only), then `fold.py` (the
  restatements, the details items, history lines with the replaced text verbatim), then `fold2.py` (two details
  readings items the fold census found unmarked), then (after merging lane/pred-rev28 for R-1) `fold3.py`
  (binding-names-own-group). Each run once, in that order, from the cut 9d1d5d06c; the `.out` files their output.
- `predfold1203b_model.py`: 9 checks (its docstring says each); plants s1..s9, `PREDFOLD1203B_SABOTAGE=sN`. Run:
  `timeout 900 python3 -I -B <this dir>/predfold1203b_model.py` (any cwd; about 15 s). It re-runs predfix152_model
  once (which re-runs the chain below it) and checks the tracked tree is unchanged.
- `predfold1203b_succ_decl.tsv`: predfix152_model's FAIL lines and last line, by their own text, with reasons.
- `predfold1203b_model.out`, `predfold1203b_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The interpreter (arm A for printed programs) covers what the renamed lines use: bindings, part labels, export
  lists (labels passed through, not filtered), paths placed and read, pattern and reference macros, conditions
  (`<`, `>=`, `==` numbers, strings, a bare label's pattern). A read resolves to the LAST group whose path holds the
  read's steps in order.
- Arm B (libpcre2) runs a label set twice under `(?J)` only where no name lookup is needed (PCRE has no "last
  setting" name read); the label-only group's last span by callouts. Compile-error and UNDECIDED cells are not run.
- The sweep reads bindings and heads by regex over printed lines and whole bullets; a definition inside a table cell
  is read as prose.

Lane files are historical after merge; never edited then.
