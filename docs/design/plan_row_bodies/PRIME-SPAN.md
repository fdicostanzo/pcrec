# [PRIME-SPAN] — DFA walks over a run of one byte class answered by a span scan

Filed 2026-12-09 by the owner: "Prime run: file unscheduled with a note to the kit. I'd want to have the item look for the general case and a census." UNSCHEDULED.

## What was seen
U3 step 3d-A (lane u3ba, docs/dev/lanes/u3ba_report.md on lane/u3ba): `(?<!x{300})c+` on the bench's `grow-x299/300/301-c` subjects stays about x2.1-2.6 vs the VM twin. The priming walk, the forward counter and the reverse pass each step the 300-byte `x` run as a dependent table chain (u3slow report, Mismatch). The priming table there is a counter-with-reset: the state is min(trailing run of the class, W) (manager's reading, hand-worked). 3d-A's FOLD (one class, no reset) and SYNC (a reset byte near) shapes are its two special cases; a backward span scan of the trailing run answers the general one 16-32 bytes per step.

## When taken
1. The GENERAL case: which DFA walks (priming, forward scan, counters, reverse/landing passes, and the VM's own loops) can step a run of one byte class, and which table shapes (self-loop states, counter chains with reset, multi-class runs) a span scan answers exactly.
2. A CENSUS over the corpus and the bench roster: how many artifacts hold such a walk, and the run lengths real subjects reach in it.
3. Only then a design. The span forms are the kit's (span-loop, span-vector, vrun; a BACKWARD span does not exist today): memfn/docs/ideas.md 2026-12-09.

## Link
The owner linked this row to [ENG-COMPOSE] (2026-12-09, "Link it to the island item as well"): a span scan answering a run inside a DFA walk is one more island/hand-off shape, so the engine-composition architecture note's site map should list it, and this row's general case should be framed in that note's shared shape once it exists.
