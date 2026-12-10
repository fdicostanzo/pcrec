# NEON V: the vector span on arm64 (R-48), design note

STATUS: PROPOSED, rev 1 (lane neonvd, 2026-12-10, base 363235e87 on lane/memfn-winsplit, the window split
BUILT). Design only: no build go is asked or implied. Next: a critic round (design mode), then a build go via
main (R-48's ASK). Read first: §0 (goals), §3 (the form), §4 (where it lives), §12 (open questions).

Inputs: R-48 (memfn/docs/requests.md); `block_span.md` (the x86 V form, rev 4.2: §3-§5, §8, §12-§14);
`window_split.md` §9 (NEON V's places) and §4.4 (the owner's rule, table by table); the kit's accepted
architecture note `memfn/docs/arch_review_2026-11.md` rev 4 (B-s2: ARV-6 + ARV-11, H4); review r206 IFACE-4;
D144 (add. 1, 4), D147, D149, D155, D204, D207. The x86 V numbers (job 710, C6 job 760) say nothing about
ARM (R-48: "I view those two architectures as independent from a simd perspective").

Every "today" number in this note carries its command (§13). `$W` is the worktree root, `$S` the lane scratch
`/var/tmp/pcrec-claude/scratch/neonvd`, `$P` = `$S/probe`.

## 0. Goals (ranked; a conflict goes to the higher one)

| # | goal | who benefits | checkable form |
|---|---|---|---|
| G-1 | **Answer identity.** Every artifact answers exactly as today, at every layer and target; at `armv8-a` the NEON block returns 1 iff every byte of [p, p+K) is in the stretch's set. | every caller | G2-V run at the arm64 target (§8.1) AND the D27 blinded G2-N (§8.2): 0 differences against python `re` on guard-page subjects; the probe's exhaustive lane check (§13 item 4) is the design-time witness |
| G-2 | **Nothing else moves.** x86 artifacts (both layers, every x86 target), the portable target, and every `-fno-memfn-simd` artifact are byte-identical to the merge base; at `armv8-a` the NEON deny restores the base's bytes exactly. | default-build users, x86 users, pcrec-bench's per-program hashes | the identity gate (`span_vector_identity.py` shape) over the corpus + SPAN-SEED at widths 32 and 4095: 0 movers at x86-64, x86-64-v3, generic and SIMD-off; at armv8-a 0 movers under the deny, movers only at V sites without it |
| G-3 | **No repeated LOSS on the Mac where it ships, and a WIN somewhere.** NEON V beats the CURRENT best scalar layer on the target hardware. | `-fmemfn-simd` users on arm64 | card C6-N (§6, kit, unofficial) then the pcrec-bench verdict on the Mac via main (official, D144 add. 4): 0 repeated LOSS against BOTH controls (§6.2), >= 1 WIN (D155 item 2); until then CANDIDATE behind the OFF switch |
| G-4 | **One mechanism per question.** Which level a V stretch renders at is ONE declared table (§4.2) in window_vform.c with its searcher; a level's C spellings come from ARV-11's one table; one selector writer. | maintainers (D204, Frank's table rule) | `grep -n 'LV_' memfn/src/window_vform.c` finds level names ONLY in the V level table's rows; `grep -c kit_selector memfn/src/vany.c` >= 1 (ARV-6); no `_mm`/`v[a-z]*q_u8` spelling in window_vform.c outside its algorithm writers (§4.3) |
| G-5 | **The floor rule stays exact at arm64.** SIMD-on at `armv8-a` = SIMD-off plus guarded blocks only (D155 item 6). | the C18 contract | `make test-memfn-simdfloor` with an `armv8-a` NAMED witness, green on the Mac |

Non-goals: SVE/SVE2 (no Apple core has SVE, isa_evaluation.md; no arm64 bench box has it); run-time dispatch
([MEMFN-RTDISPATCH]); 32- and 64-byte unrolled blocks (measured directionally in §13, filed with a trigger, §3.4);
widening V's k bounds (§4.4: a wfS change at every target, its own event); x86 V development (the dev box's
item); flipping `-fmemfn-simd` on by default (its own ruled event); NEON forms of vrun, mfind, vany or fn-pair;
big-endian aarch64 as a TESTED target (the text is endian-safe by construction, §3.6, but nothing runs it).

## 1. Premise and today

| fact | command | seen |
|---|---|---|
| base | `git -C $W rev-parse HEAD` | `363235e87dd3fb6d831d3921b7998204470d5fb8` |
| V's level is hard-coded | `grep -n LV_X86_W32 $W/memfn/src/window_vform.c` | 6 lines: 117, 118, 164, 165, 170, 173 |
| arm64 target exists, no level | `grep -n neon $W/memfn/src/targets.def` | :51 (comment), :94 `MF_TARGET(MF_TGT_ARMV8_A, "armv8-a", ..., MF_NO_NEEDS, "neon", ...)` |
| NEON compiles | `gcc-16 -O2 -march=armv8-a -S` of a `vceqq_u8`+`vmaxvq_u8` function | `cmeq` + `umaxv` emitted |
| levels named outside levels.* | `grep -n "LV_X86" $W/memfn/src/*.c \| grep -v levels \| wc -l` | 21 (vany 2, vrun 13, window_vform 6) |
| V at arm64 TODAY | `$W/build/pcrec -p rx -fmemfn-simd=armv8-a -o $S/hex_fon.c --pattern '[0-9a-f]{32}'` (build: `make -j8 CC=gcc-16 build/pcrec` in `$W`) | the wrapper `rx_mf1_vs0` calls `rx_mf1_vs0__body` (the H64 text, 31 inline range tests); `RX_MEMFN_FORMS "none"`; `RX_TARGETS "arm64:armv8-a"`; the family guard `#if !(defined(__aarch64__))` |

So today an arm64 SIMD-on artifact already carries V's WRAPPER (option A, block_span.md §5: the wrapper is at
every layer and target) and no level block, because `wf_span_v_define` admits only `LV_X86_W32`
(window_vform.c:164). NEON V adds exactly one thing an artifact can see: the level block and the selector's
replaced call, at targets admitting the new level.

## 2. Site map (found by grep at the base)

