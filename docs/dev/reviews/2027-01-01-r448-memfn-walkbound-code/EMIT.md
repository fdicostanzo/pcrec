# EMIT

## Findings

### EMIT-1 (CONFIRMED by reading + a control; severity: evidence/answer-coverage; effort: small; blast: R-8 (b)'s charter cell only)
The lane's R-8 (b) answer leg (docs/dev/lanes/r69build_evidence/vecans/{run.sh,drv.c,vecans_mac.txt}) cannot see the
defect class the mend is about (a read past the subject), and its oracle is not independent:
- drv.c passes ONE stack buffer `unsigned char s[128]` to `rx_search(s, m, ...)` for every length m and every prefix of
  it, so a read at s[m..127] is in-bounds, initialised memory; run.sh's `build()` compiles `-O2 -w` with no sanitizer.
  A LIM/BOUND defect that reads P[d] one byte past N (the mend's own risk, walk_bound.md §2.2 "P[d] is read only inside
  the subject") reads a stale byte and usually gives the same answer.
  Control (mine): the subject's `\d{8}` default artifact with LIM planted to `S + N + 1` (EMIT/ctl/a) aborts at once
  under an exact-size heap copy + ASan (heap-buffer-overflow, 186,071 cases); drv.c's layout would not report it.
- The oracle is pcrec itself: the vec build is compared with the same pcrec's `-fno-memfn-simd` build and its
  `-fno-memfn-simd --memfn=no-walk-loop` build. All three share WT's text, E-find, the DFA and the harness. R-8 (b)
  asks for "the scalar oracle", so this is within the ruling's letter, but a defect common to the WT/E-find text is
  invisible to it (no libpcre2 leg; the kit's `ans.sh` has one).
- WHICH ARM EACH CELL EXECUTES: every `vec` cell, under gcc-16 AND clang, runs the PLACE CLAUSE's one-arm `#else`
  line (the gcc arm is `#undef`'d), so the 32 vec cells test only the WV vector walk inside today's loop. The mended
  gcc arm (LIM from d, the stop-path bound) executes only in the `off` side of the 8 `armv8-a=gcc-16` cells; the 24
  clang cells (armv8-a clang, both x86 legs) never execute it on either side. Starts are 3 per subject ({0, random, m}),
  prefixes for 1 subject in 50 - not every start.
Expected: exact-size heap subjects under ASan (the kit's ansdrv.c shape) and a libpcre2 comparison, and the report's
charter line naming which arm each cell runs. Held where I ran it: see PROBED-AND-HELD (194 ASan cells, libpcre2, 0 differ).

### EMIT-2 (CONFIRMED by reading; severity: doc; effort: trivial; blast: the OWED line R-8 (b) requires)
The x86 OWED command is written twice, differently: run.sh's header says
`bash run.sh build/pcrec OUT x86-64=gcc x86-64-v3=gcc`; vecans_mac.txt's last line says
`... OUT x86-64=gcc x86-64-v3=gcc x86-64=clang x86-64-v3=clang`. One must be THE command. Neither names OUT (it must
not exist; the mandate puts it under $PCREC_TMPDIR/scratch/<lane>/). Also, the Mac x86-64-v3 leg's `-mavx2` is a
no-op (the artifact carries its own `#pragma GCC target` / `clang attribute push (target("avx2,..."))`), and the leg
only runs because this macOS's Rosetta executes AVX2 - worth one sentence, since "DIRECTIONAL" is the cell's label.
On x86 gcc the owed cells' `vec` side again runs the one-arm `#else`; only the `off` side executes the gcc arm.

### EMIT-3 (CONFIRMED, DIRECTIONAL: gcc-16 -O2 arm64 on the Mac; severity: size; effort: none to note, a listing line to track; blast: the former bit-test sites)
At the two R-67 bit-test witnesses (w = d = 0), the subject's text changes gcc's INLINING, a function-level move the
§4.3 stop-path listing (which reads the loop) does not see: `(?:[.!?])` and `[^ac]` (`--no-captures`, default):
unitA's rx_search / rx_search_in are tail calls `b _rx__search`; at the subject gcc inlines rx__search into both
(asm lines 632 -> 678 and 630 -> 678, +7 %). Cause isolated: the subject's artifact with ONLY the stop text put back
to unitA's bit test (EMIT/ctl/c) keeps both tail calls (662 lines), so the flip follows the chain replacing the bit
test (R-69 §3.1, ruled), not the bound. Other witnesses (d8, d1w3, wd2, raise, abcd, mix, capw, qx, d30, raise2) move
+0..+5 lines, no inlining change. Not an answer issue; a size fact for the timing/object report (unit T/P): the ruled
deletion has a code-size consequence at exactly its sites, and gcc 15.2 on Linux should be read for the same flip.
Repro: `gcc-16 -O2 -S -w -I D -o x.s D/rx.c` for D = EMIT/sw/{unitA,subject}/pun.def, `grep -c 'b	_rx__search$'`.

## PROBED-AND-HELD

- PLACE CLAUSE, text (sweep: 16 patterns x 12 flag sets x 2 trees (subject, unitA) = 384 compiles; scripts
  EMIT/s/{sweep.py,an.py}, results EMIT/s/an_subject.txt, diffA.txt). Classes: w > d = 0 (`\d{8}`, `\d{30}`),
  0 < d < w (`[a-z][QXZ][a-z][a-z]`, `[QXZ]\w\w`), w = d > 0 (`[a-z]{2}[A-Z]`, `([a-z]{2})[0-9]`), w = d = 0
  (`(?:[.!?])`, `[ab]|[cd]`, `[^ac]`, the mixed set), RAISE (`\b[\xc7-\xff][A-Z]`, `\b\d{3}\b`), plus 4 non-WL
  patterns; flags default, no-walk-loop, -fno-memfn-simd, armv8-a, x86-64, x86-64-v3, -e utf8, -i, armv8-a with q16
  denied, v3 with w32 denied, armv8-a+utf8, v3+-i. The one-arm pair appears in 65 cells, EXACTLY the cells with a WL
  block AND bracket B's vector WV (65/65); in 0 of the 53 WL cells without a vector WV (default, -i, utf8, no-simd,
  armv8-a with q16 denied: no level rung, no pair) and in 0 of the 3 vector cells without WL (d1w3/nac/qx at v3 -i).
  Every pair stands directly after its block's `#endif` and its `#define` is the `#else` line byte for byte. At the
  WL use the WV in force is bracket B's (`rx_mf1_wv(`) in all 65 pair cells, the base walk in the 53 others; no WV
  definition between the WL block and its use anywhere. Subject vs unitA: every artifact moves the abi (124 -> 126:
  header comment + `.abi`); the 74 non-WL artifacts move ONLY those 2 lines (incl. vector sites without WL); the 53
  non-vector WL artifacts move only the gcc-arm line; the 65 vector WL artifacts move the gcc-arm line, add the pair and
  move SIMD_GUARDED_BYTES. R-7 holds in this population.
- Per-site state: rc (with wv_on/wv_lv) is a stack local zeroed per site by wf_rc_init in wf_find_define, and wv_on
  is set only after bracket B is written, so state cannot leak across sites. I found NO artifact with two window sites
  (every WL/WV artifact here is handle 1; 22 extra multi-window / lookaround / alternation / `--engine=vm` probes gave
  one or zero sites, VM none) - the multi-site clause stays unwitnessed (as wrap_shape_check's r415 F3 note says).
- Dead text (ruled, R-7 option 2): at a vector WL site the 5-line `#if` block (709 bytes at `\d{8}` v3) is written
  and then replaced by the 248-byte pair; artifact +262 bytes vs unitA at `\d{8}` v3. Within the ruling; not filed.
- Answers, libpcre2 10.4x oracle (EMIT/s/dual.c: exact-size heap copies, every start offset, seeded; the pcre2 side a
  native arm64 dump, so the x86 rx side runs under `arch -x86_64` and is compared line by line). Every rx build ASan.
  Matrix: 15 uniform-bank witnesses x 6 legs (gcc-16 default = gcc arm; gcc-16 armv8-a = one-arm #else + NEON WV;
  clang default; clang armv8-a; clang x86-64 and x86-64-v3 under Rosetta) = 90; 12 SEGMENTED witnesses (long non-stop
  runs so the vector body and the 16/32-byte tail run, NMAX 120) x 5 legs = 60; 4 `-i` (PCRE2_CASELESS) + 7 `-e utf8`
  (PCRE2_UTF, ASCII banks) x 4 legs (gcc def, gcc armv8-a, x86-64, x86-64-v3) = 44. 194 cells, 0 differ, 0 ASan
  reports; 11.8k to 186k cases a cell (short-subject rows: `\d{8}` NMAX 20, `[a-z]{2}[A-Z]` NMAX 6 so N < d = 2 is
  hit, RAISE NMAX 4 so N < |clo|; every start; the last window at the subject's end by construction). Controls red:
  LIM planted `S + N + 1` -> ASan heap-buffer-overflow; bound planted `c + 6` -> ASan + 184,075 differ.
  MINIMUM WITNESS LENGTH reached: N = 0..120.
- asm (gcc-16 -O2 arm64, 12 default witnesses x 2 trees = 24 C builds): apart from EMIT-3, the mend adds 0-5 asm lines.
- Budget: ~618 pcrec compiles (384 sweep + 38 probes + 2 smoke + 194 answer cells), ~270 C builds.

## End

CRITIC COMPLETE
