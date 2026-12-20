# CRITIC FIDELITY: memfn-cardsfix (r261)

## Findings

### FIDELITY-1: the "relative layout" is now the WRAPPER's distance to the loops, not the loops' layout; pool_refusal's relative/32-B/distinct clauses and C6_DISJOINT pass on it while the hot loops did not move (CONFIRMED on real a64 builds; x86 SUSPECTED)
- severity: answer (a proof reports PASS / DISJOINT for pools the rule's own words would refuse). effort: small-to-medium (re-base each head on
  the entry of the function that HOLDS it: layout_heads already tracks `start`; keep the absolute address for the phases). blast radius: every
  pool proof and every C6_DISJOINT / C6N_DISJOINT pair on every host where the matcher is out of line; the c6_prepared.json `layouts` column.
- where: cards.py:1171-1183 (`heads.add(int(m.group(2), 16) - at)`: offset from `rxa_search`, whatever function holds the head),
  cards.py:1186-1203 (layout_of: `at` = rxa_search's nm address), consumed at cards.py:1224-1226 (rel), 1240-1270, 1282-1293, 2355.
- mechanism: the subject reads loops in `rxa__search` but keeps offsets from `rxa_search`. The rel tuple now contains the distance between the
  two functions, which is the size + alignment padding of EVERYTHING gcc places between them. Real gcc-16 aarch64 builds (cards' own
  build_cell, layer off-a64/on-a64): order is `_rxa__search`, `_rxa__match`, the DRIVER's `_fa`, `_rxa__one_local`, `_rxa_next_n`,
  `_rxa_next`, the DRIVER's `_call`, then `_rxa_search`; so the "relative layout" moves with the padding of the driver and of untimed functions.
  The comment's meaning ("the SAME instruction stream with other alignment padding, so another RELATIVE layout", cards.py:228-233; r41 L9;
  r44 C's 32-B half "two variants of ONE relative layout share their per-loop 32-B phase vector") is the loops' own layout; the descriptor
  no longer measures it, so r44 C's 32-B clause compares nothing (each variant is its own "relative layout").
- repro (real builds, Mac, gcc-16 + Apple clang; scripts in FIDELITY/probe2.py, probe3.py; rundir FIDELITY/run1):
  `CC=gcc-16 python3 -I FIDELITY/probe2.py`: for every C6_REAL pattern x {off-a64, on-a64, on-a64-clang} x {V-N, H64, H64.b, V-body}
  (36 pools) it runs the subject's pool_proof and re-runs pool_refusal on the SAME heads re-based on their own function's entry.
  13 / 36 verdicts differ: subject PASS, own-function REFUSED. Examples:
  * c6_hex32 off-a64 H64: subject rel {(-2896,), (-2644,), (-2624,)} PASS; own rel {(28,), (32,)} -> "variants 1 and 2 of one relative
    layout share the 32-B phases (0,); 3 distinct built layouts of 4 variants" (the exact r44 C defect: the hot loop's 32-B phase did not move).
  * c6_hexb32 on-a64-clang H64/H64.b/V-body, c6_dig32 on-a64-clang H64/H64.b/V-body: subject rel {(52,140),(64,152)} PASS; own rel
    {(48,136)} -> "every variant shares one relative layout". The ONLY difference is `_rxa__search` at +0x4 vs +0x10 from the 4-byte wrapper
    (the odd variant aligns the function); the loops' layout is byte-identical in all four variants.
  `CC=gcc-16 python3 -I FIDELITY/probe3.py` (C6_DISJOINT-shaped pairs H64/H64.b, H64 0/1, H64.b 0/1, V-body 0/1, V-N 0/1 per pattern x
  layer): c6_hex32 off-a64 and on-a64: subject DISJOINT; own-function "V-body/0 and V-body/1 share 2 built layout(s) ((0,),(0,),(32,))"
  (and V-N/0 vs V-N/1 at off-a64): the RE-TIME pool re-times the first pass's hot-loop placement, which r80 ruling (c) ("a re-time builds a
  FRESH pool ... never the first pass's", cards.py:331-345) forbids; the descriptor passes it only through the wrapper distance.
- constructed x86 listing through the REAL layout_heads/pool_refusal (FIDELITY/probe4.py): four variants whose rxa__search body (loops at
  +0x20, +0x40) is identical and whose loops sit at ONE 32-B phase, with only the wrapper's distance varying (0x900/0x910/0x908/0x918):
  wrapper-relative -> pool_refusal None (PASS); same heads body-relative -> "every variant shares one relative layout; variants 0 and 1 of
  one relative layout share the 32-B phases (0, 0); 2 distinct built layouts of 4 variants".
- x86 status: SUSPECTED, not shown. What would confirm: on the Linux box, for one pool, `nm` the four exes and print
  `rxa__search - rxa_search` per variant; if it differs within an alignment class (gcc 15/16 `align_tight_loops` pads small loops to 32 B,
  i.e. by the 32-B phase the prelude changes, in the driver and the untimed functions too), the x86 pools have the same defect. Note the
  a64 half is PRE-EXISTING (the a64 argv and the `- at` are unchanged by the subject), but the subject generalises it ("read from BOTH
  symbols on every host", cards.py:1191-1194) and the Linux "refused 0" now rests on it.
- argued against the ruling: no weakening asked. The rulings say the RULE stays; this finding is that the descriptor the rule is applied to
  is not the quantity the rule names. Fixing the descriptor may make pools REFUSE that now pass (13/36 on a64): that is the rule working.

### FIDELITY-2: two `--disassemble=` options are honoured only by GNU binutils >= 2.45; on <= 2.44 only `rxa__search` is listed (SUSPECTED from the manuals; harmless today, wrong docstring, one untested false-PASS path)
- severity: doc + answer (latent). effort: tiny (docstring; optionally read the two symbols in two objdump calls, or `--disassemble` +
  filter by symbol, which is version-independent). blast radius: x86 layout_of. where: cards.py:1191-1194, 1200-1202.
- source: GNU binutils manual, objdump `-d`/`--disassemble=symbol`. docs-2.38, docs-2.42, docs-2.43, docs-2.44
  (https://sourceware.org/binutils/docs-2.4x/binutils/objdump.html): "If the optional symbol argument is given, then display the assembler
  mnemonics starting at symbol ... If there are no matches for symbol then nothing will be displayed" (singular; `-j` alone says "may be
  specified multiple times"). docs-2.45: "If the optional symbol argument is given (perhaps multiple times), then display ... starting at
  (all the) symbol ... If there are no matches for any symbol then nothing will be displayed." The <= 2.44 code (a single `disasm_sym`
  assigned from optarg, so the LAST option wins) I could NOT fetch (sourceware git blocked by Anubis, GitHub raw/gh 404 from this box): the
  last-wins reading is inferred from the manual change, hence SUSPECTED. Distros: Ubuntu 24.04 ships 2.42, Debian 13 2.44 (last wins);
  Ubuntu 25.10+ 2.45 (both).
- outcomes through the real layout_heads (FIDELITY/probe4.py):
  * both listed (>= 2.45): wrapper `jmp` contributes no head; heads = rxa__search's loops, offsets from rxa_search. pool proof as FIDELITY-1.
  * only rxa__search listed (<= 2.44): `start` resets at its header; IDENTICAL heads (probe4: `only == lay_wrap` True). No verdict change
    while the wrapper is a bare jump. The docstring's "read from BOTH symbols on every host" is false there.
  * no `rxa__search` symbol (fully inlined; or a renamed clone `.constprop.0`/`.isra.0`/`.part.0`): objdump matches the exact name, lists
    nothing for it; heads () in every variant -> "every variant shares one relative layout" (+ 32-B clause) REFUSES loudly (probe4). Cloning is
    blocked by the emitted `__attribute__((noclone))` on rxa__search (kit/probe/hex32_off.c:77-80), so the realistic case is inlining.
  * false-PASS path (SUSPECTED, untested): >= 2.45, body inlined into every caller (incl. the DRIVER's `fa`) and rxa_search itself holding a
    loop: the reader reads rxa_search's copy, the timer runs `fa`'s copy (DRIVER calls rxa_search, which gcc inlines into fa). On <= 2.44 the
    same build is read as no-loop and refused loudly. Today not the case on a64: in every gcc-16 a64 exe built (36 pools) `_fa` (gcc) or
    `_call` (clang) branches to `_rxa__search` out of line, and `_rxa_search` is not called by the driver at all.
- Linux "refused 0" is consistent with either binutils version provided rxa__search is out of line (both give the body's heads); the earlier
  "7 failed / every variant shares one relative layout" at 30abe99f2 is consistent with reading the bare-jump wrapper alone. Neither tells
  which version the box has; the LAYOUT READER row (cards.py:8066-8082) exercises layout_heads on a canned two-function listing, never
  layout_of's argv, so the version semantics is uncovered (citing; CHECKS owns plants).

### FIDELITY-3: the LAYOUT READER control only covers wrapper-BEFORE-body at a fixed distance; it cannot see FIDELITY-1 (SUSPECTED gap, test coverage)
- severity: maintenance/test-coverage. effort: tiny. where: cards.py:8066-8082. The row's listing puts the wrapper at 0x401000 and the body at
  0x401040 in one variant; no row asserts that two variants whose bodies are identical but whose wrapper distance differs describe ONE
  relative layout. Real gcc places the body BEFORE the wrapper with the driver between (FIDELITY-1). Cited, not planted.

## PROBED-AND-HELD
- Exe identity end to end: pool_proof (cards.py:1213), the manifest's `exes` (2355, exe_id), the timer's re-check against the manifest
  (2401-2406) and prepare_cell's timed argv (1454-1457, argv_exe) all name build_cell's ONE cached exe per (text, prelude, flags, cc).
  The exe the proof reads is the exe the clock launches. Held (code read).
- Phases: pts = at + o (cards.py:1224) = the head's ABSOLUTE address, so the 64-B / 32-B phases are the hot loop's own, independent of
  which symbol `at` names. Held (code read + probe4).
- Which function runs the hot loop: in all 36 real a64 pools (144 exes, gcc-16 and Apple clang) the DRIVER reaches the matcher via a direct
  branch to `_rxa__search` (gcc: from `_fa`, with rxa_search inlined; clang: from `_call`), and every backward branch of the search sits in
  `_rxa__search`; no hot loop in another helper (`_rxa__match`'s loops are not on the window path for these patterns; not timed-proved).
- Clone risk: emitted `__attribute__((noclone))` on rxa__search blocks `.constprop/.isra` renames; a missing symbol refuses loudly (probe4).
- layout_heads `start` reset per function header: a cross-function backward branch is not a head; held for both listing formats.
- Runs: 3 real-build probes (probe1: 4 pools; probe2: 36 pools; probe3: 9 pattern x layer pair sets), 1 constructed-listing probe. No
  c6selftest mutant runs (0 of 60).

## End

CRITIC COMPLETE
