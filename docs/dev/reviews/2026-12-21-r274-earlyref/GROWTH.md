# GROWTH: critic findings, round earlyref

## Findings

### GROWTH-1 CONFIRMED: when an early-stopped compile finds a rung that fits, run 2 does the whole over-limit attempt again, unstopped, and can then REFUSE
Severity: size (memory) + doc. Effort: medium. Blast: compile.c driver, vm_stmt/StrBuf, limits.md 8.1p5.
Where: compile.c `compile_driver` (COMPILE_AGAIN -> `early=false`); `compile_attempts`: `if (early) cx.size_floor_bound = ...`. On run 2 the bound is 0, so neither `pcrec_size_floor` call (vm_build, vm_build_region_saves) stops anything.
Shape: nested counter loops, big at the default K=8, small at K=1, so run 1 stops early, the ladder fits, run 2 starts. Patterns in GROWTH/p/. All runs `-- --engine=vm`.
(a) REFUSED, and the memory is not bounded by the limit. ring20_4.txt (242 bytes): SUBJECT rc=1, 596.6 MB, "pattern too large (VM exceeds 131072 emitted nodes)"; BASE same refusal, 598.0 MB: no gain.
   Run 2 is reached only if run 1 had a FITTING artifact (`--unroll=1` on this pattern: accepted, 500,169 bytes total, 12.9 MB). Run 1's artifact was discarded, then the complete default attempt hit the node cap, which has no ladder row. Second shape: ring2 T=10 D=3 m=16 (260 bytes): rc=1, 591.0 MB.
(b) ACCEPTED, same cost. ring10_3_8.txt (196 bytes): rc=0, 1065.1 MB. The same pattern with `--unroll=8` is refused early in 20.9 MB; with the caps raised its K=8 text is 40.6 MB, i.e. run 2 stores 80x the code limit. T=14 (232 bytes): SUBJECT 1103.5 MB, BASE 1103.9 MB. T=2: 590 MB.
Expected: 8.1p5 "a refusal's memory follows the limit and not the pattern"; (a) is a refusal that does not. The bound on both is PCREC_MAX_VM_NODES (131,072), about 1.1 GB on the worst I found, not the emitted-code limit. A neighbour of (a) that no rung fits (T=40, 422 bytes) is refused in 36.2 MB.
"None newly accepted" explains (a)'s verdict, not its memory. Fix shape: run 2 needs only the FIGURES of attempts past 3x the cap (size term, quoted sizes), never their text. Let such an attempt go on COUNTING (measure, then discard body text, records and listing events). No text that cannot ship is stored, and run 2's peak follows the limit.

### GROWTH-2 CONFIRMED: the alternation merge's passes cost (branches x sum of distinct widths) time, outside PCREC_MAX_ALTNF_WORK; now that the memory is gone, an in-limit pattern burns 100 s
Severity: speed. Effort: small. Blast: src/opt/altnf.c only. Not a regression of this change: BASE runs the same passes and dies of memory first.
Where: altnf.c `anf_merge` (loop over every present width w and every position p < w, repeated until a sweep folds nothing) -> `anf_merge_pass`, which per pass clears 2n..4n buckets (`anf_heads_clear`) and walks all n branches twice (the `other` prefix count, the re-hash loop) even when one branch has width w. None of it is charged: `anf_tick` is called only from `anf_reach`/`anf_passes`, so PCREC_MAX_ALTNF_WORK (1,000,000), which the file header (l.59-60) says bounds the call, bounds only the adjacency tests.
Bound from the code: n x (W^2/2) per sweep, n branches and W distinct widths; a pattern under the 500,000-byte entry limit allows n=48,000 with W=680, ~1.1e10 branch visits a sweep.
Measured (`gen.py altw n OUT W`: n four-letter words plus `z`-runs of widths 5..W+4; `lib subject compile`, default options, CPU seconds; same clock and box, two runs of one row differed by 1.5x):
  n=20,000: W=100 0.75, W=200 3.27, W=400 15.8 and 23.7. n=40,000: W=200 5.01, W=400 23.5. n=48,000 W=680 (474,939 bytes): 100.8 s, 1.7 GB, ACCEPTED.
  Attribution (flags=1024 is PCREC_NO_ALTCLS_MERGE, 2048 PCREC_NO_ALTCLS_FACTOR): n=20,000 W=400 23.7 s, merge denied 6.9 s. n=20 W=800 (324,499 bytes) 98.1 s, merge denied 22.0 s. The n=20 rows are the same loop too: rule P factors the `z`-runs and calls `anf_list` again one level deeper (`anf_sublist`, up to PCREC_MAX_ALTCLS_FACTOR_DEPTH = 64), so the bound is 64 x n x W^2/2 (the factor 64 is read from the code, not separately measured).
  BASE at n=20,000 W=400: killed at 4.3 GB after 2.6 s. At n=20 W=200 both accept: BASE 3,477 MB (default route), SUBJECT 183 MB (run with engine=2, not the same route); the map fix itself works.
