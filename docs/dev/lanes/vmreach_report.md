# vmreach: the rest of K219, a long chain of groups that call each other

## Summary

K219's chains are near x2 per doubling. No artifact, listing or diagnostic moved. A graph where each group calls several others is better but still over x3 per doubling; it stays in the K entry with its figures.

Whole compile, millions of instructions, before (8c3357f6c) and after:

| family | n | before | after |
|---|---|---|---|
| a chain of groups | 1,000 / 2,000 / 4,000 / 8,000 | 217 / 657 / 2,251 / 8,302 | 102 / 192 / 371 / 730 |
| the .rxt chain of definitions | 8,000 / 16,000 / 32,000 | 8,522 / 32,313 / 125,844 | 951 / 1,891 / 3,776 |
| a chain of cycles of two | 1,000 / 2,000 / 4,000 / 8,000 | 206 / 528 / 1,543 / 5,049 | 145 / 284 / 562 / 1,119 |
| linked and inlined groups in turn | 1,000 / 2,000 / 4,000 / 8,000 | 247 / 701 / 2,271 / 8,050 | 139 / 263 / 515 / 1,018 |
| n/2 groups calling the head of a chain | 1,000 / 2,000 / 4,000 / 8,000 | 320 / 805 / 2,314 / 7,484 | 232 / 451 / 890 / 1,768 |
| three calls each to near groups | 1,000 / 2,000 / 4,000 / 8,000 | 278 / 775 / 2,466 / 8,692 | 237 / 595 / 1,699 / 5,553 |
| `--emit-ir`, n capture groups, limits lifted | 4,000 / 8,000 | 3,678 / 10,878 | 1,918 / 3,837 |

The prototype was at 508 M for 4,000 groups and 3.07 G for 16,000 definitions. It is not what was built, and its file is deleted.

Peak memory of these families is x0.99 to x1.02 of before, and of the ten largest corpus patterns x0.987 to x1.008.

## What was built

`vm_reach` (src/gen/emit_vm.c) answers which targets a called group reaches and which groups those can write. Three readers use it: the size of an inlined call's save block, a linked region's save list (`vm_build_region_saves`), and the inlined call's list when its site is emitted. Each reader uses only the SET (sizes are sums over it, lists are sorted), so the order of the walk is free.

The walk is now a stack that is kept between questions. When target `c`'s walk ends, `reach_end[c]` records how long the stack is: that first stretch is exactly what `c` reaches. A question for `i` takes the longest recorded stretch among `i`, the other targets of its cycle, and all their callees; cuts the stack back to it; and walks only the rest. The two slot sums move as targets go in and out.

WHY THE KEPT ANSWER IS THE WALKED ONE. (a) A stretch taken is what a callee (or a member of `i`'s cycle) reaches, so all of it belongs to `i`'s answer, and no call leads out of it, so nothing behind it is missed. (b) A stretch stays true while its target is on the stack: a cut goes back to another whole stretch, and if that one still holds `c` it holds everything `c` reaches. A target put in again has no stretch until its own walk ends (S5131 removes that rule). Case by case:

- Recursion cycles: every target of a cycle reaches the same set. The walk follows calls inside the cycle to the end (S5130 stops there), and the end is recorded for all of them.
- A call into a group that holds the caller: a call inside k nested targets is an edge of each, so this is a cycle like any other.
- Groups never reached: a group no call names is not a target. A target the main pattern never reaches is walked like the others, as before.
- Duplicate names: a call is resolved to one number before the graph exists. A group inside two targets: the mark on each group counts it once.
- Conditionals: only `(?(DEFINE)...)` is implemented, and it leaves ordinary groups; the others are refused before this code.
- The `{0}` body, lookarounds and atomics: a body's groups are listed by `vm_walk_caps` and its per-copy slots by the count pass; neither changed. The sums start again from an empty stack once those counts exist.

Inlined targets are now walked callees first with the linked ones between them, once before the slots are counted and once for the save lists. Asked in site order they started from nothing.

SIBLINGS, by grep over src/gen and src/facts for a walk or list read again at every group, target or call: 5 sites. `vm_reach`, its sum of capture slots and its sum of per-copy slots: fixed. The `--emit-ir` group rows, which read all events for each group: fixed (S5133). The name of a PENDING slot, searched for over the groups at each write (`vm_slot_name`): under 5% at 4,000 groups with the limits lifted, left. src/facts has none (`groups.c` memoises widths). The walks that read each target's whole body are bounded by the parenthesis nesting limit.

LEFT, in K219: the graph with several calls per group. Its profile at 4,000 is `vm_reach` 44%, `vm_reach_back` 13%. Three calls each to ANY later group got slightly dearer, 793 to 843 M at 4,000 (x1.06).

## Checks run

- Identity against the compiler before the fix, comparing exit code, stdout, stderr and every file written:

| population | runs | files | moved |
|---|---|---|---|
| corpus patterns, byte and utf8: auto, vm, dfa and the listing (auto, vm) | 63,210 | 60,302 | 0 |
| 4,000 generated patterns (calls, cycles, DEFINE and `{0}` bodies, shared names, lookarounds, conditionals), 7 option sets and the listing | 32,000 | 40,338 | 0 |
| another 4,000, mostly refused for a conditional, 7 option sets (before the listing fix) | 28,000 | 19,146 | 0 |
| the .rxt files of tests/ and examples/, byte and utf8 (before the listing fix) | 996 | 248 | 0 |

  The generated set can tell: with S5130 planted 9,289 of its 28,000 runs without the listing move, with S5131 4,156.
- New checks: tests/resource Section 1f, `regions` (four shapes) and `listset`, counts and no clock; run_recursion_diff.sh section 6, a second slot count. Against the compiler before the fix, run to the end: the four `regions` checks and `listset` fail, because that compiler prints no such records (that its walks grow is shown by the table above and by S5126 and S5133, which put them back); the slot count passes on both, as an answer control must. Six other lines of that run fail only because the old compiler's copy had no `pcrec-harness` beside it.
- Sabotage, once each through the matrix: S5126 to S5130, S5132 and S5133 DETECTED; S4784 (its anchor moved, re-aimed) and S4785 DETECTED. S5131 was UNDETECTED at first (no committed pattern told it apart), so the second slot count of run_recursion_diff.sh was added; it is DETECTED by that count, 108 for 107. S5130 is a wrong answer: 13 corpus checks fail. S5128's restored loop counts its own steps; a loop that does not count is not seen by these checks.
- Suites: rc=0 for test-core, test-alloc, test-resource, test-registry, test-recursion, tests/codegen/run_vm_identity.sh, run_ir_listing.sh, test-cpset-structure, test-doc-lint, test-spec-history, test-cloud-population, test-claudemd-size, `make strict`; no stale sabotage anchor. The mech shard table is regenerated from measured_mech.tsv. No `.rxt` file was added, so no pin moved.

## STATE AT HANDOFF

All work is committed on lane/vmreach. Nothing merged; main and lane/landstack5 not touched. The rulings file was empty at every step. OWED: the cloud runs named in the handback message.
