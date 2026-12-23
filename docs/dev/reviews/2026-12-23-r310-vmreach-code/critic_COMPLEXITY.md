# Critic COMPLEXITY: vmreach r310

## Read
COMMON.md, SUBJECT.diff, K219 and its neighbours, emit_vm.c 8160-8520, 8680-8745, 8895-8925, 10370-10480, 11060-11400, callgraph.c 365-420, 780-1170, tests/resource Section 1f (walk cases).

## Findings

`COMPLEXITY-1` | CONFIRMED | speed | effort small to medium | blast radius: `vm_reach`'s two callers, or the order in `cg_condense` | src/gen/emit_vm.c:8227-8262 (walk), 8733-8742 (first pass), 8410-8419 (second pass)
A COMB whose leaf is declared AFTER the links is still quadratic and is DEARER than BASE. Link i = `(a(?i+1)(?leaf_i))`, the leaves `(c)` declared last, `--features all`, whole compile, instructions:u (n = all groups, half of them leaves):
| n | BASE | SUBJECT | ratio | `regions` steps |
|---|---|---|---|---|
| 1,000 | 177 M | 253 M | x1.43 | 1.50 M |
| 2,000 | 456 M | 756 M | x1.66 | 6.00 M |
| 4,000 | 1,362 M | 2,550 M | x1.87 | 24.0 M |
| 8,000 | 4,586 M | 9,295 M | x2.03 | 96.0 M |
As .rxt definitions (`a(?&next)(?&helper)`, the helper called LAST): 1,390 -> 2,578 M at 4,000, 4,643 -> 9,350 M at 8,000, 16,868 -> 35,521 M at 16,000 (x2.11). The same with the helper called FIRST: 1,390 -> 479 M at 4,000 (x0.34). Smallest size where it shows: 200 groups x1.01, 400 x1.19 (both refused as too large); 40 and 100 groups compile and are x1.00.
CAUSE: callees-first order puts the leaf between link i+1 and link i. The leaf's own walk keeps nothing (its reach shares no stretch), so `vm_reach_back` drops the whole chain, and link i walks it again. perf at 4,000, subject: vm_reach 59%, vm_reach_back 19% (base: vm_reach 43%, vm_plan 13%, vm_reach_cap_slots 11%). With the leaves declared FIRST the same graph is linear: 1,306 -> 394 M (x0.30), 39,984 steps. So the fix depends on the order the groups are written in.
PLAUSIBLE: yes, the shape is "each rule calls the next rule and one small helper of its own"; not at 4,000 groups. It is the ordinary form of LEFT (1) ("the one walked last is not the largest"), but the entry measures only two random graphs and gives x1.06 as the worst loss. x1.87 is the figure to write there.
Generator: COMPLEXITY/fam.py `comb_after`, `comb_before`; run: `kit.py run -- python3 -I COMPLEXITY/run1.py 1000,2000,4000 comb_after comb_before`.

`COMPLEXITY-2` | CONFIRMED | speed | effort small | blast radius: `vm_plan_regions` only | src/gen/emit_vm.c:8729-8742
THE FIRST PASS WALKS EVERY TARGET AS SOON AS ONE IS INLINED, also when no inlined target reaches a linked one. It is what turns COMPLEXITY-1 from a small loss into x2. Two controls:
- `comb_after` with `-fno-splice-calls` (first pass empty): 1,377 -> 1,490 M at 4,000, x1.08, 12.0 M steps. Default linkage: x1.87, 24.0 M steps.
- 4,000 self-recursive groups, three calls each to any later one, nothing inlined: 1,059 -> 966 M (x0.91), 3.45 M steps. Add ONE inlined `(z)` that calls nothing: 1,061 -> 1,148 M (x1.08), 6.90 M steps. BASE did not move.
SUGGESTION: the pass needs only the targets some inlined target reaches. One walk of the order from the callers' end marks them, O(targets + calls); the linked targets between inlined ones (S5132's shape) stay in. This alone brings `comb_after` to about x1.08, by the control above; not built.

`COMPLEXITY-3` | CONFIRMED | doc | effort trivial | docs/dev/known_issues.md K219
The heading "FIXED for chains" and LEFT (1) understate the loss. The entry's worst figure is x1.06 dearer, on a random graph. Measured worse than BASE, whole compile at 4,000 groups: comb with the leaves last x1.87 (x2.11 as 16,000 definitions); n/11 links of 10 groups each with one leaf x1.44 (x1.72 at 8,000); n/3 callers that each call one chain's head and a private leaf x1.28; callers of two chains' heads in turn x1.09; the comb with nothing inlined x1.08; three calls to any later group x1.07. The two chain-with-leaf shapes and the two-heads shape are quadratic (steps x4 per doubling); three calls to any later group grows x2.2 per doubling at this size (steps x3.1). Also "Groups whose calls are inlined are walked with the others, once ... and once ..." omits the third walk, at the first emitted site (`vm_splice_w`, line 8498), which the `regions` record does not count, since it is printed before emission.

