## Findings

### COMPLEX-1 CONFIRMED. The cover walk is still quadratic on a loop of period 2 or more (speed; small)
Site: src/gen/known.c kn_walk, the `kept` test (kn_rows_kept, :193, :254). In BASE too: the subject cures period 1 only.
`kept` needs F(j) inside F(j+1). On a loop of p bytes the rows at depths j and j+1 are disjoint, so it is never set and every row is expanded at every depth: O(k * rows * ncls).
Repro: `(?:bc)*ac` x N, `kit/work.sh COMPLEX subject p/perN`:
| N | states | cover steps | insn base | insn subject |
|---|---|---|---|---|
| 256 | 514 | 66,048 | 623M | 399M |
| 512 | 1,026 | 263,168 | 1,693M | 799M |
| 1024 | 2,050 | 1,050,624 | 5,489M | 1,919M |
| 1360 | 2,722 | 1,852,320 | 9,419M | 2,881M |
Steps x4.0 per doubling, 680 per state at 1360. `(?:bcc)*acc`: 99,200 -> 395,008 (x4.0) at 256/512, 962,800 at 800.
Share (callgrind, inclusive): cc_width 6.4% at 512, 10.7% at 1024; at 1360 the walk's removal saves 12.8% of the compile (plant below). BASE at 1360: 67.7%. So the constant fell about 17 times, the order did not.
Cap that binds first: PCREC_ANCHORED_MAX_STATES. N=1365 still walks; N=2040 prints no cover record. Its effect starts below 4096 final states.
Fix, planted and measured (plants/COMPLEX-depths, about 45 lines, not a few): merge DEPTHS, not rows. A row first met at depth i and met again at j says S_j == S_i, and then S_(j+1) == S_(i+1): union-find on depths, each row expanded at first arrival, one re-met row carried so that C10 still declines. It replaces `kept`/`fresh`. Steps 1,023 / 2,047 / 4,095 / 5,439 at N = 256 / 512 / 1024 / 1360 (x2.0); 2,881M -> 2,514M insn at 1360. No loss on `.*a` x 1024 (1,706.5M vs 1,706.6M). C, rc, stderr and --emit-facts equal to the subject on 130 generated patterns (99 cover walks); that sample is small, the dual sweep should run before anyone lands it.
Judgement: the remaining cost is about 0.37G instructions at the largest shape found. Accepting it is reasonable; the comments then need the period-1 condition (COMPLEX-2).

### COMPLEX-2 CONFIRMED. The claim "each state once" is unconditional where it holds for period 1 only (doc / test reach); new
known.c's "THE KEPT ROWS" text is conditional and right. tests/resource/run_resource_tests.sh:1259 ("TWO WALKS EXPAND EACH STATE ONCE") is not, and all three cover cases there (`.*a`, `a*b`, `[0-9]*[a-z]`) have a one-byte loop. `(?:bc)*ac` x 512 would fail its own limit of 3 steps per state (256 measured). Also stale: docs/design/kit_notes/cover_cap.md:349 still says `kn_walk` steps 256 BYTES per row; it now steps one per byte class. State the condition, or add that case with COMPLEX-1's fix.

### COMPLEX-3 CONFIRMED. kn_liveness, beside the walk, is quadratic (speed; small); in BASE, unchanged
known.c:119, loop at `while (ns > 0)`: every popped state rescans all n states and up to ncls edges, O(n^2 * ncls). callgrind cc_anchored: 32.1M -> 128.2M insn at N=512 -> 1024 of COMPLEX-1's family (x4.0), 226M = 7.7% at 1360; 1.9% on `.*a` x 2040. Same cap as COMPLEX-1.
Fix, planted and measured (plants/COMPLEX-live, about 20 lines): reverse edges in CSR form, one visit. 2,881M -> 2,656M insn at 1360; `.*a` x 1024 1,706M -> 1,679M. Same 130-pattern equality. Cheapest real gain left here.

### COMPLEX-4 CONFIRMED. The width walk costs about twice BASE's on small finite lookaround bodies (speed; minor); new
kset.c width_max + src/ir/scc.c run on every walk, where BASE's frontier was one or two states wide. 64 x `(?!X[a-c]{1,200}z)` then `\w+`: pcrec_width_walk 5.24M -> 10.61M insn over the same 86 calls; whole compile 125.2M -> 130.4M (+4.1%). 60 x `(?=(?:ab|cd|ef){1,400}z)`: +1.7%. Linear, about 5M instructions: record it, no fix proposed.

## PROBED-AND-HELD

- Bounds by reading. pcrec_width_walk: O(NFA states + edges): wvisit keeps its marks (kset.c), width_max reads each edge once, pcrec_scc is Tarjan, O(V+E). kn_rows_alloc O(states + 256). Once `kept`, a row is expanded once. kn_rows_kept is O(rows) per depth, so it adds only a constant to an un-kept walk.
- Width growth: steps at most 2 per state in every record seen, largest n = 14,003 (`(?:ab|cd)?` x 2000, 28,002 steps). Larger literal patterns (to 120,000 bytes) printed no width record: they went to the VM or were refused first. The 131,072-state cap was NOT reached by a width walk.
- Period 1: `.*a` x 256/512/1024/2040: steps = states; 25,311M -> 5,632M insn at 2040. The rest is DFA construction (make_state_plain 60%).
- Many byte classes (`.*X`, 62 letters, to N=1024): subject below base at each size.
- A row that leaves at every depth (a long fixed chain beside the loops): 4 families tried, none reached the cover walk in that shape. By the code it would also defeat `kept`; SUSPECTED only, and COMPLEX-1's fix covers it.
- Sibling walks not changed: pcrec_kset_walk is capped by PCREC_PREFIX_K_MAX depths. pcrec_land_char stops at the first live character; its memo scan (land_mid) is quadratic in distinct mid-character frontiers. An alternation of 500/1000/2000 CJK letters under utf8 costs the same in both trees. That family grows x6.4 and x7.6 per doubling to 10.9G insn, 94% in src/core/cpset.c pcrec_cpset_add (at 1000): in BASE, outside this subject, worth its own row.
- Recursion and stack: pcrec_scc is iterative on arena arrays of n+1; no new recursion.
- Allocation: width_max + pcrec_scc take 12 ints and 1 byte per state (49 bytes), about 6.4 MB at 131,072 states. Sizes are size_t; `int ne` holds at most 2n, safe below 2^30 states. The memory stays in the arena until teardown, once per lookaround body.
- Peak RSS, base/subject KB on 7 patterns: within 336 KB, largest 190,596/190,832; `.*a` x 2040 117,252/117,588.
- Failed allocation: `ulimit -v` 22000/28000/34000/40000 KB on `(?:bc)*ac` x 1360: both trees refuse at the first three (rc 1, "out of memory compiling this pattern") and compile at the fourth. No new refusal or limit in any base/subject pair run.

Harness note: one command set `ulimit -v` outside kit/p. The wrapper could not fork, looped until I stopped it (task stop, my own task), and reset kit/count.COMPLEX from about 955 to 1. I did not edit the counter. True total is about 970, under the 1500 cap.

## End
CRITIC COMPLETE
