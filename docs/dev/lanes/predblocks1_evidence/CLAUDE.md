# docs/dev/lanes/predblocks1_evidence/ — lane predblocks1's evidence (building blocks)

Evidence for docs/dev/lanes/predblocks1_report.md and docs/dev/pred/building_blocks.md: the predicate language
decomposed into building blocks, grouped into the owner's three categories (record "2026-11-30 OWNER RULING —
first-set-test"). A PROPOSAL: nothing here rules; nothing under `make` reads it.

## Files

- `blocks.tsv` — one row per building block (`kind` = block: id, meaning, pieces, depends, category 1/2/3, reason,
  pcrec_benefit, status) and one `noblock` row per document piece no block covers (id = the tag, meaning = why,
  depends = the block it would extend, if any). Tab-separated, header line first.
- `blocks_check.py` — reads blocks.tsv and the piece tags of docs/design/predicates/{core,library,parked}.md;
  checks C1 ids unique, C2 dependencies exist, C3 acyclic, C4 every piece covered, C5 every named piece exists,
  C6 category 1 closed, C7 categories and status; one planted bad row per check, caught only when the check names
  the plant; then prints category 1's phases, the first candidates, the partial pieces and each category-1 block's
  open questions. Exit 0 iff all checks pass and all plants are caught (the last line says which).
  Run: `python3 -I docs/dev/lanes/predblocks1_evidence/blocks_check.py` from the repository root.
- `blocks_check.out` — its committed output.
