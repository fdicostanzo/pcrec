# earlyrefuse: K151 and K154, patterns that spent gigabytes before a refusal

Lane earlyrefuse (opus), 2026-12-21, branch lane/earlyrefuse from 0a1546290. Bug lane, go quoted in the brief.

## Summary

- K151 and K154 are fixed. 1,000 chained calls: over 4 GB before, 6 MB now. 1,000,000 alternatives: over 4 GB before (killed), 11 MB now.
- No new limit. Both refusals come from the existing emitted-code limit, asked earlier.
- No pattern that compiled is refused, and no emitted byte moved, on 1,680 random compiles built to sit around the size limits, nor on the whole corpus at byte and utf8.
- 36 repeated shapes at 480,000 bytes of text (the most the limit still lets into the compiler) all stay under 370 MB. One of them, a ring of 21,725 calls, does not finish in 60 s: K165's time half, still open.
- For the owner: a called `.rxt` definition has no length limit (Sibling sites, last item).

## Cause

- K151: `vm_build_region_saves` kept a row of every state slot for every call target and joined them pairwise, targets squared times slots. The call graph held targets-by-targets matrices beside it. Behind both sat the artifact itself: n linked targets write about n x n restore lines, all built before the size limit was asked.
- K154: 47% of the memory was syntax nodes. A node was 264 bytes because the rarest payload (a callout's) sized all of them; a pattern byte costs up to two nodes. 34% was the alternation pass allocating a fresh hash map for every merge pass. And the size limit was asked at the end.

## Fix

Step 1, make the work cheap:

- `src/gen/emit_vm.c`: what a target reaches is walked when asked (`vm_reach`), never tabled. Targets in one cycle share one save list; a spliced target's list is built when its first site is emitted.
- `src/opt/callgraph.c`: edges and the condensation replace the matrices and the cubic closure. Splice eligibility is one callees-first pass plus one sort for the total budget.
- `src/core/internal.h`: `Ast` is 96 bytes (a `_Static_assert` holds it); the callout payload and the delivery plan are out of line. `src/opt/altnf.c`: one hash map per merge.
- `src/opt/possessify.c`: the context-only walks no longer build a chain nothing reads (K165's memory half, one line).

Step 2, refuse before the work, for what step 1 cannot remove (the size of the artifact itself, and the cost of parsing a text that cannot fit):

- A pattern longer than the emitted-code or total limit is refused before it is parsed. This is exact, not an estimate: the artifact carries the pattern's text in `rx_info.pattern`, at least one byte per byte, whatever the engine. An attempt that emits no `rx_info` is not tested.
- The VM program: each statement is measured as it is written, with the limit's own measure, leaving out the lines a later pass rewrites and the SIMD text the limit does not charge. When that sum, or the restore lines the save lists will need, passes three times the limit, the attempt stops. Three times is the factor the unroll ladder's trials already use.
- Why no accepted pattern is lost: an early stop is a size refusal like any other, so the retries (unroll ladder, dropped islands, dropped prefilter) still run. If one of them fits, the whole compile runs again with early stops off, and that run decides. So what ships, and every figure in it, is what the unmodified compiler produces.
- Cost: a pattern that is rescued this way compiles twice. I did not count how often.

Caller-visible change: the refusal text. Past three times the limit it reads "at least N bytes"; for an over-long pattern it says "its own text is N bytes of emitted code". A pattern past the limit is now refused for its length before a syntax error in it is seen, and some patterns that named the VM-node limit now name the emitted-code limit. `docs/spec/limits.md` §8.1¶5 states all of it.

## Sibling sites

Found by grep for allocations sized by a product, then by measuring 36 shapes at 60,000 and 480,000 bytes (`shapes.py` in scratch).

| site | product | bound |
|---|---|---|
| call graph matrices and closure (K164) | targets squared, cubed in time | FIXED here; rounds inside one cycle remain, K164 stays open for them |
| possessify's fixpoint (K165) | targets x nodes | memory FIXED here; time still targets x nodes: ring of 4,000 calls 6 s, 8,000 28 s, 21,725 over 60 s. K165 stays open |
| VM statement records | program size | bounded here by the early stop (`a*b` x 160,000: 1.5 GB to 238 MB) |
| `pcrec_nfa_mark_distances` (nfa.c) | NFA states x 8 | the NFA state limit, constant factor |
| lookaround product tables (dfa.c) | product states x checkers | state limit and the lookaround cells budget; K166 is the uncharged store there, not touched |
| DFA transition tables | states x byte classes | `PCREC_MAX_TABLE_ENTRIES` |
| class kit blocks (clskit.c) | pages x block size | the code-point range |
| growing arrays (dfa.c, nfa.c, facts, varexp) | one count, doubled | linear |
| a called `.rxt` definition | text length, about 225 bytes per byte | NONE, see below |

FOR THE OWNER: a definition's text is not in the artifact, so the entry refusal does not cover it. A definition of 1,000,000 alternatives (7.9 MB) called from a small pattern COMPILES, in 1.8 GB (over 3 GB, killed, before this lane). It is linear, not a runaway, but no limit bounds it. A limit would refuse something that compiles, so I built none. If you want one, 8,000,000 bytes of definition text per compile (about 2 GB) keeps everything measured here.

## Growth numbers

Peak resident memory and compile CPU, shipped limits, library compile.

| shape | n | before | now |
|---|---|---|---|
| call chain | 100 | 606 MB, 0.8 s | 35 MB, 0.05 s |
| | 200 | 2,424 MB, 5.1 s | 4 MB, 0.01 s |
| | 1,000 / 2,000 | over 4 GB, killed | 6 / 7 MB, 0.02 / 0.07 s |
| | 4,000 / 8,000 / 16,000 | not run | 11 / 18 / 31 MB; 0.2 / 0.7 / 2.8 s |
| call ring | 100 / 200 | 142 / 551 MB | 4 / 4 MB |
| | 1,000 | over 4 GB, killed | 5 MB, 0.45 s |
| alternatives, compile | 10,000 / 20,000 / 40,000 | 46 / 98 / 198 MB | 19 / 35 / 67 MB |
| alternatives, refused | 80,000 / 150,000 | 398 / 831 MB | 4 / 4 MB |
| | 1,000,000 | over 4 GB, killed | 11 MB |

Above 200 calls the refusal comes from the save lists' sizes, before any text; at 100 to 160 it comes from the program text, which is why those rows are the larger ones.

## Tests

- `tests/growth/cells.tsv`: the K151 `red` is gone (`calls_big` merged into `calls_past`, now to 4,000); `alt_past` runs at 1,000,000 (the K154 cell). New pairs at the emitted-code limit: `calls_ring` 22 / 23, `star_rep` 5,475 / 5,476. The two early points have no pair of their own: a pattern just short of either is already refused by the same limit at the end of the work. The far-past cells of the state and node limits moved to lifted size limits, because at shipped limits the emitted-code limit now answers first.
- `tests/thread/run_compile_stack.sh`, MEMORY arm (in `make test`): the chain, the ring and the million alternatives under a 24 MB cap, 160,000 starred elements under 384 MB; control: the chain with the size limits lifted runs out of memory under the same 24 MB.
- `tests/resource/run_resource_tests.sh`: the 512 KB lookbehind witness is now past the entry refusal, so it lifts the size limits to reach the site it times.
- `tests/codegen/run_size_term.sh` §3c: a pattern whose first attempt is stopped early still compiles at a smaller unroll factor, and one whose first run would have shipped is refused by the complete run, as before.
- Sabotages S4777 to S4786, each planted and run here: 

| row | plants | seen by |
|---|---|---|
| S4777 | the early refusal never fires | the chain and the ring, 2 fail |
| S4778 | an over-long pattern is parsed first | the million alternatives |
| S4779 | the context walks build the chain again | the ring |
| S4780, S4782 | an early stop hides the unroll ladder | §3c, 2 fail each |
| S4781 | a cut-short run ships | §3c, 1 fail |
| S4783 | the restore line's minimum is overstated | recursion corpus, 669 fail |
| S4784 | the walk stops at direct callees | recursion corpus, 5 fail |
| S4785 | save lists shared across cycles | the splice-against-linkage differential, 6 fail; the corpus itself stays green |
| S4786 | program text not counted | the starred elements |

Clean tree through the same scripts: 0 fail.

- Re-anchored for the rewritten code: S148, S149, S150 to S153, S175, S177, S3705 (S150 to S153 were already recorded UNDETECTED). S148, S149, S175 and S177 re-run by hand: red. S1843 and S1844 needed no change in the end. S150 to S153, S3705 and the four callout rows I respelled (S1649, S1659, S1665, S1672) are in the cloud mech run.

## Checks

- `emit_sweep.py` against 0a1546290, at byte and at `-e utf8`: 0 movers in every C, IR, facts, composition and dump stream over 8,091 patterns; 0 patterns changed between accepted and refused. The run exits 1 on 5 movers in the message streams, all in `tests/known_fail/vlb2_chain_emit_size.rxt`: the same refusal, now "at least 1500192 bytes" where it gave the exact figure.
- Differential around the size limits, base against fixed, 11 flag sets: 1,680 random patterns, 0 differ in acceptance or in one output byte. 69 differ in the refusal's text only. No "at least" figure was above the exact one. 1,460 of these ran on the first version of the early stop, 220 on the final one.
- `make strict` clean. Green: `test-codegen`, `test-stackdepth`, `test-rxtsource`, `test-spec`, `test-plan-lint`, `test-doc-lint`.
- `test-resource`: 1 red on the first run (the 512 KB witness above), green after its fix. `test-registry`: 2 reds, the two new constants not listed; listed with the reason, and the whole section is green after.
- Growth sweep, memory and spine families on the final build: 166 and 224 pass, 0 fail.
- valgrind on a rescued, a re-refused and an early-refused compile: no leak in the library.
- Not run: ASan and UBSan suites, `make test` as a whole (cloud).

## Cloud runs

Both on commit b7be96dee (this report's cloud section is the only later change). Dispatched, not waited for; no verdict is known here.

```
b7be96dee30ba8bc140bf750158dfface749fe04	refs/heads/cloud/main/mechrows/earlyrefuse-rows.rows.S4777_S4778_S4779_S4780_S4781_S4782_S4783_S4784_S4785_S4786_S148_S149_S150_S151_S152_S153_S175_S177_S3705_S1843_S1844_S1649_S1659_S1665_S1672
b7be96dee30ba8bc140bf750158dfface749fe04	refs/heads/cloud/main/test/earlyrefuse-test
```

## STATE AT HANDOFF

- Last ruling applied: R-1 (no box work 20:00 to 03:00).
- K151 and K154 marked FIXED, their plan rows moved to plan_completed.md; K164 and K165 have addenda and stay open.
- Files also in lane k192fix's area: `src/gen/emit_vm.c`. I changed only the call, splice and region functions, the slot counting of a spliced call, and the class re-spelling's search text.
OWED: none
(The two cloud verdicts above are still to come and reach main as CLOUD-DONE.)
