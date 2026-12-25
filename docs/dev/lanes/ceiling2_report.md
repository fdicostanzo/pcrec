# lane ceiling2: K236, repairs from review r350 (2026-12-24)

## Summary
r350's F1, F3, F4, F5 and F7 are repaired on `lane/ceiling`. The lane was cut by a power loss at 12:23; a second agent read the unfinished
rewrite against the rulings, kept it with one correction (a scan's iteration under way when the length tests are off) and finished.

**F1, F3, the class.** `vm_hold_rep` (src/gen/emit_vm.c) reads its price from a table of the ways out of a loop:
| way out | left on the stack | who pays |
|---|---|---|
| an iteration that consumed | the body's constant part; a greedy loop's own frame | its first byte |
| an iteration that matched empty | the same | nobody: as many as the count allows, one for an open tail |
| a LAZY loop left with iterations to go | one frame, the one that would run another iteration | nobody (F1) |
| a body that can never consume | every iteration is an empty one | nobody, and so no price per byte (F3) |
| a cut loop (possessive, atomic) | the trail; the frames only while it ran | the first byte; a proved possessive lazy loop runs greedy (K258) |
| a scan that gives bytes back | the trail the scan wrote | nobody: the bytes are free again |

**F4.** A witness in tests/vm/ceiling_check.py for each term, and a row for each of twelve: S5400 lazy frame, S5401 atomic mark, S5402 lookbehind
slots, S5403 counter trips, S5404 `\K`, S5405 body that cannot consume (a least-stamp cell: 13, 2 with the term dropped), S5406 lookbehind retry
frame, S5407 call frame, S5408 island, S5409 revdet base, S5410 and S5411 the two halves of the cycle price.
Of the eight terms the review left open: seven have a witness. The `mrl` peak has two, no row (the id range is used up).
The eighth, call delivery, has none: 12 delivering sites priced at 204 trail entries hold 133, so dropping their 24 stays covered.
I did not prove that none can exist. The new give-back term has none either: the trail compaction frees those writes first.

**F5.** The price is taken after the size stops. Instructions, before this lane and after (the critic's `xdeep`, 200 to 1600 copies):
15.8 G to 0.61 G, 27.5 to 1.11, 48.8 to 1.94, 87.2 to 3.77, each within 0.2 % of the code before K236.
EXCEPT where the `K` ladder can act (a counted loop in the pattern): it compares the price of attempts that are stopped, so the first walk still
runs before the stops. That family with a counted loop, 1000000 frames: 192.6 G to 23.8 G; before K236 it was 7.7 G.

**F7.** Both comments and the K236 entry are corrected. F2 (K258) and F6 were not this lane's.

**Corpus stamps** (6,462 patterns; default, `--tune=-2`, VM): 33, 33 and 51 move, ALL UP, none down. Largest: 7 to 204 (two), 2 to 122, 1 to 87, 1 to 68.
No other artifact byte moves. The one pattern listed as OTHER, `a(?C)b`, carries the output file's name; built under one name it is identical.

## Decisions
1. For main: is the 3x on refused patterns with a counted loop acceptable? I kept it: without that figure the ladder could pick a `K` that lowers the reach.
2. For main: a PCRE2 bug to file, no U number taken. `((?:a|\1*)b)` on `b`: libpcre2 10.46 says no match, and matches with NO_START_OPTIMIZE. pcrec
   matches, and so does main's build. It is the one answer difference in the generated run. Repro: ceiling2_evidence/p2.py.
3. For main: two free sabotage ids would give the `mrl` peak its rows; its witnesses are in the check.
4. The price does not count on the trail compaction, so it can be lower than what an artifact really reaches.

**ARCHITECTURE NOTE.** No new seam. The price stays in `vm_cost`, one `Hold` an array. `vm_plan_ceiling` is split: the first figure (which the ladder's
floor reads through `Job.vm_subject_ceiling`) and `vm_plan_ceiling_search`, which raises it to the exact one once the size stops have passed.

## Checks run
- Generated patterns, the critic's generator: 10,200 (3,600 aimed at counted lazy loops, 6,600 general); 1,407 + 2,666 stamped over 1 and run up to
  their stamp (lengths over 40 sampled): 0 give-ups, 1 answer difference (decision 2). They ran before the last comment edits, on the same code.
- `run_subject_ceiling.sh`: green, 55 s at 3 processes, 342 patterns stamped over 1, 1.7 M answers equal to libpcre2's.
- The twelve rows' edits applied by hand to a borrowed copy, against the check's fixed patterns: each red for its own reason. NOT yet through the matrix.
- `make test-vm`: green (190 s), the listings among it. `make strict`: green. Spec table limits.md 8a: the six figures hold.
- test-cloud-population's mech, axes and san tables: green, with twelve rows added to the mech table by hand. Sabotage anchors: 0 stale (S5257, S5366, S5367 re-anchored).
- test-rungselect was cut by my own 20:00 deadline at 147 s, no failure line until then: NOT a result.

## State at handoff
All committed on `lane/ceiling`; no queued jobs. OWED (not started, the owner has the box from 20:00), from the worktree root:
- `make -k -j4 -Otarget test-core test-possessify test-rungselect test-counterk test-recursion test-registry test-codegen test-gentimeout`
- `scripts/cloudrun --owner ceiling2 --kind mechrows --rows S5257,S5366,S5367,S5400,S5401,S5402,S5403,S5404,S5405,S5406,S5407,S5408,S5409,S5410,S5411 --name ceiling2`
  (rows S5400 to S5411 carry a PREDICTED figure until then).
For main: the abi number, the changelog line, a code critic round. Evidence and drivers: docs/dev/lanes/ceiling2_evidence/.