| site | what NEON V does there | unit |
|---|---|---|
| `memfn/src/levels.def` (2 rows) | +1 row, the arm64 level: family `arm64`, needs `neon`, its include bit, vw 16 (DERIVED: the register), test_march `armv8-a`, forbid 0, stamp `<stamp>` | N2 |
| `memfn/src/fields.def` (`NO_<level>` classes, POSITIONAL after SIZE) | the row brings its class `NO_<token>`; appended last among the levels, it renumbers every class defined after the NO_ block (gate.c's `_Static_assert` holds the order) | N2 |
| `memfn/include/memfn.h` `MF_INC_LEVEL_*` (bits 1, 2) | +1 bit `MF_INC_LEVEL_<STAMP>` (1u << 3) | N2 |
| `memfn/src/includes_c.def` | +1 row: `"#include <arm_neon.h>\n"` | N2 |
| ARV-11's spelling table (does not exist; window_split.md §9: a `.def` beside targets_c.def compiled into levels.c) | created by N1 with the x86 rows; N2 adds the arm64 row | N1, N2 |
| `memfn/src/window_vform.c` `vs_w32_block`, `wf_span_v_define` | the V LEVEL TABLE (§4.2) replaces the hard-coded `LV_X86_W32`; the x86 writer reads ARV-11; the NEON writer is added | N1 (table, x86 row), N2 (NEON row) |
| `memfn/src/window.h` `WF_VBLK_MIN/MAX`, `WF_VWIN_*`, `WF_VSCAN_*` | NO line added (§3.4: B derives from the level's vw; §4.4: bounds stay layer-invariant) | none |
| `memfn/src/window_span.c` Table wfS (`s_vwin_holds`, `s_vscan_holds`) | untouched (§4.4) | none |
| `memfn/src/options.def` | +1 deny row `<deny>` (§5) | N2 |
| `memfn/tests/check_targets.sh` | RED on the Mac today (§13 item 6); the arm64 vocabulary and the "enable a need" spelling per family | N0 |
| `memfn/tests/g2_vspan.py`, `g2/g2_vspan_drv.c`, `g2/g2_vwhole_drv.c` | TARGET is the literal `x86-64-v3`; the drivers test `__builtin_cpu_supports("ssse3")`, which does not compile on aarch64 | N3 |
| `memfn/tests/span_forms/cards.py` | `SIMD = "-fmemfn-simd=x86-64-v3"`, `taskset`, `/proc/stat`: Linux-only; C6-N needs a Darwin box path | N4 |
| `tests/memfn/simd_bounds.tsv`, `simd_guarded_check.py` NAMED, `simd_floor_check.py` | +1 bound row, +1 NAMED witness at armv8-a | N2, N3 |

## 3. The NEON form

### 3.1 The block test: a 256-bit bitmap through a 32-entry table lookup

x86's block test is the NIBBLE test because `pshufb` indexes 16 entries per lane: two 16-entry tables
(high nibbles 0-7 and 8-15, the second reached through `xor 0x80`) and a third lookup for the bit
(block_span.md §4.1, §4.3). NEON's `tbl` with two registers (`vqtbl2q_u8`) indexes 32 entries, which is the
whole 256-bit membership bitmap addressed by `x >> 3`. So the NEON form is a different, shorter algorithm, not
x86's ops re-spelled:

```
x  = load 16 bytes at p                      vld1q_u8(p)                       ldr q
by = bitmap[x >> 3]   (32-entry lookup)      vqtbl2q_u8(T, vshrq_n_u8(x, 3))   ushr + tbl (2 regs)
bt = 1 << (x & 7)     (16-entry lookup)      vqtbl1q_u8(B, vandq_u8(x, 7))     and + tbl (1 reg)
ok = (by & bt) != 0, per lane                vtstq_u8(by, bt)                  cmtst
all lanes ok?                                vminvq_u8(ok) == 255              uminv + umov/fmov + cmp
```

`T` is the stretch's set as 32 bytes (bit `x & 7` of byte `x >> 3`), computed by the kit from `w->set[st->i]`
exactly as the x86 writer computes its nibble tables (window_vform.c:103-108); `B` is the constant
`{1,2,4,...,128,1,2,...,128}`. Correct for every set, the empty and the 255-member ones included: `x >> 3` is
always in 0..31, so `tbl`'s out-of-range zeroing never fires (contrast `pshufb`, whose zeroing the x86 form
relies on). The probe holds it exhaustively (§13 item 4: 1,064,960 (set, byte, lane) cells, 0 mismatches).

Measured against the alternative (§13 item 2): the nibble test ported to NEON (one 32-entry lookup of
`(x & 15) | ((x >> 3) & 16)` plus the bit lookup) is 14-20 % slower than the bitmap at every K in the pass
regime (K 31: 2.16 vs 1.81 ns; K 256: 17.8 vs 15.6 ns). The bitmap is the form (D155 item 4: fastest wins).

### 3.2 The reduction (the movemask substitute)

V needs only "are all lanes true", never a lane index, so NEON needs no movemask emulation: one across-lanes
minimum `vminvq_u8` (`uminv`). The `shrn`-narrowing substitute (`vshrn_n_u16(.., 4)` to a 64-bit word, compared
with all-ones) measured the same within noise (§13 item 2: K 31 pass 1.80 vs 1.81 ns; K 1000 61.6 vs 61.6).
CHOSEN: `vminvq_u8`, one ACLE intrinsic; labelled MEASURED-EQUAL on M1 Max (D149), re-opened by a box where
they differ.

### 3.3 The emitted text, per V stretch, inside the arm64 bracket

Names follow block_span.md §4.1's rule; `<s>` is the level's stamp (§12 Q-2). B = 16 always (§3.4).

```c
static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>_b(const unsigned char *p)
{
    static const unsigned char m[32] = { <the set's bitmap, index order> };
    static const unsigned char b[16] = { 1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128 };
    const uint8x16_t x = vld1q_u8(p);
    const uint8x16x2_t t = { { vld1q_u8(m), vld1q_u8(m + 16) } };
    const uint8x16_t y = vqtbl2q_u8(t, vshrq_n_u8(x, 3));
    const uint8x16_t z = vqtbl1q_u8(vld1q_u8(b), vandq_u8(x, vdupq_n_u8(7)));
    return vminvq_u8(vtstq_u8(y, z)) == 255;
}
static inline __attribute__((always_inline)) int rx_mf1_vs0__<s>(const unsigned char *rx_mf1_s, size_t rx_mf1_c)
{
    const unsigned char *p = rx_mf1_s + rx_mf1_c + LO;
    size_t i = 0;
    for (; i + 16 < K; i += 16) if (!rx_mf1_vs0__<s>_b(p + i)) return 0;
    return rx_mf1_vs0__<s>_b(p + (K - 16));
}
```

then the selector's one line `return rx_mf1_vs0__<s>(rx_mf1_s, rx_mf1_c);` by `kit_selector`, `__body`
unchanged (its `unused` attribute already covers the uncalled body, block_span.md §5), the include bit on the
ART (`art->includes |= kit_level(lv)->includes`, `<arm_neon.h>` written by pcrec at file scope ahead of the
region), and the MEMFN_FORMS token `span-vector@<s>`. The function `__<s>`'s body is x86's `__w32` with B = 16:
the same loop shape, the same flush-last block.

- **No `#if`, no `#include` in kit text** (D155, review r5 X-1): the family guard and the (empty) armv8-a
  region come from pcrec's target text; the header is an `mf_includes` fact. The armv8-a target has
  `MF_NO_NEEDS`, so its region pair is empty (targets.c's `MF_NO_NEEDS "", ""`): NEON is the baseline.
- **Fidelity probe** (§13 item 5): this exact text, compiled `gcc-16 -O2 -march=armv8-a`, gives the probe
  kernel's instruction stream for K 31 up to two register moves (32 instructions); it also compiles warning-free
  under Apple clang 21 (`-O2 -Wall -Wextra`) and gcc-16 `-O0`.
- **Tables as function-local `static const` arrays loaded by `vld1q_u8`**, never vector literals: see §3.6.

### 3.4 Block width B (D149)

| constant | value | label |
|---|---|---|
| vw (the level's register width) | 16 | DERIVED: the AArch64 Q register |
| B | 16 at every K | DERIVED: B = vw, the largest block one register holds; the same rule as x86's (B = the level's vw where K >= vw, else 16), so the x86 row keeps B in {32, 16} with no byte moved |
| K >= 16 | safety floor | DERIVED (block_span.md §4.2): below 16 no block fits; the renderer keeps its `kit_fail` |
| the loop (not unrolled) | 1 block per trip | MEASURED as a form on M1 Max (§13 item 2), CANDIDATE until C6-N |

The 2- and 4-register blocks (AND of the lane masks, one reduction per 32 or 64 bytes) were measured as
alternatives (§13 item 2): they win in the pass regime at K >= 32 (K 256: 13.3 / 11.5 ns vs 15.6 for B = 16;
K 1000: 52.9 / 46.4 vs 61.6) and lose when the span fails in its first block (fail0, K 64: 1.93 / 2.97 vs 1.30
ns). They are an UNROLL (D149: measured, never adopted silently), the trade flips with the regime, and every
real V site has K = 31 (block_span.md §0.1), where B = 32 is unreachable. So B = 16 only. FILED, not built
(D77): a 32-byte NEON block, trigger "a real V site with K >= 64 enters the corpus or the bench, or C6-N's long-K
cells read a standing WIN margin under 2x".

### 3.5 Over-read and boundary argument

block_span.md §4.2's argument holds with B = 16: the hoisted bound puts [p, p+K) inside the subject; each trip
reads [p+i, p+i+16) with i+16 < K; the final block reads [p+K-16, p+K), K >= 16. No read below p or at/after
p+K on any path. `vld1q_u8` has no alignment requirement (byte elements; AArch64 normal memory allows any
address), so an unaligned span needs nothing. The `m`/`b` table loads read the kit's own static arrays.

### 3.6 Answer identity, lane order and endianness

Today's text and V compute the same pure conjunction over the same bytes (block_span.md §4.3). Lane order:
`vld1q_u8` loads byte i into lane i, and `tbl` indexes lanes, on BOTH endiannesses, so tables written in INDEX
ORDER into byte arrays and loaded with `vld1q_u8` are endian-safe. A GNU vector literal `(uint8x16_t){...}` is
NOT (its element order follows GCC's big-endian lane numbering, the inverse of `vld1q_u8`'s); the writer never
emits one. The family guard `defined(__aarch64__)` admits `aarch64_be`; the text is correct there by this
argument but untested (§12 Q-4). x86's lane-order hazard (`_mm*_set_epi8` takes the highest lane first,
block_span.md §4.1, r68 SOUND-1) has no NEON counterpart in this text.

### 3.7 Compilers

The text is ACLE intrinsics only (`<arm_neon.h>`), valid under gcc and clang. On the Mac the platform compiler
is Apple clang (the plain `gcc`); pcrec's house compiler there is `gcc-16`. Both compile it (§13 item 5).

## 4. Where it lives

### 4.1 Recommendation: the TABLE route, not a second hard-coded renderer

**Recommended: N1 lands ARV-6 + ARV-11 first, as their own no-mover unit, and builds the V LEVEL TABLE in
window_vform.c with its x86 row only; NEON V (N2) is then one row in each of levels.def, ARV-11's `.def`,
includes_c.def, options.def and the V level table, plus its algorithm writer.**

Grounds:
1. **The design of record says so.** The architecture note fires ARV-6 + ARV-11 on "R-48's architecture note
   (the next per-level form)" (B-s2) and its goal 4 lands a remodel "FIRST, as its own answer-identical unit"
   at its event; window_split.md §9 names the table's home (a `.def` beside targets_c.def, compiled into
   levels.c, its lookup the only public name; vform and vrun.c call it). A second hard-coded renderer would be a
   DEVIATION from both, and it would make the level choice (B6's three spellings) a fourth.
2. **The admission fact is R-48's to decide** (B-s2 bounds ARV-11 at spelling and leaves "which levels does the
   V form serve", mech row S3535, to R-48). §4.2 decides it as a declared table.
3. **D204's interface rule** puts each table with the functions that search it and makes those functions the
   file's public names: ARV-11's table in levels.c (public: its lookup); the V level table in window_vform.c
   (static; its searcher static; the file's public names stay `wf_span_v` and `wf_span_v_define`).

**What the table route CANNOT do, and the finding this note makes of it.** ARV-11's table spells a level's
SHARED vocabulary (vector type, load, broadcast, and/or: the ops vany.c, vrun.c and V all use). It cannot make
one renderer emit both levels' V blocks, because the two block tests are different ALGORITHMS (§3.1: nibble +
`pshufb` + movemask vs bitmap + 32-entry `tbl` + `uminv`), and their nearest "same-named" ops have different
semantics: `pshufb` zeroes a lane on index bit 7, `tbl` on index >= 16 or 32; `movemask(cmpeq(and, 0)) == 0`
tests a FAILURE mask, `vtst` + `uminv` a SUCCESS mask. A vocabulary entry `lookup16` spelled `pshufb` on one row
and `vqtbl1q_u8` on the other would be one name over two meanings, an answer-identity hazard the spelling
layer is meant to remove. Running x86's nibble algorithm on NEON to share one renderer is possible but measured
14-20 % slower (§3.1). So the V level table's row names an ALGORITHM WRITER (two today: `vs_nib_block`, x86's
`vs_w32_block` renamed and re-spelled through ARV-11 with zero byte move; `vs_tbl_block`, NEON's), and each
writer reads ARV-11 for the vocabulary it shares and spells its algorithm-specific ops itself. That is one
writer per algorithm, chosen by a declared table, not one renderer per level hard-coded by constant.

### 4.2 The V level table (window_vform.c, static)

```
V LEVEL TABLE, first match over the art's admitted levels, widest first:
  level        writer          B rule              k bounds (§4.4)
  LV_X86_W32   vs_nib_block    vw (32) / 16        the wrap bounds (no narrowing)
  LV_<arm64>   vs_tbl_block    vw (16)             the wrap bounds (no narrowing)
```

- Its searcher `vs_level_of(art, k)` (static) returns the first row whose level is in `art->levels` (and whose k
  bounds hold), or none; `wf_span_v_define` calls it once and, with a row and the sink's bracket, opens
  `simd_open(row->level)`, sets `art->includes |= kit_level(row->level)->includes`, calls `row->writer`, closes,
  and passes `(top, row->level)` to `kit_selector`; the form token is `span-vector@<kit_level(level)->stamp>`.
  This replaces the 6 `LV_X86_W32` lines (window_vform.c:117-173) by reads of the row, so mech row S3535
  (which anchors the admission block's stamp read) re-aims in N1, as B-s2 says it binds "the admission change".
- No row's level is named anywhere else in the file (G-4's grep).
- A target admits at most one family's levels (levels.c `admits`), so the table never picks across families;
  "widest first" orders x86's future rows (a w16-only V row, if ever measured) and is a no-op on arm64.
- The table is the one place the "which levels serve V" fact lives. It is not a second walk over a decision
  table already walked: wfS decides WHETHER a stretch is a V stretch (every layer); this table decides AT WHICH
  LEVEL its block renders (SIMD-on only), the question B6 found spelled three ways. Whether it joins `kit_walk`
  (deny, gate, REACH) or stays a ruled plain first-match array (plan_frame.md R5's shape) is the critic round's
  question (§12 Q-5); the leaning is plain array, because the deny is the options row's (§5) and its rows serve no
  contract field.

### 4.3 ARV-11's table: what N1 builds and what it does not

N1 is the arch note's unit as filed (B-s2; H4's choices made here because NEON V is the event that needs them):
- **File:** `memfn/src/levels_c.def` beside targets_c.def, compiled into levels.c; its lookup `kit_level_c(lv)`
  the only public name (window_split.md §9); joins Makefile KITHDRS and check_targets.sh's file list.
- **Key: the level.** A width-B block inside level L takes the spellings of L's family row whose vw = B (x86's
  16-byte rung inside `w32` reads `LV_X86_W16`'s spellings, which is what the text is today: `__m128i`, `_mm_`).
  This keeps the key one-dimensional and states the (level, width) case as a rule, not a second key.
- **Vocabulary: the ops at least two forms use** (B5: type, broadcast, load, and, or; ctz/mask type stay
  `mfind`'s fact columns per B-s2). V's algorithm-specific ops are NOT vocabulary (§4.1).
- **Fact columns** (`npos`, `vw`, `shift`) go to the facts half (B-s2): their home is H4's and N1's, not this
  note's.
- **ARV-6:** `vany_selector` writes through `kit_selector`; S2996 re-aims.
- **Control:** byte identity over the corpus at x86-64 and x86-64-v3, both layers, both engines (no-mover at x86,
  as filed), and G2 (vany's `run_g2_any.py`, vrun's G2, G2-V on the dev box).
- **Box:** the identity arm is runnable on the Mac (emission is host-independent: `-fmemfn-simd=x86-64-v3` emits
  x86 text on any host); the x86 G2 runs that EXECUTE x86 text are dev-box arms, OWED to main (as winfin's
  Linux arms were).

### 4.4 IFACE-4: per-level k bounds

**Finding: V's k bounds must stay LAYER-INVARIANT, so a per-level bound can only NARROW, and it lives in the V
level table, not in wfS or window.h.** Reason: Table wfS (window_span.c) decides which stretches are WRAPPED, and
the wrapper is rendered at EVERY layer (option A, block_span.md §5). If wfS read a level's bounds, SIMD-on and
SIMD-off would wrap different stretches, and SIMD-on would no longer be SIMD-off plus guarded blocks (D155 item
6, the floor rule; C18). So:
- the WRAP bounds (`WF_VWIN_*`, `WF_VSCAN_*`, window.h) stay as they are and stay level-free;
- a level whose card measures a loss INSIDE the wrap bounds narrows ITS block's k range in its V level table
  row (§4.2's last column): the stretch stays wrapped, and the selector calls `__body` there (today's arm64 bytes);
- a level that would WIN OUTSIDE the wrap bounds cannot widen them alone: that moves the wrap at every target
  and layer, a wfS change with its own measurement on every box (out of scope, a non-goal).

The NEON row starts with NO narrowing: the x86 bounds, labelled in place "UNMEASURED ON arm64: the wrap bounds,
CANDIDATE until C6-N" (D149). The probe's per-call numbers give no reason to narrow (NEON wins 4-41x at every K
from 16 to 1000 when the span is reached past its first block, §13 item 2), and C6-N's bound-edge cells (k 16,
24, 64, 1000) are where a narrowing would be measured. Consequence for window_split.md's Goal 2 ("NEON V touches
only window_vform.c + one window.h line"): NEON V adds ZERO window.h lines (B derives from vw, §3.4; bounds stay,
above); the files it touches outside window_vform.c are the level's own tables (§2), which Goal 2 does not count
as the window family.

