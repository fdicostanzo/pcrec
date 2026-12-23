# Critic CHECKS: vmreach r310

## Read

COMMON.md, SUBJECT.diff, the changed functions of emit_vm.c, walkwork_case, run_recursion_diff.sh section 5 and 6, the resource and recursion arms of run_sabotage_matrix.sh. style.md; coding.md by its comment rules only (section 4.2), not in full. Against 4.2 the new headers hold (first sentence in plain words, the why-not kept, history short); the false or stale sentences are CHECKS-1, CHECKS-6 and the last line of PROBED-AND-HELD.

## Findings

`CHECKS-1` | CONFIRMED | severity: maintenance (a false reach claim in a check and in a sabotage header) | effort: small | blast radius: S4784's header, the section 6 comment | tests/recursion/run_recursion_diff.sh:540-542, tests/mech/sabotages/S4784_reach_stops_at_callees.sh:4-9

The re-aimed S4784 no longer does what its header and the section 6 comment say. Both claim 17 slots where 26 are due on `^(?:(a(?1)?b)((?1)c)){0}(?2){1,3}$`. The S4784 plant compiler prints `RX_NSLOTS 26` there, the right value, so the first `slots_case` is green under the row. The row is seen in section 6 only by the NEW case (91 for 107). Cause: callees are asked first, so "read one target after the kept stretch" is no longer "stop at the direct callees": group 1's whole stretch is already in the walk. The plant now cuts only the targets that are new to one ask (a cycle, or two callees not in the walk). Command: `kit.py cc plant:S4784 o.c -- PAT`, then grep RX_NSLOTS (subject and base: 26 and 107). The 17 is what plant C9 gives.
Fix: put "91 where 107 are due, second case" in both texts. No committed row was seen to redden the 26 case (S4784, S5130, S5131 all give 26); C9 does.

