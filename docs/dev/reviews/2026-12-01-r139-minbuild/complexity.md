# CRITIC complexity — r139 minbuild

## Findings

### COMPLEXITY-1 — after B2, the dominant superlinear compile cost on variable-width chains is the width walk (pre-existing, not minimization)
CONFIRMED (measured; pre_existing — src/facts/kset.c is untouched by the subject). Severity: speed. Effort: separate row (a frontier-set walk, not this change). Blast radius: every pattern whose byte frontier widens with depth (variable-width repeat bodies: utf8 `(?:[a-z]|é){0,N}`, byte `(?:a|bc){0,N}`), default engine AND --engine=dfa.
- Repro: `kit.sh cpu subject -e utf8 --pattern '(?:[a-z]|é){0,N}'` (default engine): N=5000 0.57 s, N=10000 2.28 s (x4.0 per doubling), N=14000 4.31 s; `--engine=dfa` identical (0.61 / 2.26 / 3.51@12000 / 4.47@14000); N=17000+ refuses early (emit cap, 0.06 s). Byte family `(?:a|bc){0,N}`: 0.33 s -> 2.54 s per doubling. Load 12-16 on 16 cores.
- perf (subject, N=10000, --engine=dfa): wdrain 61 %, wclose 24 %, pcrec_width_walk 8 % = 93 % in `pcrec_width_walk` (src/facts/kset.c:415, called from src/facts/facts.c:420); minimization not visible (<1 %). The frontier `w.cur` at depth j holds every chain position in [j/2, j], so the walk is O(N) per step x O(N) steps = O(N^2); its `j > nfa->n` backstop (kset.c:452) bounds the steps, not the per-step width.
- BASE on the same pattern: 2.93 s / 10.86 s (Moore + the walk). So B2 removed the larger term and this walk is now what is left: at the largest reachable size (~16000) it extrapolates to ~5.8 s on the dev box, i.e. ~1.7x under the new K7_CPU=10 s and OVER it on ubuntubudu (2.3-2.6x slower). No tests/resource cell carries this shape, so nothing reds; the K7_CPU comment's claim "every cell this budget bounds" is true, but the claim "10 s is what the construction side alone would need" is not a statement about all patterns.
- Not a defect of the subject; reported because the brief asks what superlinear cost remains around minimization. Suggest a K/plan row, not a fix here.

### COMPLEXITY-2 — the 1 s witnesses catch Moore-class quadratics but sit AT the threshold for a cheap (1-compare) quadratic
CONFIRMED (measured with scratch-only variants, no sabotage row). Severity: maintenance (check design). Effort: small (a third witness or a larger-n/ratio check). Blast radius: tests/resource Section 1d's claim "has gone super-linear again (K25)" (run_resource_tests.sh:1186-1235).
- Two scratch variants of src/ir/partition.c, each linked as `gcc -O2 -std=gnu11 cli/main.c p_X.c build/libpcrec.a` into complexity/exp/, both answer-identical to SUBJECT (emitted C equal but for the -o basename):
  (a) `pcrec_partition_split` relabels by scanning all n positions per split (O(n) per split, the partition.c:92 loop widened) -> `[a-z]{0,30000}` 15.9/17.9/18.3 s, `(?:a|b){1,31000}` 10.7/11.2/11.2 s: CAUGHT, ~11-18x over.
  (b) `pcrec_partition_canon` finds each block's lowest element by scanning all n elements (O(n*nb), partition.c:112-117; nb = n on both witnesses) -> `[a-z]{0,30000}` 1.47/1.46/1.38 s, `(?:a|b){1,31000}` 0.91/1.00/0.95 s, load 14.5/16 (ratio ~0.9). One witness crosses 1 s by 1.4x, the other does NOT cross, and a quieter box would pass more.
- So the 1 s bound detects a regression whose per-pair cost is >= ~1.5-2 ns (Moore ~25 ns/pair: 22 s; the S3664 larger-half plant: 18.9/18.0 s), and is blind to a cheap whole-n^2 pass or anything n^2/k with k >= 2 (standalone: one n^2 compare pass at n=30001 = 0.17-0.23 s). The comment's "a regression to quadratic would cross" (and its 17.5x margin) is true of the algorithmic (smaller-half) regression S3664 models, not of quadratic housekeeping in canon/group_by_key/split.
- Fix shape (if wanted): a DOUBLING ratio rather than an absolute bound (time n=15000 and n=30000 and require ratio < ~3), or a third witness with the most blocks the table cap allows; the measurement noise at 0.05-0.1 s argues for repeats. Not a correctness issue.

