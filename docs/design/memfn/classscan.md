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

Commands (scratch `$S` = `/var/tmp/pcrec-claude/scratch/classscan`, `$C` = `docs/design/memfn/classscan`):
`python3 -I $C/oracle_gen.py $S/cases.bin 1`; `gcc-16 -O2 -march=armv8-a -I$C -o $S/oracle_test $C/oracle_test.c &&
$S/oracle_test $S/cases.bin` (output `classscan/oracle_run.txt`).

- **Population**: classes `\d`, `[0-9a-f]`, `\w`, a 1-member (`[\x80]`, a high byte), a 255-member (`[^\x00]`)
  and the empty class (`[^\x00-\xff]`); K = 1..70, 100, 256, 1000; inputs random at member densities 0.5, 0.9,
  0.99, 1.0, run-boundary adversarial (runs of K-3..K+1 at the start, the middle and the end), near-miss (runs of
  K-1, half with one K run planted), a single run exactly at the start / at the end / alone; pos at 0, 1, n,
  n-K, n-K+/-1, random, and every sampled run start -1, +0, +1, +2, +K/2 (pos INSIDE a run: the back walk must not
  cross it). **390,195 cases.**
- **Oracle**: python3 `re`, `re.compile(rb'CLASS{K}').search(buf, pos)`; the C side's class bitmap comes from its
  own member predicates (oracle_test.c `member()`), not from the `re` text.
- **Over-read**: every case runs twice per version, the subject's last byte against a `PROT_NONE` page and its
  first byte just after one (mmap guard pages): **3,901,950 version runs (A B C C2 REF x 2 layouts), 0
  mismatches, no fault** (gcc-16 -O2 -march=armv8-a; Apple clang -O2 the same). AddressSanitizer: `gcc -O1 -g
  -fsanitize=address` (Apple clang 21; gcc-16's ASan hangs at exit on this host, K54) with `CS_HEAP=1` (each case
  an exact-size malloc copy): **3,901,950 runs, 0 mismatches, no report**.
- **The test can fail** (`$C/mutants.sh $S/cases.bin $S`, output `classscan/mutants_run.txt`): 10 one-line mutants
  of classscan.h, **9 killed, 1 equivalent**: B's miss jump +1 (14,111 mismatches), C's stride K-14 (1,685), C's
  back walk below p (29,800), C without the `r > last` guard (a guard-page FAULT; under ASan a fault too), C's
  forward confirm skipped (31,861), C2's lane +1 (37,091), C2's FIRST failing lane for the last (14,008), B's and
  C2's remembered bound one too far (19,625; 6,058). EQUIVALENT: B without `g = p` on a miss jump (after the jump
  g <= e < p, so max(g, p) = p either way). (The first mutant run compiled the unmutated header, because a quoted
  `#include` searches the source's own directory first; every mutant then SURVIVED, which exposed it; the script
  builds a copy beside each mutant header.)
