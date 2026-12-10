# docs/dev/lanes/predfix157_evidence/ — lane predfix157's evidence

Evidence for docs/dev/lanes/predfix157_report.md: review r157's ruled dispositions (of lane predfold1203b:
no-shadowing and binding-names-own-group) applied to the predicate documents, with a successor evidence model.
Design evidence only; nothing here rules and no check under `make` reads it. The model here is the predicate
evidence CHAIN HEAD, successor of ../predfold1203b_evidence/predfold1203b_model.py.

## Files

- `fix.py`: every edit, run once from the cut 05e78dac4 (anchors asserted); `fix.out` its output. It writes
  `renames.tsv` (file, old line, new line: the token renames `date`->`ymd`, `rx`->`x`, `text`->`t`). Then `fix2.py`,
  run once: one more residue reading (a reference parameter `=date`) the model's unparsed-parameter guard found. Then
  `fix3.py`, run once after merging lane/pred-rev28: label-paths, ruled during the lane (rulings file R-1).
- `predfix157_model.py`: 10 checks (its docstring says each); plants s1..s7, s6v, s9, s10 and the sweep's
  per-arm plants w1..w11, `PREDFIX157_SABOTAGE=<id>`. Run: `timeout 900 python3 -I -B <this dir>/predfix157_model.py`
  (any cwd; about 16 s). It re-runs predfold1203b_model once (which re-runs the chain below it) and checks the
  tracked tree is unchanged. `ONLY=CHECK,..` and `MUT_DOC` are the mutation driver's hooks, never set by a plain run.
- `predfix157_succ_decl.tsv`: predfold1203b_model's FAIL lines and last line, by their own text, with reasons.
- `predfix157_model.out`, `predfix157_sabotage.out`: the committed runs at the delivered tip.
- `predfix157_mutate.py`, `predfix157_mutation.out`: the r157 grid critic's mutation driver adapted to this model (48
  mutants; run it from a scratch dir holding `base.py` = the model with HERE pinned) and its run: 47 caught, Q2 named.

## Known limits

- The helpers (piece, entry, claims, CondRx, PcRx, the program interpreter, arm B) are predfold1203b's, unchanged;
  its interpreter limits hold.
- NAMEGRID157 (B) is pinned DATA: a cell's verdict is checked against the polarity of the sentences its keys name,
  not derived from the text; a sentence restated keeps its key only if the fragment and its sense word survive.
- The sweep reads bindings, heads, holes and labels by regex over printed lines and whole bullets; a definition
  inside a table cell is read as prose. Its allowances (a)..(f) are listed in the docstring and the report.

Lane files are historical after merge; never edited then.
