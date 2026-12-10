# docs/dev/lanes/predfix149_evidence/ — lane predfix149's evidence

Evidence for docs/dev/lanes/predfix149_report.md: review r149's ruled dispositions (predfold1202d + predfix148)
applied to the predicate documents, the review filed, the three record entries after the last chain head cited,
and building_blocks' data carried (`label-domain` depends on `emptiness-equivalence`, carries presence). Design
evidence only; nothing here rules and no check under `make` reads it. The model here is the predicate evidence
CHAIN HEAD, successor of ../predfix148_evidence/predfix148_model.py.

## Files

- `predfix149_model.py`: checks SUCC149, FIX149, DOC149, PLAN149, PROGRAM149, IDENT149, ANSWERS149, CITES149,
  REVIEW149, READING149, HELD149 (the docstring says each); plants s1..s11, one per check. Run from the worktree
  root: `timeout 900 python3 -I -B <this dir>/predfix149_model.py`; `PREDFIX149_SABOTAGE=sN`.
- `predfix149_succ_decl.tsv`: the FAIL lines of predfix148_model's re-run, each declared by its own text with its
  reason, and the run's expected last line.
- `fold149_apply.py`: the document edits as applied (record only; not re-runnable on the delivered tree).
- `blocks_fix149.py`, `blocks/`: building_blocks' data carried from predfix148's, a verbatim `blocks_check.py`,
  needs_waivers.tsv (five READ waivers added for the filled pieces cell), its output.
- `predfix149_model.out`, `predfix149_sabotage.out`: the committed runs at the delivered tip.

## Known limits

- The runs use ../predfix148_evidence/runs148.py's kit (libpcre2 callout model); its MODEL LIMIT stands: a label at
  two depths is run with the outer setting renamed (PROGRAM149 renames the first `(?<h>` of a two-group pattern).
- PROGRAM149 parses only the program forms its ten lines use: `/re/` operands, `~/re/`, and entries `(h ?: <n)`,
  `(h: <n)`, `(h = "v": <n)` with `<` or `>`.
- Fix and doc checks are presence/absence of named sentences.

Lane files are historical after merge; never edited then.
