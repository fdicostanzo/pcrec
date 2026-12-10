# docs/dev/lanes/predfold1202h_evidence/ — lane predfold1202h's evidence

Evidence for docs/dev/lanes/predfold1202h_report.md: the late 2026-12-02 rulings folded into the predicate documents
(rx-skip-scope (a); bare-label-pattern; bare-label-clash; the manager's subroutine-call readings; own-name recursion,
under construction; namespace-construction) and review r150 RULING-9. Design evidence only; nothing here rules and no
check under `make` reads it. The model here is the predicate evidence CHAIN HEAD, successor of
../predfix150_evidence/predfix150_model.py.

## Files

- `fold.py`, `details_fold.py`: the base and details edits (each run once at the cut c66447a16, in order).
- `predfold1202h_model.py`: checks SUCC1202H, RXSKIP1202H, BARE1202H, CAPCOPY1202H, REC1202H, READINGS1202H,
  NAMESPACE1202H, NAMEGRID1202H, RULING9_1202H, CITES1202H, HELD1202H, LINT1202H (its docstring says each); plants
  s1..s12, one per check, `PREDFOLD1202H_SABOTAGE=sN`. Run from the worktree root:
  `timeout 900 python3 -I -B <this dir>/predfold1202h_model.py`. It re-runs predfix150_model once and checks the
  tracked tree is unchanged by that run.
- `predfold1202h_succ_decl.tsv`: predfix150_model's FAIL lines and last line, by their own text, with reasons.
- `predfold1202h_model.out`, `predfold1202h_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The translator covers the printed bare-label programs only (`[x = …]`, rx and string atoms, `..`, a bare label,
  `x?`, `$x`); each line's program must also equal the PCRE text the line declares.
- The bare-name grid's condition cells are evaluated by enumerating match ends in python3 re (the condition checked
  per candidate), not by a pcrec build; three cells are printed UNDECIDED, as the documents leave them.

Lane files are historical after merge; never edited then.
