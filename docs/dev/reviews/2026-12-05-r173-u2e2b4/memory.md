# memory (opus): critic round r173, u2e2b4

## Findings

### MEMORY-1 (CONFIRMED unreached; maintenance/nit; effort tiny; blast radius none today) the unbounded-floor arm has no witness
`emit_resolve_floors` (src/gen/emit_dfa.c:7216-7218) emits `const size_t reverse_resolve_floor = 0;` when
`resolve_before < 0` (`pcrec_nfa_side_reach(&job->rnfa, CHK_UPCOMING)` returns -1 when one checker is unbounded). The
UPCOMING side of RECOVER's reverse machine holds LOOKBEHINDS only, and pcrec refuses an unbounded one before any
machine exists: `(?<=a(?<=b*a))c+` / `(?<=a)c+(?<=a\w*)` -> "every alternative of a lookbehind must have a bounded
length"; `(?<=a(?=b*c))b+` -> "requires the VM engine". Over 250 twin artifacts (52 patterns) the arm appeared 0 times
(grep `reverse_resolve_floor = 0;`). It is the SAFE direction (floor 0 = walk the whole side, no wrap, no read below
0), so no memory hazard; but it is an emitted arm no artifact, `.rxt` cell or sabotage row can reach (learnings §3,
"populations nobody counts"). Shape: either keep it and say in the comment that it is unreachable while lookbehinds
must be bounded (and what would reach it), or make `dfa_resolve_before` a loud internal error on -1 like its role
check. Not a defect; a reviewer's note.

## PROBED-AND-HELD

**(a) EMITTED CODE, ASan+UBSan, all HELD (0 sanitizer reports).** Driver: kit `mdrv.c` modified to copy each subject
into an EXACT-SIZE `malloc(n)` (memory/mdrv_x.c, memory/mx.sh), so `subject[-1]` and `subject[n]` hit a heap redzone
(kit mdrv keeps subjects at offset 0 of a static 1 MiB buffer, where an under-read is not reliably seen). CONTROL:
the SUBJECT artifact of `(?<=[a-z]{2})[a-z]+` with its bound test hand-edited `<=` -> `<` trips ASan
heap-buffer-overflow READ at the step (rx.c:227) at once; unedited it is clean. (A second control, the floor's clamp
removed, `search_from - 2` wrapping, does NOT read out of bounds: the wrapped floor makes `rewind_position <= floor`
true and the next arrival breaks; a wrong answer, never a wild read. The bound test, not the clamp, is the memory
guard.) Every artifact: `_search` from EVERY start 0..n, `_match` at every start, find-all from 0, under
`-fsanitize=address,undefined -fno-sanitize-recover=all`, all levers on (`--harness=product --harness=product-emit
--engine=dfa --features all`).
- Pool: 400 compiled+run artifacts (r172 pop lookbehind rows, all 9 product_resolve.rxt patterns, gate 3a's after-(b)
  list incl. `x*(?=ab)[ab]+`, the r161 family rep 2/5, plus 28 crafted rows), each x {default, -fno-premul-table,
  -fno-scan-edge, -fno-view-edge, -fno-prefilter}: 37,388,290 cells, of which 250 artifacts / 27,054,945 cells carry the
  twin table (52 distinct patterns). 0 ASan, 0 UBSan.
- FORMS REACHED (twin artifacts): scalar tail (all); by-class tail with the switch-then-step arm 15 (`(?<![a-z]{2})\b\w+`,
  its -i form, `(?<![a-z]{2})\b\w+$` = VIEWED + BY-CLASS), each on premul AND indexed; viewed forms writing both
  variables 63 (`(?<=ab)c*\z`, `c+$`, `\Z`, `(?m)...$`, `(?<=\d{3})\w*\z` = view + scan edge, `(?<=ab)[^a]*\z` = view +
  stay); reverse STAY skips bounded by the floor 25 (`(?<=ab)c[^c]*`, `(?<=b)[^a]*z`, view+stay); reverse scan-edge
  chains bounded by the floor 42 (counted runs `b{3}`, `\d{5}`, `\d{4,8}`, `[a-z]{2}`, `ab{3}`; one and two edges per
  loop); premultiplied 192 (twin `unsigned short[n*ncls]`) / indexed 58 (twin `short[n]`); accept cells u8 235 and
  i16 15 (`(?<=a{300})`, dist cells up to 301); value kinds dist (MIN rule) 245 and plain 5 (`(?<=[a ]\d{3})\b\w+`);
  -i 5 patterns; -e utf8 6 patterns over 3,906 valid UTF-8 subjects (every diff there is error-vs-error at a
  mid-character start, 0 answer diffs); -fno-scan-edge / -fno-view-edge / -fno-prefilter variants of each.
