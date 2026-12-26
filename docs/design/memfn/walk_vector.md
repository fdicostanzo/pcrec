# The byte loop's vector form: a SIMD row above B-walk (R-64)

**Status: PROPOSED rev 0** (lane r64des, 2026-12-26). Go: D239 (design AND build); this is the design step only. Request: `memfn/docs/requests.md` R-64. Order (R-64): this design, design critic r390 (ARCH + DESIGN mode, rulings file R1), build, code critic r391, then a rule frozen before any timing. No code yet. Evidence: `docs/dev/lanes/r64des_evidence/` (every number below names its command there). **One question decides the shape: Q-1, where the vector call sits (§3).** The rest of the design (§4-§8) is the same under all three answers.

## 1. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | At a window site whose stop is found by a byte loop, a `-fmemfn-simd` artifact finds the stop faster than the yardstick | a caller who opts into SIMD (D210) and searches text where stops are rare | SIMD-on over yardstick, at most 0.70 on text without a match and 0.90 on natural text, pooled by pattern (the rule fixes the numbers) |
| G2 | No regime gets much slower, the two R-64 names in particular: stops close together, and short calls | the same caller | no cell over 1.10 on natural text, no mean over 1.03 on packed near misses, and no short-call band (subject 0-15, 16-63 bytes) over 1.05 |
| G3 | The default artifact does not move by a byte | every caller who does not opt in (D210) | the identity sweep at `-fno-memfn-simd`: 0 movers over the corpus and the bench patterns |
| G4 | The choice can be found in the table, with its condition, its deny and its measured basis | the next kit worker | one row in `ren_search[]`, one level table, one deny, one `MEMFN_FORMS` token |

In a conflict G3 beats G2, G2 beats G1, and G4 beats size. **Not goals:** a SIMD default (D210); the choice of WALK itself (R7w); the scalar row (R-62/D238, which keeps its own rule); E-stmt's walk arms (`pf_walk`, `pf_walk_bounded`, Q-6); K249; reopening the set-FIND default question (`walk_vs_v1_record.md`: that record is about the default for an unknown subject, and this form is opt-in. Its dense-text losses are exactly what G2's regimes test).

## 2. Why no form is taken today

**Premise test, as briefed** (`r64des_evidence/premise.sh WORKTREE OUTDIR`, build `make CC=gcc-16`, HEAD 56149479f). Each of the six patterns, with groups and with `--no-captures`, at the default and at `-fmemfn-simd=x86-64`, `x86-64-v3`, `armv8-a`, `--features all`: **48 of 48 artifacts stamp `MEMFN_FORMS "none"`**. Control: `\d{30}` stamps `span-vector@q16` at armv8-a and `span-vector@w32` at x86-64-v3 (`build/pcrec -p rx --features all --no-captures -fmemfn-simd=T -o OUT --pattern '\d{30}'`), so the stamp and the SIMD layer are live.

**The cause, read from the kit's own trace** (a scratch build `make CC=gcc-16 BUILD_DIR=<scratch> CFLAGS="-O2 -g -DMF_TRACE"`, `memfn/docs/trace_format.md`; `\d{8}`, the same records at `-fno-memfn-simd` and at armv8-a):

    END table=wfE ... chosen=E-find      END table=fd ... chosen=R7w      END table=wfS ... at=1 k=7 chosen=T-head

