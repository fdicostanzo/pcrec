# possquad — two slow compiles in the possessify pass (K206, K210)

Base 62eb9066f, branch lane/possquad.

## Summary

Both patterns now compile in time proportional to their size. A third pattern of the same kind, found on the way, cost n cubed and is fixed too. No possessify decision, emitted byte, exit code or message moved in the corpus or in 5,200 random patterns.

One thing a caller can see: `--list-limits` has a new row, `PCREC_MAX_POSS_GATES`. See "Bounds" for the one kind of pattern on which it can move a decision.

## What was fixed

All in src/opt/possessify.c.

- **K206, nested loops.** Three repeats, not one. `gk_link` compared successors pair by pair; it now reads them once, as one union. The position automaton was built again for every enclosing loop; a nest is now settled from the inside out, and a body that fails settles every body around it. The continuation summary folded each inner loop again at every level; an item with no zero-width gate in it now uses its FIRST, which the walk already had.
- **K210, chains of calls.** The entry named the first-set fold, but that is only where the time was spent. `pss_run` repeated a walk of the whole pattern once per link of the chain. One walk now records which context reads which, and `cc_solve` settles them over the strongly connected components (`pcrec_scc`). Mutual and self recursion form one component and get one value, the same least solution as before.
- **Gate chains (new).** `a+` before n different gates that can all be skipped: each link copied the next one's list. The links now share it.

Deleted: the `fconflict` array (one flag now), the pairwise wiring, the repeated context walk and `cc_grew`, `pcrec_possessify`'s return value with `Pss.marked`, the round loop and `SELECT_MAX_ROUNDS` in select_engine.c (no verdict reads a mark, so a second round could not find anything), `pg_union`, and the shadow walks that ran with no positive verdict to lose.

Whole-compile instructions, millions:

| pattern | base | now | growth per doubling now |
|---|---|---|---|
| K206, n = 30 / 60 / 120 / 240 | 202 / 2,516 / 38,329 / not run | 38 / 70 / 138 / 296 | 1.84, 1.97, 2.14 |
| K210, n = 500 / 1,000 / 2,000 / 4,000 | 1,181 / 4,388 / 16,926 / not run | 162 / 314 / 628 / 1,281 | 1.94, 2.00, 2.04 |
| gates, n = 200 / 400 / 800 (the pass alone) | 178 / 1,557 / 12,698 | 3.2 / 9.8 / 34 | 3.1, 3.5 (up to the limit) |

## Bounds

- The pass costs nodes times nesting depth, and `PCREC_MAX_GROUP_DEPTH` (250) bounds the depth. An automaton holds at most 256 positions.
- Comparing gates is quadratic up to `PCREC_MAX_POSS_GATES` (4,096) and stops there: 8.4 M steps at 4,200 gates and at 5,500.
- **The limit can move a decision.** Past 4,096 different gates after one quantifier, that quantifier keeps its backtracking where base made it possessive. The answer is the same, the matcher may be slower. The cheapest spelling I found costs about 270 bytes of code per gate, so about 1,800 fit within the default size limits; reaching the limit needs raised size limits. My first value, 64, moved a decision at 65 gates, which is why it is not 64.

Left superlinear, not filed. Growth on the final code, whole compile with the pass / without it:

- n same-named groups with n references to the name: each reference reads every group. The pass alone: 10 / 36 / 133 M at n = 100 / 200 / 400.
- `--emit-ir` only: the self-check `cont_fold` folds the chain again for each quantifier. `a?` x 500 / 1,000 / 2,000: 323 / 660 / 2,240 M, against 288 / 523 / 1,153 M. Base: 358 / 797 / 3,325 M.
- `ds_has` (src/opt/atomic.c) scans the list of discharged groups for every atomic group. Not visible up to n = 1,000 (831 M with the pass, 921 M without).
- `co_seal_same` (src/opt/callout.c) runs one whole survey per call. Read, not measured.
- Outside the pass, same on base: nested `(?:\p{L}*...c?)*` costs 68 / 144 / 247 G at n = 8 / 12 / 16 in utf8. A nest of loops over different letters costs 11 G at n = 50 and was stopped above 238 G at n = 100, with 6.5 M of that in this pass. Possibly K204; I did not look for the cause.

## Checks run

- **Same decisions.** Old and new pass in one process, comparing every verdict with the follow and enclosing sets it was given, the arm stamps, the census, the survey's set and every unique-iteration answer. Emitted text, exit code and messages compared as well. Byte and utf8; auto, dfa and vm; possessify on and off.
  - Corpus: 6,276 patterns, 75,312 cells, 16,252 verdicts, 0 differences. This run used a gate limit of 2,048; only that constant changed afterwards.
  - Random, seed 23, final code: 5,200 patterns, 62,400 cells, 551,184 verdicts (133,150 possessive), 0 differences.
  - 2,500 small patterns of mutual and self recursion: 0 differences.
  - The follow is compared together with the enclosing set, because the new pass records a loop body's follow without it and every reader joins the two.
- **The comparison can fail.** It reported a real move during the work (`(z)(?:a[^\s\S])+(?=a)a`, since fixed) and each planted defect below that changes a decision.
- **Everyday patterns.** 12 patterns, auto and vm: instructions x0.9945 to x1.0002, peak memory x0.961 to x1.030.
- **New checks.** tests/resource section 1h (steps, no clock), tests/possessify section 12, tests/recursion/k210.rxt, tests/possessify/k206.rxt (expectations from libpcre2 10.46).
- **Sabotage S4971-S4980** and S587, re-aimed because its anchor is gone. Planted by hand, each red for its stated reason, through the witness code of their suites run against a planted compiler. The mech rows themselves are queued, see below.
- rc 0 on the final code: `make strict`, `make test-core`, the limits registry check, the allocation injector (no pin moved), the compile-stack check, the cpset structure check, the possessify and resource suites. `make test` was not run here: the cloud run is the first full one.
- Corpus pins regenerated, 0 lost; the four D3-FLOOR notes re-read and extended.
- `--engine=dfa` axis on the two new files: 0 mismatches, 0 undocumented refusals; the only failures are the population floors, expected on two files.

## STATE AT HANDOFF

Last ruling applied: R-1 (pin regeneration ahead of the queue, once).

Queued on the box, held out of 20:00-01:00 by their own readiness check: the 39 sabotage rows of possessify.c, new ones first (`possquad-mechnew`, `possquad-mechold1`, `possquad-mechold2`). They went in with `boxqueue add`, not `batch`, because a batch cannot declare hours. Dispatched to the cloud: test and recidentity, name `possquad`. None of these verdicts was known when this was written.

For lane/bool7b, which adds node kinds to this file: a new arm that starts a context must save, set and restore `P->dep`; a kind that `ps_node` records as a gate must be counted in `P->gates` where the walk meets it.
