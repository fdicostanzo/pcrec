# Lane caretrm: RM-1 and RM-3, the two clean-ups in front of the one-pass `^` search

## Summary
RM-1 (`ca84e0ac7`) is built and moves no emitted byte. RM-3 is built; ruling R-2 (ask the fact plainly) is in. Ruling R-1 (skip a
dead branch, by the NEVER column) is NOT in: I built it, and it takes 7 movers to 104. STOPPED; a new ruling is needed.
Generated patterns that move against the merge base (byte; 6,000 of seed 1 / 6,000 of seed 2):

| "every way passes a start anchor" | seed 1 | seed 2 | what moves |
|---|---|---|---|
| as committed: nothing skipped | 7 | 6 | one attempt becomes a split |
| R-1: NEVER column (`walk_never_column.patch`) | 104 | 106 | seed 1: 101 splits become plain; 3 of the 7 stay |
| two arms: `(?!)` counts, a call reads its body (`walk_leading_never_and_calls.patch`) | 1 | 0 | one attempt becomes a split |

- **My first cause was wrong in part.** Of the 7, four have a `(?!)` in front of a branch; three CALL a group in the branch
  (`(?(DEFINE)(\A[^\s\S]a\Z))(?:\Gb|(?1)[^\s\S])`), and the walk does not look through a call.
- **Why R-1 cannot give 0.** `(?!)` is a negative lookaround, which the column answers NO, so it is not seen as dead. `[^\s\S]`
  is dead to the column, but today's compiled form keeps it alive at the start: `^a|[^\s\S]b$` IS a split today and stops being
  one. The old test never asked "can it match?"; it asked whether the compiled form can start anywhere but at the anchor.

## Decisions
- **RULING ASKED, "seven movers":** (a) accept the 7 as they are; (b) R-1 as ruled, about 25 lines, and accept its movers (the
  truest reading of the property); (c) the two arms, about 5 lines, 1 mover in 12,000, but `(?!)` is then a dead shape named by
  hand, which R-1 forbids. With 0 movers as the goal I lean to (c); it is the closest and not exactly 0. The one left is
  `(?(DEFINE)((?m:^)\z))(?:(?!b)^\B\Z|(?1)[^\s\S])`. Answers were compared for the 7 only: equal, 7,737 searches each.
- R-2: over the 6,688 real patterns `used` of `never_matches` goes `no` to `yes` on 145 and nothing else in `--emit-facts` moves.
  No committed pin needed a change in the checks run so far.
- S5481 is not used: its row waits for the ruling, as do R-1's new cases.
- A1 is three conjuncts: A1 (DFA chosen), A1p (partly anchored, more than one attempt asked), A1m (not proven to match nothing).
  Their dead readers are deleted; `declines.tsv`: 4 candidates A1 to A1p, admits the same. S306, S1188 re-aimed; S5475-S5480 new.
- One slip: a stray file `/tmp/x`, listed and deleted.

## Checks run
- `caretrm_evidence/bytecmp.py` against `5e98b8300` (C, exit code, stderr). RM-1: 6,688 real patterns, six arms, 0 moved. RM-3 before
  R-2: the same patterns, default engine, 0 moved. R-2's own C text over them is the queued job below.
- S5475-S5480 planted by hand, each red for its reason; S5478's line changed since (R-2) and was not planted again.
- On the final source: `make strict`, run_facts_checks (25), check_declines, sabotage anchors, all green.

## State at handoff
Branch `lane/caretrm`, not merged; the final sha is in the message. OWED, both queued on this tip:
- `200-caretrm-rm3f-bytes`: one process, six arms, 12,721 patterns; not between 01:00 and 02:45. It WILL end red on the 7.
- `202-caretrm-sections2`: not before 02:50 on 2026-12-26; 22 sections. No test section has run on either unit yet.
- Main sends: cloud `test`, and `mechrows` S219,S306,S440,S1157,S1176,S1188,S3032,S5475,S5476,S5477,S5478,S5479,S5480. The other
  engine flags of `emit_sweep.py` have not been run.
A ruling that changes the walk makes both jobs stale: cancel and queue again.
