# docs/dev/lanes/predfold1202e_evidence/ — lane predfold1202e's evidence

Evidence for docs/dev/lanes/predfold1202e_report.md: the owner's domain-context ruling (b) folded into
core/conditions/form/optional-general (and its pointer in optional-entry), the three record entries after the last
chain head cited at their tags. Design evidence only; nothing here rules and no check under `make` reads it. The
model here is the predicate evidence CHAIN HEAD, successor of ../predfix149_evidence/predfix149_model.py.

## Files

- `predfold1202e_model.py`: checks SUCC1202E, RULED1202E, PROGRAM1202E, READING1202E, HISTORY1202E, CITES1202E,
  ANSWERS1202E, HELD1202E, LINT1202E (the docstring says each); plants s1..s9, one per check, most document-side.
  Run from the worktree root: `timeout 900 python3 -I -B <this dir>/predfold1202e_model.py`;
  `PREDFOLD1202E_SABOTAGE=sN`.
- `predfold1202e_succ_decl.tsv`: the FAIL lines of predfix149_model's re-run, each declared by its own text with
  its reason, and the run's expected last line.
- `predfold1202e_model.out`, `predfold1202e_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The (b) domain is computed over a finite pool (every string to length 4 on `0-9`, `x`, `a`, space), searched
  at every start through ../predfix148_evidence/runs148.py's callout model; (a) is runs148's WHOLE-only domain.
- PROGRAM1202E / READING1202E parse only `/re/ & (h ?: <n)`.
- CITES1202E's range ends at the domain-context ruling (rulings file R-1); later record entries are the next fold's.

Lane files are historical after merge; never edited then.
