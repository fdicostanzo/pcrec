# Review r310 vmreach-code (code, three critics): the call-graph walk of K219

Subject: lane/vmreach 8700506fb against 8c3357f6c (its parent, lane/landstack5; not the merge-base with main). `vm_reach` goes on from the longest part of the last walk that is exactly a callee's reach, the slot sums are kept as targets go in and out, both passes ask every target, and the `--emit-ir` listing reads its events once.

Result: no wrong answer, artifact byte, listing or diagnostic was found. Two findings should be fixed before landing: an ordinary shape still grows with the square and costs up to TWICE what it did before the change, and three wrong versions of the change, all of them cost defects, pass the checks. A small prototype of the speed fix (emit_vm.c only) is built, tested and attached; it cures the shape found, not every relative of it.

## Lenses

| lens | model | question | why chosen |
|---|---|---|---|
| ANSWERS | opus | does the continued walk ever differ from a walk from nothing, or a capture from libpcre2? | a wrong save set is a wrong capture |
| COMPLEXITY (with the two standing questions: sibling, general form) | opus | which graphs are still superlinear, or dearer than before? | the promise is a growth claim |
| CHECKS | opus | what can each row and count see, and what wrong version passes? | nine sabotage rows |

Which lens caught what: COMPLEXITY alone found the regression; CHECKS alone found the uncaught wrong versions; ANSWERS and CHECKS each found the "both callers" sentence, and COMPLEXITY its half in the known-issues entry.

Coordinator's instruments: a DUAL compiler (after each walk, walk again from nothing and abort on any difference); the full `emit_sweep.py` run, BASE against DUAL (8,195 pattern rows, 496 composition files): no mover, no abort; 19 plants; the sabotage anchor audit and cloud shard population: green.

## Findings, with proposed dispositions

**COMPLEXITY-1 + COMPLEXITY-2 — speed — FIX-NOW.** A chain in which each group calls the next one and one small helper of its own, the helpers written after the chain, is still quadratic and dearer than before: 177 -> 253, 456 -> 756, 1,362 -> 2,550, 4,586 -> 9,295 M instructions at 1,000 / 2,000 / 4,000 / 8,000 groups (x1.43 to x2.03); as .rxt definitions x2.11 at 16,000. With the helpers written first it is linear (x0.30). Cause: a helper stands between two links in callees-first order, its walk keeps nothing, and the next link walks the whole chain again; and the new first pass does all of it twice as soon as one target anywhere is inlined. It shows from about 400 groups; everyday patterns move by at most 0.05%.
Fix, prototyped (`fix_prototype.patch`, two parts, emit_vm.c only): (1) ask the targets that call nothing first, then the rest callees first; (2) in the first pass, walk only what an inlined target reaches. Whole compile, M instructions:

| shape, groups | before the lane | lane | (1) only | (2) only | both |
|---|---|---|---|---|---|
| helpers after, 4,000 | 1,361 | 2,550 | 450 | 2,518 | 450 |
| helpers after, 8,000 | 4,586 | 9,295 | 886 | 9,134 | 887 |
| callers of one chain, each with a helper, 4,000 | 1,110 | 1,426 | 482 | 953 | 482 |
| callers of two chains in turn, 4,000 | 1,221 | 1,326 | 1,327 | 854 | 854 |
| three calls to any later group, 4,000 | 737 | 786 | 787 | 731 | 732 |
| three calls to the next ones, 4,000 | 2,416 | 1,732 | 1,733 | 1,719 | 1,719 |
| plain chain, 4,000 | 2,221 | 342 | 343 | 343 | 343 |
| helpers that call a helper, 4,000 | 1,056 | 1,843 | 1,844 | 1,794 | 1,795 |
| helpers that call a helper, 8,000 | 3,377 | 6,486 | 6,489 | 3,673 | 3,675 |

NOT cured: helpers that themselves call a helper, written after the chain. They stay quadratic and dearer than BASE, x1.70 at 4,000 and x1.09 at 8,000 with both parts (x1.75 and x1.92 without). The prototype with the dual check: no byte moved and no abort on 6,000 generated graphs; the five walk cases, run_recursion_diff.sh and tests/recursion (2,269 cases) green. It moved the step counts of three of the four `regions` shapes, so those graphs did reach it. Not run on it: the corpus sweep, the sabotage rows. The fix needs a `regions` case for this shape and a row per part.

**COMPLEXITY-3 — doc — FIX-NOW (with the fix).** K219 gives x1.06 as the worst loss; write the figures that stand after the fix, name the shape that stays quadratic and dearer (helpers that call helpers, written last), and the third walk.

**COMPLEXITY-4 — design — (a) is part (1) above; (b) PLAN, no build.** An order that finishes the callee with the largest reach last would also serve helpers that call helpers. It is not built or measured. Main may prefer it to part (1) now, since it is the only form named here that would remove the x1.70 case; otherwise the trigger is a real grammar where `vm_reach` is over 10% of a compile. The 64-at-a-time bit sets wait behind the same trigger.

**CHECKS-2 — check gap — FIX-NOW.** "Keep the shortest stretch, not the longest" passes everything: in all four shapes no target outside a cycle calls two others. On a chain whose groups all call one shared helper: 4,812 / 9,612 steps, the wrong version 644,808 / 2,569,608, and twice BASE's instructions at 3,000. Add the shape and a row.

