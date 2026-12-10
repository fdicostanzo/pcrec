# docs/dev/lanes/predfix152_evidence/ — lane predfix152's evidence

Evidence for docs/dev/lanes/predfix152_report.md: review r152's ruled dispositions (A1-A7) and the owner's ruling
one-kind-per-name folded into the predicate documents, with a successor evidence model. Design evidence only;
nothing here rules and no check under `make` reads it. The model here is the predicate evidence CHAIN HEAD,
successor of ../predfold1203_evidence/predfold1203_model.py.

## Files

- `fold.py` (the base restatements, the details items, the history lines with the replaced text verbatim) then
  `fold2.py` (four details readings items the fold census found unmarked). Each run once, at the cut 2d53b18cd.
- `predfix152_model.py`: 9 checks (its docstring says each); plants s1..s10, `PREDFIX152_SABOTAGE=sN`. Run:
  `timeout 900 python3 -I -B <this dir>/predfix152_model.py` (any cwd). It re-runs predfold1203_model once (which
  re-runs the chain below it) and checks the tracked tree is unchanged.
- `predfix152_succ_decl.tsv`: predfold1203_model's FAIL lines and last line, by their own text, with reasons.
- `predfix152_model.out`, `predfix152_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- Arm A builds python regexes from the part-label program text by a small translator; arm B passes each rx-text
  spelling to libpcre2 verbatim, the label-only group as a non-capturing group whose span two callouts record
  (runs with a callout use the no-auto-possess, no-start-optimize option set only: with optimizations on, PCRE skips
  callouts). Compile-error and UNDECIDED cells are not run (no build).
- The sweep reads label settings by regex over printed lines and whole bullets; a setting inside a table cell is read
  as prose.

Lane files are historical after merge; never edited then.
