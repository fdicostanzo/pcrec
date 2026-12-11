# CRITIC fact: u3bb (r208)

## Findings

### FACT-1 CONFIRMED (speed/cost; design) — the walk's up-front charge declines in-budget primed machines whose fact very likely holds; the lever loses the admitted NEXT row
- Site: src/ir/dfa.c `pcrec_dfa_s0_fresh` (lane/u3bb c935b3e90, the lines `const long long space = (long long)d->n * nrow * nlast;` and `if (space + nrow * 256 > limit) return false;`).
- The charge is the FULL product states x rows x (classes+1), computed before walking. On a product machine the forward state and the priming row grow together (the state carries the checker tuple), so the charge is ~quadratic in the machine, while the REACHABLE configuration set is near-linear (state mostly determines row).
- Repro (SUBJECT lever, default budgets): `PCREC_DFA_BUILD_TRACE=1 worktrees/crit-u3bb/build/pcrec-harness --harness=product --features all -p rx -o X.c --pattern '(?<=[^a]{N})aYZQW|(?<=[^b]{N})bYZQW|(?<=[^c]{N})cYZQW'`:
  N=6: priming 280 rows, search minimized=497 ncell=8, `s0_fresh=1`, RX_DFA_PREFILTER "handoff" (K 0).
  N=7: priming 428 rows, search minimized=753 ncell=8 (6,024 cells, well inside the 16,384 cells budget), `s0_fresh=0`, RX_DFA_PREFILTER "none". Charge 753 x 428 x 9 = 2.90M > 2,000,000 (PCREC_MAX_TABLE_ENTRIES), so the walk never ran.
  BASE lever: "none" at both N (so this is a missed admission, not a regression; answers unaffected).
  The same happens without a NEXT row in the brief's family: `(?<=[^a]{8})a|(?<=[^b]{8})b|(?<=[^c]{8})c|d` has 622 states, 621 rows, 5 cells, so the charge is 2.32M: `s0_fresh=0` by budget alone (N<=7: 1).
- Expected: "fact holds" on these machines (the family is uniform in N; N<=6 holds), or at least a decline whose reason can be told apart. Observed: `s0_fresh=0`, which the trace prints for a real FAIL too (dfamemo.c `build_trace`: one field, `s0_fresh=0|1`), so nobody can tell a budget decline from a hazard (cost-only, observability).
- Fix shape (class: a size guard that charges the cross product of two correlated dimensions instead of the work done). Charge the configurations as the BFS interns them (accumulate `qn`, stop at the limit -> FALSE) and keep the start enumeration's rows x 256; trace `s0_fresh=0|1|budget`. Sibling sites: grep `space + ` / up-front products in dfa.c. The letter's S0F_SPACE_MAX (32M, product_check.c) has the same up-front shape.
- Effort: small. Blast radius: lever only, cost only (FALSE still declines, never wrong).