Expected: the declared work bound holds. Fix shape: list the live branches of each width once (a pass then touches only its own width; `other` is needed only when a fold is tried), size the map to that list, and tick n per pass.

### GROWTH-3 CONFIRMED: prefix factoring rebuilds every tail at every level, so an in-limit alternation still takes 2.5 GB before a refusal (K154's family, not covered)
Severity: size (memory) + doc. Effort: small to medium. Blast: src/opt/altnf.c `anf_prefix`/`anf_suffix`/`anf_sublist`; limits.md 8.1p5; K154's "Fixed" note.
Where: altnf.c `anf_prefix`: per level it flattens every branch (`pcrec_spine_flatten`) and rebuilds each remaining tail (`pcrec_spine_build(cx, A_CAT, el[x] + k, len[x] - k)`), then `anf_sublist` recurses to depth 64. All of it is arena memory kept to the end of the attempt: 64 levels x pattern characters x a 96-byte node, ~6 KB per pattern byte. `anf_tick` charges only the comparisons.
Command: `stair.py L OUT` (branch i = `a`*i `xy` `b`*(L-i-2), one width), `lib subject compile @OUT o.c`, default options:
  L=300 (89,998 bytes): accepted, 640 MB, 9.0 s (BASE 1,553 MB, 10.7 s).
  L=600 (359,998 bytes): REFUSED "pattern too large (VM exceeds 131072 emitted nodes)", 2,506 MB, 37 s. With flags=2048 (factoring denied): same refusal, 124.5 MB, 1.1 s.
  x4 bytes, x3.9 memory: linear in the pattern's text, at 20x the unfactored cost. The other shape, `altw 20 800` (324,499 bytes), is accepted at 2,362 MB.
Expected: 8.1p5's first sentence ("a refusal's memory follows the limit and not the pattern"). Here the pattern is under both limits' text check, so nothing stops it before the VM starts.
Fix shape: factor the full common prefix chain in place over (array, offset, length) views, building a spine only for what the rule finally emits; or charge spine nodes to PCREC_MAX_ALTNF_WORK, whose overflow is already a decline.

### GROWTH-4 CONFIRMED: limits.md 8.1p5 promises more than its two cases deliver
Severity: doc. Effort: trivial. File: docs/spec/limits.md 8.1p5, sentence 1.
"A pattern far past a limit is refused before the work the limit bounds is done, so a refusal's memory follows the limit and not the pattern (3.3.1p1's promise, for these limits)." Counterexamples: GROWTH-1(a), 242 bytes, 597 MB; GROWTH-3 L=600, 2,506 MB, against 11 to 36 MB for refusals that do stop early. Both end in the PCREC_MAX_VM_NODES refusal, which is itself one of 3.3.1p1's ceilings ("never ... exhaust memory").
Last sentence, "when a later attempt of the same compile fits, the compile runs again with every attempt complete": true, but it does not say the rerun has no early stop, nor that the rerun can refuse.
Suggested: scope sentence 1 to the two cases below it ("In two cases a pattern far past a limit is refused early, and there the memory follows the limit"), and add to the last: "that second run is not stopped early, so its memory is that of the largest attempt, and it may still refuse on another ceiling".

