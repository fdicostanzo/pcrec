# docs/dev/lanes/predfold1202g_evidence/ — lane predfold1202g's evidence

Evidence for docs/dev/lanes/predfold1202g_report.md: the owner's pcrec-first-level ruling (a short first level of
`pcrec`; `sys` and the families `date`, `json`, `file`, `text` one level down) folded, every printed program of the
base files respelled by script, the no-go-back WHOLE witness and the three record entries of the range cited. Design
evidence only; nothing here rules and no check under `make` reads it. The model here is the predicate evidence CHAIN
HEAD, successor of ../predfold1202f_evidence/predfold1202f_model.py.

## Files

- `respell.py`: the scripted respell (moved names get their home in front: `options.on(` -> `sys.options.on(`, ...);
  its classes and KEEP list in its docstring. Run once at the cut; commit 6191fc890 is its output alone.
  `respell.out`: that run's log, one line per span (RESPELL, HEADING, or the class it was left under).
- `modules.tsv`: every library piece's module, TABLE (the asked table) or READING (the manager's, with its reason).
- `details_fold.py`: the details-file edits of the fold (citations, readings, history, `formerly:` lines), run once.
- `predfold1202g_model.py`: checks SUCC1202G, CENSUS1202G, MODULE1202G, NOGOBACK1202G, CITES1202G, ATOMIC1202G,
  R1_1202G..R3_1202G, HELD1202G, LINT1202G (the docstring says each); plants s1..s11, one per check, most
  document-side. Run from the worktree root: `timeout 900 python3 -I -B <this dir>/predfold1202g_model.py`;
  `PREDFOLD1202G_SABOTAGE=sN`. It re-runs predfold1202f_model and restores that model's census.out afterwards.
- `predfold1202g_succ_decl.tsv`: predfold1202f_model's four FAIL lines, each declared by its own text with its reason.
- `census.out`: written by CENSUS1202G: per file the OLD/NEW spelling counts at the cut and now, and every remaining
  old spelling with its class.
- `predfold1202g_model.out`, `predfold1202g_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The census and respell share one notion of a "moved name" (the record's table); the classes are computed by the
  model's own scanner, but KEEP is respell.py's list, read by the model.
- The prose-quote tracker is a per-paragraph `"` parity: a stray `"` in prose would misclassify a span (none found:
  every QUOTE row was read by hand).
- R2 checks spellings of the table only; user bindings named like a family (`date :=`, a parameter `text`) are
  counted, not judged (they hide the family by the shadow rule: a reading).

Lane files are historical after merge; never edited then.
