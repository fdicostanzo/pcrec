# CLAUDE.md before the D209 reshape - notes

History, rationale and long per-file detail moved out of CLAUDE.md (D209 shape).

## CLAUDE.md before the D209 reshape (moved verbatim by lane kitguides, 2026-12-12; headings demoted one level; was the title line `# memfn/tests/span_forms`)

The span-form measurement cards (C1-C6, C6c, and the Mac's C6-N cards C6N, C6Ni, C6Nc) and their rules; not G2. See `../CLAUDE.md` for the section list.

- `cards.py` — the cards' planner, builder, timer and decider; commands in its docstring. On the Mac (Darwin) `plan`/`dry`/`time` act on the a64 cards (`on-a64`, `off-a64`, `on-a64-clang` layers; arms V-N, H64, H64.b, V-body); `c6ndecide` reads a C6-N record; a full `c6selftest` on a non-x86 host (the Mac) SKIPs, counted and named, the rows that build x86 layers (the timer end to end, check_c6's plants; lane cardsfix), and a refused pool's text names pattern, arm, layer, round and rule; `c6selftest --only c6n` runs C6-N's rows alone (rule and constants, the Darwin control, the RECORD through its reader, the drills, one row per mutant).
- `c6_rule.md` — THE RULE of C6/C6c (kit-grid@8); its fenced block's sha is computed, never typed.
- `c6n_rule.md` — THE RULE of C6-N `span_vector_neon` (kit-grid@9, NEON V, `docs/design/memfn/neon_v.md` §6), written before any timing; its P-core spin reference line is an `UNMEASURED DEFAULT:` the timing run replaces before any timing (every run is REFUSED until then).
- `rule_710.md` — job 710's rule, which c6_rule.md adapts; `selftest_unit_costs.tsv` — `cards.py selftest`'s unit costs.

## Layout reader and c6selftest notes (lane cardsfix3, r261, 2026-12-20)

- `layout_of` reads the hot loops of BOTH `rxa_search` (the wrapper) and `rxa__search` (the out-of-line body) and measures each head
  from ITS OWN function's entry (`layout_heads` returns {name: (entry, heads)}; `layout_desc` builds the descriptor). The relative
  layout is the tuple of per-function head offsets, never an offset across two functions: measured from the wrapper it carried the
  wrapper-to-body distance (the padding of whatever the linker put between them), and 13 of 36 real a64 pools passed that the rule
  refuses (r261 FIDELITY-1). The 64-B / 32-B phases stay absolute head addresses. Rows: LAYOUT READER, LAYOUT OF (argv + identical
  bodies at different wrapper distances), POOL REFUSAL TEXT (the real pool_proof and c6_prepare exits on stubbed builds).
- Binutils: GNU objdump honours `--disassemble=SYM` given twice only from binutils 2.45 (r261 FIDELITY-2). On 2.44 and earlier
  (Ubuntu 24.04 ships 2.42) only the last is listed, i.e. only `rxa__search`; while the wrapper is a bare jump the heads are the
  same either way, but `layout_of`'s "read from BOTH symbols" is not true there. A version-independent read (two objdump calls, or
  one `-d` filtered by symbol) is PLAN.
- Row counts are NOT pinned (r261 CHECKS-5): nothing reads c6selftest's count, and a run with SKIPs exits 0 by design. Expected
  today: Mac 188 rows + 2 SKIPPED; Linux x86 about 205 (the Mac count plus the rows the SKIPs hold), no SKIP.
