# vmreachfix: the fixes of review r310 on K219's call-graph walk

## Summary

The general order won. On every row of the review's table it costs at most 0.5% more than the prototype, and helpers that call helpers, which the prototype left quadratic and dearer than the unfixed compiler, are linear. No artifact byte, listing or diagnostic moved, and the dual check never aborted.

ONE THING IN THE RULING DID NOT HOLD: visiting callees from the smallest to the largest does not contain the prototype's part (1), "targets that call nothing first". Many callers of one chain, each with its own helper: that order alone costs 956 M against the prototype's 482. The ruling left open where the walk starts, so the built order starts at the targets that call nothing and then goes from the callers' end. With that it passes the rule on every row; without it, it fails one.

Whole compile, M instructions (instructions:u). BASE is 8c3357f6c, LANE 8700506fb, PROTO the review's patch, ORDER the callees-by-size walk from the callers' end alone, BUILT what is committed:

| shape | groups | BASE | LANE | PROTO | ORDER | BUILT | BUILT / PROTO |
|---|---|---|---|---|---|---|---|
| helpers after | 4,000 | 1,361.8 | 2,550.3 | 450.8 | 452.8 | 452.9 | 1.005 |
| helpers after | 8,000 | 4,586.0 | 9,295.0 | 887.8 | 891.9 | 892.1 | 1.005 |
| callers of one chain, a helper each | 4,000 | 1,110.7 | 1,426.6 | 481.9 | 955.5 | 483.7 | 1.004 |
| callers of two chains in turn | 4,000 | 1,221.1 | 1,326.5 | 854.4 | 855.1 | 855.2 | 1.001 |
| three calls to any later group | 4,000 | 737.8 | 786.5 | 731.9 | 715.7 | 715.8 | 0.978 |
| three calls to the next ones | 4,000 | 2,416.8 | 1,732.7 | 1,719.5 | 1,713.1 | 1,713.2 | 0.996 |
| plain chain | 4,000 | 2,221.6 | 342.6 | 343.8 | 345.1 | 345.2 | 1.004 |
| helpers that call a helper | 4,000 | 1,056.7 | 1,843.2 | 1,795.4 | 442.8 | 443.7 | 0.247 |
| helpers that call a helper | 6,000 | 2,063.6 | 3,814.0 | 2,233.1 | 653.3 | 654.4 | 0.293 |
| helpers that call a helper | 8,000 | 3,377.6 | 6,486.7 | 3,675.5 | 865.4 | 866.7 | 0.236 |

Each shape with the helpers written after, before and between, and the chain written in both directions, 4,000 groups:

| shape | helpers | BASE | LANE | PROTO | BUILT |
|---|---|---|---|---|---|
| a chain, a helper each | after / before / between | 1,362 / 1,306 / 1,249 | 2,550 / 394 / 336 | 451 / 395 / 337 | 453 / 397 / 339 |
| the same, chain written backwards | after / before / between | 1,365 / 1,307 / 1,250 | 2,553 / 393 / 2,438 | 452 / 394 / 337 | 454 / 396 / 339 |
| a chain, helpers that call a helper | after / before / between | 1,057 / 957 / 957 | 1,843 / 339 / 339 | 1,795 / 341 / 341 | 444 / 343 / 343 |
| the same, chain written backwards | after / before / between | 957 / 958 / 958 | 1,743 / 339 / 1,744 | 1,695 / 341 / 1,695 | 342 / 343 / 343 |
| callers of one chain, a helper each | after / before / between | 1,111 / 1,058 / 1,009 | 1,427 / 1,375 / 1,325 | 482 / 429 / 380 | 484 / 431 / 382 |
| callers of one chain, helpers that call a helper | after / before / between | 723 / 722 / 724 | 901 / 902 / 902 | 636 / 637 / 637 | 638 / 637 / 639 |

Fifteen other shapes of the review's critics at 4,000 groups: BUILT is within 0.7% of PROTO and never over 1.018 of BASE (a binary tree). STILL DEARER THAN BASE, the only one found: callers of one group that calls a quarter of all groups, each with a helper that calls a helper, 584 / 707 M at 4,000 (x1.21) and 1,640 / 1,773 M at 8,000 (x1.08); PROTO is the same there (704 / 1,769). It and five other shapes that still grow with the square are in K219 with figures.

WHAT THE ORDER COSTS where one group calls thousands: 7,999 callees of one group 1,096.5 -> 1,102.6 M (+0.6%), 4,000 callees that each call another 965.2 -> 969.4 M (+0.4%), 60 groups that each call every later one of 320 591.9 -> 599.9 M (+1.4%). It sorts each group's callees and runs the linear condensation a second time. Three everyday patterns with calls: at most +0.03%. Memory: +0.4 to +0.5 MB at 4,000 to 8,000 groups (at most x1.03).

On another random graph (K219's own, three calls to the next ones) BUILT is 1,731 M at 4,000 and 5,695 at 8,000 against LANE's 1,699 and 5,553 (+2 to 3%); BASE 2,466 and 8,692.

## What was built

- `cg_order` (src/opt/callgraph.c) replaces the call graph's order for all its readers. "Largest" is the longest call chain below a target, a cycle counting all its targets; it is read off the first condensation in one pass. The second condensation runs over the same calls with sorted rows and one more node that calls every target. The other two readers of the order (`cg_eligibility`, `vm_memo_region_costs`) need only callees before callers. `vm_reach` and the order its two list builders use are untouched, so the prototype's `Vm.ask` is not needed.
- `vm_spliced_reach` (src/gen/emit_vm.c): part (2) of the prototype.

Findings:

- COMPLEXITY-1, -2: above. COMPLEXITY-4: (a) and the order of (b) are built; the 64-at-a-time bits wait for their trigger in K219. COMPLEXITY-3: K219 rewritten with the figures at the last code commit, the slow shapes and the three callers.
- CHECKS-1: the texts of S4784 and section 6 say what is seen now. The new order moved it again: under S4784 and S5131 the second slot pattern is refused by an internal error (it was 91 and 108 slots); the 17 is S5179's.
- CHECKS-2: case `one shared helper`, row S5175. CHECKS-3: case `one large cycle`, rows S5176 and S5177. CHECKS-4: row S5171.
- CHECKS-5: the `regions` cases require the text "pattern too large" (`WALK_SAYS`); row S5180 makes eight of the ten red by it.
- CHECKS-7: `slots_case` reads `refused` when a compile fails.
- CHECKS-8: S5130 deleted, S5179 (plant C9) in its place.
- CHECKS-9: tests/recursion/k219.rxt, three patterns from libpcre2 (k219.gen.py), 27 cases.
- ANSWERS-1 = CHECKS-6: `vm_reach`'s header names its three callers and what the record leaves out.
- The order's rows: S5172 (callees not sorted), S5173 (started from the callees' end), S5174 (targets that call nothing not first); part (2): S5178.

## Checks run

CHECKS_PLACEHOLDER

## STATE AT HANDOFF

STATE_PLACEHOLDER