Three facts, each shown:
1. **The FIND has no SIMD row.** fd row R7w (`memfn/src/finder.c`, "the default for every set FIND: main's walk") picks WALK, and on E-find the only search renderer row keyed by WALK is B-walk (`memfn/src/window_ren.c` `ren_search[]`, `RB_WALK`), whose text `wf_b_walk` (`memfn/src/window_find.c`) is the scalar `while (C + d < N && !(TEST)) C++;`. The wide FIND forms V1/W64 are unbuilt picks with no renderer row. They were withdrawn as the default by the walk ruling (D169 addendum, `walk_vs_v1_record.md` §5). Contract `ct_r7w` serves `LY_OFF` only. No row on any frame renders WALK at a SIMD level.
2. **The byte-table instructions serve the CHECK, not the find.** `levels_c.def`'s `LC_SHUFFLE` (x86 nibble test) and `LC_TBL2`/`LC_TBL1`/`LC_TST` (NEON bitmap) are used by one form, the V span (`window_vform.c`, `vs_nib_b`/`vs_tbl_b`). It tests that a stretch of k positions are ALL members, and Table wfS (`window_span.c`) admits it only at T-vscan (finder row R7w, 24 <= k <= 64) or T-vwin (D-hors, 16 <= k <= 1000). The six patterns' stretches are at most 7 (`\d{8}`: k=7), so wfS picks T-head (scalar).
3. **At target `x86-64` there is no byte table at all.** `LV_X86_W16` needs `sse2` only (`levels.def`), and `pshufb` is SSSE3. The W16 cells of `LC_SHUFFLE` are read only for 16-byte blocks inside the w32 region (`vs_nib_b`'s comment). The V level table has rows for w32 and q16 only. The x86-64 form has to be built from SSE2 compares (§4.2).

**And four of the six do not reach B-walk as written** (traced, `phase=define` END records):

| pattern | with groups (as R-64 writes it) | `--no-captures` |
|---|---|---|
| `\d{8}` | E-find, R7w, B-walk | the same |
| `[A-Za-z0-9]` | E-find, R7w, B-walk | the same |
| `([.!?])\s` | E-stmt, R7w, composer arm `pf_walk` | E-find, B-walk |
| `([[:upper:]]{2})\b` | E-stmt, `pf_walk_bounded` | E-find, B-walk |
| `\b(\d{4})\b` | E-stmt, `pf_walk_bounded` | E-find, B-walk |
| `\b(\w\w)\b` | E-stmt, `pf_walk_bounded` | E-find, **D-hors** (the skip table: no byte loop) |

With groups, pcrec's `cover` row condition C1 (findwhy's R-1) sends the pattern to the DFA route, and its window site is E-stmt, whose WALK is a composer arm, not a `ren_search[]` E-find row. So a row above B-walk reaches 2 of the 6 as written, and 5 of 6 without groups. Q-6 asks whether E-stmt's walks join (a second table: above the size trigger).

## 3. ARCHITECTURE: where the vector call sits (Q-1)

### 3.1 The conflict

B-walk's text is a **piece in the middle of one line**: E-find's whole search is ONE statement expression (`scan_position = ({ ... for (;;) { while (...) C++; if (!(BOUND)) break; ... } ... });`, read in every artifact above). The SIMD contract admits, between the SIMD-off text (OFF) and the SIMD-on text (ON), only **whole bracketed lines plus one replaced `return <fn>__body(..);` line per selector**:
- `docs/spec/limits.md` §8.3¶1 (the lengths decided are the OFF lengths exactly; "an artifact for such a target is its SIMD-off text plus those lines, the one replaced call line per SIMD function aside");
- C18 (c), `tests/memfn/simd_floor_check.py` (the raw diff OFF to ON deletes no line but the stamps and one `return <fn>__body(<args>);` per SIMD FUNC; inserted bytes equal `<P>_SIMD_GUARDED_BYTES`);
- `docs/spec/match_api.md` §6.3.10¶8 (`<P>_SIMD_GUARDED_BYTES`);
- pcrec's StrBuf refuses a bracket opened or closed mid-line (`src/core/sb.c` `pcrec_sb_simd_open`/`_close`: "a bracket opened mid-line").

So no vector find can be placed at this site under today's contract without the OFF text moving. `block_span.md` met the same wall for the V span (its "option A vs option B") and took A, moving OFF bytes, with the owner's "just code organization" (D201 add. 2). D239 as briefed and D210 forbid A here (G3).

### 3.2 The three placements, each worked to the same depth

The site map comes from `r64des_evidence/sitemap.sh WORKTREE` (output `sitemap.txt`: tracked files naming each item, with lane reports, reviews, journals and history excluded). Counts: `replaced call` 6 files, `s8-3-p1`/`§8.3¶1` 4, `s6-3-10-p8` 2, `SIMD_GUARDED_BYTES` 55, `simd_open` 48, `MF_SITE_ABI` 138, `B-walk` 19, `span-vector` 53.

**(A) SIMD-off through a selector (block_span option A).** At every layer B becomes `C = <H>wv<j>(S, N, C + d) - d;`, where `<H>wv<j>` is a file-scope `always_inline` selector whose `__body` is today's walk. ON brackets the level helper and the selector's one call line.
- *Moves:* the default artifact of every E-find WALK site, in bytes (and in machine code on some sets, as `block_span.md` §4 found for `\w`-like sets). Pins: the (B) identity pin, size rungs, `renderer_rows.tsv`, `purity_rows.tsv`, G1 alpha at SIMD-off.
- *Contract:* no change. C18 (c), §8.3¶1 and the sink stand as they are.
- *Owners:* the kit's alone (`window_ren.c`, `window_find.c`, a new level table beside `window_vform.c`, `options.def`).
- *Coverage:* every find, near misses included.
- *Verdict:* **the record, not a candidate.** It breaks G3, and D239/D210 as briefed (rulings R1). Only the owner can lift that.