### GROWTH-general: the two standing questions
1. SIBLING OF AN EXISTING MECHANISM: yes. `StrBuf.abort_over` (compile.c, ST_LADDER: armed on csb, vmsb and hsb at 3x the TOTAL cap) already is "an attempt that cannot ship stops writing"; `pcrec_size_floor` is a second one, for the CODE cap, on one buffer, armed by `early` and not by phase. Both now share `size_stop_bound`. The default and final attempts of run 2 have neither.
   Other places where work precedes a refusal already certain (`grep -rn "too large" src`):
   - emit_vm.c:961, node cap charged during emission: GROWTH-1 stores the body up to the cap;
   - altnf.c factoring before any size is known: GROWTH-3;
   - altnf.c merge passes outside their declared work bound: GROWTH-2;
   - possessify's call-site fixpoint, time O(T*N) (K165, left open and recorded);
   - callgraph.c `cg_loop` rounds inside one component (K164, left open and recorded);
   - the DFA attempt's uncharged store (K166, open). Its filed shape at 1,800 copies now costs 79 MB on SUBJECT and 125 MB on BASE, not 3.3 GB: K166's entry looks stale and wants a re-measure.
2. THE GENERAL FORM: one per-attempt ledger (code, total, nodes, arena bytes) that every producer charges, with two responses past its bound: STOP (nothing can use the figure) or COUNT ONLY (a later choice quotes it). It would unlock: no second run (COMPILE_AGAIN goes, since run 1 would hold true figures), GROWTH-1 closed, and one memory promise the spec can state for every refusal. An arena byte budget alone is the cheap first step: it would cover GROWTH-3 and K166 without naming either.
   TRIGGER: build it at the next K-entry of the class "work done before a size refusal" (K151, K154, K165, K166 and GROWTH-3 are five), or when a caller needs a stated peak for untrusted patterns. Until then fix GROWTH-3 on its own.

## PROBED-AND-HELD
69 compiles charged of 70 (every one is a compile-only probe: no artifact was run, so no subject length applies). BASE runs: 8, two of them killed at 4 GB.
Bounds, from the code (T targets, G groups, E call edges, N pattern bytes; group nesting is capped at 250):
- `vm_reach`: O(E + groups reached) per walk. Each target reached owns a group, so a linked region's walk is paid for by the restores it then counts; `vm_build_region_saves` checks the floor after each region, so at most one list past the bound is built on run 1. Members of one cycle share one list.
- `vm_splice_nw`: one walk per spliced target, memoised. A spliced helper that reaches a linked cycle walks all of it, so S helpers x T targets. Probed at S=T=2,000 and 4,000 (48,901 and 98,901 bytes): refused at 11.5 / 16.5 MB, 0.12 / 0.14 s. BASE at 2,000: killed at 4.2 GB after 65 s.
- `vm_plan_regions` and `cg_build_edges` walk every target body, so nested targets cost depth x N, at most 250 x N. Probed with 200-deep nests holding 10 calls each, all levels called: T=2,000 and 4,000 (17,655 and 36,465 bytes): 11.5 / 11.6 MB, 0.11 / 0.13 s.
- `cg_condense` (Tarjan) O(T + E); edge rows add one sort per row; `cg_eligibility` is one pass over the edges plus one O(T log T) sort. No quadratic term found by reading.
- `vm_code_floor_of`: one measure and one `strstr` per record. The record just rendered is the buffer's tail, so the search reads that record only: linear in the text.
- Raised limits: the stop follows them (`--max-emit-code-bytes=1000000`: stopped at 3,586,816; 21 MB).
limits.md 8.1p5, sentence by sentence:
- (a) 500,001 x `(`: refused by its own text at 11.5 MB, ahead of the syntax error; 500,000 x `(` gets the syntax error, so the edge is exact. With the code cap raised to 5,000,000, 1,000,001 bytes is refused by the total cap. Holds.
- (b) "exact, as before" between 1x and 3x: `ring.py 26 4`, `--unroll=1`: refused with 737,334 bytes; the same pattern with both caps at 2,000,000 is accepted and reports 737,335 (the options differ by the cap flags). Past 3x the text says "at least". Holds.
- "Both follow the raised value": holds for the code flag (stop and text check); the total flag was only raised together with it (`ring.py 26 4`). Both flags are raise-only.
- 8.1p2's edit: holds.
- NOT RUN: the `.rxt` definition sentence (the kit has no `--source` route), and an artifact without `rx_info`.
CPU figures are single runs on a shared box.

## End
CRITIC COMPLETE