### 4.5 D155 and D204, applied

- **D155 (a function that does work contains no `#if`):** no kit function gains an `#if` (the kit's only `#if` is
  targets_c.def's host chain); the emitted functions contain none; the region is pcrec's, around them.
- **D204 (the file interface):** levels.c owns levels.def and levels_c.def and their searchers
  (`kit_level`, `kit_level_c`, `kit_target_levels`); window_vform.c owns the V level table and its searcher;
  neither table is read outside its file (window_split.md §4.4's census command `tables.py` re-run at N1/N2:
  expect 0 new cross-file table reads).

### 4.6 The owner's D204 reading (rulings file R-1, 2026-12-10), applied

R-1: D204 protects REPRESENTATIONS, not names: a table's or struct's layout is read or written only in its owning
file, other files reach it through that file's functions; applied when code is touched for a reason; measured by
the table census. Applied to this design:
- **ARV-11's table (levels.c):** its row struct is NOT exported. The lookup is per spelling, not per row:
  `kit_level_c(lv, op)` returns the C text of vocabulary entry `op` (an enum in kit.h) at level `lv`, or NULL
  where the level has none. vform and vrun.c never see the row layout, so adding a vocabulary column touches
  levels.c and the enum only. (The rev-1 wording of §4.3, "its lookup the only public name", stands; its SHAPE
  is this one.)
- **The V level table (window_vform.c):** static, its rows read only by `vs_level_of` and `wf_span_v_define` in
  the same file; window_span.c reads no part of it (§4.4: the wrap bounds stay window.h's).
- **levels.def's `mf_level` rows:** today window_vform.c reads `kit_level(LV_X86_W32)->stamp` and `->includes`
  directly (window_vform.c:118, :165, :173): another file reading levels.c's layout. N1 EDITS those lines (they
  become reads of the V level table's level), so by R-1 (3) the edited reads are findings fixed in N1: levels.c
  gains `kit_level_stamp(lv)`, `kit_level_includes(lv)` and `kit_level_vw(lv)`, and window_vform.c calls them.
  vrun.c's, vany.c's and ofsskip.c's existing `kit_level(..)->` reads are NOT refactored by N1 (R-1 (3): fixed
  when their file next changes for a reason; ARV-11's own edit of vrun.c's and vany.c's spelling tables is such a
  reason for the lines it touches, and only those). The tests' `mf_levels()` (the public entry, memfn.h) keeps
  its struct: it is the kit's published interface, not a cross-file read inside the kit.
- **Measure:** window_split.md §4.4's `tables.py` census at N1 and N2: 0 new table names in another file's
  function bodies, and `grep -n 'kit_level(.*)->' memfn/src/window_vform.c` = 0 after N1.

## 5. The deny row

```
MF_OPT("<deny>", MF_OPT_DENY, MF_B_ANY, MF_L_SIMD,
       "a long window span of one byte set is tested 16 bytes per step with the target's 16-byte vector "
       "table lookups (arm64); denied, the span's function tests it byte by byte as at -fno-memfn-simd")
```

- **Layer SIMD** (inert at `-fno-memfn-simd`): it removes the level block only; the wrapper stays. Its OFF arm is
  therefore today's arm64 SIMD-on bytes EXACTLY (§1's artifact), which is G1's alpha control (D144 item 4: the
  change's own deny). `span-vector` (layer scalar) keeps its meaning: it un-wraps the stretch at every layer and
  target, so it denies NEON V too.