**(B) One replaced inline expression per site (a third kind of difference). Recommended.** OFF keeps today's text byte for byte. At ON the B piece is replaced in place by the selector's call `C = <H>wv<j>(S, N, C + d) - d;`, and the level helper and selector are bracketed at file scope as today.
- *Moves (contract, D80 hunks in the same change):*
  - `limits.md` §8.3¶1 gains the inline replacement as a third kind, its OFF length the one decided;
  - `match_api.md` §6.3.10¶8 states what `SIMD_GUARDED_BYTES` counts for it;
  - `tuning.md` §2.43¶4 (the same floor);
  - C18 (c) in `simd_floor_check.py` gains the leg "a line differing only in one declared substring, the OFF side the site's B piece, the ON side a call of a selector whose top call names an admitted level";
  - `simd_guarded_check.py` and `target_text.py` gain the new arithmetic;
  - `tests/memfn/d27_region/lib/d27.py` (the §8.3¶1 reader) is a blinded author's file, re-cut, never edited alone.
- *Seam:* the sink gains ONE callback, appended last: `simd_inline(u, level, off, on)` writes `on` and tells pcrec the OFF length. That is an `MF_SITE_ABI` step (31 to the next number at landing). Its readers are the 138 files of `sitemap.txt` (kit `memfn/src` 15, `memfn/include` 2, `memfn/tests` 21, `tests/memfn` 26, `tests/mech` 15, `src/gen` 5, …), found by grep and re-pinned in the same commit.
- *pcrec's side:* `src/core/sb.c` (a counted inline span beside `simd_guarded`), `src/core/compile.c` (every length reader subtracts it as it subtracts the guarded text), `src/gen/memfn_sites.c` (the sink's new member), `src/gen/memfn_stamps.c` (the stamp).
- *The kit's side:* `memfn/include/memfn.h`, `kit.h`, the row and its text.
- *Default artifact:* 0 bytes. *Coverage:* every find, near misses included (§4.4).
- *What changes shape first:* the sink and length accounting (pcrec's unit, main's to build or approve), before any kit row can render.
- *Deleted:* nothing.

**(C) A whole guarded "pre-advance" line ahead of the search statement.** OFF unchanged. ON adds one bracketed line before pcrec's `scan_position = (...)` statement: `scan_position = <H>wv<j>(subject, subject_length, scan_position + d) - d;`. The unchanged scalar expression then starts at the first stop. This is answer-identical, because no candidate lies before the first byte of the stop set at offset d.
- *Moves (contract):*
  - `limits.md` §8.3¶1's list of guarded line kinds gains "a pre-advance statement line";
  - C18 (c) is unchanged (insertion only), but its exclusivity and placement lint must admit a bracketed line inside a function body that is not a selector;
  - `routing_shape.py` (C18 (d)).
- *Seam:* the use reply gains a "pre-statement" piece that pcrec places at line start. That is an `MF_SITE_ABI` step, with the same 138 readers. pcrec's emitter places it (`src/gen/emit_dfa.c`'s cover window, `src/gen/memfn_sites.c`'s use writer).
- *Default artifact:* 0 bytes. *Deleted:* nothing.
- *Coverage:* **the first find of each call only.** Every later find (after a near miss) is the scalar walk.

### 3.3 What separates (B) and (C): finds per call, counted

`r64des_evidence/finds_per_call.py` (a count, no timing). The 143 byte-loop patterns of findwhy each get ONE counter at the head of E-find's `for (;;)` (the only edit to the emitted C). Each is called as an iterator over five 64 KiB texts.

| text | calls | finds | finds after the first of their call (what (C) leaves scalar) | patterns with any | patterns where it is 50 % or more |
|---|---|---|---|---|---|
| prose | 2,334,591 | 2,732,308 | 14.6 % | 45 | 40 |
| C source | 2,246,543 | 2,601,275 | 13.6 % | 46 | 41 |
| CSV | 2,425,067 | 3,130,207 | 22.5 % | 41 | 36 |
| no stop | 143 | 143 | 0 % | 0 | 0 |
| dense | 3,246,631 | 4,424,320 | 26.6 % | 41 | 36 |

The pooled share hides the split. For 94 of the 143 patterns no call makes a second find on any of the five texts (their window is one position, so every find is a match): finds = calls, and (C) covers them all. For the other 49, nearly every find is a near miss: `\d{8}` on prose makes 2 calls and 2,484 finds (99.9 % after the first), and `([.!?])\s` makes 459 calls and 888 finds (48 %). Those patterns are the R-64 kind. **So (B) is recommended.** (C) is the better choice only if the row is limited to one-position windows, where it covers the same finds with a smaller seam. The measured condition is finds per call at most about 1.05 for the patterns the row serves. Q-1 offers that as a first step (C1) with (B) after it.

