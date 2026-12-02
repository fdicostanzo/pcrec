# docs/dev/lanes/predfold1202f_evidence/ — lane predfold1202f's evidence

Evidence for docs/dev/lanes/predfold1202f_report.md: the owner's no-go-back ruling (the new piece
core/patterns/no-go-back, `::` = PCRE's `(*SKIP)`) and sequence-mark ruling (`..` the sequence, `...` an error, no
spacing rule) folded; every printed program of the six predicate files respelled by script. Design evidence only;
nothing here rules and no check under `make` reads it. The model here is the predicate evidence CHAIN HEAD,
successor of ../predfold1202e_evidence/predfold1202e_model.py.

## Files

- `respell.py`: the scripted respell `...` -> `..` (operator uses in code spans, rx text and strings masked) and
  the listed code elisions -> `…`; overrides keep his quoted programs. Run once at the cut, its output is commit
  44d442f31 exactly; the hand edits (the pieces naming the mark) came after it.
- `predfold1202f_model.py`: checks SUCC1202F, CENSUS1202F, NOGOBACK1202F, CITES1202F, ATOMIC1202F, R1_1202F..R5_1202F,
  HELD1202F, LINT1202F (the docstring says each); plants s1..s12, one per check, most document-side. Run from the
  worktree root: `timeout 900 python3 -I -B <this dir>/predfold1202f_model.py`; `PREDFOLD1202F_SABOTAGE=sN`.
- `predfold1202f_succ_decl.tsv`: predfold1202e_model's three FAIL lines, each declared by its own text with its
  reason, and its expected last line.
- `census.out`: written by the model's CENSUS1202F: per file the `...` / `..` / `…` counts at the cut and now, and
  every remaining `...` with its class.
- `predfold1202f_model.out`, `predfold1202f_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The census's split of `...` outside code spans into "his-words" and "prose" is a heuristic (a quote mark before
  it on the line, or a "his words" line); both are allowed classes. In code spans its operator test is its own
  regex, not respell.py's scanner.
- R4's pool: 9 P x 7 Q regexes x every string to length 4 on `abc`, WHOLE only (ANCHORED|ENDANCHORED).
- NOGOBACK1202F / R3 translate only `/re/ OP B` with B `(h ?: <5)` (domain (b)) or one string.

Lane files are historical after merge; never edited then.
