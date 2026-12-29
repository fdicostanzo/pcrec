# Lane k265: a loop never gives back before a group and its reference (K265)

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
marking walk, the removal of a harmless cut (`pcrec_discharge_atomic`) and the advice in the callout refusal
(`co_seal`), both through `pcrec_poss_survey`. All are fixed with it. `pcrec_uniq_iteration`
(2 calls, src/opt/revdet.c) and `pcrec_revdet_first` ask about the loop's body, not what follows.
No skip or prefilter reads ARM B's set: `first_of` is static to the file (grep `first_of`,
`poss_survey`, `giveback`, `uniq_iteration` over src/ and memfn/src/).

**Why run_possdiff.sh missed it.** In every reference pattern it had, the group stands before the
loop or cannot be empty, so its text never changed where the loop gave back.

### A second bug, not fixed here: K266

A loop's body with two empty ways, the first leaving a group unset and the second setting it.
`(?:b(?:|())k){2}\1` on `bkbk` answers no match; libpcre2 and Python answer 0..4.

- **Site**: `body_admits_unique_iteration` (over `gk_build`), src/opt/possessify.c.
- **The rule it breaks**: "there is exactly one way to run an iteration" (U1). It is decided on the
  body's letters. An alternation of two empty branches adds no letter, so the body reads as having one
  way, and it has two, which differ only in what they leave in the group. The proof takes "one way"
  to mean that running the iteration again changes nothing, and `\1` can see the difference.
- **Why `(?:|())` fails and `(?:()|)` does not**: the loop keeps the way tried FIRST. In `(?:|())`
  that leaves group 1 unset, `\1` fails, and the second way, which would set it, is gone with the
  loop's retry points. In `(?:()|)` the first way sets the group and `\1` matches at once.
- **Which rows**: the exact-count row (`{2}`) and the disjoint one (`(?:b(?:|())k)+c\1`). Both read the
  same test. Also wrong: `(?:b()??k){2}\1`, `(?:b(c?)??k){2}\1`, `(?:b(?:|(c?))k){2}\1`,
  `(?:b(?:|())k){2}(\1|c)`. Right: `(?:b(c?)?k){2}\1`, `(?:b(?:(c)|c)k){2}\1`.
- **Not ARM B**: right with `--harness=no-possessify`, wrong with `--harness=no-poss-bref-first`.
  `(?:b(?:|())k)+\1` was wrong too; K265's rule covers it, because a loop sets the group.
- **The other direction**: the harmless-cut removal reads the same test. With
  `--harness=no-possessify`, `(?:b(?:|())k){2}+\1` answers 0..4 where libpcre2 has no match.
- **Another reader to check**: `pcrec_uniq_iteration`, 2 calls in src/opt/revdet.c. Nothing wrong was
  seen there.
- **Releases**: the exact-count row is in all three (read from the source, not run there).

Shapes: `k265_evidence/second_bug.txt`. The sweep's random generator does not write this shape
(`rand_pattern`'s comment); K266's lane should let it.

## Decisions

- Widen at the reference rather than ask each loop which groups it holds. Cost: a group set before
  the loop starts loses its loop too (`(k*+)b+\1`), and so does `b+(?>(k*)\1)`. In the corpus
  (927 patterns with a reference, 788 compile alone, 159 had a possessive loop) 3 patterns of before
  this lane lose one, none of which had to: `((?=a))+\w*\1+?`, `((?!a)){0,2}\w*\g{-1}`,
  `(?<n>(?:\b)?){0,2}\w*\g{n}` (composition_d27.rxt). Their group is always empty. The other 27 are
  this lane's own; `b+(k*+)\1c` and `b+(?>(k*)\1)` among them did not have to. Under 20, accepted.
- A group under a loop of one fixed count is not counted: such a loop never gives back.
- tests/lib/p2gen.py takes `nap=1` (libpcre2 without its own auto-possessification): by default
  libpcre2 loses the match in the two-names block. That is U32's fault in a new shape, added to
  U32; no U33.
- The mech shard table was written with `--shards 120`: `make cloud-reweight KIND=mech` would have
  put it back to the 90 that reached the time limit.

## Checks run

- Premise: `b+(k*+)\1` on main's build 63 of 2,005 cells wrong; 0 with `--harness=no-poss-bref-first`.
- The 61 hand shapes on the fixed build: only K266's `(?:b(?:|())k){2}\1` is wrong.
- tests/possessify/refempty.rxt on the final code: 440 cases pass. On main's build 205 of them fail.
- Sabotage anchors: none stale. `cloud_population.sh`: all kinds hold their populations.
- The sweep, `run_refempty.sh`: 1,586 patterns, 3,179,930 cells, 0 wrong; 1,081 patterns also against
  Python, 0 differ; ARM B still makes a loop possessive in 260 (floor 250). 24 s on 4 processors.
  On main's build 526 patterns are wrong, 180 of them loops that set the group themselves. With
  possessify denied on main's build 44 are wrong: the harmless-cut removal had read the same fact.
- 2,486 more random patterns (`--random 2500 --seed 7`), 4,984,430 cells: 0 wrong.
- `regen_pins.py`: nothing lost; diff committed. DFA axis on refempty.rxt: 0 undocumented refusals
  (its FAIL lines are the whole-corpus floors, expected on one file).
- `make test-possessify` green: possdiff 294 patterns, 0 diverged, its 38 named rows unmoved;
  46 checks of run_possessify_tests.sh; the new sweep. The sweep under address, undefined and leak
  sanitizers: green.
- `make test-codegen`: 22 of 23 scripts passed. The red was [TT-9], run_refempty.sh in no sanitizer
  list; it is in `san_scripts.txt` now (cloud asan and ubsan run it), and that script passes, 373
  checks. The section was not run again whole.
- `make strict` and `start_readers_check.py`: green.
- Sabotage S5810 to S5814: 5 of 5 detected, each by the corpus and by the sweep.
- The box runs were made at 4 processors, nice 19, beside the box lock with main's leave.

## State at handoff

Built, committed, checked on the box; a code critic is next. OWED, dispatched to the cloud as this
lane's last act (branches `cloud/main/KIND/k265`): `test`, `recidentity`, `asan`, `axes`, and
`mechrows` with S5810 to S5814 and the older rows on this code. The whole `make test` was not run here.

Pushed at a7b0a0e6857f35eb31f3b8785a99b535c67f0bab, seen by `git ls-remote origin`; no verdict read:
`cloud/main/{test,recidentity,asan,axes}/k265` and `cloud/main/mechrows/k265.rows.S5810_..`, 26 rows:
S5810 to S5814, S3440, S5116, S5138, S5143, S4581, S4584, S45 to S49, S157, S1156, S1194, S1196,
S560 to S565.

For the landing: the identity gate's two pins (`FILEPIN`, `ABASEPIN`) name this lane's last src
commit, 03846a70e, and move to the merge. K266's lane starts from this branch.

Rulings applied: R-x of 2026-12-27.
