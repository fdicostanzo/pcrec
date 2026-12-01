# docs/dev/lanes/predblocks1_evidence/ — lane predblocks1's evidence (building blocks)

Evidence for docs/dev/lanes/predblocks1_report.md and docs/dev/pred/building_blocks.md: the predicate language
decomposed into building blocks, grouped into the owner's three categories (record "2026-11-30 OWNER RULING —
first-set-test"); revised by lane predfix119 for review r119 and first-build-engine (b). A PROPOSAL: nothing here rules; nothing under `make` reads it.

## Files

- `blocks.tsv` — one row per building block (`kind` = block: id, meaning, pieces, depends, category 1/2/3, reason,
  pcrec_benefit, status, builder: `main: why` or `pred: why`, the build-ownership PROPOSAL) and one `noblock` row per document piece no block covers (id = the tag, meaning = why,
  depends = the block it would extend, if any). Tab-separated, header line first.
- `blocks_check.py` — reads blocks.tsv and the piece tags of docs/design/predicates/{core,library,parked}.md;
  checks C1 ids unique, C2 dependencies exist, C3 acyclic, C4 every piece covered, C5 every named piece exists,
  C6 category 1 closed, C7 categories, status and builder, C8 needs-derived edges (every block pair a piece's
  `needs:` line implies is in the graph or waived in needs_waivers.tsv; r119); one planted bad row per check, caught only when the check names
  the plant; then prints category 1's phases, the first candidates, the partial pieces and each category-1 block's
  open questions. Exit 0 iff all checks pass and all plants are caught (the last line says which).
  Run: `python3 -I docs/dev/lanes/predblocks1_evidence/blocks_check.py` from the repository root.
- `needs_waivers.tsv` — C8's declared allowlist: block, target, class (READ, SHARED, LATER, OPEN, RULED; meanings
  in blocks_check.py), reason. A waiver whose pair is no longer derived is itself a finding.
- `blocks_check.out` — its committed output.