`COMPLEXITY-4` | SUSPECTED (a design proposal, not built; a step count of it on `comb_after` and `head_leaf` would confirm it) | design | effort small to medium | src/gen/emit_vm.c:8227, src/opt/callgraph.c:373
GENERAL FORM. The defect is one saved walk where the order needs the walk of the callee that matters. Two forms:
(a) A target that calls nothing needs no walk: its answer is its own runs, so it can be answered without `vm_reach_back`. This removes `comb_after`, `comb_caps` and `head_leaf`. TRIGGER: already met by COMPLEXITY-1, if the owner wants K219 closed for combs.
(b) A callees-first order that finishes the callee with the largest reach last. It would serve helpers that call helpers, which (a) does not. It does not serve `alt2` or `head_leaf`. TRIGGER: a real grammar where `vm_reach` is over 10% of a compile. The entry's 64-targets-at-a-time bits belong behind the same trigger (D77).
IS IT A SPECIAL CASE OF SOMETHING THE TREE HAS? Partly: `cg_loop` (callgraph.c:388) also goes callees first and reuses a callee's answer, but it adds up one number per target. Here shared callees must be counted once, so a set is needed and the loop cannot be reused as it stands.

## PROBED-AND-HELD

BOUNDS, by reading (T targets, E distinct calls, G groups' own runs, R(i) = what i reaches):
- `vm_reach` 8227: a scan of the cycle's calls (sum over asks is E a pass), the take-back (at most what earlier walks put in, so amortised by the adds), then groups + calls of the part not kept. Worst case per pass: sum of R(i), as BASE; best T + E + G.
- `vm_plan_regions` 8733-8742: one pass over all T if any target is inlined, else none. `vm_build_region_saves` 8410-8419: one pass over all T, one ask a cycle. BASE: inlined targets only on demand, linked ones only in the second.
- `vm_splice_w` 8494: one ask per inlined target at its first emitted site, any order. Each site also emits a save per slot walked, so the group half is bounded by output.
- `pcrec_callgraph_cycle`: O(1), a stretch of the order. `vm_render_listing` 10397: events + groups, was events x groups.
HELD, whole compile, BASE -> SUBJECT at the top size (1,000 / 2,000 / 4,000 also run unless noted): chain down 8,243 -> 672 M and up 8,246 -> 670 M at 8,000; combs with the leaf right after its link (4,365 -> 665 M) or two leaves (3,111 -> 667 M) at 8,000; leaves first 1,306 -> 394; diamonds 2,307 -> 459; callers of one chain head 1,826 -> 404, of one cycle 4,140 -> 875 (8,000); cycles of two 4,980 -> 1,050 (8,000); one cycle 419 -> 419; both heads per caller 1,688 -> 1,367; recursive chain 2,568 -> 555, with one inlined target 2,571 -> 560; marked groups 2,448 -> 568; 10 groups a body 259 -> 200; uncalled inlined blocks 762 -> 677 (8,000); lookbehind chains 2,338 -> 459 and 2,465 -> 585; possessive chain 2,469 -> 589.
WITHIN 2%: binary tree x1.01, fan-out x1.01, 100 nested called groups x1.02, 100 inlined callers of two linked heads in turn, emitted with the limits lifted, x1.00.
BASE'S OWN WORST: the chain, x0.08 at 8,000.
EVERYDAY (8 patterns, 0 to 6 called groups, two runs each): +0.000% to +0.045%, at most 7 k instructions. Peak memory within 100 KB.
FIGURES OF THE ENTRY: chain 95.6 / 178 / 343 / 672 M here against 102 / 192 / 371 / 730 (numbered, not named, groups): linear, holds. Definitions 0.97 / 1.93 / 3.86 G at 8,000 / 16,000 / 32,000 against 0.95 / 1.89 / 3.78: holds; BASE 8.5 and 32.4 G hold (32,000 not run on BASE). Three of the next ones at 4,000: 2,417 -> 1,733 M against 2,466 -> 1,699 (other seed), and as definitions 1,872 -> 5,952 M for 4,000 -> 8,000, x3.2 against x3.3: holds. Three to any later: x1.07 against x1.06: holds. Listing 3,730 / 10,980 -> 1,969 / 3,940 M (`--engine=vm`, limits lifted) against 3,678 / 10,878 -> 1,918 / 3,837: holds. Memory: equal to within 1 MB on every row (resolution 1 MB); no growth found.
SIBLINGS looked for: other readers of the call graph (cg_loop, cg_eligibility, cg_build_edges, vm_memo_region_costs) visit a target once; the event loops of emit_vm.c are single passes. Nested called groups are the one remaining family where every target reads its whole body again (cg_build_edges, vm_count_slots, vm_walk_caps, the cost walks): depth 50 / 100 / 200 round 2,000 groups 315 / 463 / 776 M on BASE, 319 / 472 / 794 M now. The parser refuses a depth of 400, so it is a bounded factor, not a growth, and needs no entry.
POOL: largest 8,000 groups in a pattern, 32,000 as definitions; 353 compiles.

## End
CRITIC COMPLETE
