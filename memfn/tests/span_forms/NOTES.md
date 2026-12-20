# CLAUDE.md before the D209 reshape - notes

History, rationale and long per-file detail moved out of CLAUDE.md (D209 shape).

## CLAUDE.md before the D209 reshape (moved verbatim by lane kitguides, 2026-12-12; headings demoted one level; was the title line `# memfn/tests/span_forms`)

The span-form measurement cards (C1-C6, C6c, and the Mac's C6-N cards C6N, C6Ni, C6Nc) and their rules; not G2. See `../CLAUDE.md` for the section list.

- `cards.py` — the cards' planner, builder, timer and decider; commands in its docstring. On the Mac (Darwin) `plan`/`dry`/`time` act on the a64 cards (`on-a64`, `off-a64`, `on-a64-clang` layers; arms V-N, H64, H64.b, V-body); `c6ndecide` reads a C6-N record; a full `c6selftest` on a non-x86 host (the Mac) SKIPs, counted and named, the rows that build x86 layers (the timer end to end, check_c6's plants; lane cardsfix), and a refused pool's text names pattern, arm, layer, round and rule; `c6selftest --only c6n` runs C6-N's rows alone (rule and constants, the Darwin control, the RECORD through its reader, the drills, one row per mutant).
- `c6_rule.md` — THE RULE of C6/C6c (kit-grid@8); its fenced block's sha is computed, never typed.
- `c6n_rule.md` — THE RULE of C6-N `span_vector_neon` (kit-grid@9, NEON V, `docs/design/memfn/neon_v.md` §6), written before any timing; its P-core spin reference line is an `UNMEASURED DEFAULT:` the timing run replaces before any timing (every run is REFUSED until then).
- `rule_710.md` — job 710's rule, which c6_rule.md adapts; `selftest_unit_costs.tsv` — `cards.py selftest`'s unit costs.
