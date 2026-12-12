# n2r224 report: r224 FIX-NOW items on NEON V N2

## Summary

All eleven FIX-NOW items of review r224 applied in one fix commit on lane/n2r224 (base 3daa78dfc). No emitted byte moves:
base-vs-fix output, byte for byte (stdout, stderr, rc), 8,400 compiles, 0 movers. No PLAN item and no d27.py change.

## Fixes by id

- COND-B: tests/memfn/span_pins.py gains A64_CELLS, three text-only cells at `-fmemfn-simd=armv8-a` on `[0-9a-f]{32}`
  (default 1/1 and MEMFN_FORMS `span-vector@q16`; `no-span-vector` 0/0, no token; `no-span-vector-q16` 1/0). The stamp is read
  from the dumper (load_level now reads both targets). Run by C18 through span_pins.run. DRILL: plant V2 (deny column NULL) in
  a scratch copy, rebuilt: cell 3 RED (1 selector, 1 `__q16`, forms `span-vector@q16`); real tree green.
- CONTRACT-2: ", R-48" dropped from registry.md §6¶8a.
- CONTRACT-3: options.def doc string ends "; -fmemfn-simd=armv8-a only"; neon_v.md §5's block the same. No test pins the
  listing text (grepped tests/, docs/spec).
- SLOT-1: vs_head takes a `more` parameter-text argument; vs_tbl_b writes the helper's trailing parameters and the calls'
  trailing arguments from one pair of names (tn, bn); no hand-written head remains. Zero movers.
- SLOT-2: vrun.c comment drops "and mfind's", states the refusal is an unreachable backstop.
- SLOT-3: fields.def comment: NONE is unreachable with two families.
- SLOT-8: tests/memfn/NOTES.md points at the constant.
- SLOT-10: simd_accept.tsv q16 line is `-` tier and `-O2 -march=armv8-a`.
- MEASURE-7: rows_check.py: q16 removed from SIMD_LEVEL_CLASSES; SIMD_ROW_LEVEL_CLASSES keyed (row, level) holds
  (`span-vector-q16`, q16) -> m1max-p; official_classes() reads both. DRILLS (make test-memfn-rows): a `vrun-w16 q16` line RED
  ("level q16 ... not declared for it"); removing the q16 line RED; restored green.
- CHECK-5: run_g2_pres.sh counts passes RUN and fails below a literal (amd64 3, arm64 2; G2P_SKIP_ARMS exempt, as a declared
  skip). DRILL: armv8-a dropped from the pass list in a scratch copy: "passes RUN floor: 1 ... want 2" RED; real run green.
- CHECK-6: run_targets.sh fails when the two compilers' `--version` first lines are equal. DRILL: CC=/usr/bin/clang RED; CC=gcc-16 green.
- neon_v.md header: STATUS ACCEPTED rev 2.2, citing the owner's "NEON V: go" (2026-12-10; D147 add. 8.2); the "Design only" sentence
  marked as history.

## Gates

- Identity: own sweep (scratch/n2r224/ident.py): base 3daa78dfc build vs the fix, 150 patterns (span_seed.rxt, vrun.rxt, extras) x
  7 settings (default, -fno-memfn-simd, x86-64, x86-64-v3, armv8-a, armv8-a with each of the two denies) x byte/utf8 x default/vm
  engine x widths 32/4095 = 8,400 compiles, 0 movers.
- `make CC=gcc-16` and `make CC=gcc-16 strict`: clean.
- `make CC=gcc-16 test-memfn-rows test-memfn-targets test-memfn-simdfloor test-memfn-finder test-registry`: no `*** [test-` line; rows
  118/0, targets 4/0, the three a64 cells PASS inside simdfloor.
- `bash memfn/tests/run_g2_pres.sh`: checks failed 0 (5,623,799 passed). `bash tests/memfn/run_arch_blind.sh`: checks failed: 0.
- No CLAUDE.md changed.

## Deviations

- The identity check is my own sweep (above), not span_vector_identity.py: that gate compares the deny arm to a pre-V reference, a
  different question from base-vs-fix equality. Same coverage of layers, engines and encodings.
- A `git checkout` of simd_accept.tsv during a drill reverted the SLOT-10 edit once; re-applied and re-verified by test-memfn-rows.
- CHECK-5's literal fails an amd64 host lacking avx2 (x86-64-v3 skipped by ISA); the dev boxes have it.

## STATE AT HANDOFF

Rulings: n2r224_rulings.md had no entries at any checkpoint (last entry applied: none). Committed on lane/n2r224, not pushed or merged.
OWED: none. Linux legs: none required (all edits are text/tests; run_g2_pres.sh's amd64 count 3 is unexercised here:
`bash memfn/tests/run_g2_pres.sh` on the Linux box).
