# docs/dev/lanes/predfix142_evidence/ — lane predfix142's evidence

Evidence for docs/dev/lanes/predfix142_report.md: review r142 (docs/dev/reviews/2026-12-02-r142-predfold1202b.md)
filed and its ruled FIX-NOW and DOC items applied to the predicate documents. Design evidence only; nothing here
rules and no check under `make` reads it. The model here is the predicate evidence CHAIN HEAD, successor of
../predfold1202b_evidence/predfold1202b_model.py.

## Files

- `predfix142_model.py`: checks SUCC142, DOMAIN142, ONEWIT142, ONEVAL142, ABILITY142, READSET142, IDENT142,
  INLOOP142, EXPORT142, QUOTES142, FOLDS142, CITES142, BLOCKS142 (the docstring says each); plants s1..s13, one per
  check. Labels are read through a per-pass marker group, never the carried capture. Verdict: its last line; exit
  non-zero iff a check fails. Run from the worktree root: `timeout 900 python3 -I -B <this dir>/predfix142_model.py`;
  `PREDFIX142_SABOTAGE=sN`.
- `predfix142_succ_decl.tsv`: the 26 lines of predfold1202b's re-run that differ from its committed .out, each with
  its reason (its reds SUCC1202B, INLOOP1202B, FOLDS1202B, all from r142's ruled moves).
- `add_rulings.py`: the rulings extractor, copied from predfix141's and its quote boundary fixed (r142 RULING-1).
- `fix142_apply.py`: the document edits as applied (record only; not re-runnable on the delivered tree).
- `predfix142_model.out`, `predfix142_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The domain is computed over a finite pool of subjects (every string up to length 2 or 3 on a small alphabet); an
  unbounded group's domain is sampled (canonical numerals 0..999) and the interval argued from monotone `math.add`.
- The arithmetic, `?:`'s assignment search and the export model are hand models of the readings run inside libpcre2
  callouts or plain Python: they show the documents agree with the readings, not that the readings are right.

Lane files are historical after merge; never edited then.