### FACT-2 CONFIRMED (doc/maintenance) — "CHARGED to PCREC_MAX_TABLE_ENTRIES" is a per-call compare, not a charge, and its unit is not the walk's work
- Site: dfa.c `pcrec_dfa_s0_fresh` header comment ("CHARGED to PCREC_MAX_TABLE_ENTRIES ... an exceeded charge answers FALSE"), internal.h's `pcrec_dfa_s0_fresh` comment ("the walk and its charge"), dfamemo.c call-site comment; design checkers.md 3d-B "THE FACT, ITS SITE AND ITS COST" and restart_theory §3.2 ("charged like the s0-fresh walk").
- What the code does: it compares `space + nrow*256` with the FIXED limit (READ_FIXED in limits.c, 2,000,000, no raise lever). Nothing is accumulated: no `cx->subset_elems`/`look_cells_charge` update. Each primed forward build (search, match-here, retry, and again on every attempt of a retry ladder) gets its own full allowance.
- The bound from the code, in user-controlled sizes. TIME is O(R_reach x J + P x 256 + 256 x J). Here R_reach <= S x P x (C+1) is the set of reachable configurations, S = forward states after minimization, P = priming rows, C = forward classes, and J <= 256 is the number of joint (forward, priming) class representatives. Each dequeued configuration pushes J successors: the inner `for (int k = 0; k < nrep; k++)` loop, plus `pcrec_dfa_seed_of` once per s0 configuration and once per (row, byte) at entry. MEMORY is 5 x space bytes (`seen` 1 B + `queue` 4 B per configuration) <= 10 MB. So the compare bounds configurations, but the work is up to J (<= 256) times that: worst case ~5 x 10^8 pushes per machine, times machines per attempt. The limit's own text in limits.def is "states*classes bound on the DFA transition table (~12 MB source)", an emitted-size meaning that is reused here as a compute cap.
- Does it matter? Measured: no. The worst computed case stays in the low ms because reachable << space (see PROBED). The finding is the wording, plus the unaccumulated multi-machine total. Fix: say "bounded by a compare against" (or accumulate it, which FACT-1's fix would do).
- Effort: trivial (text). Blast radius: none.

### FACT-3 CONFIRMED (check design) — the independent letter shares the build's data, its start-entry model and its blind spot (neither reads the emitted artifact), and no check reaches the budget exit
- Site: tests/core/product_check.c `s0fresh_indep` / `s0fresh_agree`.
- Independent: the CODE. It is a DFS per byte (no joint representatives), finds reachable rows by fixed point, and keys `last` by byte, not class.
- SHARED with the build (learnings §3: a control that shares a source with what it controls):
  (a) the accessor `pcrec_dfa_seed_of` and the tables `d->catom`, `d->clsmap`, `pt->tr`, `pt->clsmap`, `d->st[].tr`;
  (b) the MODEL: configurations (state, whole-history row, last byte), the entries "s0/row 0 at position 0 + every reachable row x 256 through the column", and the stage (in-memory, pre-scan-edge). Both are ports of the same F-2 walk (fresh_fact*.py).
  (c) Its own comment asserts, without checking, that the emitted length-fold walk "is a spelling of this table".
  A model defect, such as an emitted start the enumeration omits or an emitted step that is not `tr`, passes both.
- What covers (b) and (c) today is executed-answer evidence (run_product_emit.sh, the rxt corpus, the census drills), not the letter. I found no instance of such a defect (PROBED below).
- Budget exit unreached: the letter returns -1 only above 32M, and the build returns FALSE above 2M. A machine between the two would make the agreement line disagree (red), so the product_check population contains none, and the `space + nrow*256 > limit` branch has no check that reaches it. Deleting it, or inverting it to TRUE, passes the letter and every pin that does not hold such a machine. Its witness exists (FACT-1's N=7 / N=8 families) but sits in no corpus.
- Severity: maintenance/check. Effort: small (add FACT-1's N=7 family as a NOTE or decline case in product_check, with the letter's cap honoured). Blast radius: none.

## PROBED-AND-HELD
ONE QUESTION, answer: YES, with one premise named. On the machine and transitions the emitted scan runs, `pcrec_dfa_s0_fresh` computes a sound OVER-approximation of the configurations at which the scan can hold `s0`. Every emitted configuration is in its set, so `s0_fresh=1` is never claimed where an emitted restart lands on a stale `s0`. It is exact up to over-approximation, so where it errs, the error is cost only (FACT-1). No counter-model was found. Line by line:
- Joint representatives: one byte per (d->clsmap, pt->clsmap) pair. The step reads `d->st[st].tr[d->clsmap[b]]` and `pt->tr[r*ncls+pt->clsmap[b]]`, which is exactly the forward and priming step of that byte. `last` is the forward class, and the check reads `seed_of(r, d->catom[last])`. The emitter's table cell is `pcrec_dfa_seed_of(d, row, upc_of_class(d, cl))`, and `upc_of_class` IS `d->catom[c]` (internal.h:6084), indexed `row*ncls + byte_class[subject[pos-1]]` (emit_dfa.c `emit_seed_table`, `seed_cell_expr`). Same function, same atom.
- Entry enumeration vs `rx_prime_fwd`. SYNC, FOLD and WALK are exact against the PLAIN WINDOW WALK from row 0 (dfa.c `prime_fold_applies`/`prime_sync_applies`). Every row they return is tr*(0, w) for some byte string w, so it is a reachable row (the walk's fixed set), and it equals `tr[prev][b]` for the window's last byte b. The FOLD row `min(at, W)` is pt's own row numbering (fold applies only when `tr[k-1]==k`). So every emitted start cell is one of the walk's entries. The walk pairs the cell with a WHOLE-HISTORY row of SOME subject, namely s[f-W..]. Whether or not window row == history row (SYNC as a machine fact), the walk's claim at q is about the cell for the subject s[f-W..], which under premise (i) answers as s does at q. So the fact is sound without SYNC being exact (argued; theory §1.1 premise (i)).
- Position 0 / startpos > 0: emitted init is `pos ? column : s0` (seed_cell_expr). The walk enters (s0, row 0, none) and never checks `last=none`, correctly, since init(0) = s0 on every form. A search_from > 0 entry is a column cell at (r_w, byte), one of the entries.
- Passes after the call site: only scanedge.c rewrites `tr` (head cells -> dead, interior members dropped, renumbering applied to s0/seedcol/s1u/s1g consistently, scanedge.c:788-872). That is a semantic-preserving compaction: the emitted scan passes through a SUBSET of the walk's positions with s0 (no block mid-edge). minimize.c runs before. The `seed_cond`/`seed_byte` overrides are never assigned (grep). The memo never holds a primed machine (`nfa->nchk` => m NULL, dfamemo.c:486). The fact is written fresh per build; nothing copies `facts` across machines.
- Edge views: `edge_read` is reverse-only. Forward EOL/END views are taken only at pos==n or pos==n-1 before a final '\n' (emit_dfa.c `view_emit_*`), and the loop steps FROM the view state there. That step reaches n only, where no restart can move (L >= q = n, KEEP). Not a hole.
- `\G` family `s1g`: not an entry of the walk. Held by premise (ii) routing (BOT/\G -> ENG_ATTEMPT). Not probed further.
- `-e utf8`: lowered to bytes; the fact walks bytes, and theory premise (E) speaks of byte positions. Islands: the island lowering is `NFA_LOOK_ERASE` (nfa.c:1290), so an island machine has no priming table and the fact is never computed on one. Overflowed: dfamemo.c returns before the call, so the fact stays false.
- Build fact vs the census's independent Python walker (u3bdplan_evidence drillB g4/g5/gW/gF + census_movers.tsv, 198 rows): 180 HOLDS -> s0_fresh=1, 10 FAILS -> 0, 0 disagree. Two census NOT-P rows (`(?<=YZ)(?<!bYZ)(?:bYZ)*$`, `...\z`) are primed on SUBJECT and read 0 (same shape as the FAILS row a13).
- Executed differential, SUBJECT lever vs libpcre2 10.46 (kit run.sh, KIT_OFF=1, every start offset), on 183 patterns (the 180 HOLDS rows + the lane's product_reseed.rxt):
  bytes: 300 subjects each (literal-token mix, length 0-40): 0 DIFF, 0 emit/gcc failures. Prefilters exercised: handoff 170, byte-class 6, run-pinned 2, run-pinned-bounded 1, memchr 1, memchr-bounded 1, none 2.
  `-e utf8`: 200 subjects each, with é / Ā / 中 mixed in: 0 DIFF (handoff 127, memchr 44, byte-class 6, memchr-bounded 4, none 2).
- MINIMUM WITNESS LENGTH my pool reached: none (no wrong answer). Subjects covered lengths 0..40 bytes at every start offset; the known fact-FAILS witnesses are 7..34 bytes (census drill), inside that range.
- COMPLEXITY (owner's item). Bound in FACT-2. Measured compile CPU, 50 compiles each, user seconds, BASE -> SUBJECT, family `(?<=[^a]{n})a|(?<=[^b]{n})b|(?<=[^c]{n})c|d`:
  n=2: 0.05 -> 0.07
  n=4: 0.09 -> 0.10
  n=7: 0.21 -> 0.27 (+1.2 ms/compile; walk computed, space 1.10M)
  n=8: 0.32 -> 0.34 (walk refused by the compare, space 2.32M)
  n=16: 0.16 -> 0.16 (product declined by the cells budget)
  Per doubling: 2->4 is noise; 4->8 the walk's share grows from ~0.2 ms to ~1.2 ms (about 6x for about 2x n, quadratic like the charge), then it hits the cap. Handoff family N=6 (space 1.25M, the largest computed with a NEXT row): 20 compiles 0.11 -> 0.15 s user (+2 ms/compile).
  With `--max-lookaround-dfa-cells=100000000` and 63 forward classes (J about 63), n=2 (space 361k) moved CPU 0.05 -> 0.05, and n=3 (3.26M) is refused by the compare. The walk never measured above ~2 ms: reachable configurations are a small fraction of the charged product.
- Compile budget used: ~1,170 of 1,200. That includes 500 in the 50x timing loops, which were over-spent. Stopped compiling there.

## End
CRITIC COMPLETE
