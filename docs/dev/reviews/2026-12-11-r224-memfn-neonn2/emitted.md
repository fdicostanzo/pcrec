# CRITIC EMITTED: r224 memfn-neonn2

## Findings

### EMITTED-1 (SUSPECTED; speed, low; effort small to probe; blast radius: every q16 site under gcc-16)
gcc-16 does not hoist the two table vectors out of the CALLER's candidate loop: inlined into `rx__search`'s
skip loop (`[0-9a-f]{32}`, -fmemfn-simd=armv8-a, `gcc-16 -O2 -S`), each candidate that reaches the span call
executes `ldr q30,[lC0]` + `ldr q26,[lC1]` + `movi v31,0` again (table setup inside the loop at L18, after the
class test), while Apple clang -O2 loads them once before the loop (`lCPI0_0/1` ahead of LBB0_4). neon_v.md
§3.3's "Fidelity" claim is about the BLOCK loop and HOLDS (K=1000 probe: both compilers load the tables once
before the block loop). Cost is two L1 loads per candidate visit, likely small; §13 items 7-8 measured per call
and "inlined", so whether gcc-16's whole-search shape differs from the harness is what to confirm: a gcc-16
whole-search timing at K 31, hit-sparse, vs the same artifact with `m`/`bb` at file scope. Not a correctness
issue; not a regression against BASE (BASE renders the scalar body at armv8-a).
Repro: K/emit.sh subject D '[0-9a-f]{32}' -fmemfn-simd=armv8-a; gcc-16 -O2 -S D/rx.c (see _rx__search).

## PROBED-AND-HELD

- (a) IDENTITY, BASE vs SUBJECT, K/abidiff.sh: 41 span_seed patterns x {default, generic, x86-64, x86-64-v3}
  = 164 cells SAME (incl. the 3 byte-encoding rows re-run with -e byte: 15 more SAME); SUBJECT armv8-a +
  --memfn=no-span-vector-q16 vs BASE armv8-a: 41/41 SAME (BASE refuses the new option by name, so the deny
  cell is compared against BASE's plain armv8-a). Extras (20: -e utf8 x3, -i x2, --features all x2, high-byte,
  NUL, single-bit pairs, K 17..1000, a UUID, a ranged literal): default 20/20 SAME, armv8-a+q16-deny 20/20
  SAME. armv8-a without deny: 31 DIFFER, all V-rendering (`span-vector@q16`), the rest SAME. Census of every
  DIFFER's hunks (31 artifacts): removed lines ONLY {abi line, `.abi =`, selector `return ...__body(...)`,
  MEMFN_FORMS "none", SIMD_GUARDED_BYTES}; added lines ONLY the q16 helper + span function, `#include
  <arm_neon.h>`, the selector call to `__q16`, FORMS `span-vector@q16`, GUARDED_BYTES. No 115/116 data value
  moves. GUARDED_BYTES delta 1072 = the bracketed V text + header line + selector call line (consistent with
  match_api §6.3.10¶8). V renders at armv8-a on exactly the patterns it renders at x86-64-v3 (38/38 agree).
- Old deny `--memfn=no-span-vector` at armv8-a: SUBJECT vs BASE SAME, FORMS none (2/2; main's condition (a)
  holds in text). New deny at -fno-memfn-simd inert: 2/2 SAME vs default.
- Callers: kit_selector (ofsskip FUNC, vany, V) - vrun-rendering witness `(?i)foobarbazqux` at x86-64
  (vrun@w16) and x86-64-v3 (vrun@w32+w16) BASE=SUBJECT, plus 3 more literal patterns x 3 targets: 12/12 SAME;
  vrun rows not offered at armv8-a (gate: FLD_target classes; NO_Q16 added to x86 targets' class sets is
  served by every vrun row's `MF_ANY & ~NO_<x86 level>`), so vrun_render's new refusal is unreachable there.
  vany (unrouted): a C harness linking each tree's libpcrec.a, mf_kernel_find_any at 6 targets x 3 sets x
  k 2..3 = 36 renders, BASE vs SUBJECT byte-identical (740 lines; armv8-a renders body+selector, no refusal).
- (b) New text: gcc-16 and Apple clang at -O0/-O2/-O3/-Os/-march=armv8-a/-march=native/-mcpu=apple-m1 with
  -Wall -Wextra -Wshadow over 6 artifacts (K 16, 24, 31; LO 0 and +N): 0 warnings. No name collision: the
  span function's locals m/bb/t/b/p/i are function-scoped, its params and the caller's statement-expression
  names are all `<prefix>_mf<h>_` prefixed. static const locals in `static inline`: legal (C99 6.7.4 restricts
  only external inline). Family guard `#if !(defined(__aarch64__)) #error` precedes the header.
- Boundary sweep: the emitted helper+span text (extracted verbatim, K and bitmap substituted) at K in
  {16,17,18,24,31,32,33,47,48,49,64,100,999,1000} x 12 sets (hex, caseless letters, 0x80-0xFF, 0x00-0x7F,
  {0x40,0xC0}, {a,c}, [^\0], [^\xff], one byte, all 256, a random 97, {0,7f,80,ff}) x {gcc-16,clang} x
  {-O2,-O3} = 672 binaries, each with PROT_NONE guard pages flush against BOTH ends of the stretch, every
  non-member at every position + random all-member runs: 0 red, 0 guard faults (K=1000 cell alone 2.1M checks).
- Block-loop hoisting (§3.3): K=1000 asm, gcc-16 and clang both load the tables once before the block loop;
  last block flush at K-16 (984). aarch64_be (clang -target aarch64_be-none-elf): vld1q_u8 -> `ld1 {v.16b}`,
  tables laid in index order, so lane order is endian-proof (asm read only; no BE execution available).
- ANSWERS vs libpcre2 (K/oracle.py), reusing emitted SUBJECT armv8-a artifacts (0 extra pcrec compiles):
  30 artifacts x {gcc-16,clang} x {-O2,-O3} = 120 runs ORACLE-SAME, subjects per artifact 142..2122 (every
  prefix length 0..17 = every lane position of the first block, near-miss probes incl NUL/0x7F/0x80/0xFF/
  member^1/^0x20/^0x80/^0x10 at each of the K positions, runs of K-1, long subjects at 16 offsets); the
  -e utf8 artifact (LO +1) 1293 valid-UTF-8 subjects vs `(*UTF)` oracle, gcc-16 + clang SAME.
- Compile budget: 662 pcrec compiles used of 700 (492 seed + 33 byte rows + 100 extras + 5 large-K probes +
  24 vrun + 8 deny); state the products as run.
- Witness sizes: pattern windows K 16 (min) .. 31 (max) reachable through pcrec (K>=32 never routes V at this
  commit: {33},{40},{100},{200},{1000} `none` at armv8-a; {65},{66},{1001},{1002} `none` at armv8-a and x86-64-v3); the extracted-text
  sweep reached K 16 .. 1000. Subjects 0 .. ~1100 bytes.

CRITIC COMPLETE
