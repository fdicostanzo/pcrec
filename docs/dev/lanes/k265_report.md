# Lane k265: a loop never gives back before a group and its reference (K265)

STATE: stopped (the box lock; the runs under "State at handoff" are owed)

## Summary

`b+(k*+)\1` on `bbk` answered no match; right is 0..1. Fixed for the class, at the one place the
fact is made: a reference that can be empty has no first-character set when its group's text can
have been set by a cut or by a loop (`PossCap.varies`, `cap_index`, `first_eval` in
src/opt/possessify.c). ARM B as a whole stays on, and there is no new fact kind.

**The proof possessify needs from a follow that may be empty:** if what follows can take nothing at
a place the loop could give back to, it can take nothing at the loop's end too.

Items tested against that, each by a run on every text of `b`, `k`, `c` up to 5 letters, at every
start, against libpcre2 10.46 with NO_AUTO_POSSESS, and Python where it can say the pattern
(`k265_evidence/shapes.txt`, 61 patterns; 57 compile):

| item | before | why |
|---|---|---|
| reference, the group under a cut or holding one | WRONG | the cut gives up the group's empty way |
| reference, the group set by the loop itself, NO cut: `(?:b(c?)k)+\1` | WRONG | the last pass sets it. Not in the K265 report |
| reference and group in one cut, a loop around it: `(?:cb+\|(?>(?:\1\|k)(k*))){4}` | WRONG | the loop comes back to the reference |
| a cut that settles another branch: `b+(?>(k)\|(c*))\2` | WRONG | same as the first |
| two groups of one name: `(?J)b+(?<n>k)?+(?<n>)\k<n>` | WRONG | the first SET group is read |
| caseless group or reference; a group holding the reference | WRONG | same as the first |
| the loop in an atomic group: `(?>b+(k*+)\1\|bbk)c` | WRONG, a match that is not one | the other branch is tried |
| reference to a group that holds the loop: `(b*(k*+))\1` | right | the group can begin with the loop's own letter |
| lookaround holding the group or the reference; a call | right | they widen by themselves |
| branch-reset group | not built | `(?\|..)` is refused |
| a conditional on the group | not built | `(?(1)..)` is refused |
| `&` operands | cannot stand beside a reference | refused |

**Other readers of the same reasoning.** The fact is made at 1 site and read by 3 questions: the
marking walk, the removal of a harmless cut (`pcrec_discharge_atomic`) and the callout refusal
(`co_seal`), both through `pcrec_poss_survey`. All are fixed with it. `pcrec_uniq_iteration`
(2 calls, src/opt/revdet.c) and `pcrec_revdet_first` ask about the loop's body, not what follows.
No skip or prefilter reads ARM B's set: `first_of` is static to the file (grep `first_of`,
`poss_survey`, `giveback`, `uniq_iteration` over src/ and memfn/src/).

**Why run_possdiff.sh missed it.** In every reference pattern it had, the group stands before the
loop or cannot be empty, so its text never changed where the loop gave back.

### A second bug, not fixed here

A loop's body with two empty ways that leave a group unset first and set second.
`(?:b(?:|())k){2}\1` on `bkbk` answers no match; libpcre2 and Python answer 0..4. Also
`(?:b()??k){2}\1`, `(?:b(?:|(c?))k){2}\1`, `(?:b(?:|())k)+c\1`. It is right with
`--harness=no-possessify` and wrong with `--harness=no-poss-bref-first`, so it is not ARM B: the
test for "one way to run an iteration" (`body_admits_unique_iteration`) counts letters, not
groups. The exact-count row is in v0.1.0-beta, and in the other two releases (read from the source,
not run there). Shapes: `k265_evidence/second_bug.txt`. The new sweep's generator
does not write this shape.

## Decisions

- Widen at the reference rather than ask each loop which groups it holds. Cost: a group set before
  the loop starts loses its loop too (`(k*+)b+\1`), and so does `b+(?>(k*)\1)`. The corpus count is owed.
- A group under a loop of one fixed count is not counted: such a loop never gives back.
- tests/lib/p2gen.py takes `nap=1` (libpcre2 without its own auto-possessification): by default
  libpcre2 loses the match in the two-names block. That is U32's fault in a new shape, added to
  U32; no U33.
- The mech shard table was written with `--shards 120`: `make cloud-reweight KIND=mech` would have
  put it back to the 90 that reached the time limit.

## Checks run

- Premise: `b+(k*+)\1` on main's build 63 of 2,005 cells wrong; 0 with `--harness=no-poss-bref-first`.
- The 61 hand shapes on the fixed build: only the second bug's `(?:b(?:|())k){2}\1` is wrong.
- tests/possessify/refempty.rxt on the final code: 440 cases pass. On main's build 205 of them fail.
- Sabotage anchors: none stale. `cloud_population.sh`: all kinds hold their populations.
- NOT RUN: the sweep's own population (about 1,590 patterns), the plants S5810 to S5814, every suite.

## State at handoff

Queued: `/var/tmp/pcrec-pcrec/scratch/k265/q.sh`, detached, waiting on the box lock since 12:01
(label `k265-suite`). It writes, in that directory:

1. `corp.out`: corpus and possdiff patterns whose possessive count moved, old build against new.
   More than 20 lost without need: tell main before going on.
2. `suite.out` (must be 0 wrong), `suite_old.out` (must be red), `suite_nop.out`, `rand.out` (2,500 random).
3. `regen.out`: the corpus pins, written into the tree; commit the diff.
4. `axes.out`, `codegen.out`, `poss.out`; their exit codes are in `q.log`.

Then: set `ARMED_FLOOR` in refempty_diff.py from `suite.out` (it is 1, a placeholder); check the
sweep takes about a minute; fill the counts in here; commit; dispatch cloud `test`, `recidentity`,
`asan`, `axes`, and `mechrows` with S5810 to S5814, S3440, S5116, S5138, S5143, S4584, S45 to S48.

Rulings applied: R-x of 2026-12-27.