### COMPLEXITY-3 — the budgets' comment figures run 1.4-1.7x low against this box's re-measure; every margin still holds
CONFIRMED (re-measure; doc). Severity: doc. Effort: trivial (restate with load noted). Blast radius: comments at tests/resource/run_resource_tests.sh:86-100 (K7_CPU), :1180-1200 (Section 1d), :425-431 (SIZECAP), :1052-1055.
Re-measured user+sys, `kit.sh cpu`, 3 repeats, nice, box shared (1-min load 8-16 on 16 cores, ratio 0.5-1.0, noted per row):
- Section 1d witnesses (comment: 0.06 / 0.04 s): `[a-z]{0,30000}` 0.09/0.10/0.11 s (L8.2); `(?:a|b){1,31000}` 0.07/0.07/0.07 s (L8.2). Margin to MINFAST_CPU=1 s: ~9x / ~14x here, ~3.5x / ~5.5x projected on ubuntubudu at 2.6x (comment says "16x ... still ~6x").
- Moore (BASE): 22.40/22.68/22.90 s and 14.98/15.78/15.82 s (comment 20.26/14.34, L8.5-12). S3664 plant: 18.66/19.30/18.91 s and 18.37/18.31/17.39 s (comment 17.53/17.80, L11.9-13.9). Consistent within load.
- K7_CPU cells (comment: slowest 0.43 s `a{65535} --engine=dfa`, 0.28 s auto fallback, minimization cells 0.02-0.12 s): `a{65535} --engine=dfa` 0.60/0.60/0.58 s (BASE 0.59, unchanged by the subject); auto `a{65535}` 0.41/0.40/0.41 (BASE 0.37); `a{20000}` 0.32 x3; `a{65535}` Section 1 0.35-0.39; minimization cells: a{0,25000} 0.07-0.08, a{0,20000} 0.05-0.07, [a-z]{0,30000} 0.09-0.11, K59PREMUL a{5,25000} 0.14-0.18, sizecap (?:[a-z][0-9]){1,13000} refuse 0.13-0.16 / raise 0.09, (a|b){5,30000} refuse 0.11-0.12 / raise 0.10-0.11, size-rung (a|b){1,30000} 0.09-0.11, PFD (\p{Xwd})\b 0.14-0.16; the rest 0.00-0.02. Slowest 0.60 s -> 16.7x under 10 s here, ~6.4x on ubuntubudu, ~3x under a further 2x -j inflation (comment: 23x / 9x / 4x). Same BASE cells: a{0,25000} 16.25, a{0,20000} 10.04, [a-z]{0,30000} 22.36, sizecap rows 12.98/13.10/15.83/15.84, K59PREMUL 10.68, size-rung 15.34 s: the 45 s and 180 s budgets were really pricing Moore, as the comment says.
- Not re-measured: the FPPAT cell runs the lowered-cap REFCAP compiler the suite builds itself (a whole-tree build, out of this lens's no-make rule); my approximation (same flags + `--max-emit-bytes=100000` on SUBJECT) refuses at 0.00 s.
- The 1 s bound vs contention: watchdog polls /proc ticks every 0.2 s (scripts/watchdog:416), and the load guard only reclassifies at 1-min-load/nproc > 2.0, so a single `make -j<nproc>` beside the suite (ratio ~1) is NOT excused. Worst case I can construct: ubuntubudu 2.6x x D45's >2x inflation x 0.11 s = ~0.57 s, still under 1 s (~1.75x). Holds, thinly; worth stating in the comment instead of "16x".

### COMPLEXITY-4 — the kept rebuild's first-occurrence renumbering is now the identity
SUSPECTED-by-reading (confirm: assert `seq[k] == k` under the dual tree over the corpus). Severity: maintenance (nit; O(n), not a cost). Effort: trivial. Blast radius: src/opt/minimize.c:122-129 and every `seq[part[...]]` read below it.
- `pcrec_refine_coarsest` returns `pcrec_partition_canon`'s numbering (partition.c:109-126, clause (e)): blocks ranked by their LOWEST element. An ascending scan over i meets each block first at its lowest element, in increasing rank order, so the "renumber classes by first occurrence" pass (minimize.c:127-129) always produces seq[k] = k. The indirection (one n-int array, one pass, and `seq[part[x]]` at 8 sites) is dead weight that a reader must re-derive; either delete it and read `part[]` directly, or keep it with a comment that it is the identity under clause (e).

## PROBED-AND-HELD


**(1) Loop bounds, from the code (SUBJECT a94006015).** n = DFA states, ncls = byte classes, natoms <= PCREC_MAX_CTX_ATOMS, m = transitions (<= n*ncls + 2n).
- partition.c:46-50 init O(n); :58-68 mark O(1) (idempotent, clause (c)); :75-95 split: per touched block O(1) + the relabel loop :92 over the SMALLER part only (:83, tie -> marked) => each element relabelled O(log n) times over a partition's life; :101 refine_by O(k) + split; :111-124 canon O(n + nb) (each block's members scanned once at :114, once at :122); :133-151 group_by_key O(n + nkey).
- pcrec_refine_coarsest :173-193 O(n + m + ninit + nlabel) (counting sorts, adjacency by head); main loop :199-213 is [Val12]'s: every initial cord is processed once (O(m)), a later cord is processed only as the smaller split part, so each transition is marked at :201 O(log m) times; blocks: all initial but block 0, then smaller parts, so each state's in-list is walked at :205-208 O(log n) times => O(m log m) total. No superlinear term in a user-controlled size.
- minimize.c accept_partition :69-74 O(8 * natoms * n) plus its refine_by calls (linear); transition build :100-101 + :106-113 O(n * ncls), m <= n*ncls + 2n; rebuild :127-172 O(n * (ncls + natoms)). Memory: ~11 ints per transition (tail/label/head 3, cord partition 7, adj 1) + ~9n; held: maxrss SUBJECT vs BASE equal within 2 % on every family incl. a 256-class dense chain at the table cap (N=15: 67.2 MB vs 68.5 MB), because the table cap (>7812 states at 256 classes) bounds m near 2M.

