# classscan: a class-run scan that jumps (study note)

**NON-BINDING STUDY. DIRECTIONAL (Mac M1 Max; D144 add. 1: verdicts are Linux, the bench's).** Lane classscan,
2026-12-10, at f7a55c08c. It builds no kit form, adds no `options.def` row and touches no `memfn/src`, `src/`,
`cli/`, `lib/` or `tests/`. Origin: the owner's R-1/R-2 (verbatim in `docs/dev/lanes/classscan_rulings.md`);
R-4 (the kit manager, from main's facts) re-scoped version A, added B0 and asked where D-hors fires.
Sources, scripts and raw outputs: `classscan/` (its CLAUDE.md lists them).

## 0. Goals and non-goals

1. **Answer R-1/R-2's question with numbers**: when a pattern needs a run of K bytes of one class, how much does a
   scan that JUMPS gain over today's byte-at-a-time scan, per regime and K (benefits the kit manager and main
   deciding a kit row; measurable: whole-search ns/B ratio to A, median of 7, with spread).
2. **Correctness before any clock**: each version's leftmost answer and no over-read, proved in writing and
   differential-tested against python3 `re` (0 mismatches, or STOP).
3. **D147's bar**: does the scalar jump (B) close the gap alone, and does NEON (C) beat B, the would-be scalar
   layer?
4. **The delegation question**: what the site would need from pcrec.

Non-goals: a kit form, a deny row, a card, a Linux verdict, a pick rule.

## 1. The site today (R-4 (a), (c)), found by rendering

Every artifact below is `build/pcrec` at f7a55c08c (`make CC=gcc-16`), rendered by `classscan/render.sh`.

| cell | default render (`RX_DFA_SCAN`) | the cover site's scan | D-hors | why not |
|---|---|---|---|---|
| `\d{16}`, `\d{20}`, `\d{32}` | `cover` | byte skip + verify (A) | no | HORS_MIN: the stop set's mass |
| `\d{64}`, `\d{1000}` | `unanchored` (DFA run counter) | cover only at `--window-search-width=4095` | no | C15 `width-limit` (default width 32); then HORS_MIN |
| `[0-9a-f]{32}` | `cover` | D-hors (probe c+31, `sh[]`) | YES | - |
| `\w{40}` | `unanchored` | at width 4095: D-hors | YES at width 4095 | C15 `width-limit` at the default |

- **D-hors's gate** is `hors_facts` (memfn/src/finder.c): a stated window of >= 2 positions AND the stop set's
  mass >= `HORS_MIN` = 145,822 ppm (plan_cost.def, PROVISIONAL). Under the shipped default rates
  (`tests/findings/default_ppm.tsv`, the embed of src/findings/default.rxt), the masses are: `\d` **74,760**
  (declines), `[0-9a-f]` 284,434 (fires), `\w` 807,006 (fires). So D-hors declines every `\d` site BY HORS_MIN,
  not by the site kind: `\d{32}` IS a cover site (the window family's E-find), and D-hors would take it were
  digits common. Evidence: `--memfn=no-window-skip` (D-hors's deny) turns `[0-9a-f]{32}`'s 2 `rx_mf1_sh[`
  reads into 0, and `\w{40}` at width 4095 reads 2 (render.sh's `hors_fires` column).
- **The cover gate at K > 32** is C15 `width-limit` (src/gen/known.c's `cover_conj[]`;
  `PCREC_DEFAULT_WINDOW_SEARCH_WIDTH` 32, `--list-limits`): `\w{40}`, `\d{64}`, `\d{1000}` render `cover` at
  `--window-search-width=4095` and `unanchored` without it. There the default is the DFA's run-counter scan edge
  (one pass, each byte read once, no verify): the DFLT arm below.
- **A is the rendered text** (R-4 (b)): `\d{32}`'s default render has the SAME scan statement and `__body` as
  neon_v's `on` arm (`dig_on.c`; diff of both: equal; the whole file differs only in its `#include` name).
  Where the cover does not take the site by default, A is rendered at `--window-search-width=4095
  --memfn=no-window-skip` (the cover, D-hors denied): the byte skip loop plus the inline `&&` verify,
  `rx_mf1_c++` after a failed verify.

## 2. The versions

All return the LEFTMOST start i >= pos with [i, i+K) in the class, or n. Precondition pos <= n (rx__search
returns earlier otherwise). Source: `classscan/classscan.h` (B, C, C2, REF), spliced into the rendered A artifact
by `classscan/splice.py`, which changes ONLY the scan statement of rx__search; `CS_IN(x)` is the class predicate
pcrec itself spells in A's skip loop, lifted from the text.

- **A, today** (rendered): skip to the next member c; verify c+1..c+K-1 (front to back); on failure c+1. Per
  skipped byte: one load and test. After a failed verify it steps ONE byte, so a long near-miss costs O(n K).
- **B0, D-hors as the kit emits it** (a reference arm, R-4 (c)): probe b = s[c+K-1]; a non-member shifts K
  (`sh[]`); a member verifies c..c+K-2 front to back and, on failure, shifts `sh[member]` = 1. Rendered natively
  at `[0-9a-f]{32}` and `\w{40}` (width 4095); at the `\d` cells D-hors does not fire, so splice.py
  TRANSPLANTS the kit's text (this class, this K). The transplant reproduces the native text BYTE FOR BYTE at
  h32 and w40 (scan statement, the `&&` body, `sh[]`; only the helper's name differs), and both are timed there.
- **B, the scalar jump** (the owner's 2026-11-20 idea (a), "reverse + remember"): the SAME probe as B0 (s[p+K-1],
  a miss jumps K). On a hit it walks BACKWARDS from p+K-2 to the last miss q in the window and restarts at q+1,
  remembering that [q+1, p+K) is in the class (`g`), so the next window's backward walk stops at g. **How B
  differs from B0:** (1) the verify direction, back to front (B) vs front to back (B0); (2) the resume, just past
  the RIGHTMOST failure (B, a jump of up to K-1) vs one byte (B0, `sh[member]` = 1); (3) B remembers the verified
  suffix, B0 re-reads it; (4) B's miss shift is the constant K, B0's is a table load `sh[b]` (the same value), which
  puts a second dependent load on the skip chain (§5). No SIMD: a SIMD-OFF layer candidate.
- **C, NEON stride blocks (K >= 16)**: test the 16-byte block ending the window, [p+K-16, p+K) (neon_v §3.1's
  bitmap test: `vqtbl2q_u8`/`vqtbl1q_u8`/`vtstq_u8`/`vminvq_u8`). A failing block jumps K-15. A passing block
  extends BACK to the run's start r (blocks while 16 bytes remain above p, then bytes, never below p), then
  confirms FORWARD to r+K (blocks, then bytes). **K < 16 runs B**: C's stride K-15 is at most 0 there (no jump at
  all), while B's stride is K; a NEON block of 16 cannot fit inside a window of K < 16 without reading outside it.
- **C2 (optional, not one of the three)**: B with lane masks. Blocks BACKWARDS from the window's end (the last block
  clamped to start at p, so every read is inside [p, p+K)); a block's fail mask (`vshrn_n_u16` by 4 to 64 bits,
  4 bits per lane) gives the LAST failing lane by `clz`; restart just past it, remember [x+1, p+K).
- **REFERENCE (not a version)**: A's loop with the NEON V verify of [c+1, c+K) inlined, neon_v's `neon2` (rev 2
  §3.3, tables hoisted). Two arms: neon_v's own `dig_neon2.c` at `\d{32}` (`nv_neon2`) and `cs_REF` spliced at every
  cell (`ref`; = A's verify where K-1 < 16).

## 3. Correctness

### 3.1 Proofs (leftmost, no over-read)

Notation: a start i is GOOD iff i + K <= n and s[i, i+K) is all in the class; `last` = n - K (when n < K every
version returns n before reading). Each version keeps the INVARIANT **(I): no start in [pos, p) is good**,
initially p = pos. It returns i only after reading s[i, i+K) all in the class with every start in [pos, i)
excluded, so a returned i is the leftmost good start; it returns n only when p > last, when (I) covers every
admissible start.

**Exclusion lemma.** If s[m] is not in the class, no start i with m-K+1 <= i <= m is good (its window covers m).

**A.** The skip loop passes only non-members (lemma, one position each). A verify failing at c+j excludes c only
(the step is c+1, sound and slow). Reads: s[c] with c < n; the verify reads c+1..c+K-1 only after
`c + K-1 < n`. No read below pos.

**B.** Window [p, e], e = p+K-1 <= n-1 (loop guard p <= last). (1) s[e] a miss: every start in [p, e] covers e
(lemma), so p = e+1 keeps (I). (2) s[e] a hit: walk q down from e while s[q-1] is a member and q > lo, where
lo = max(p, g) and **(G): [p, g) is all members** (maintained: after case (3) g = old e+1 and the new p = q has
[q, old e] read as members; after case (1) g = p). If q reaches lo, [p, lo) (G) and [lo, e] (read) are members:
p is good, and by (I) the leftmost. (3) Else s[q-1] misses with p <= q-1 <= e-1: every start in [p, q-1] covers
q-1 (a start j in [p, q-1] has j <= q-1 and j+K-1 >= p+K-1 = e > q-1), so p = q keeps (I);
g = e+1 <= q+K-1 = the new e, so (G) is within the new window. Reads: s[e], e <= n-1; s[q-1] with q-1 >= lo >= p
>= pos. Termination: p strictly grows in (1) and (3).

**C.** bk = p+K-16 >= p (K >= 16) and bk+16 = p+K <= n: the block read is inside [p, n). (1) A failing block has a
miss m in [bk, bk+15]; a start j in [p, bk] has j <= bk <= m and j+K-1 >= p+K-1 = bk+15 >= m: excluded, p =
bk+1 keeps (I). (2) A passing block: r walks down from bk by blocks [r-16, r) only while r-16 >= p, then by
bytes while r > p; so every back read is in [p, bk) — **never below p, so never below pos**. If r > p, s[r-1]
misses; a start j in [p, r-1] has j+K-1 >= p+K-1 = bk+15 >= r-1 (r <= bk): excluded. So the leftmost candidate is
r. **If r > last, return n**: every admissible start in [p, last] is in [p, r), excluded (this guard is what
keeps the forward confirm inside the buffer; the mutant without it faults on the guard page, §3.2). Else end =
r+K <= n; forward reads [e, e+16) only while e+16 <= end, then bytes e < end: all inside [bk+16, end) subset of
[0, n). A miss at e excludes every start in [r, e] (j <= e < r+K <= j+K... j >= r so j+K-1 >= r+K-1 >= e), p =
e+1 keeps (I). If e reaches end, r is good and leftmost.

**C2.** As B with blocks: the window [p, p+K) is read by blocks [bs, bs+16) with bs = e-16 while e >= p+16, else
bs = p; since K >= 16, [p, p+16) is inside the window, so every read is in [p, p+K) subset of [pos, n). Lanes at
or above e - bs were read good already, so the highest failing lane x = bs + (63 - clz(mask)) / 4 is the
rightmost miss in [lo, p+K); restart at x+1 with g = p+K, as B's (3). No miss down to lo: p is good.

**REFERENCE.** A's loop; the V verify reads [c+1, c+K) by blocks [c+1+i, c+17+i) with i+16 < K-1 and the last
block [c+K-16, c+K): inside [c+1, c+K) when K-1 >= 16 (neon_v §3.5).

**Ends and edge cases**, each a generated case family (§3.2): K > n (every version returns n before reading);
runs touching s[0] and s[n-1]; a run exactly [n-K, n); pos inside a run (C's and B's back walk stop at p >= pos:
the answer is pos itself when [pos, pos+K) is good, never the run's earlier start); pos = n; the empty class (C's
block never passes, B never hits); a 255-member class (C's block passes almost always: back extension and forward
confirm at full length).

### 3.2 Differential test against python3 `re`

PLACEHOLDER_CORR

## 4. Timings

PLACEHOLDER_TIME

## 5. The hot loops in instructions (gcc-16 -O2 -march=armv8-a -S, `\d{32}`, function rx__search)

PLACEHOLDER_ASM

## 6. Findings

PLACEHOLDER_FIND

## 7. The three standing questions

1. **Measurement regime: RELEVANT.** Whole search (find-all, 1 MiB, the subject in cache), throughput in ns/B,
   Mac M1 Max, gcc-16 16.2 `-O2 -march=armv8-a` and Apple clang 21 `-O2`, Darwin libc irrelevant (no libc call
   in any scan). A different regime flips decisions: the ratios depend on the regime's member density and run
   lengths (§6 names where), and a Zen 4 / Linux run is the verdict's box (D144 add. 1), not this one.
2. **Independent control: RELEVANT.** Every version and every timed binary is checked against python3 `re`
   (§3.2), which shares no source with the versions (the class is stated twice: `re`'s own `\d`/`\w`/bracket
   text, and the C side's member predicates); the oracle test is shown able to fail (mutants, §3.2). Every timed
   arm's match count is printed and must agree across arms in a cell (§4). The population: every grid cell is
   listed in render.sh, every arm in time.sh; no sampling.
3. **What moves on regeneration: NOT RELEVANT** to this study (no table, stamp or emitted byte of pcrec's moves);
   the study's own rendered artifacts move with pcrec's text (render.sh regenerates them; the B0 transplant is
   re-checked against the native D-hors text each time it is read, §2).

## 8. Open questions

PLACEHOLDER_OPEN