- **One deny per (form, width)** (D155 item 7): this row is V's 16-byte arm64 block's; the name is arch-blind
  and main's to assign (`<deny>`; options rows are kit-owned and arch-blind, D147 add. 9).
- The row needs its `MEMFN_CLASS` rows in `tests/axes/memfn_arm.py` (`(<deny>, "default")` ASSERT_ZERO: inert at
  SIMD-off; `(<deny>, "simd")`: DIFFER at an arm64 host's SIMD-on, ASSERT_ZERO at an x86 host's, since the axes
  sweep compiles at the host default) in the same commit, and `registry.md` §6¶8a's row plus §6¶8b's floor +1.
  How `make test-axes` reads a row whose class depends on the host family is a question for the N2 lane to
  settle in `memfn_arm.py` (§12 Q-6).

## 6. The measurement plan

### 6.1 Cards and cells

**Card C6-N `span_vector_neon`** (kit, unofficial), its row in `memfn/data/cards/kit-grid.tsv` (append-only, a new
`kit-grid@N` rev), visibly UNMEASURED until the Mac runs it. Same population as C6 (block_span.md §8), for
comparability with x86's verdict and because every rung is the 16-byte one on NEON:
- the 3 real sites (`[0-9a-f]{32}`, `\b[0-9a-f]{32}\b`, `\d{32}`), width 32;
- window k 16 and 31 at width 32; k 32 and 1000 at width 4095;
- scan k 24 at width 32; k 64 at width 4095;
- k 17 at width 32 (NEW: the smallest two-block span, the overlap's worst case: 15 of 16 lanes re-tested);
- every F2-N DIFFERS pattern (§6.4), width 4095.

### 6.2 Arms and layers (both layers, D147)

| arm | layer | text | role |
|---|---|---|---|
| V-N | on (`-fmemfn-simd=armv8-a`, gcc-16 -O2) | default | the subject |
| V-body | on | `--memfn=<deny>` (wrapper + `__body`: today's arm64 SIMD-on) | G1 alpha: the change's own deny |
| H64 | on | `--memfn=no-span-vector` (inline H64) | the other scalar text the caller can have |
| H64.b | on | `--memfn=no-span-vector`, own salted layout pool | A/A (C6's clause) |
| V-off, H64-off | off (`-fno-memfn-simd`, gcc-16 -O2) | default / `no-span-vector` | the SIMD-off layer, reported (D147: every acceptance reading reports both layers) |
| V-N-clang | on, Apple clang -O2 | default | compiler axis, REPORTED, not gated (C6c's precedent; §12 Q-3) |

"The CURRENT best scalar layer" (D147) is, per cell, the faster of V-body and H64 (and of V-off and H64-off at
the off layer); NEON V must beat that one, not a chosen one.

### 6.3 Regimes and the rule

The cards' six regimes plus near-miss-in at the window sites (C6's cuts, by name: not-warm and short-subject VOID
BY METHOD; near-miss at window k <= 32 N/A by construction; `\b..\b`'s miss byte a space). The risk cell is
NEAR-MISS: the probe's fail0 regime shows the NEON block costs about +0.56 ns per call over the scalar chain when
the span fails at its first byte (§13 item 2: 1.30 vs 0.74 ns at K 31). A rule file `memfn/tests/span_forms/
c6n_rule.md`, committed BEFORE any C6-N timing, its sha computed by cards.py, adapts C6's rule
(`9a2875a6bf089837`) clause by clause BY NAME: UNIT, RE-TIME, N/A count, A/A (H64.b, 0.05 VOID rate), WINDOW,
first-match VERDICT, RECORD header (plus the box identity: `sysctl machdep.cpu.brand_string`, macOS version),
the power statement; and a DARWIN clause (§6.5).

**Acceptance (G-3):** per (card, layer) on the Mac: 0 repeated LOSS of V-N against the best scalar arm over the
readable cells; at least one WIN (D155 item 2); verdict NO LOSS. A repeated LOSS confined to one k range is a
narrowing of the NEON row's k bounds (§4.4), re-measured; a repeated LOSS at the real sites blocks the level
(D155 item 2). Contingent arm, NOT built (D77): if near-miss reads LOSS, a scalar first-byte pre-test ahead of
the first block (`if (!in(p[0])) return 0;`), a new form with its own deny and its own card.

### 6.4 F2-N, machine-code fidelity

block_span.md §6's F2 applied to arm64: `objdump -d` (or `otool -tv`) of `rx_search` of the shipped
`-fmemfn-simd=armv8-a` artifact against the C6-N timed build, addresses normalized, on each C6-N cell. On the Mac
the shipped text IS what C6-N times (one binary, one pcrec), so F2-N checks the card's build path, not a foreign
harness; a DIFFERS enters the population and blocks the landing until the code round rules it.

### 6.5 The regime on the Mac (the target hardware)

- Box: Apple M1 Max (8 Firestorm P-cores, 2 Icestorm E-cores; `sysctl -n machdep.cpu.brand_string
  hw.perflevel0.physicalcpu hw.perflevel1.physicalcpu`), macOS, gcc-16 (Homebrew GCC 16.2.0), Apple clang 21.
- macOS has no `taskset`, and cards.py's quiet sample reads `/proc/stat`. The DARWIN clause: no pin; a warm-up
  spin of at least 300 ms before each timed launch (pcrec-bench O-69's frequency-ramp finding, which it names as
  applying to Mac numbers); LAUNCHES 5, the median; the A/A arm catches the P/E-core lottery a launch may draw
  (a launch landing on an E-core reads as an A/A non-TIE and is re-timed); the quiet sample is `sysctl -n
  vm.loadavg` plus a per-launch `getrusage` involuntary-switch count, thresholds CHOSEN and labelled in the rule.
- Throughput (ns/B, find-all, 1 MiB subjects) as C6; per-call latency is what the probe measured, and the probe
  is directional (D144 add. 1).
- **The official verdict is a pcrec-bench run on the Mac via main** (D144 add. 4), testee at
  `-fmemfn-simd=armv8-a` against `--memfn=<deny>` and `--memfn=no-span-vector`. The Mac is the only arm64 box
  that runs V, so "every box" (D155 item 2) is this one (U-13: no Graviton-class box). Whether pcrec-bench has a
  SIMD-on arm64 testee today is main's to check through the bench handshake (§12 Q-1).

## 7. The abi package (D146/D147, D207)

**N2 is an abi event (a real bump, `<abi N+1>`).** Under D207 the number steps for INTERFACE and SCAFFOLDING
bytes, not for program text. N2 moves both kinds, but only in arm64 SIMD-on artifacts:
- interface: the stamp `MEMFN_FORMS` gains a value (`span-vector@<s>`), a new member of a stamp's value set
  (D207: "stamp macro names and their value sets"); `SIMD_GUARDED_BYTES` changes value (a number, not a new set
  member);
- scaffolding: a new file-scope `#include <arm_neon.h>` line, ahead of the region;
- program text: the two block functions and the selector's call line (alone, these would be program-only).
The ritual is D94's: every reader of the number found by an unfiltered `git grep -n -w <N>` (block_span.md §9.2's
reader list as the starting point, never as the list), then the suites that count (registry, codegen,
rxtsource). Spec hunks (D80): `registry.md` §6¶8a/¶8b (the row, the floor); `tuning.md` §2.43¶3a/¶3b (what On
renders at arm64); `limits.md` §8.3¶3 (the per-form bound); `match_api.md` §1 and §6 through the abi ritual.
`_MEMFN_LIBC`: unchanged (no libc call). `MF_SITE_ABI`: unchanged (no site field). `MF_CLASS_V`: unchanged
by the include bit (it rides the art, block_span.md §9.3); N2's lane checks that the `NO_<level>` class
renumbering (§2) reaches no pinned or traced class number (`git grep` the tests for class indices) and records it.

**N0, N1, N3, N4 move no emitted byte** (N1's control is byte identity), so they carry no abi event.

## 8. G2 and the checks (independent controls)

### 8.1 G2-V at the arm64 target

`memfn/tests/g2_vspan.py` (unit and whole) already has the right control (python `re`, never the kit's set) and
the right space (generated sets of 1-8 ranges in both polarities, >= 0x80 sets, empty, 255-member and
one-removed sets; k at every rung edge and random interior k; guard pages at both ends; drive-witness lines).
N3 makes TARGET a per-host-family fact (arm64: `armv8-a`; x86: `x86-64-v3`) and makes the drivers' host test a
family fact (aarch64: none needed, NEON is the baseline; never `__builtin_cpu_supports`, which is wrong on Darwin,
isa_selection.md §0 item 3); its floors re-measure on the Mac (K35: literals less ~10 %, as today's are on Linux).
It also reads the kit's own numbers off the `__<s>` text (`p = S + C + LO`, K, B) and holds them to the k source.

### 8.2 G2-N: a D27 blinded author (recommended)

A second, independent G2 written FROM THE GOAL by an author denied `memfn/src/`, `tests/` and this note's §3-§4
(the D27 cell, `scripts/mk_d27_cell.sh`), given only a cut extract `neon_v_d27_extract.md` (§0, the contract
sentence "at an arm64 target with `-fmemfn-simd`, every pattern answers as python `re`; the span function reads
no byte outside the span", the CLI flags, the guard-page method's interface). Its GENERATED predicate space is
its own (not g2_vspan's set generator): the D27 measurement of 2026-08-10 is the reason, tests derived from the
code inherit its alphabet. Its oracle: python `re` and the scalar byte loop (`all(b in S for b in window)` over a
set the author writes as a class string). It lands at N3 beside G2-V; a disagreement between the two is a failure.

### 8.3 The rest

- the identity gate (G-2), with its declared mask, at x86-64, x86-64-v3, generic, SIMD-off and armv8-a + `<deny>`;
- C18 / `simd_floor_check.py` and `simd_guarded_check.py`: a NAMED armv8-a witness (`[0-9a-f]{17}`), the
  `simd_bounds.tsv` row `span-vector-<s>` (guarded_max CHOSEN at build, labelled UNMEASURED DEFAULT);
- G1 alpha (integration.md §17.2): the population by pcrec's diff of default vs `--memfn=<deny>` at
  `-fmemfn-simd=armv8-a` over the corpus and the bench patterns (never the kit's `moved`), SPAN-SEED as the
  floor witness; at SIMD-off the deny is inert, so G1's SIMD-off population is EMPTY BY CONSTRUCTION (stated, and
  checked: 0 movers);
- sabotage rows with reach for the NEON writer's load-bearing lines (the `>> 3` shift, the table index order, the
  `== 255` test, the flush-last block, the K >= 16 refusal), each with a REACH witness at armv8-a;
  `python3 scripts/m6read_check_sab_anchors.py` re-anchors S3535 at N1;
- `make test-memfn-targets` (the table check) green on the Mac (N0) with the new level admitted and refused where
  it should be.

## 9. Constants register

| constant | label | source |
|---|---|---|
| vw 16 | DERIVED: the Q register | §3.4 |
| B 16 | DERIVED: B = vw | §3.4 |
| K >= 16 | DERIVED safety floor | block_span.md §4.2 |
| the reduction `vminvq_u8` | MEASURED-EQUAL to `shrn` on M1 Max; CHOSEN as one intrinsic | §3.2, §13 item 2 |
| the bitmap form over the nibble form | MEASURED on M1 Max (14-20 %), directional | §3.1, §13 item 2 |
| the loop shape, 1 block per trip | MEASURED as a form, directional; CANDIDATE until C6-N | §3.4 |
| the NEON row's k range = the wrap bounds | UNMEASURED ON arm64, CANDIDATE until C6-N | §4.4 |
| `guarded_max` for `span-vector-<s>` | CHOSEN at N2, UNMEASURED DEFAULT, a cap by construction | §8.3 |
| C6-N's Darwin warm-up (300 ms), quiet thresholds | CHOSEN in `c6n_rule.md` before data | §6.5 |

## 10. The three standing questions

1. **The measurement regime (RELEVANT).** Probe: M1 Max, gcc-16 -O2 -march=armv8-a, one process, no pin
   (macOS), calibrated 20 ms loops x 7, median, per-call latency of independent calls at successive positions,
   three regimes (pass, uniform failing depth, fail at depth 0), box load average 3.4-3.8 during the runs
   (`uptime` before and after). What could flip a decision: (a) the whole-search context: V is called only after
   the skip loop's probe byte is in the set, so the near-miss regime (many calls that fail early) is where the
   +0.56 ns/call fail0 cost could add up to a LOSS: C6-N's near-miss cells decide it; (b) another arm64 core
   (none in the bench fleet); (c) Apple clang instead of gcc-16 (reported, §6.2); (d) the probe's scalar text is
   pcrec's own `__body` extracted from today's artifacts, but in a microbenchmark harness, not `rx_search`
   (directional, D144 add. 1). The official verdict: pcrec-bench on the Mac (D144 add. 4).
2. **The independent control (RELEVANT).** §8: answers against python `re` (G2-V at arm64) and against a
   blinded author's own predicate space and scalar loop (G2-N, D27); the population from pcrec's diff against
   the change's own deny, never the kit's `moved`; the identity gate against the merge base; the probe's
   correctness check against the extracted scalar body at every position and the exhaustive lane check against
   direct membership (§13 items 3-4), neither sharing the kit's table code.
3. **What moves when the data is regenerated (RELEVANT).** No data file prices NEON V (a rule row, as x86 V).
   A C6-N re-measure that narrows the NEON row's k range moves emitted bytes at arm64 SIMD-on (program text only:
   the selector calls `__body` instead of the block for those k), which under D207 is program-only (no abi step;
   re-pin what it moves). `kit-grid` is append-only; the `span-vector` form hash gains a NEON instance (`n16`:
   k 31 at armv8-a) and stales C6-N on any change to §3.3's text. Re-running the probe moves nothing.

## 11. The build units, in order

| unit | what | moves bytes? | gates |
|---|---|---|---|
| **N0** | The arm64 table check: `check_targets.sh` gains the aarch64 vocabulary (`neon` -> `__ARM_NEON`), the per-family spelling of "enable one need" (x86 `-m<need>`; aarch64 `-march=<target>+<ext>`, gcc's extension name for NEON being `simd`), and level admission compared on an arm64 host (today RED there, §13 item 6) | no | `make test-memfn-targets` green on the Mac and on the dev box |
| **N1** | ARV-6 + ARV-11 (§4.3) and the V level table with its x86 row (§4.2); S3535 and S2996 re-aimed | no (x86 identity) | identity gate at x86-64 / x86-64-v3 / generic / SIMD-off, both engines: 0 movers; `tables.py` census; `m6read_check_sab_anchors.py`; G2 (vany, vrun, G2-V) on the dev box OWED to main; `make test` async |
| **N2** | The NEON row: levels.def, fields.def's class (by the row), memfn.h's bit, includes_c.def, levels_c.def, options.def `<deny>` (same commit, D144 item 4), `vs_tbl_block` + its V level table row, `simd_bounds.tsv`, the spec hunks, **the abi package `<abi N+1>`** (§7), `MEMFN_CLASS` rows, registry floor +1 | yes (arm64 SIMD-on only) | identity gate: 0 movers at x86 / generic / SIMD-off and at armv8-a + `<deny>`; movers only at V sites at armv8-a; F2-N; C18 at armv8-a; the suites that count; `make test` on the Mac and the dev box |
| **N3** | G2-V at arm64 (§8.1), G2-N from the D27 cell (§8.2), sabotage rows with REACH at armv8-a, G1's manifest and dry run | no | `run_g2_win.sh` section V green on the Mac with re-measured floors; G2-N green; `REACH_ONLY=1` |
| **N4** | Card C6-N: `c6n_rule.md` committed first, cards.py's Darwin box path and layer rows (`on-a64`, `off-a64`, `on-a64-clang`), the form hash's NEON instance, `cards.py plan`/`dry` green, NO timing | no | `cards.py c6selftest` (drills the verdict incl. the Darwin clause) |
| **timing** | C6-N on the Mac in a window main clears (lock `worktrees/.mac-suite.lock`), then pcrec-bench's run via main | — | G-3's rule; CANDIDATE until the bench verdict |

N1 may start on its own trigger (it is filed and fired by this note); N2 waits for N0 and N1; N3 and N4 may
share a lane after N2. The critic round reads this note before any unit.

## 12. Open questions (each with a recommendation)

- **Q-1 (main / bench): does pcrec-bench have, or will it add, an arm64 SIMD-on testee on the Mac?**
  Recommendation: yes, a testee at `-fmemfn-simd=armv8-a` plus the two deny arms, requested through the inbox
  when N2 lands (the official verdict needs it; nothing else does).
- **Q-2 (main): the level's stamp and the deny's name.** Recommendation: a stamp distinct from every other level's
  (MEMFN_FORMS tokens are read across boxes by the bench; `span-vector@w16` would read as x86's w16 level), opaque
  and arch-blind, e.g. `q16`; the table check asserts stamp uniqueness. The deny named by main, arch-blind.
- **Q-3 (owner): does a repeated LOSS under Apple clang block NEON V?** Recommendation: no, report it (C6c's
  precedent for x86: the compiler axis settles "no surprises", not the CANDIDATE gate); gcc-16 is the house
  compiler on the Mac.
- **Q-4 (kit manager): aarch64_be.** The family guard admits it. Recommendation: keep it admitted (the text is
  endian-safe by §3.6's construction) and say "untested" in `tuning.md`; excluding it would be a guard change at
  every arm64 artifact (scaffolding: an abi event) for no measured need.
- **Q-5 (critic round): the V level table as a plain first-match array or a `kit_walk` table?** Recommendation:
  plain array (plan_frame.md R5's shape for tables with no contract field); revisit with ARV-8's REACH work.
- **Q-6 (N2 lane): a `MEMFN_CLASS` row whose class depends on the host family.** Recommendation: state the class
  per family in `memfn_arm.py` (the host family is a fact `pcrec --list-cpu-targets` prints), never skip.

## 13. TODAY NUMBERS and probe evidence (each with its command)

Probes are evidence for the design, not the card run (D144 add. 1). Sources in `$P` (scratch; the kernel text is
§3.3 and kern.h's two block tests are below so the numbers survive a scratch cleanup).

1. **The scalar text under test is pcrec's own.** `make -j8 CC=gcc-16 build/pcrec` in `$W`; for n in 17 25 32 33
   65 257 1001: `build/pcrec -p rx -fmemfn-simd=armv8-a --window-search-width=4095 -o $S/hex$n.c --pattern
   '[0-9a-f]{n}'`, and `[0-9A-Za-z_]{32}`, `{257}` as `word`; `python3 -I $P/extract.py` lifts each artifact's
   `rx_mf1_vs0__body` (K = n - 1; the bodies test offsets 0..K-1; K <= 64 all inline, K 256 and 1000 a 64-head plus
   a loop). Tables: `python3 -I $P/gentab.py $P/tables.h`.
2. **Timing:** `gcc-16 -O2 -march=armv8-a -o $P/bench $P/bench.c`; `$P/bench pass`, `$P/bench uniform`,
   `$P/bench fail0` (output `$P/run1.tsv`; pass re-run `$P/run2_pass.tsv`, every median within 3 % of run 1 except
   the scalar word rows, within 12 %). ns per call, median of 7 x 20 ms; regimes: `pass` every byte in the set (the
   span is read whole), `uniform` a non-member every K bytes (failing depth uniform over 0..K-1), `fail0` every
   byte a non-member.

   | set, K | scalar (pass) | bm16 (pass) | nib16 (pass) | bm32 (pass) | bm64 (pass) | scalar (uniform) | bm16 (uniform) | scalar (fail0) | bm16 (fail0) | bm32 (fail0) | bm64 (fail0) |
   |---|---|---|---|---|---|---|---|---|---|---|---|
   | hex 16 | 7.18 | 0.98 | 1.18 | 1.01 | 1.01 | 3.92 | 0.98 | 0.73 | 0.97 | 1.02 | 1.01 |
   | hex 24 | 10.50 | 1.87 | 2.14 | 1.81 | 1.84 | 6.30 | 1.45 | 0.74 | 1.30 | 1.30 | 1.29 |
   | hex 31 | 12.92 | 1.81 | 2.16 | 1.82 | 1.83 | 7.61 | 1.55 | 0.74 | 1.30 | 1.29 | 1.30 |
   | hex 32 | 13.28 | 1.89 | 2.14 | 1.61 | 1.63 | 7.95 | 1.59 | 0.74 | 1.30 | 1.61 | 1.63 |
   | hex 64 | 26.25 | 3.95 | 4.44 | 3.34 | 2.97 | 16.64 | 2.69 | 0.74 | 1.30 | 1.93 | 2.97 |
   | hex 256 | 147.37 | 15.62 | 17.77 | 13.34 | 11.52 | 71.19 | 9.24 | 0.74 | 1.63 | 1.93 | 3.15 |
   | hex 1000 | 639.28 | 61.62 | 68.92 | 52.90 | 46.40 | 320.02 | 33.48 | 0.74 | 1.30 | 2.06 | 3.21 |
   | word 31 | 75.64 | 1.84 | 2.16 | 1.84 | 1.84 | 31.66 | 1.52 | 0.65 | 1.29 | 1.30 | 1.30 |
   | word 256 | 315.25 | 15.66 | 17.72 | 13.06 | 11.90 | 209.16 | 9.16 | 0.66 | 1.30 | 1.96 | 3.31 |

   `bm16`/`bm32`/`bm64`: the bitmap form, 1/2/4 registers per block, `vminvq_u8`; `nib16`: the nibble form ported.
   `shrn` reduction columns (`bm16-shrn`, `bm32-shrn`) are in `run1.tsv`, equal to `minv` within noise.
   Reading: pass regime NEON wins 6.6-10.4x on hex and 20-41x on word (the scalar range chain mispredicts on random
   members); uniform 4.0-9.6x; fail0 NEON loses 0.23 ns (K 16) to 0.64 ns (word 31) per call.
3. **Correctness of the probe kernels against the scalar body:** `$P/bench pass check`, `uniform check`, `fail0
   check`, `random check`: "all variants agree with the scalar body at every position" (4096 positions x 9 (set, K)
   x 6 variants, each regime).
4. **Exhaustive lane check:** `gcc-16 -O2 -march=armv8-a -o $P/exh $P/exh.c && $P/exh`: `cells 1064960
   mismatches 0` (260 sets: empty, full, `[^\n]`, a single byte, 256 random; every byte value at every lane, the
   other lanes members; bitmap with `minv` and `shrn`, nibble with `minv`).
5. **Emitted-shape fidelity and compilers:** `gcc-16 -O2 -march=armv8-a -S $P/emitted.c` (§3.3's text, hex, K 31)
   vs the probe kernel `$P/one.c`'s `v31`: the same mnemonic stream except two `mov` (32 instructions per call);
   `gcc -O2 -Wall -Wextra -c $P/emitted.c` (Apple clang 21.0.0): no diagnostic; `gcc-16 -O0 -march=armv8-a
   -Wall -Wextra -c`: no diagnostic. Per block: `ldr q`, `ushr`, `and`, `tbl` (2 regs), `tbl` (1 reg), `cmtst`,
   `uminv`, `umov`, `cmp`, branch.
6. **The target table check is RED on this Mac today:** `(cd $W && TARGETS_GCC=gcc-16 bash
   memfn/tests/check_targets.sh)` prints `MISMATCH the host family MF_FAM_AARCH64 compared no target against
   gcc-16 -march`, `MISMATCH the features control compared no target`, `MISMATCH level admission compared 0
   admitted and 0 refused (both must be >= 1)`. Pre-existing (no arm64 level, `MF_NO_NEEDS` at armv8-a, an
   x86-only vocabulary); N0's item.

The probe's two block tests (kern.h):

```c
static inline __attribute__((always_inline)) uint8x16_t bm_ok(const unsigned char *p, uint8x16x2_t bm)
{   const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t by = vqtbl2q_u8(bm, vshrq_n_u8(x, 3));
    const uint8_t bt[16] = {1,2,4,8,16,32,64,128,1,2,4,8,16,32,64,128};
    const uint8x16_t bit = vqtbl1q_u8(vld1q_u8(bt), vandq_u8(x, vdupq_n_u8(7)));
    return vtstq_u8(by, bit); }
static inline __attribute__((always_inline)) uint8x16_t nib_ok(const unsigned char *p, uint8x16x2_t lh)
{   const uint8x16_t x = vld1q_u8(p);
    const uint8x16_t idx = vorrq_u8(vandq_u8(x, vdupq_n_u8(15)), vandq_u8(vshrq_n_u8(x, 3), vdupq_n_u8(16)));
    const uint8x16_t row = vqtbl2q_u8(lh, idx);
    const uint8_t bt[16] = {1,2,4,8,16,32,64,128,1,2,4,8,16,32,64,128};
    const uint8x16_t bit = vqtbl1q_u8(vld1q_u8(bt), vshrq_n_u8(x, 4));
    return vtstq_u8(row, bit); }
/* all lanes true: vminvq_u8(v) == 0xFF, or the shrn form:
   vget_lane_u64(vreinterpret_u64_u8(vshrn_n_u16(vreinterpretq_u16_u8(v), 4)), 0) == ~0ull */
```

The bench calls each V variant through `B = largest of {64, 32, 16} <= K allowed by the variant`, the loop
`for (i = 0; i + B < K; i += B) if (!blk(p + i)) return 0; return blk(p + K - B);` (§3.3's shape), at positions
c = 0..4095 with an empty `asm volatile` on `c` per call, summing results.

## 14. Findings for other owners

- **F-1 (kit / main):** `check_targets.sh` is red on an arm64 host (§13 item 6); `make` only warns, `make strict`
  fails. N0 fixes it; until then a Mac `make strict` is red on this check regardless of NEON V.
- **F-2 (kit):** G2-V's drivers call `__builtin_cpu_supports("ssse3")` unguarded, so `g2_vspan_drv.c` and
  `g2_vwhole_drv.c` do not compile on aarch64; on the Mac G2-V cannot run today. N3's item.
- **F-3 (kit):** cards.py is Linux-only (`taskset`, `/proc/stat`); no kit card can be timed on the Mac until N4.