- **The timed binaries themselves** (`$C/artcheck_all.sh $S/r g16|clang $S/cases.bin`, outputs
  `classscan/artcheck_g16.txt`, `artcheck_clang.txt`): every arm of every grid cell as compiled for timing
  (rendered A, DFLT, native D-hors, B0 transplant, B, BT, C, CT, C2, REF, neon_v's `on` and `neon2`) against the
  cases of its class and K, both guard layouts: **62 binaries per compiler, 0 failing** (e.g. `\d{32}`: 1,050
  cases x 2 each).

## 4. Timings

### 4.1 Method

- **Arms per cell**: DFLT (default render), A (rendered cover, D-hors denied), HORS (native D-hors, h32 and w40),
  B0 (D-hors transplanted), B, C, C2, REF (`cs_REF`), and at `\d{32}` neon_v's own `neon2`. At h32 and w40 also
  **BT/CT**: B and C with a 256-byte membership table for `CS_IN` (the DFA's own `scan1[]` spelling) instead of
  pcrec's multi-range predicate (§6 says why).
- **Driver** `classscan/csdrv.c`: find-all over a 1 MiB subject (where a regime has no match this is one
  find-first call, as neon_v's `drv.c`); each repetition loops until >= 50 ms; 7 repetitions; median ns/B with min
  and max; the match count is printed and agrees across every arm of every (cell, regime) (tables.py checks it).
- **Regimes**: `rand` (uniform bytes), `eng` and `dlog` and `nmi_short` (neon_v drv.c's generators byte for byte,
  srand(7)), `hitdense` (class-member runs of K..2K bytes, one space after each: about n / 1.5K matches),
  `nearmiss` (runs of exactly K-1 members, one space after each: no match; A's worst case, a verify of K-2 bytes
  per start).
- **Build**: `$C/render.sh /Users/claude/pcrec/worktrees/classscan $S/r` (pcrec at f7a55c08c, gcc-16 build),
  `$C/build.sh $S/r gcc-16 g16` (`-O2 -march=armv8-a`), `$C/build.sh $S/r gcc clang` (Apple clang 21, `-O2`); the
  scan is inlined into rx__search exactly as in the rendered artifact (every arm `-Dmain=genmain -c`, then linked
  with the driver).
- **Runs** (under the Mac suite lock, `owner classscan`, 22:16-22:23): `$C/time.sh $S/r g16 1 premise`,
  `$C/time.sh $S/r g16 1 grid`, `... g16 2 grid`, `... clang 1 grid`; `python3 -I $C/tables.py out/grid_g16_1.txt
  out/grid_g16_2.txt out/grid_clang_1.txt` (all in `classscan/out/`). Load (`uptime`, 1-minute) 2.43 -> 2.82 ->
  2.78 across the batches, at this box's idle floor (neon_v §13 recorded 3.2-3.9); no batch LOAD-SUSPECT. gcc-16
  round 1 vs round 2: the median |change| of a ratio to A is **0.3 %**; the worst is DFLT `\d{32}` nearmiss 11 %
  (its own spread, max/min, was 6 % in round 1), every other ratio within 6 %. Round 1's `\d{32}` absolute numbers
  ran about 5 % slow in every arm (A 0.678 vs the premise's 0.643); ratios to A held, round 2's absolutes matched
  the premise. The tables are gcc-16 round 2.

### 4.2 The premise (neon_v §13 item 9 reproduced; STOP RULE not met)

`$C/time.sh $S/r g16 1 premise` (output `out/premise1.txt`), neon_v's own `drv.c` on neon_v's own `dig_on.c` and
`dig_neon2.c`, rebuilt here: ns/B, median of 7.

| arm | rand | eng | dlog | nmi_short |
|---|---|---|---|---|
| `on` (here / neon_v r1) | 0.6431 / 0.6394 | 0.7356 / 0.7323 | 2.667 / 2.535 | 4.077 / 4.072 |
| `neon2` (here / neon_v r1) | 0.7255 / 0.7207 | 0.8274 / 0.8242 | 2.306 / 2.214 | 3.771 / 3.758 |
| ratio neon2/on (here / neon_v) | **1.128** / 1.127 | **1.125** / 1.126 | 0.865 / 0.871 | 0.925 / 0.922 |

The +13 % scan-site loss reproduces to 0.1 point. (This run's `on` dlog median was noisy, max 2.95; csdrv's
re-run 2.553.) This study's own driver reproduces it on the same objects and on the study's arms: `csdrv` `on`
0.6429, rendered A 0.6435, `neon2` 0.7238, `cs_REF` 0.7274 (rand); the same agreement within 0.6 % in eng and dlog.
(In nmi_short `cs_REF` read 3.96 against `neon2`'s 3.87, both with wide max; in the grid rounds they agree within
0.3 %.)

### 4.3 The headline: `\d{32}` (gcc-16, round 2; ns/B, ratio to A)

| regime | A (today) | B (scalar jump) | C (NEON stride) | REFERENCE (`neon2`) | B0 (D-hors) | C2 |
|---|---|---|---|---|---|---|
| rand | 0.643 (1) | **0.0219 (0.034)** | 0.0324 (0.050) | 0.724 (1.12) | 0.109 (0.17) | 0.273 (0.42) |
| eng | 0.739 (1) | **0.0238 (0.032)** | 0.0324 (0.044) | 0.828 (1.12) | 0.114 (0.15) | 0.274 (0.37) |
| dlog | 2.546 (1) | 0.171 (0.067) | **0.0324 (0.013)** | 2.218 (0.87) | 0.331 (0.13) | 0.280 (0.11) |
| nmi_short | 4.067 (1) | 0.215 (0.053) | **0.0324 (0.008)** | 3.762 (0.92) | 0.449 (0.11) | 0.280 (0.069) |
| hitdense (22,055 matches/MiB) | 1.638 (1) | 0.476 (0.29) | 0.564 (0.34) | 0.666 (0.41) | 1.889 (**1.15**) | **0.325 (0.20)** |
| nearmiss (runs of 31) | 4.00 (1) | **0.0163 (0.004)** | 0.131 (0.033) | 1.158 (0.29) | 0.097 (0.024) | 0.271 (0.068) |

Apple clang 21 (`-O2`), the same cell: A rand 0.600, B 0.0266 (0.044), C 0.0367 (0.061), REF 1.03, B0 0.18; dlog
B 0.072, C 0.017; hitdense B 0.164, C 0.167, C2 0.135, REF 0.301, B0 1.10; nearmiss B 0.0064, C 0.045. **Under
clang the REFERENCE loss is 3 %, not 13 %** (rand 1.03, eng 1.03): the loss is gcc-16's, as F-5 suspected.

### 4.4 The grid (gcc-16, round 2; ratio to A; A's ns/B in brackets)

Every number: `out/tables.txt` (`## g16 r2`), with the medians in ns/B; clang's in `## clang r1`.

| cell | regime | A [ns/B] | DFLT | B0 | B | C | C2 | REF |
|---|---|---|---|---|---|---|---|---|
| `\d{16}` | rand | [0.642] | 1.00 | 0.34 | **0.069** | 0.87 | 0.82 | (= A's verify) |
| | eng | [0.735] | 1.00 | 0.31 | **0.068** | 0.76 | 0.72 | |
| | dlog | [2.54] | 1.00 | 0.26 | **0.15** | 0.22 | 0.22 | |
| | hitdense | [1.13] | 1.00 | 1.24 | 0.56 | 0.62 | **0.42** | |
| | nearmiss | [2.45] | 1.00 | 0.079 | **0.013** | 0.23 | 0.21 | |
| `\d{20}` | rand | [0.651] | 1.00 | 0.27 | **0.054** | 0.17 | 0.67 | 1.11 |
| | eng | [0.746] | 1.00 | 0.24 | **0.053** | 0.15 | 0.58 | 1.11 |
| | dlog | [2.55] | 1.00 | 0.21 | 0.11 | **0.044** | 0.18 | 0.87 |
| | hitdense | [1.15] | 1.00 | 1.24 | 0.48 | 0.54 | **0.44** | 0.57 |
| | nearmiss | [2.67] | 1.00 | 0.058 | **0.0098** | 0.042 | 0.17 | 0.39 |
| `\d{64}` | rand | [0.643] | 1.07 | 0.085 | 0.018 | **0.018** | 0.21 | 1.46 |
| | eng | [0.739] | 1.10 | 0.078 | 0.017 | **0.016** | 0.19 | 1.43 |
| | dlog | [2.55] | 0.85 | 0.064 | 0.030 | **0.0044** | 0.054 | 0.96 |
| | hitdense | [2.91] | 0.19 | 1.06 | 0.13 | 0.088 | **0.062** | 0.27 |
| | nearmiss | [8.63] | 0.052 | 0.0056 | **0.0012** | 0.0093 | 0.016 | 0.24 |
| `\d{1000}` | rand | [0.641] | 1.07 | 0.053 | **0.0009** | **0.0009** | 0.017 | 1.42 |
| | eng | [0.732] | 1.09 | 0.047 | **0.0008** | **0.0008** | 0.015 | 1.38 |
| | dlog | [2.55] | 0.85 | 0.026 | 0.0005 | **0.0002** | 0.0039 | 0.94 |
| | hitdense | [46.7] | 0.0094 | 0.50 | 0.0065 | **0.0009** | 0.0010 | 0.10 |
| | nearmiss | [224] | 0.0020 | 0.28 | **0.000002** | 0.0001 | 0.00004 | 0.098 |
| `[0-9a-f]{32}` | rand | [1.01] | 0.115 | 0.115 (HORS 0.115) | 0.031 (BT 0.025) | 0.032 | 0.27 | 1.07 |
| | eng | [4.17] | 0.093 | 0.093 | 0.046 (BT 0.043) | **0.0078** | 0.067 | 0.93 |
| | dlog | [4.02] | 0.118 | 0.118 | 0.055 (BT 0.059) | **0.0080** | 0.070 | 0.81 |
| | hitdense | [3.81] | 1.05 | 1.05 | 0.163 (BT 0.124) | 0.160 (CT 0.143) | **0.087** | 0.19 |
| | nearmiss | [6.83] | 0.014 | 0.014 | 0.0030 (BT **0.0017**) | 0.026 | 0.040 | 0.19 |
| `\w{40}` | rand | [3.06] | 0.73 | 0.055 (HORS 0.056) | 0.028 (BT 0.021) | **0.0072** | 0.072 | 0.81 |
| | eng | [4.95] | 0.43 | 0.148 | 0.060 (BT 0.048) | **0.0065** | 0.049 | 0.53 |
| | dlog | [4.16] | 0.37 | 0.157 | 0.070 (BT 0.053) | **0.0053** | 0.056 | 0.50 |
| | hitdense | [13.9] | **0.045** | 0.99 | 0.166 (BT 0.030) | 0.076 (CT 0.029) | **0.022** | 0.057 |
| | nearmiss | [56.9] | 0.0078 | 0.0014 | 0.00034 (BT **0.00018**) | 0.018 (CT 0.0025) | 0.0038 | 0.026 |

DFLT is today's DEFAULT: at `\d{16..32}` it IS A; at `\d{64}`, `\d{1000}`, `\w{40}` the DFA run counter (not a
cover site at width 32); at `[0-9a-f]{32}` D-hors. So **the honest "today" column at `\d{64}`/`\d{1000}`/`\w{40}`
is DFLT, not A**: there the bars to beat are 0.44 ns/B (`\d{64}` nearmiss), 0.56 (`\d{64}` hitdense), 0.44
(`\d{1000}` hitdense), 0.62 (`\w{40}` hitdense), 2.2 (`\w{40}` rand).

## 5. The hot loops in instructions (gcc-16 -O2 -march=armv8-a -S, `\d{32}`, function rx__search)

Per SKIPPED byte on a miss path, the instructions and what the next iteration's address depends on (outputs
`classscan/out/*_d32.rx__search.s`; command: `gcc-16 -O2 -march=armv8-a -w -Dmain=genmain -I$S/r -S
$S/r/<arm>_d32.c`):

| arm | the miss loop | instructions per skipped byte | the next address depends on | measured per probe (rand) |
|---|---|---|---|---|
| A | `ldrb; sub; and; cmp; bls; add; cmp; bcc` | 8 per byte | the index +1 (no load) | 0.64 ns/B |
| B0 | `ldrb; sub; and; cmp; bhi` then `ldrb [sh, w5]; add; add; cmp; bcc` | 10 per 32 bytes (0.31) | the LOADED byte, through `sh[b]` (two dependent loads per probe) | 3.5 ns per 32 B |
| B | `add; ldrb; sub; and; cmp; bhi` then `add; mov; cmp; bcc` | 10 per 32 bytes (0.31) | the index + 32 (no load: the probe only steers a predicted branch) | 0.70 ns per 32 B |
| C | `add; ldr q; ushr; and; tbl; tbl; cmtst; uminv; umov; cmp; bne` then `add; cmp; bcc` | 14 per 17 bytes (0.82) | the index + 17 (no load) | 0.55 ns per 17 B |
| C2 | the block (`ldr q; ushr; and; tbl; tbl; cmtst; not; shrn; umov; cbnz`, and one table re-load `ldr q29` per block, not hoisted) then `clz; mov; sub; add; lsr; add` and the window setup | about 22 per window | the LOADED bytes, through `clz` of the lane mask | 8.7 ns per 32 B |

**The deciding fact is the dependence, not the count.** B and B0 execute the same 10 instructions per probe and
differ 5x (0.0219 vs 0.109 ns/B): B's next probe address is `p + K`, known before the probe's load returns, so the
core runs probes ahead under branch prediction; B0's is `c + sh[s[c+K-1]]`, a load feeding a load feeding the
next load (about 11 cycles a probe). C2 has the same defect at a higher latency (the whole NEON chain plus `clz`,
about 28 cycles a window): its exact restart (the lane) costs more than the bytes it saves except where windows
hit (hitdense, where it is the fastest arm). C's miss stride is a constant, like B's.

## 6. Findings

Every ratio below is gcc-16 round 2 unless named; clang agrees in direction everywhere (`out/tables.txt`).

**F-1. The jump pays, by one to three orders of magnitude, wherever windows mostly MISS** (rand, eng, nearmiss,
and dlog/nmi_short): at `\d{32}` B is 0.004-0.067 of A and C 0.008-0.050; at K 1000 both are at most 0.001 of A.
It also beats today's DFA run counter (DFLT) at K 64 and 1000 in every regime (`\d{1000}` rand: B 0.0006 vs DFLT
0.685 ns/B).

**F-2. Where the jump does NOT pay** (the regimes named):
- **hit-dense, against the DFA run counter, with pcrec's multi-range predicate**: `\w{40}` hitdense B 2.31 ns/B vs
  DFLT 0.62 (**B 3.7x SLOWER**), C 1.06 (1.7x slower). The predicate `(x>=48&&x<=57)||(x>=65&&x<=90)||x==95||...`
  takes a data-dependent branch per byte in B's backward walk and C's byte tails; with a 256-byte table (BT/CT)
  B is 0.41 and C 0.40 (both 1.5x FASTER than DFLT). C2 (0.31) wins either way. So the jump pays at hit-dense only
  with a branch-free membership test; at `\d` (one range) the predicate is fine (`\d{64}` B 0.39 vs DFLT 0.56).
- **hit-dense, for D-hors (B0)**: B0 is SLOWER than A at every hit-dense cell (`\d{16}` 1.24, `\d{20}` 1.24,
  `\d{32}` 1.15, `\d{64}` 1.06, h32 1.05 = today's default there; clang 1.07-1.19): a hit probe verifies front to
  back and then steps ONE byte, re-reading the run. B's resume past the rightmost failure is what removes it
  (`\d{32}` hitdense B 0.29 of A).
- **short K for C**: C's stride is K-15, so at K 16 it is 1 (C 0.87 of A at `\d{16}` rand, and 12x B's time); at
  K 20 the stride 5 still loses to B in rand/eng/nearmiss (C 0.17 vs B 0.054 of A). **C pays only from about
  K 32.**
- **the gains shrink at hit-dense**: at `\d{32}` the best arm is 0.20 of A (C2), against 0.004-0.07 elsewhere; the
  scan's own work there is the matches.

**F-3. B alone closes the scan-site gap, with a wide margin.** The gap: REFERENCE (`neon2`) is 1.12 of A in rand
and eng (premise reproduced, §4.2). B is 0.034 / 0.032 of A there, so 33-35x faster than REFERENCE, and B beats
REFERENCE in every `\d{32}` regime (hitdense 0.476 vs 0.666 ns/B, the closest). With no SIMD.

**F-4. C does NOT beat B across the board: D147's bar is met by regime, not by site.** At `\d{32}`: C wins dlog
(5.3x faster than B) and nmi_short (6.6x); C LOSES rand (1.48x slower), eng (1.36x), hitdense (1.19x) and nearmiss
(**8.0x**). At h32/w40 C wins every regime but hitdense/nearmiss (CT vs BT: h32 hitdense 0.543 vs 0.471; w40
nearmiss 0.144 vs 0.010). C's advantage is one question: how often does the probe byte HIT when the window
fails? B's single-byte probe hits whenever the window's last byte is a member (dlog, nmi_short, English text for
a common class) and then walks back byte by byte; C's 16-byte block fails on any non-member in the last 16, so
it jumps K-15 there. Where members are rare (rand, eng for `\d`) or windows fail early in the run (nearmiss), B's
longer stride K and cheaper probe win. Under D147 (SIMD must beat the CURRENT best scalar layer at real sites),
**C as specified would not be accepted against B**: it loses real-site cells (`\d{32}` rand, eng). A hybrid (B's
byte probe first; on a probe HIT, C's block test of the window's last 16 before the backward walk) would keep B's
miss path and take C's dlog/nmi_short wins; NOT built or measured here (§8 Q-1).

**F-5. C2 (optional)**: the fastest arm at hit-dense in every cell (`\d{32}` 0.20 of A, w40 0.022), the slowest
jumping arm elsewhere (`\d{32}` rand 0.42 of A, 12x B), because its restart depends on loaded data (§5).

**F-6. D-hors (B0) vs B**, at the cells where D-hors fires today (h32; w40 at width 4095): B is 3.7x (h32 rand),
2.0x (eng), 2.2x (dlog), 6.5x (hitdense), 4.8x (nearmiss) faster than the kit's D-hors; BT more. D-hors's
`sh[]` table buys nothing for a class run (every member shifts 1, every non-member K) and costs the dependent
load (§5). **D-hors's HORS_MIN gate keeps it off `\d`**, yet B (and B0) win at `\d` too: the rare-set case is
B's BEST case (the probe misses almost always). So a B row would not inherit HORS_MIN: the measured gate for B
vs A is "none" (B is at most 0.56 of A in every cell and regime, both compilers).

**F-7. The delegation question.** R-4 (a): `\d{32}` is the kit's COVER site (the window family's E-find; the scan
statement `scan_position = ({ ... });` is the kit's text). Every version here replaced ONLY that statement and
read only what the site already states: the window's K positions and their sets (all equal: a class run), `pos`
(`scan_position` on entry), n, and the leftmost contract (return the start, or `subject_length`). So B, C, C2 are
KIT ROW changes (a new E-find renderer under the window family, beside D-hors), with **no pcrec request**: no new
term, no placement change. Two facts the kit would need and already has: (1) that every window position holds the
SAME set (B's miss jump K and C's block test rely on it; for a window whose positions differ, B's backward walk
generalizes but the miss jump is the Horspool shift of the probe byte, D-hors's own table); (2) the cover's
leftmost contract with `pos` as a hard lower bound (the back walk stops at `p >= pos`, §3.1). The only pcrec-side
fact the study touches is the C15 `width-limit`: at `\w{40}`, `\d{64}`, `\d{1000}` the cover does not take the site
at the default width 32, so a kit row there reaches nothing until main widens it; and there the incumbent is the DFA
run counter (DFLT), which B/C beat everywhere except `\w{40}` hitdense with the range predicate (F-2). That is
main's decision (the cover width), not a request this study makes.

**F-8. Membership spelling matters to the jumping forms**: for a multi-range class the scalar walk wants a table
(BT/CT), as the DFA's run counter already uses (`rx_forward_scan1[]`); for one range (`\d`) pcrec's range test is
as good. A kit B row would pick the spelling by the class's range count.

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

- **Q-1 (kit)**: the hybrid of F-4 (B's byte probe; on a probe hit, C's 16-byte block test of the window end before
  the backward walk). Recommendation: measure it before any C row, since C alone loses real-site cells to B.
  Trigger: a kit lane building a B row.
- **Q-2 (kit)**: is B's win kept at a window whose positions hold DIFFERENT sets (B's miss jump becomes the probe
  byte's Horspool shift, a table again, and the dependent load of §5 returns)? Recommendation: keep B to uniform
  class runs until measured.
- **Q-3 (main)**: the C15 `width-limit` (32) keeps `\w{40}`, `\d{64}`, `\d{1000}` off the cover site, where B/C
  beat the DFA run counter by 2-1000x except hit-dense `\w{40}` with the range predicate. Whether to widen it is
  main's (cover_cap.md); this study only reports the cells.
- **Q-4 (Linux)**: every number here is the Mac's. The dependent-load argument (§5) is microarchitectural; Zen 4
  should show the same ORDER (B >> B0 on miss paths) but not these factors. Verdicts: the bench's box (D144 add. 1).
- **Q-5 (kit)**: C2's table re-load per block (gcc-16 did not hoist `ldr q29`, as neon_v SOUND-1 saw at K >= 33)
  costs it at every window; a C2 with the restart computed off the critical path (e.g. B's constant jump first,
  the lane mask only on a hit) was not tried.

## Caveat added 2026-12-10 (kit manager, at the owner's request)

The owner, verbatim: "For the table lookups vs range: make sure you note that's Mac measurements because that kind of detail might not hold on i86". Every finding here about the class-membership spelling (the 256-byte table against pcrec's range predicate, and the \w{40} hit-dense reversal) was measured on the Mac (M1 Max, aarch64; gcc-16 and Apple clang). It is directional ONLY and may not hold on x86. It is an open choice until the Linux dev box (Zen 4) measures it (R-52, class_jump.md's measurement plan).
