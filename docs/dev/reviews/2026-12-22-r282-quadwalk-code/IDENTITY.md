# IDENTITY findings: quadwalk-code (r282)

## Findings

None. Every result a consumer reads is equal, by proof and by test. One internal difference exists and has no reader (held probe 3).

## PROBED-AND-HELD

1. COVER, proof read against src/gen/known.c. The step is a union over rows, so F(j) in F(j+1) carries to every later depth. At the depth where `kept` turns true `fresh` is still 0, so all of F(j+1) is scanned once with `mark` = j+1, the value F(j+1)'s members carry; only later depths skip rows. `next` aliasing `row` is safe: the loop bound is the old `nrow`, and the stamp keeps the array <= nv. `set[j-1]` is read after `kn_set_at` may have moved the array, from the copied cells. An old row cannot accept or have the view-gated newline (either ends the walk); `eolview` is sticky and read at arrival.
2. CLASS STEP. `clsmap` is onto 0..ncls-1 and numbered by first byte: `refine_by` (src/ir/dfa.c) is the only builder of a Dfa's map, so no class without a byte can add a row, and discovery order is unchanged until rows are kept.
3. ORDER. Kept rows sit in another order than BASE's. C10 is an all-rows test; C11 fills `ctx_after` from row 0 but passes only when all rows agree. The set cell at a BRANCH depth (`set[k]`) can differ (14 of 200,000 synthetic machines, bit 32); no code reads it: all readers of `cv->sets` stop at `exact_len` = k, or read `sets[0]` (C12), and k = 0 cannot branch (one row).
4. WIDTH, proof read against src/facts/kset.c. `width_succ` matches `wdrain` for all 10 NKinds; both drop out-of-range edges. Old "live past n" or a repeated frontier <=> a reachable cycle with a consuming state, accept or no accept, which is `width_max`'s return. A finite path has at most n consuming states, so the old `j > n` stop never cut a finite answer. An eating state inside a component of several states has its only edge inside it, so no case is missed. Unreached states get no edges and are skipped.
5. SCC. `pcrec_scc`'s body equals BASE's `cg_tarjan` except one comment word; the callgraph caller's arguments and buffer sizes are unchanged.
6. SYNTHETIC GRAPHS (IDENTITY/w/uw.c, uk.c: the dual tree's old and new functions called directly, ASan+UBSan). Width: 300,000 random NFAs, n to 400, all kinds, out-of-range edges, 0 differ (89,229 never match, 29,851 cannot accept but have a consuming cycle, 4,614 unbounded, 176,306 finite, deepest 38). This reaches the never-matching answer, which the coordinator's gen arms do not (w_never 0). Cover: 200,000 random machines with scan spans, self-loop edges, eol and end views, atom accepts: 0 differ in stop, k, eolview, row membership or sets below k (kept walks 60,634: accept 43,421, branch 16,089, view 1,124; k to 52, 118 rows). These are arbitrary graphs, not all buildable from a pattern.
   Controls: planted faults are seen: `kept` set on row count only (1,847 of 20,000), first fresh row's eol view skipped (1,394), consuming cycle ignored in `width_max` (2,288).
7. PATTERNS, dual compiler: 1,200 compiles, 0 DISAGREE. 870 default: scan chains hanging off a kept loop, eol/\Z/(?m)$ ends, \b \B and lookaround bodies, utf8, epsilon loops, empty classes. 249 and 81 with --emit-facts (the second -fno-scan-edge). Largest: 2,309 virtual states, 1,024 rows, k 121, NFA 1,005. Kept walks ending at VIEW: 30 per facts arm (`(?s:.*A.{1}$\n)`).
   NOT reached by a pattern: a scan chain under a kept loop behind a prefix (the cover was not asked there); the synthetic machines cover that graph shape.

## End

CRITIC COMPLETE