**CHECKS-3 — check gap — FIX-NOW.** No case has one LARGE cycle. Dropping the ask-a-cycle-once test in either caller gives 162,804 / 645,604 or 161,200 / 642,400 steps for 3,204 / 6,404 or 1,600 / 3,200, with the five count cases green (answers cannot move). One ring with one inlined target covers both; add it and a row per caller.

**CHECKS-1 — false claim — FIX-NOW.** S4784's header and the section 6 comment say 17 slots where 26 are due. The re-aimed row gives 26 there, the right count; it is seen by the new case (91 for 107) and by 13 corpus cases.

**CHECKS-8 — rows — FIX-NOW.** S4784 and S5130 fail the same 13 corpus cases with the same spans, and S5130's `recursion` arm is green. Replace S5130 by plant C9 (the first target after the kept stretch is not read): wrong captures on an acyclic pattern, 56 corpus failures, and the only plant that gives the 17.

**CHECKS-5 — weak check — FIX-NOW.** The `regions` cases accept any exit 1. A plant that dies of `internal error: the spliced callee ...` leaves all four green. Require the "pattern too large" text.

**CHECKS-9 — thin witness — FIX-NOW.** One pinned slot count is the only net for S5131, whose effect is that a good pattern is refused. Add `^(a(b|c)(?2)(?3)(?1)?)(d)(?1)$` with `abbddacbd` and `abcddacbdabbd` as corpus rows (checked against libpcre2; plant C9 is wrong on both).

**CHECKS-7 — harness — FIX-NOW.** `slots_case` reads the last case's file when a compile is refused. One line.

**CHECKS-4 — rows — FIX-NOW, small.** `many callers of one head` is the only case that sees "go on only from the whole last walk" (242,800 / 965,600 steps for 3,204 / 6,404), and no row plants that.

**ANSWERS-1 = CHECKS-6 — doc — FIX-NOW.** `vm_reach`'s header says "as both callers do". There are three: `vm_splice_w` asks in emission order. The answer is right in any order; its walks are not in the `regions` record, which is printed before them.

## PROBED AND HELD
- Identity: 10,000 generated graphs of 2 to 14 groups and 500 of 15 to 60, base = subject = dual (cycles, shared callees, (?R), duplicate names, atomic, lookarounds, counted repeats, back references; VM forced, all linked, no captures, listing, byte and UTF-8). The generator sees the class: plant C1 moves 1,507 of 2,000, S5130 341, S5131 418, C2 601.
- Answers against libpcre2: 10,360 cells of 1,077 patterns, 9,059 of them matching, 0 disagreements.
- The invariant, by reading, by ANSWERS and the coordinator: a kept stretch is closed under calls, so no target left in the walk can hold an end past it. No sum changes between putting in and taking out. No cyclic target is inlined.
- The entry's own figures hold within 8%: the chain, the definitions, both random graphs, the listing, memory.
- Of the coordinator's plants C1 to C10, C10 is equivalent and C7 is CHECKS-2; every other one goes red somewhere.
- 26 and 107 slots follow from the patterns by hand.
- Not probed: `--engine=dfa`, conditionals, generated .rxt compositions (the corpus ones are in the sweep).

## By id
ANSWERS-1; COMPLEXITY-1, 2, 3, 4; CHECKS-1 to 9: all above. FIX-NOW: ANSWERS-1, COMPLEXITY-1, 2, 3, CHECKS-1 to 9. PLAN: COMPLEXITY-4 (b). None rejected.

## Freeze drift
Frozen at main c2da7b47c, origin/main 237bb8409; at hand-back both are fefec5b2a (K224 landed). It touches neither emit_vm.c nor callgraph.c, and no decision or plan row moved. A trial merge of the subject with main conflicts in one file, tests/ci/cloud_mech_shards.tsv: regenerate it.

## Lessons for the guide
- A walk that goes on from the last one is only as good as the ORDER it is asked in: brief the complexity critic to change the order things are DECLARED in, not only the shape. The same graph was x0.30 or x1.87 by that alone.
- A count case for "takes the best of several" needs an input with several to choose from.

## Rulings (main, 2026-12-23)

- COMPLEXITY-1, -2, -4: FIX-NOW, the general form FIRST. Part (1) is a special case of it (a callee that calls nothing is the smallest callee). Order: one callees-first walk that visits the callees of each target from the smallest to the largest, so that the largest finishes last and the next walk goes on from it; "largest" by a number that is linear to compute (the longest call chain below it), never by the reach itself. Part (2) is taken as prototyped. DECISION RULE, set before the data: the general order replaces part (1) if, on every row of the table above plus both helper-of-helper sizes, it costs at most 5% more than "both", and both helper-of-helper rows cost no more than BASE. Otherwise the prototype is taken as it is, K219 names the shape that stays, and 4 (b) waits for its trigger.
- COMPLEXITY-3, CHECKS-1 to -9, ANSWERS-1: FIX-NOW as proposed. S5130 has not landed: it is deleted, and plant C9 gets a new number.
- The emission order of the subroutines and every emitted byte stay as they are.
- Lane vmreachfix (branch off 8700506fb). No second round: the coordinator's dual check (walk again from nothing, abort on a difference) is run by the lane on the final code over the corpus and 6,000 generated graphs, and main reads the diff.
- Process: 1 ACCEPTED as CPLX-13; 2 and 3 ACCEPTED into CHECK-20 and SC-30.
