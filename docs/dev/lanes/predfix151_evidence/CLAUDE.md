# docs/dev/lanes/predfix151_evidence/ — lane predfix151's evidence

Evidence for docs/dev/lanes/predfix151_report.md: review r151's ruled dispositions (F1-F12) applied to the predicate
documents, the "placement" vocabulary (his sense: the labelled group where it is set), review r151 filed, and the
rulings-file items R-1 (bare-name-conditions RULED), R-2 (`?:` on `$h`, a told statement withdrawn), R-3
(optional-on-always-set RULED), R-5/R-6 (clash-spread-names RULED; labels named like spread names renamed), R-7
(strict-spelling RULED), R-4 (label-rhs-binding RULED; folded after R-7), R-8 (R-4's held line renamed). Design evidence only; nothing here rules and no check under `make` reads it. The
model here is the predicate evidence CHAIN HEAD, successor of ../predfold1202h_evidence/predfold1202h_model.py.

## Files

- `fold.py`, `details_fold.py`: the r151 base and details edits; `rulings_fold.py` (R-1, R-2; its two rulings-item
  texts patched after the run to end without a quote-paren, the documents edited the same way) and
  `rulings_fold2.py` (R-3), `rulings_fold3.py` (R-5, R-6), `rulings_fold4.py` (R-7; its warning name then
  renamed `pcrec.names.spread` by sed) `rulings_fold5.py` (R-4) and `rulings_fold6.py` (R-8), all through `details_fold_lib.py`. Each run once at the cut 36aeb4c3a, in that order
  (the record entries of R-1..R-7 merged from lane/pred-rev28 between).
- `predfix151_model.py`: 20 checks (its docstring says each); plants s1..s20, one per check,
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
