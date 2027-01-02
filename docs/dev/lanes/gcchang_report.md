# Lane gcchang: gcc's value-range pass and our `switch` walks

## Summary

- It is a gcc weakness (valid C, 42 lines, no library): compile time grows by a factor of 2.5 to 3 per label.
- No report of this symptom was found. A trunk change for another bug (PR125758, July 2026) alters the rule that causes it, so gcc 17 may be cured. That was not run.
- Our text reaches it only on lane/walkutf so far: 5 Cyrillic words before `\z` with a second branch take 4.65 s, 6 words about 10 s. Main (abi 124) writes the same patterns without a `switch`, in 0.08 to 0.12 s.
- Recommendation: take the address table for these walks. It cures the time and halves the text (14,647 to 6,487 bytes). Where a `switch` must stay, let `last` begin as `subject_length + 1`. Run speed was not measured for either.

Numbers: gcchang_evidence/numbers.txt. Nothing was built under src/, nothing was sent anywhere.

## The small program

gcchang_evidence/repro.c: 18 labels, each `switch (next ()) { case i: goto li; ... }`, and `x`, which is 1 at the start and 2 after the last label. The macro form stays. One shared `switch` in a loop is shorter but compiles in 0.02 s, so the copies are the point, and written out they would be 19 blocks of 7 lines.

No warning with `-std=c11 -Wall -Wextra -Wpedantic` (repro.c at -O1, its 10-label form at -O2).

## Endless or only slow

Only slow, but exponential. User CPU seconds after the reboot; the first agent's table agrees:

| labels | -O2 | -O2 -fno-tree-vrp | -O1 |
|---|---|---|---|
| 8 | 0.02 | 0.01 | 0.01 |
| 10 | 0.06 | 0.01 | 0.01 |
| 12 | 0.42 | 0.01 | 0.01 |
| 13 | 1.30 | 0.01 | 0.01 |
| 14 | 3.55 | 0.01 | 0.01 |

Cause. Every label has a PHI of `x` whose arguments are the PHIs of the other labels. gcc's own trace shows vrp1 asking for each of them 4,627 to 5,433 times at 9 labels, where evrp asks 2 or 3 times. Reading the gcc 15 source gives the reason: after a recalculation `set_global_range` gives the name a new timestamp even if its range is unchanged, which makes its dependents stale again. This fits the trials: a variable with one known value is never stale, and an unknown value ends the PHI's loop at once. I did not confirm it with a patched gcc.

## Which versions

| version | state | basis |
|---|---|---|
| 15.2.0 | has it | run |
| 16 branch (16.2.1) | probably has it | the same rule in the source; not run |
| trunk (17) | perhaps cured | r17-2181 keeps "calculated" and "changed" apart; not run |
| clang 21 | not affected | run by the first agent |

## Known already?

No report found with this symptom. Searched: Bugzilla for range_of_phi, for "exponential" and for ranger with compile-time-hog, plus three web searches. A report in other words could have been missed.

| report | what it is | same? |
|---|---|---|
| PR125758, fixed in 17 | stack overflow in ranger; its first fix is r17-2181 | another symptom, perhaps the same cure |
| PR128905, PR129117, fixed in 17 | exponential through statements with two operands | no, `x` has none |
| PR127094, fixed in 17 | the PHI analyzer visits names repeatedly | no, quadratic |
| PR128082, patch on trunk | FRE on a `switch` dispatch loop | no, another pass |

No parameter is meant for this:

- `ranger-recompute-depth` and `ranger-logical-depth` bound the walk back through statements, not through PHIs. At 1 they do not help.
- `vrp-block-limit` swaps in a simpler pass, but only above 150,000 blocks. Set to 10 it cures the repro (0.01 s).

## What we should not write

The shape needs all of these at once:

- many states that each jump by their own `switch` to many of the others;
- a variable carried through all of them with a few known values: here `last`, which begins as -1;
- a start position gcc knows (`start_max = 0`, a `^` pattern);
- a state that writes `last = at;` and goes on.

How many states it takes (lane/walkutf, utf8, `^.*?(?:WORDS)\z|^(?:failed)`, Cyrillic words):

| words | switches | gcc -O2 |
|---|---|---|
| 3 | 33 | 0.21 s |
| 4 | 39 | 0.38 s |
| 5 | 49 | 4.65 s |
| 6 | 61 | 9.9 s |

With `\Z|^ok` it is milder (57 switches, 2.52 s). Without the second branch there is no free-standing `last = at;`, and 42 switches take 0.11 s. From 8 words, or with Latin words, the writer takes its `table` row in most of these shapes and the time is normal.

Corpus: of 35,827 files written, 1,317 have the shape and 561 of those have 14 switches or more. All 561 compile, the slowest in 0.61 s. So the corpus has no witness, and a count of switches alone does not predict the time: one file has 314 and takes 0.57 s.

Ways out, for the `\z` pattern with 6 words (9.88 s, 14,647 bytes as it is):

| change | gcc -O2 | text | price and risk |
|---|---|---|---|
| each `switch` a table of label addresses | 0.08 s | 6,487 | the form row `table` already writes; one table per state; run speed on these shapes not measured |
| `last` begins as `subject_length + 1`, test `last <= subject_length` | 0.13 s | 14,199 | plain C, two lines; keeps the length alive to the end; relies on gcc not knowing the length |
| `last` as a pointer | 0.11 s | 14,327 | plain C, but a NULL subject of length 0 that matches would read as no match |
| empty asm on the start position | 0.11 s | 13,943 | one line; GNU C; hides `start == 0` from all of gcc, and cost 16 bytes on the byte-mode pattern |
| `optimize("no-tree-vrp")` on the function | 3.54 s (first agent's file) | not taken | not a cure |
| `last` begins as 0 and holds `at + 1` | 9.33 s | 14,551 | not a cure |

On 20,000 random lines the cures in rows 1 to 4 gave the answers of the unchanged text.

Recommendation: widen the `table` row so these walks take it. gcc joins computed jumps into one place early, which would explain why the web does not form (my reading, not traced). If timing speaks against the table, use the `subject_length + 1` start. Either way add a compile-time test, since the corpus cannot catch this.

Patterns for the suite (answers are right; the compile time is the defect), both `-e utf8`:

- `^.*?(?:ошибка|сбой|отказ|паника|тревога|запрет)\z|^(?:failed)`
- `^.*(?:ошибка|сбой|отказ|паника|тревога|запрет)\Z|^ok`

They are not added here, because this lane may not change tests/.

## The draft report

gcchang_evidence/report_draft.txt, marked NOT FILED, with the program to attach beside it (repro.c). Before filing, run it on 15.3, 16.2 and trunk. If trunk is cured, the report becomes a request for a testcase and perhaps a backport. U35 in docs/dev/upstream_issues.md records it.

## STATE AT HANDOFF

OWED: none

- Last ruling applied: R-1. Validation complete for this lane's questions.
- Doubts: only gcc 15.2.0 was run; the cause is from the trace and reading; the cures have no run-time measurement.
- Scripts: gcchang_evidence/cures.py and cures_answers.py (arguments: a pcrec, a scratch folder, then an artifact or cures.py). Two parts of cures.py's output are to be ignored: its `end + 1` variant does not compile, and its last case needs a header that is not beside it. cures_answers.py has the corrected variant.
- Files fetched from the web (bug reports, gcc sources) were read as data in scratch, never run, and not committed.