**(1) Measured scaling, user+sys, ratio per doubling (SUBJECT 2 repeats / BASE 1), --engine=dfa, load 12-16 / 16 cores:**
| family | sizes | SUBJECT s | ratio | BASE s | ratio |
|---|---|---|---|---|---|
| a{0,N} | 7500/15000/30000 (n=N+1) | 0.015/0.04/0.10 | 2.7, 2.5 | 1.36/5.57/22.12 | 4.1, 4.0 |
| [a-z]{0,N} | same | 0.01/0.05/0.095 | ~2 | 1.31/5.40/21.95 | 4.1, 4.1 |
| (?:a\|b){1,N} | 7750/15500/31000 | 0.01/0.035/0.07 | ~2 | 0.97/4.01/15.85 | 4.1, 4.0 |
| MERGING ^(?:a{N}\|a{1.5N})*$ (+caps raised) | N=2000/4000/8000, n=6002->3003 ... 24002->12003 | 0.02/0.06/0.135 | 3, 2.2 | 0.21/0.84/3.26 | 4.0, 3.9 |
| 63 classes (62-char literal){0,N} | N=120/240/480 (n~7.4k..30k) | 0.345/0.68/1.18 | 2.0, 1.7 | 20.31/>60 (killed)/>60 | - |
| \b[a-z]{0,N}\b (natoms=2) | 7500/15000/30000 | 0.055/0.155/0.29 | 2.8, 1.9 | 1.57/6.32/25.58 | 4.0, 4.0 |
| (?m)^[a-z]{0,N}$ (+goto cap raised) | 1500/3000/6000 | 0.035/0.065/0.125 | ~1.9 | 0.14/0.46/1.96 | 3.3, 4.3 |
| -e utf8 (?:[a-z]\|é){0,N} | 5000/10000 | 0.60/2.26 | 3.8 (width walk, COMPLEXITY-1) | 2.25/9.95 | 4.4 |
| 256 classes (\x01..\xff){0,N} | N=7/15 | 0.70/1.73 | 2.5 (cc_anchored in src/gen/known.c:257 = 44 %, minimization <2 %) | N=15: 28.25 | - |
Every BASE family is ~4x per doubling (Moore); every SUBJECT minimization family is ~2x (n log n + cache). Reach/identity checked with the `dual` tree (R139_COUNT, `R139 MINDUAL MISMATCH` never printed) on a{0,7500}, [a-z]{0,7500}, (?:a|b){1,7750}, the merging family at N=2000/4000, wordb 7500, mline 6000, utf8 10000, plus 15 small shapes (n=3..1680, nparts 3..1640): primitive count == Moore count on all. perf on [a-z]{0,30000}: dfa.c's eqclasses `refine_by` (src/ir/dfa.c:122, O(256 * NFA states), linear) 38 %, subset construction ~20 %, all minimization symbols ~18 % of ~0.1 s.

**(2) Witness questions, held:** both witnesses cross 1 s by 15-22x on BASE and 17-19x on plant:S3664 (above); a future lower state cap (PCREC_MAX_DFA_STATES_TABLE 32000) turns the `--engine=dfa` witness into an rc=1 refusal, which minfast_case's `*)` arm reports as `bad` (loud, not vacuous); a future change that skips minimization on these chains is caught only by S3664 in the mech battery, as the comment says. Sizes reached: n = 3 .. 31001 states, ncls 2 .. 256, natoms 1 .. 2. Compiles used: ~330 of 1,500.

CRITIC COMPLETE
