# docs/dev/lanes/predfix151_evidence/ — lane predfix151's evidence

Evidence for docs/dev/lanes/predfix151_report.md: review r151's ruled dispositions (F1-F12) applied to the predicate
documents, the "placement" vocabulary (his sense: the labelled group where it is set), review r151 filed, and the
rulings-file items R-1 (bare-name-conditions RULED), R-2 (`?:` on `$h`, a told statement withdrawn), R-3
(optional-on-always-set RULED). Design evidence only; nothing here rules and no check under `make` reads it. The
model here is the predicate evidence CHAIN HEAD, successor of ../predfold1202h_evidence/predfold1202h_model.py.

## Files

- `fold.py`, `details_fold.py`: the r151 base and details edits; `rulings_fold.py` (R-1, R-2; its two rulings-item
  texts patched after the run to end without a quote-paren, the documents edited the same way) and
  `rulings_fold2.py` (R-3), both through `details_fold_lib.py`. Each run once at the cut 36aeb4c3a, in that order
  (the record entries of R-1..R-3 merged from lane/pred-rev28 between).
- `predfix151_model.py`: 19 checks (its docstring says each); plants s1..s19, one per check,
  `PREDFIX151_SABOTAGE=sN`. Run from the worktree root: `timeout 900 python3 -I -B <this dir>/predfix151_model.py`.
  It re-runs predfold1202h_model once and checks the tracked tree is unchanged by that run.
- `predfix151_succ_decl.tsv`: predfold1202h_model's FAIL lines and last line, by their own text, with reasons.
- `predfix151_model.out`, `predfix151_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The value-side, `?:` and always-set lines are run by python3 re with match ends enumerated (the condition checked
  per candidate), not by a pcrec build; the absent case of `?:` is derived from h's domain as optional-edges says.
- The "placement" census is a count per (file, piece) against the cut with every move declared; it cannot read a
  sentence's sense, so the pattern-sense check is a phrase list.

Lane files are historical after merge; never edited then.