`CHECKS-2` | CONFIRMED | severity: speed (uncaught cost regression in the new code's one choice) | effort: small, one more `reach_shape` and a row | blast radius: tests/resource Section 1f | tests/resource/run_resource_tests.sh:1645-1669, src/gen/emit_vm.c:8235

No check sees plant C7, "keep the SHORTEST non-empty stretch instead of the longest". All its nets are green (STATUS: walk cases 5 ok, recursion_diff rc 0, harness 2269/0), and its steps equal the subject's on all four shapes at 400 and 800. The answers cannot move (any stretch is exact), so it is a cost defect, and an ordinary shape shows it: a chain whose groups all also call one shared helper, `(?<g0>a(?&g1)(?&h))...(?<gN>b)(?<h>c)`. First `regions` record at N=400/800: subject 4,812 / 9,612 steps; C7 644,808 / 2,569,608 (x3.99). In all four committed shapes a target outside a cycle has one distinct callee, so there is never a choice between two stretches.
Fix: add this shape (cap 12 fits it: 12.0 a target, so give it 14) and a sabotage row.

(CHECKS-2, cost) `instr` on the same shape at N=3,000 (CHECKS/helper3000.txt): base 1,482 M, subject 374 M, C7 2,894 M. The wrong version is twice as slow as the code before the change, with every check green.

`CHECKS-3` | CONFIRMED | severity: speed (uncaught regression, K219's own class) | effort: small, one shape and one or two rows | blast radius: tests/resource Section 1f | src/gen/emit_vm.c:8411-8414 and :8736-8738

Nothing counts ONE LARGE cycle; `cycles` has cycles of two. `vm_reach` scans every member of the cycle at each ask, so both callers must ask a cycle once. Two plants of mine, compiled from the subject's emit_vm.c with one edit each (CHECKS/own/D2, D3):
- D2 drops the new `same_cycle ... continue` in `vm_plan_regions`. Ring of N plus one inlined target, N=400/800: 162,804 / 645,604 steps (x3.97); subject 3,204 / 6,404.
- D3 drops the same skip in `vm_build_region_saves`. Ring of N (`(?<gi>a(?&gi+1)?)`, the last calls the first): 161,200 / 642,400 (x3.99); subject 1,600 / 3,200.
On the four committed shapes both stay at 4,604 / 9,204 steps or less, 11.5 a target, under the cap of 12 and at x2.0: green. S4785 plants the opposite error (lists shared across cycles).
Fix: a `ring` shape with one inlined target covers both.

`CHECKS-4` | CONFIRMED | severity: maintenance (a case with no reach proof) | effort: one row | tests/resource/run_resource_tests.sh:1669

`many callers of one head` is the only case that sees the prototype's limit, "go on only when the callee's stretch is the WHOLE last walk" (my plant D1: `reach_end[r].n == v->reach_n`): 242,800 / 965,600 steps there, unchanged on the other three. No sabotage row plants it: S5126, S5128 and S5132 redden this case but each reddens another one too. Without a row, deleting the case or shrinking its shape loses K219's difference from the prototype silently. Fix: a row with D1's edit.

`CHECKS-5` | CONFIRMED | severity: maintenance (the four cases cannot tell a refusal from a crash of the invariant) | effort: small | tests/resource/run_resource_tests.sh:1665-1670, :1316

The four `regions` cases run with `WALK_RC=1` and read only the step record, so ANY exit 1 passes. Plant C1 on `down` N=400 exits 1 with `internal error: the spliced callee for group 17 reserved 1155 save slots and needs 0`, where the subject says `pattern too large`; its walk.out shows all five cases OK. C1 is a wrong-capture defect (see the plant table). Fix: for these cases also require `pattern too large` in the log (and no `internal error`).

`CHECKS-6` | CONFIRMED by reading | severity: doc (false sentence) | effort: one line | src/gen/emit_vm.c, `vm_reach`'s header, "Asked callees first, as both callers do"

There are three callers: `vm_plan_regions`, `vm_build_region_saves` and `vm_splice_w`. The third asks at each inlined target's first site, in EMISSION order, callers before callees. Its result is right (the walk is exact from any earlier state) and its cost is held by the text it emits, but the sentence is false, and its steps are added after `pcrec_walk_trace("regions", ...)` has printed, so no count sees them. The known-issues text ("once for their save blocks and once for the save lists") leaves out the same third walk. Fix: name `vm_splice_w` in the header as the caller that asks in any order, and say its walks are not in the record.

`CHECKS-7` | CONFIRMED | severity: maintenance (a stale file read as a result) | effort: one line | tests/recursion/run_recursion_diff.sh:546-551

`slots_case` writes the same `$WORKDIR/slots.c` for each case and never empties it, so a refused compile is judged on the case BEFORE it. Under plant C8 the second pattern dies of an internal error and the line reads "allocates '26' slots, expected 107". Today 26 and 107 differ, so it still goes red; a later case with the count of its neighbour would pass on a compile that failed. The old single case could not do this. Fix: test pcrec_run's exit status, or give each case its own file.

`CHECKS-8` | CONFIRMED | severity: maintenance (two rows, one defect) | effort: small | tests/mech/sabotages/S4784_*.sh, S5130_*.sh

On this code S4784 and S5130 are the same defect to every check: the same 13 cases in tests/recursion fail with the same wrong spans (k210.rxt:60-72, k69.rxt:85, mrl.rxt:46-55 and :78). S4784 also reddens the second slots case; S5130 reddens nothing else, so its `recursion` arm is green and the row adds no detection. The class S4784 named, "a callee's callee is missed" on calls without a cycle, is now planted by neither for the first slots case (CHECKS-1). Fix: drop S5130 or its `recursion` suite. A more useful row is plant C9, "the first target after the kept stretch is not read": it is the off-by-one this code invites, it gives wrong captures on an acyclic pattern (table below), 56 harness failures, and it is the only plant seen to redden the 26 case.

`CHECKS-9` | CONFIRMED | severity: maintenance (one witness for a defect that refuses good patterns) | effort: one .rxt row | tests/recursion/run_recursion_diff.sh:553, S5131

Only the 107 case sees S5131: walk cases 5 ok, harness 2269/0, and one recursion_diff line (108 for 107; its header is true). The effect is more than a mis-sized block: under S5131 `^(a(b|c)(?2)(?3)(?1)?)(d)(?1)$` is REFUSED with `internal error: the spliced callee for group 2 reserved 3 save slots and needs 6`; the subject accepts it and agrees with libpcre2 on `abbddacbd` and `abcddacbdabbd`. The section's comment lets a layout change re-pin the count, which would drop the only witness. Fix: that pattern as a tests/recursion row (span oracle, no pinned layout).
I found no wrong ANSWER for S5131 and argue there is none: a stale stretch only leaves out targets below the region asked, and each of those restores its own set on return. The region's own groups and its cycle's are always walked fresh.

### Plant table (nets from STATUS; answers from my runs)
| plant | walk cases | recursion_diff | harness | class |
|---|---|---|---|---|
| S4784 | ok | red, 107 case (91) | 13 | answer (cycles) |
| S5126 | 4 red | ok | ok | cost, header true |
| S5127 | `cycles` red | ok | ok | cost, header true, sole witness |
| S5128 | 4 red | ok | ok | cost, header true |
| S5129 | `turns` red; `down` red by a little (11,380 for 801 targets) | ok | ok | cost, header true |
| S5130 | ok | ok | 13, same as S4784 | answer |
| S5131 | ok | red, 107 case (108) | ok | internal error or size |
| S5132 | `turns` and `one head` red | ok | ok | cost, header true |
| S5133 | `listset` red (808,404 for 200) | ok | ok | cost, header true |
| C1 | ok (CHECKS-5) | 197 lines | 1264 | ANSWER: `^(a(b\|c)(?2)(?3))(d)(?1)$ -fno-splice-calls` on `abbddacbd` gives group 2 = (6,7), libpcre2 (1,2); internal error by default |
| C2 | ok | 13 lines | 288 | internal error: `^(ab?)(c(?1))(d(?1))(?2)(?3)$` by default; with -fno-splice-calls a larger artifact (32,376 for 31,848 bytes), same answers |
| C3 | `one head` red (no record) | 6 lines | 192 | internal error: `^(ab?(?1)?x)(c(?1)c?)(?2)$` |
| C4 | ok | 2 lines ([A==B]) | ok | internal error, only with -fno-splice-calls in what I ran: the 107 pattern |
| C5 | 4 red | 17 lines | 263 | internal error on most patterns |
| C6 | `cycles` over the cap in my run (283,400) | not in STATUS when I ended | same | cost; same bytes on 3 patterns |
| C7 | ok | ok | ok | COST, uncaught: CHECKS-2 |
| C8 | ok | red, 107 case only | ok | internal error on that pattern |
| C9 | `cycles` red | 3 lines | 56 | ANSWER: `^(a(b\|c)(?2)(?3)(?1)?)(d)(?1)$` on `abbddacbd` gives group 1 = (5,9), libpcre2 (0,4) |
| C10 | ok | ok | ok | EQUIVALENT: `vm_plan_regions` sets every `rgn_own` to 0 before it walks, so `reach_own` is 0 there |

## PROBED-AND-HELD

About 300 compiles in all; largest size 800 targets for steps, 3,000 for instructions. Three plants of my own (CHECKS/own, built from the subject's emit_vm.c) beside the coordinator's 19.
- **26 and 107 by hand.** 26 = 6 pair slots + 2 pending + 3 inlined sites x 6. 107 = 14 pair slots + 6 low-water (one per emitted `c?`) + 5 pending (groups 1, 2, 4, 5, 6) = 25, plus save blocks 82: `(?2)` 5; `(?1)` 8 with its inner `(?2)` 5, in each of groups 5 and 6 = 26; `(?4)` 3; `(?5)` and `(?6)` 11 + 13 each = 48. Both follow from the pattern, and base prints the same.
- **What the counter leaves out.** Taking back (`vm_reach_back`): each target or group taken out was put in, and counted, before, so it is at most a constant factor. The cycle scan counts callees, not members; a member of a cycle has a callee, so it is covered. The save list copy and its sort run only while the size stop is not passed. The walks of `vm_splice_w` are after the record (CHECKS-6), held by emitted text (by reading, not measured).
- **Superlinear shapes that pass.** One large cycle and a shared helper under a wrong version (CHECKS-2, -3); on the subject both are linear. The entry's own LEFT (1), three calls each, has no case, which the entry says openly.
- **`listset`.** 4,002 / 8,002 events for 200 / 400 groups; the cap of 40 is twice the need. S5133 is 100 times over.
- **WALK_RC, WALK_ARGS, WALK_IR** are all emptied after the block and read as `${X:-}`; nothing leaks to `work_source`. The second `WALK_ARGS=` is a leftover with no effect.
- **"8 to 10 a target"** is true (3,204/401 and 4,004/401).
- **Comments.** No text left names `vm_splice_nw`, `seen_rgn` or `vm_reach_cap_slots` in src or tests (two old reviews do). In `vm_build_region_saves`, "its sum is of the slots counted since" is hard to read: the last walk was summed BEFORE the slots were counted, and that is why it is emptied.

## End
CRITIC COMPLETE
