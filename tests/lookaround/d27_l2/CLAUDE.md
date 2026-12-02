# tests/lookaround/d27_l2 — span_arms L2's D27 blinded promise cells

Goal-written cells for lookaround unit L2 (`docs/design/span_arms.md` §14.4 L2, AHEAD): "a positive
lookahead's fixed bytes join the required run past the consumed end" (`docs/spec/facts_listing.md`
§4.1.2¶8). Written by a D27-blinded author from the spec only (lane l2d27, `docs/dev/lanes/l2d27_report.md`;
authored as `tests/lookaround/d27/l2_*`, moved here beside `d27_l1/` and `d27_l3/` by lane l2fix).

## Files

- `l2_promise.tsv` — 536 cells: 263 `facts` cells (an `expect` per cell, or `SILENT`: observed only,
  where the spec says nothing) and 273 `match` cells (answers against python `re`). The author's file:
  do not edit an `expect` except to re-judge a cell against the spec, with a `# RE-JUDGED` line naming
  the old value and the reason (lane l2fix re-judged L2-056/057/058 on the rewritten ¶8 sentence).
- `l2_check.py` — the author's checker: `python3 -I l2_check.py [--pcrec P] [--update] [--no-match]`;
  exit 0 only if every non-SPEC-SILENT cell passes. Build-side edits (lane l2fix): a private temp dir
  per run, `$CC` for the match compiles. `make test-lookaround` runs it.

## Rules

- A later unit that moves a `facts` cell turns the check red on it: re-judge it against its `claim`
  (the spec sentence it quotes), never copy the observation. `--update` rewrites only the
  observed/verdict columns.