- Table index ranges, read and exercised: `twin[state]` is indexed only by a LIVE cell (every write of the state
  variable is dead-checked before the next switch; the viewed switch indexes `twin[view]` only after `view_live`), so
  premul index <= (n-1)*ncls < n*ncls = table length, indexed index < n; STOP twins are the dead cell and are
  dead-checked BEFORE the step. The floor `search_from > b ? search_from - b : 0` cannot wrap; at the switch
  `rewind_position == search_from` so the post-switch `subject[--rewind_position]` runs only when search_from >
  resolve_floor >= 0; by-class context byte `subject[floor - 1]` is guarded by `floor ?`; MIN's `accept_cell - 1`
  under `accept_cell &&`; edge/stay loops all test `rewind_position > reverse_floor` before each read. The DFA's
  32,000-state cap keeps indexed `short` cells in range (`(?<=a{256})\B\w+` refuses at the cap).
- Not counted as findings: answer diffs seen (negative lookbehinds whose libpcre2 start is 0: `(?<!ab)c+`,
  `(?<!b\n)c*$`, `(?<!ab)c+\d{4}`, `(?<![a-z]{2})\b\w+[$]`) are COMMON.md's staged (d) EDGE class (b02: all 376 diffs at
  pcre2 start 0); the answers lens owns them.
- Subject lengths: MIN 0, MAX 604 bytes (`(?<=a{300})c+` over r172's g17 list); exhaustive pools to 6-10 bytes.

**(b) THE COMPILER, all HELD.** The subject adds NO new `setjmp`/frame: it adds two jump SOURCES
(`dfa_resolve_before`'s role check, `dfa_walks`' out-of-set role) into the existing top FAIL frame (compile.c:2621).
`dfa_walks`' exit is unreachable by construction (its three callers pass `DFA_WALK_RETRY` or a nonzero
`dfa_walk_bit`, guarded `bit == 0 ||`). Between the frame's arm and `dfa_resolve_before`, the derivation's own
allocations are arena fragments (`dfa_fragf` -> `cx->arena`); scanedge's heap scratch is freed before its own
`pcrec_ctx_nomem`.
- plant:SAN0 / plant:SANF1 harnesses (ASan+LSan+UBSan+arena poison, leaks reported) over 76 rows x {--engine=dfa,
  auto} x {default, -fno-premul-table, -fno-scan-edge}: 912 compiles; SANF1 took the new longjmp 228 times; 0 leak,
  0 poison read, 0 ASan/UBSan report. LSan verified live (`verbosity=1` prints its exit check); malloc-minus-free
  is 3 on every SANF1 refusal, equal to a parse error (`a(b`) and to a clean compile.
- STALE FRAME / carried state, in ONE process (memory/rep.c linked against each plant's build-asan/libpcrec.a,
  `pcrec_harness_compile` with product + product-emit): 54 compiles alternating SANF1 refusals with clean compiles
  and a parse error, 6 rounds: clean, outstanding allocations constant (4) regardless of rounds (no growth);
  memory/rep2.c: six patterns compiled before and after a SANF1 longjmp are BYTE-IDENTICAL.
- `--emit-facts` under SANF1 refuses the compile with the same internal error (the emitter runs before the facts
  listing), clean.

Budget used: about 1,390 compiles (435 mx artifacts + 912 SAN compiles + ~40 probes/controls).

## End

CRITIC COMPLETE
