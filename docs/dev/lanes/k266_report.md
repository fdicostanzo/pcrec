# Lane k266: two empty ways through a loop's body that a reader can tell apart (K266)

## Summary

`(?:b(?:|())k){2}\1` on `bkbk` answered no match; right is 0..4. Fixed for the class, at the one place
the fact is made (`gk_build` and `body_admits_unique_iteration`, src/opt/possessify.c), as a third
condition beside (U1) and (U2).

**What "one way through the body" must mean (U3).** The letters an iteration reads fix the places it
passes in the body, and nothing more. An item that can be passed taking nothing in two ways reads the
same letters in both, and can leave a group set in one way and as it was in the other. There are two
such items, and no others (a second path to the same places links them twice, which already reads as a
conflict):
- an alternation with two branches that can be empty: `(?:()|)`;
- a quantifier other than `{1}` over a body that can be empty: `(c?)??`, `(c?)*`, also `(c?){2}`.

The loop now declines when one of those ways sets a group while taking nothing AND something reads that
group.

**Who can read it.** A reference anywhere in the pattern (after the loop, in the next loop out, in a
lookaround, in a group reached by a call), and a callout, which is handed every group. The callout is new
here: `(?:b(?:|())k){2}(?C"g1set")` was wrong too.

**The groups reported to the caller are right without a reader.** Every way ends the loop at the same
place. With nothing that reads a group, what follows matches after all of the ways or after none, so the
first way is the one libpcre2 reports, and it is the one a possessive loop keeps. Run as well: 1,155
patterns with no reference, spans and every group against libpcre2, 0 wrong before the fix and after.
So a loop whose groups nothing reads keeps its possessive form.

**The order of the ways does not matter.** The brief and K265's report had "right when the first way sets
the group". That holds for `\1` alone. `(?:b(?:()|)k){2}(?!\1)` on `bkbk` (0..4) and
`(?:(c?)?b){2}\1k` on `cbbck` (0..5) were wrong: the set group is the one that fails, or the text left
from the pass before is the one needed.

**Every reader of the fact** (grep over src/ and memfn/src/):

| reader | before | why |
|---|---|---|
| marking walk, fixed count | WRONG | `(?:b(?:\|())k){2}\1` |
| marking walk, disjoint (greedy, lazy, counted) | WRONG | `(?:b(?:\|())k)+c\1` |
| marking walk, arm A1 | same test | reads the same verdict |
| removal of a harmless cut (`pcrec_discharge_atomic`) | WRONG, a match that is not one | `(?:b(?:\|())k){2}+\1`, seen with possessify off: the marking walk otherwise puts the cut back |
| callout `once` advice (`co_seal`) | same survey | a row in advice_check.py |
| `pcrec_uniq_iteration`, 2 calls in src/opt/revdet.c | right | its shape scan refuses an empty item and every ranged count, so no body there can pass an item empty |
| DFA captures | not a reader | nothing there asks it; 1,155 patterns with `--harness=vm-free-search`, 0 wrong |

**Other shapes the brief asked about.** `(?:(c)|c)` and `a(b)?|ab` begin two ways with one letter, which
(U1) sees: right before. `(?:(c)|)` and `(c)??` have one empty way: right before. Lazy options, nested
optional groups, a group left from the pass before and two groups of one name were wrong and are fixed.

**Population, first family** (6,440 patterns): 584 wrong before, and 241 with possessify off (the cut
removal). After: 0 and 0. None of the wrong ones was without a reference.

## Decisions

- Corpus patterns that lose a possessive loop: 0 of the 4,751 that compile, outside this lane's own rows.
- An atomic group in the body has one way only, and is counted as if it had them all: `(?:b(?>|())k){2}\1`
  loses its loop without need. Seeing it costs a frame per nesting level; no corpus pattern has it.
- `pcrec_uniq_iteration` is not told what the pattern reads, so it takes every group as read.
- A reference inside the loop's body (ruling R-1's question): (U3) leaves room for that change. Such a
  body has no position automaton and declines before (U3) is asked, and `Gk.read` is a table of the
  whole pattern, so a rule on the reference's own place can be added beside it.
- K265's random generator now writes empty branches, empty groups and lazy counts (`rand_pattern`).
- The callout oracle's floor went from 45 to 49 cells (53 today).
- The mech shard table was written with `--shards 120`, as K265's was.

## Checks run

- Premise: the repro is right with `--harness=no-possessify`, wrong without.
- tests/possessify/twoways.rxt (62 blocks) and tests/callouts/shapes.rxt pass; on the build before the fix
  the 52 blocks not marked "right before" fail, and only they.
- The sweep run_refempty.sh, K265's and K266's halves together: 4,314 patterns, 0 wrong, 0 refused;
  the rows Python can say, 0 differ; 157 of the 160 loops whose groups nothing reads are possessive
  (floor 150). 69 s on 4 processors at nice 19 beside other lanes. An earlier form of it (3,040 patterns)
  on the build before the fix: 198 wrong.
- 8,722 more random patterns (`--random 9000 --seed 266`), 17,487,610 cells: 0 wrong. No third bug, K270 not used.
- Plants S5820 to S5827, each by hand in a borrowed copy: all 8 detected (S5824 by the callout rows,
  S5827 by the sweep's floor, the others by wrong answers).
- `make test-possessify`, `make test-callouts`, `make strict`,
  `start_readers_check.py`, sabotage anchors, `cloud_population.sh`: green.
- `regen_pins.py`: nothing lost. DFA axis on the three files: 0 undocumented refusals.
- `make test-codegen`: 23 of 23 scripts passed.

## State at handoff

Built and committed on lane/k266, over lane/k265 and lane/k265b (6762ec81c), with main at
4f73f0a01. A code critic is next. Rulings applied: R-1, R-2.

OWED, no verdict read: cloud `test`, `recidentity`, `asan`, `axes`, and `mechrows` with S5820 to S5827 and
20 older rows on this code. The whole `make test` was not run here.
Pushed at 9e8f694545b46f50eae307da1b4dd4f4f5bc727b, seen by `git ls-remote origin`:
`cloud/main/{test,recidentity,asan,axes}/k266` and `cloud/main/mechrows/k266.rows.S5820_..`, 28 rows:
S5820 to S5827, S5810 to S5817, S45 to S50, S157, S3440, S5116, S5138, S5143, S1638.

For the landing: the identity gate's two pins (`FILEPIN`, `ABASEPIN`) name 028151a24 and move to the
merge. Lane shown4's three patterns in tests/known_fail/ still have to move to the regular tests; its
landing was not in the rulings file. The sweep that found the shapes and the corpus count are in
`k266_evidence/`.
