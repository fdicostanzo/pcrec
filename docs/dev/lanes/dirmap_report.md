# dirmap report (2026-12-11, sonnet, read-only: nothing moved)

Memo: `docs/dev/design_dirs/code_map_2026-12-11.md` (companion census TSV and script beside it).

## Map
Nine directories mapped into families (memo section 1): src/gen (entries, kit_seam, text_tables; emit_dfa.c, emit_vm.c STAY), src/core (knowledge, tables_and_defs), src/parse (modules, rxt_source, ucd, analysis), src/opt (alternation, bounded_repeat, analysis), tests (modules, optimizations, contract, tracker_checks), tests/lookaround (corpus, product, decline_and_levers, vlb, d27), tests/memfn (rows, simd, finder, proof_and_spans, arm_and_routing, census_and_gates, targets), and KIT-OWNED memfn/src (window, find, tables) and memfn/tests (reports, g2). Guide-size verdict (section 0 and 6, measured by `## ` section bytes): src/gen, src/core, src/parse are 60-67% Standing rules, so a de-bulk to NOTES.md beats a split there; src/opt, tests, tests/lookaround, memfn/src, memfn/tests are 53-87% file lists, so a split relieves them; tests/memfn's guide is per-lane history, so de-bulk then split. memfn/src has no NOTES.md.

## Readers
Counted by class from `git ls-files` (memo section 2; per-entry rows in the census TSV): sabotage plant paths dominate (about 1380 SAB_FILE lines across the five source dirs, Makefile:117-121 and 135 one-level wildcards, `"core/internal.h"` at 168 includers, tests/lib/san_scripts.txt, tests/ci tables, 302 test files with a `../..` root). Emitted bytes (section 3): no path reaches generated C (sample compile: zero hits; no `__FILE__`); paths do reach diagnostics, `--dump axes`/limits output (limits.def, axes_dump.c) and 17 IR-listing baselines naming src/gen/emit_vm.c, so those families need docs/spec hunks, not abi bumps.

## Risks
Section 4: one-level globs and object sets, include spellings, sabotage re-anchoring, test-depth `../..`, CI/san tables, population pins, live lanes, D27 cell allowlists, the kit's no -I boundary, guide text read by sabotage rows (src/opt). Section 4 also lists what a code-tree move tool must add to scripts/design_move (a)-(g).

## Pilot
Section 5: memfn/src/window (20 files, 58 readers, 57 sabotage), memfn/tests/reports, tests/lookaround/vlb, tests/memfn/targets, tests/tracker_checks, then B2-B4 order. Step 0 is a no-move de-bulk of the guides. Unchecked: the per-class counts include .rxt comment lines under script/test, and the dated-line history share is an upper bound by keyword match.