### 3.4 Seams and units

The kit owns the row, the level table, the helper text and the deny. pcrec (main) owns the length accounting, the sink callback's host side and the placement. The spec hunks are shared, each landing with its reader. Under (B) or (C) the build has two owners, so main reviews the seam unit before the kit row lands (§9's unit order).

## 4. The design (the same under (A), (B) and (C))

### 4.1 The helper

One per site, at file scope, the selector shape the kit already writes (`kit_selector`, D155):

    static inline __attribute__((always_inline)) size_t <H>wv<j>(const unsigned char *S, size_t N, size_t Q)

It **returns the least q' >= Q with q' < N and S[q'] in the stop set, else max(Q, N), and reads only [Q, N)**. Then `C = <H>wv<j>(S, N, C + d) - d` equals B-walk's `while (C + d < N && !(TEST)) C++;` in every case, `C + d >= N` on entry included (the helper returns Q, so C is unchanged and BOUND breaks). `__body` is the scalar walk over Q (B-walk's TEST, or R-62's table when that row is below). `__<stamp>` is the level helper (§4.3). Under (A), `__body` is what OFF calls. Under (B) and (C), OFF never calls the selector, so `__body` exists at ON only, as the fall-through of a level that cannot take the site (§4.2).

### 4.2 The stop-set classification (which test covers which set exactly)

A census over the 143 byte-loop patterns (`r64des_evidence/stopsets.py PCREC POP OUTDIR`, output `stopsets.tsv`) reads each stop set back FROM THE EMITTED B-walk line by evaluating its TEST for all 256 bytes, never from the kit's tables. It then simulates each block test lane by lane, with `pshufb`/`tbl` zeroing emulated. Its written-compare count equals findwhy's on 143 of 143 (an independent agreement).

| test | ops a 16-byte block (prototype asm) | exact for | the 143 sets | level |
|---|---|---|---|---|
| **bitmap** (`vs_tbl_b`'s lookup: `tbl` of a 32-byte bitmap by x>>3, bit 1<<(x&7)) | `ldr, ushr, and, tbl(2), tbl(1), cmtst, shrn, umov, cbnz`: 14 instructions a block in the gcc-16 loop, about 0.9 a byte | every set (x>>3 is 0..31, so the zeroing never fires) | 143 | q16 (armv8-a) |
| **truffle** (`vs_nib_b`'s nibble test: `pshufb` of low nibble for x < 128 and for x ^ 0x80, high-nibble bit) | 17 instructions at SSSE3 (clang, no VEX), fewer with VEX | every set | 143 | w32 (x86-64-v3; 32 lanes, or 16 inside the region) |
| **shufti8** (two nibble tables, 8 buckets, AND) | about 8 | sets with at most 8 distinct high-nibble rows (checked, not assumed) | 143 (bucket counts 1:45, 2:47, 3:15, 4:16, 5:7, 6:4, 7:6, 8:3) | a w32 variant, not rev 0 (§8, Q-4) |
| **ranges** (`x - a <= b - a` unsigned, by `min_epu8`+`cmpeq`, ORed) | 4 per range + `movemask` | every union of R ranges | 119 at R <= 4 (range counts 1:52, 2:23, 3:25, 4:19, 5+:24) | **w16 (x86-64, SSE2 only)** |

The exactness checks fail when they should. `exact_selftest.py` runs 22,312 sets (every single byte, ranges, 20,000 random of every density): bitmap 0 failures, truffle 0, shufti8 0 wrong where it admits, and 18,005 refused for more than 8 buckets. Its sabotage, truffle without the 0x80 flip, is caught on 1,324 of 2,000. `sse2_ranges.c` (Rosetta, x86-64): 232,896 unions of 1-4 ranges, 0 lane mismatches.

**The walk-vector level table** follows the V level table's shape, first match over the art's admitted levels, widest first. Each row has a level, a block writer and a *covers(set)* predicate:

| row | level | writer | covers | deny |
|---|---|---|---|---|
| WV-w32 | `LV_X86_W32` | truffle (`vs_nib_b`'s tables, a first-lane reply) | always | `walk-vector` |
| WV-q16 | `LV_A64_Q16` | bitmap (`vs_tbl_b`'s tables, a first-lane reply) | always | `walk-vector`, `walk-vector-q16` |
| WV-w16 | `LV_X86_W16` | ranges | at most `WV_W16_RANGES` ranges (4, UNMEASURED, labelled; Q-3) | `walk-vector` |

No row covers the set: the row's predicate fails, and B-walk (or R-62's row) renders. The block writers do not repeat the V form's tables: the set-to-table step (`vs_nib_b`'s `lo_t`/`hi_t`, `vs_tbl_b`'s bitmap) moves out of the two V writers into one shared function per algorithm. Both forms then call it (no second copy; a unit-1 refactor, byte-identical for the V form).

### 4.3 The loop's shape: stride, tail, over-read

    lead-in: L scalar tests at Q (L in {0, 1}: an arm of the rule, §7)
    q0 = Q
    while (q + VW <= N)  { m = block(S + q); if (m) return q + first(m); q += VW; }
    if (q < N && N >= VW && N - VW >= q0) { f = N - VW; m = block(S + f) >> (q - f); return m ? q + first(m) : N; }
    return __body(S, N, q)     /* the scalar tail */

- **Stride:** the level's width (16 at q16 and w16, 32 at w32 with a 16-lane block for the tail half when N - q < 32, `vs_nib_b`'s B = 16 inside the region).
- **First lane:** NEON `shrn` of the 0xFF lanes by 4 gives a 64-bit mask, then `ctz >> 2`. x86 `movemask` (complemented for truffle's zero test), then `ctz`. New `levels_c.def` ops: `LC_SHRN4`, `LC_GET64` (q16); `LC_SUB`, `LC_MINU`, `LC_SET1` (exists) (w16). Adding an op touches that file alone.
- **Over-read rule (integration.md §17's guards; no read past the caller's bound):** every block reads [q, q + VW) with q + VW <= N, or the final [N - VW, N) with N - VW >= q0, so nothing is read below the call's entry or at or past N. Lanes below the next untested byte are shifted off (q - f is 1..VW - 1, never the register width). Calls shorter than one block (N - q0 < VW) run `__body` entirely: **the short-call regime costs one compare plus the scalar walk**, which is R-64's first named risk (§7 times it).
- **Checked:** `vfind_proto.c` runs the exact loop above against the scalar loop over 6 named and 200 random sets, 20 texts each, every n 0..80 with the subject at the END of a heap block, every q, and L in {0, 1}: **28,032,480 cells, 0 mismatches** with NEON native (gcc-16), the same under AddressSanitizer (clang), and **0** for x86 truffle under Rosetta. Its two plants are caught: lanes left unmasked in the final block give wrong answers, and the block bound `<= N + 1` gives an ASan heap-buffer-overflow.

### 4.4 The hand-off after a near miss

A stop that fails the window's TEST resumes by today's stream row (S-restart, `C + 1`), and the loop head calls the helper again at `C + 1 + d`. Nothing is carried between calls, so there is no mask state and no stale positions. That is the record's lesson (`walk_vs_v1_record.md` §6, flattening and carried modes cost more). Each call reloads its first block from the new position, so on dense stops the cost is one block per stop. That is R-64's "stops close together", and the reason for the lead-in arm L = 1, which returns at once on a stop that is the very next byte. The table loads must hoist out of E-find's loop: the helper is `always_inline` and its tables are `static const`. The prototype shows that this is NOT automatic. gcc-16 kept one `ldr` (the bit table) inside the block loop. So the q16 writer spells the bit as `vshlq_u8(vdupq_n_u8(1), x & 7)` (one op, no table, equal by definition to `1 << (x & 7)`), and the build reads the emitted assembly of the six patterns for a table load inside the loop (a verification item, §6). The own cursor that R-62 adds to keep gcc from joining the two steps comes for free here, because the helper's return value is a new cursor.

### 4.5 The row

In `ren_search[]` (`memfn/src/window_ren.c`): `RB_WALK_VECTOR`, id `B-walk-vector`, key (E-find, `REN_PICK(FF_WALK)`), **first among the WALK rows**:

| column | value |
|---|---|
| predicate | `walk_vector_holds(x)`: `x->b` non-NULL (a plan exists); a row of the walk-vector level table holds for the art's levels, the opts and the stop's set; the sink offers the brackets (and, under (B), `simd_inline`); `walk-vector` not denied |
| find | `wf_b_walk_vector`: the call of §3.2's placement |
| define | the helper, `__body`, the bracketed level block and the selector (the search rows' `define` column) |
| libc | 0; head, skip as B-walk's |
| basis | "R-64 (D239): opt-in vector find; landing rule `r64_rule.md` (frozen before its timing)" |

**The predicate opening is R-62's, reused, not rebuilt** (`walk_table.md`, "How the frame's rows come to take a predicate"):
- one context `ren_x { const mf_site *s; const wf_bx *b; }`;
- a plan predicate answers 0 when `b` is NULL, so `wf_renders` (asked over the site, before a plan) still sees WALK renderable through the unpredicated B-walk below;
- `wf_ren_check`'s refusal ("an E-find search renderer row takes a predicate") becomes the rule "a predicated E-find row has below it a row with the same keys and no predicate".

The vector row has B-walk (and B-walk-table where R-62 lands) below it, so it satisfies the rule.

**Either way with R-62:**
- *R-62 lands first* (its own branch; this build is cut over it): the order is B-walk-vector, B-walk-table, B-walk. The opening exists, and this build adds only its row. `__body` is the scalar text the row below would render for that site: B-walk-table's table walk where that row holds, else B-walk's chain. One function renders it, the row below's own `find`, called with the helper's names, so the body cannot drift from the scalar row.
- *R-62 does not land:* the order is B-walk-vector, B-walk. Unit 1 of this build is R-62's opening, exactly as `walk_table.md` designs it (its text and its checks), with no table row. `__body` is B-walk's chain.

In both cases OFF is untouched: at `-fno-memfn-simd` no level is admitted, so the predicate fails and the row below renders the same bytes.

### 4.6 Deny rows, trace and stamps

- `memfn/src/options.def`: `MF_OPT("walk-vector", MF_OPT_DENY, ..., MF_L_SIMD, ...)`, inert at `-fno-memfn-simd`. Denied, the SIMD-on artifact renders the row below, byte for byte as today's SIMD-on artifact. `walk-vector-q16` is the aarch64 deny, kept apart because aarch64 cells have their own verdict rule (D147 add. 8, Q-2), as `span-vector-q16` is.
- Stamp: `<P>_MEMFN_FORMS` gains `walk-vector@<stamp>` (q16, w16, w32), written as `wf_span_v_define` writes `span-vector@<stamp>`. `<P>_SIMD_GUARDED_BYTES` counts the new bytes. `MEMFN_LIBC` does not move. `tests/memfn/simd_bounds.tsv` gains the form's byte bound (limits.md §8.3¶2: each form bounds its own bytes), set by the build's measured worst plus its stated margin.
- Trace: `FDROUTE ... row=R7w ren=B-walk-vector`. `tests/memfn/renderer_rows.tsv` gains (R7w, B-walk-vector, E-find, witness `[A-Za-z0-9]`), and its D1w row likewise (Q-5).

## 5. The standing questions

1. **Measurement regime: relevant.** Every number in this note is a count, a simulation or emitted-assembly reading (no timing, by brief). The rule's regimes are §7. Two regime facts could flip the choice: the short-call band (below one block, the vector adds a compare and saves nothing), and dense predictable stops, where the record (`walk_vs_v1_record.md` §3) saw a wide form lose. Box and compiler: Zen 4 gcc 15.2 for x86 (verdict), the Mac M1 Max gcc-16 for q16 (verdict grade only by Q-2's ruling).
2. **Independent control: relevant.**
   - *Answers:* G2 compares the row's text against the scalar byte loop's semantics, written in the reference (`memfn/tests/g2/` `g2_win_run.c`'s own decision, never another kit output), over a GENERATED predicate space: stop sets drawn by density, range count, bucket count (over 8 included, where w32 must still be exact and shufti would refuse), offsets d below, at and above 0, subjects of 0..3·VW+1 bytes ending at a guarded page, entry positions at every lane. The census sets of §4.2 are read from the emitted C, not from the kit.
   - *Population:* the movers manifest comes from pcrec's compile, OFF against ON and default against `no-walk-vector`, counted with a K35 floor.
   - *Reach:* each sabotage plant's witness is a named pattern whose ON artifact stamps `walk-vector@<stamp>`, checked by `REACH_ONLY=1`.
3. **What moves when data is regenerated: relevant, small.** No measured table or calibration feeds the row at rev 0. `WV_W16_RANGES` is a labelled constant, and a re-measure that moves it moves the SIMD-on (x86-64) text of the sets at the edge. It is not an abi event (D207: program bytes only, under (B) or (C) the seam unit carries the one `MF_SITE_ABI` step). The rule's verdict may delete a level row (a SIMD-on byte move, no spec change beyond the form list).

## 6. Checks and sabotage

- **Identity at OFF (G3), the build's control:** `emit_sweep` OFF against the parent, 0 movers over the corpus and bench, every axis arm of §17.1 included. One mover is a red build.
- **ON:** G1 alpha at both layers (D147), C18 (amended per Q-1), C9 cross-target syntax, `simd_guarded_check.py`, UBSan/ASan over the ON artifacts of the corpus (`make ubsan`/`asan`), the shown corpus run with and without `walk-vector` (`make test-axes`'s memfn arm), and the six patterns' assembly read for a table load inside the loop.
- **Sabotage plants (ids S5650-S5689; named here, added at the build, one cloud `mechrows` run):**

| id | plant | expected |
|---|---|---|
| S5650 | final block not masked below q (`>> 0`) | G2 wrong answer |
| S5651 | block bound `q + VW <= N + 1` | ASan / G2 guarded-page fault |
| S5652 | final-block condition `N - VW >= q0` dropped | G2 wrong answer (a stop before the entry) |
| S5653 | truffle without the 0x80 flip | G2 wrong answer on a set with members of 128..255 |
| S5654 | q16 bit `1 << (x & 7)` replaced by `1 << (x >> 5)` | G2 wrong answer |
| S5655 | first lane by `clz` in place of `ctz` | G2 wrong answer (not the least) |
| S5656 | w16 covers() admits R_MAX + 1 ranges, writer writes R_MAX | G2 wrong answer at R_MAX + 1 |
| S5657 | `walk-vector` deny unread | the deny's identity check (ON default = ON denied) red |
| S5658 | the row's predicate ignores the art's levels (fires at OFF) | the OFF identity sweep red |
| S5659 | `- d` dropped from the call (stop offset ignored) | G2 wrong answer at d > 0 |
| S5660 | the unpredicated-row-below check deleted | `wf_ren_check` self-check plant red |
| S5661 | `MEMFN_FORMS` token not written | the stamp census red |

## 7. The timing rule's SHAPE (the rule itself is frozen in a later step)

- **Yardstick:** R-62's scalar row where it landed, else today's B-walk, as the OFF artifact. Both layers are reported (D147): OFF (equal bytes to the yardstick, so its cells are the null) and ON.
- **Arms:** at each admitted level, V-L0 and V-L1 (the lead-in). The rule picks one before the run by its stated criterion, never after.
- **Patterns:** new ones, not used by the findwhy or loopmend nights, halved by hash (a choosing half and a judged half), in every written-compare band (1, 2, 3, 4, 5-8, 9+: the row has no compare floor at rev 0, Q-4) and both window kinds (one position; several positions with near misses), plus R-64's six (with `--no-captures` where they do not reach B-walk as written).
- **Texts:** no match; natural (prose, C source, CSV, a web log); packed matches; **packed near misses and alternating stops (stops close together)**; **short calls: subject lengths 0-15, 16-63, 64-255 bytes**, each cell a fresh call (the cold-start and short-text regime R-64 names).
- **Judged:** pooled ratios by text kind (G1), worst cell caps and the short-call band (G2), per level and box (x86 verdicts on Zen 4; q16 per Q-2). Any losing cell carries its cause read from the emitted C, checked by one change (D233), and whether the same loss exists on another route today.

## 8. What is not in rev 0, with triggers (D77)

- shufti8 at w32 (about 8 ops against truffle's 11-17). Trigger: the rule shows w32 short of G1 on the census sets, all 143 of which shufti covers.
- a range form at q16 for one range (2 ops). Trigger: a q16 cell short of G1 where the set is one range.
- E-stmt's walks (Q-6). Trigger: the owner's yes to a second table, or pcrec dropping cover's C1.
- the writer's other callers (`generic.c`'s loops, `ofsskip.c`'s `set_at`), which are R-62's "out" list. Trigger: a loss traced to one of them.

## 9. Build units, in order, and the files each touches (from `sitemap.txt` and the greps named)

| unit | what | files (grep that found them) |
|---|---|---|
| U0 (main; only under (B) or (C)) | the seam: sink `simd_inline` (B) or the use's pre-statement (C); length accounting; spec | `memfn/include/memfn.h`, `src/core/sb.c`, `src/core/compile.c`, `src/gen/memfn_sites.c`, `src/gen/memfn_sites.h`, `src/gen/memfn_stamps.c`, (C) `src/gen/emit_dfa.c`; `docs/spec/limits.md` §8.3¶1, `match_api.md` §6.3.10¶8, `tuning.md` §2.43¶4; `tests/memfn/simd_floor_check.py`, `simd_guarded_check.py`, `target_text.py`, `routing_shape.py`; every `MF_SITE_ABI` reader (`git grep -l MF_SITE_ABI`, 138) |
| U1 | the predicate opening (R-62's, if it did not land), and the shared set-to-table functions out of `vs_nib_b`/`vs_tbl_b` (V form byte-identical) | `memfn/src/window_ren.c`, `window.h`, `window_frame.c`, `window_vform.c`, `kit.h`; `tests/memfn/decider_census.py`, `decider_census.tsv` (`git grep -l wf_ren_check`) |
| U2 | the level table, the block writers' first-lane reply, the new `levels_c.def` ops | `memfn/src/levels_c.def`, `levels.c`, a new `memfn/src/window_wvec.c` (with its `PROVENANCE.md` row and `memfn/src/CLAUDE.md` line), `Makefile` (`KITSRCS`) |
| U3 | the row, its text and define, deny, stamp, trace, with every pin in the same commit (Q36) | `memfn/src/window_ren.c`, `window_find.c`, `options.def`, `formhash.c` (the form's hash entry); `tests/memfn/renderer_rows.tsv`, `purity_rows.tsv`, `simd_bounds.tsv`, `simd_accept.tsv`, `stamp_mover_census.py`, `rows_check.py`; `tests/axes/memfn_arm.py`, `tests/ci/cloud_axes_shards.tsv` (one more deny); `docs/spec/registry.md`, `tuning.md` (the option), `match_api.md` (the form token) (`git grep -l span-vector`, 53, read for each analogue) |
| U4 | G2: the generated predicate space at each level, the guarded-page subjects | `memfn/tests/g2/g2_win_gen.c`, `g2_win_run.c`, `memfn/tests/run_g2_win.sh` (`git grep -l B-walk`) |
| U5 | the sabotage rows S5650-S5661 and their reach | `tests/mech/sabotages/`, `tests/ci/cloud_population.sh` (BOILERPLATE's row rules) |
| U6 | the rule, frozen; then the timing | `docs/dev/lanes/<lane>_rule.md` |

## 10. Open questions

- **Q-1 (the owner; the kit manager asks it in parallel): where the vector call sits.** (A) SIMD-off through a selector: the default moves, so it is the record and not a candidate. (B) One replaced inline expression per site: a seam and contract change, 0 default bytes, every find vectorized. (C) A pre-advance line: a smaller seam, the first find per call only. **Recommendation: (B).** §3.3 counted that the near-miss patterns, the R-64 kind, leave 48 % to 99.9 % of their finds after the first. (C) is the better choice only for a row limited to one-position windows, and could come first as a smaller step.
- **Q-2 (the owner): verdict grade of the q16 cells.** D147 add. 8 refuses aarch64 SIMD-on forms without Mac readings admitted as verdict-grade. Addendum 8.1 admitted them for NEON V's own cells only. **Recommendation:** ask for an 8.2 on 8.1's terms (core-class record, efficiency cores refused, the official verdict a pcrec-bench run on the Mac) for walk-vector-q16's cells. Without it, q16 is built and guarded by G2 but not selected, as K-4 says.
- **Q-3 (kit): the w16 (SSE2) row.** R-64 names `-fmemfn-simd=x86-64`, where no byte table exists. **Recommendation:** build WV-w16 with ranges at most 4 (119 of 143 census sets), the 4 labelled UNMEASURED, and let the rule keep or delete the row.
- **Q-4 (kit): a compare floor.** R-62 fires at 4 written compares or more. **Recommendation:** no floor at rev 0. Every set is exact, and the rule reads every band and may add one with its measured basis.
- **Q-5 (kit): one-member WALK sites (D1w on E-find).** The row would take them, since WALK is its key. **Recommendation:** no special case. The population count at U3 names how many there are, and the rule reads them.
- **Q-6 (main): E-stmt's walk arms** (`pf_walk`, `pf_walk_bounded`, composer arms in `compose.c`). They are where four of R-64's six patterns land with groups. Their walk is a whole line inside pcrec's restart loop, so a (C)-style pre-advance line there would vectorize every find. **Recommendation:** not in this build (a second table: above the size trigger). Trigger: the owner's yes, or pcrec dropping cover's C1 (findwhy's R-1), which would bring those patterns to E-find.

## 11. Evidence (`docs/dev/lanes/r64des_evidence/`)

`premise.sh` (48 artifacts); `stopsets.py`, `stopsets.tsv` (143 sets); `exact_selftest.py`; `vfind_proto.c` (NEON and x86 loop, 28,032,480 cells each); `sse2_ranges.c`; `finds_per_call.py`, `finds_per_call.tsv` (715 cells); `sitemap.sh`, `sitemap.txt`.
