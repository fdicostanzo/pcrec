# onewriter2: the one-writer design after r434, and its text timed

Lane onewriter2, 2026-12-30, on lane/onewriter. Nothing under `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. Design: `docs/design/dfa_engine/one_writer_design.md`, revision 2. Evidence: `onewriter2_evidence/`.

## Answer
**The speed marks FAILED, on one class, so by the brief this is a stop and a finding. Nothing was tuned after the run.** The text itself is right everywhere it was asked, and much faster nearly everywhere else.

- **Verdict:** 1,683 cells, better 1,369, worse 1, summed -38,887 cycles. One class of the 211 asked is over the mark: late failures on short calls, 27 cells, +0.64 cycles (6.7 %; the marks are 0.5 cycles and 2 %).
- **It is real.** Ten other placements gave +0.68. With copying decided as the rule says (below) it is +0.81.
- **What it is.** 1,589 of the class's 1,664 texts fail the length test in front of the walker and never reach a state. The 13 cells on VM artifacts lose (+0.62); the 14 on the DFA do not (-0.37).
- **What I could not show** (main showed it afterwards: one taken jump, `front2.txt`, design section 7). The exact cause. One change (marking the length test unlikely) did not move it. So D233 is not met for this class.
- **Answers:** 0 wrong, all groups, at the default tuning and at `--tune=-2`.

**For main to rule: does this class stop the design?** My leaning is no. The loss is two thirds of a cycle on calls that end before any state runs, against 9 to 36 cycles won on a matching call. But the rule was frozen with this class in it, and I have not moved it. If the answer is "find the cause first", the place to look is the entry of a VM artifact's prefilter, `^(a)(b)(?-1)$`.

## What was run
| check | result | file |
|---|---|---|
| answers, default: 492 patterns, two forms each | 8,061,492 short calls a form and 1,583,278 on long texts; 0 differ from today, 0 from libpcre2 (9,575,416 asked) | `check.txt` |
| answers, `--tune=-2` | 8,063,030 and 1,582,887; 0 differ | `check_tune-2.txt` |
| the review's hard patterns, both tunings | 116 runs, 0 wrong | `hard.txt` |
| unit B: today's text from the records, by the trial printer, whole file compared | 0 texts moved in 12 populations at both tunings, the corpus also by default | `ident.txt` |
| the 17 plants the design names | all red; the loop kept: gcc over 60 s against 0.4 | `plants.txt` |
| warnings, `-Wall -Wextra -Werror` | none in the new texts | |
| engine or scan moved | 0 of 492 | `check.txt` |

**The records gave today's group step by a trial printer**, not by hand.

## Copying (F11), by the frozen rule
The find body stays out of line: copying gains 0.43 cycles, under the mark, and costs 132 KB over 39 patterns. A VM artifact's prefilter may be copied: 1.48 cycles faster over 235 patterns, 18 KB less.

## The worse cell
`(?i:\G)*`, find-all, 26,474 to 30,184 cycles, worse again the second time. gcc made the last test a conditional move; with that switched off 25,843 against 29,691 (`worse.txt`). One pattern, not a class.

## The limits (F12)
Of 21 families six lose range, 14 gain, one is never on this walker. Worst: a row of different sets, 1,854 to 979; different loops, 1,793 to 1,503; `^(?:\d*[a-z]){N}`, 2,946 to 2,659. Best: `^\w{1,N}$`, 765 to 2,358. The first spelling lost up to 31 % on the loop families; one-line `if`s and the short name `end` brought that to 10 %. The table is in the design's section 6.

## Findings and where they are answered
| finding | design | how |
|---|---|---|
| F1 | 2 | `end`, `end_nl`, `end_way` |
| F2 | 2 | a dead cell is `CODE_DONE`; plant |
| F3 | 2, 5 | the order is the record's order; a step before its writes; views and atoms named; end columns |
| F4 | 2 | `at`, range end, text end; plant |
| F5 | 3 | `all` and `all-writes`; plant |
| F6 | 3 | shared by the interval list; plant at `--tune=-2` |
| F7 | 2, 3 | what a way is; *plain* and a line defined; the row `only` |
| F8 | 2 | the machine, the calls, the second start list |
| F9 | 8 | new witnesses, each run |
| F10 | 2, 8 | condition 4 with its distance; a witness exists after all: `^(?:\n(?m:^))*` |
| F11 | 4, 8 | unit D gone; copying decided |
| F12 | 1, 6 | G3 restated; the table |
| F13 | 7, 8 | rule by class, new placements, a second timing |
| F14 | 3, 7 | the short spelling is the compiler's output |
| F15 | 7, 8 | groups and long texts compared; the find-all text only where a start may be anywhere |
| F16 | head, 7 | one run, one text; `cells.tsv` committed |
| F17 | 9 | the readers |
| F18 | 3 | three comparisons move, one stays; a cell |
| F19 | 8 | a list of label printers |
| F20 | 3 | open; what a row for a state would need |
| F21, F22, F23 | 3, 4, 11 | the deviation; D254 as the reason; gain, copies and range in the question |
| F24 | 6, 11 | both families in `limits.py`; the shared table waits |
| F25 | 1 | goals 3 and 4 changed places |
| F26 | 11 | the other walks; the counter |

## What to know about the run
- **The text timed is one spelling older than the text in `trial.diff`.** While the timing ran I put each short `if` on one line and named the end `end`, because of the limits. The object code of all 984 timed artifacts is equal to the new spelling's (`samecode.py`), so the cycles stand for it. The sizes of the C files in the design are the new spelling's; `cells.tsv` and `verdict.txt` hold the older one's (`c_bytes.tsv`, `as_decided.py`).
- **My own checks ran on other cores during the timing** (load 7 to 13). My first command was cut off by its time limit after two of the ten placements; the other eight ran in two halves, on cores 6 and 4. No cell was timed twice for the verdict.
- **k285c's load on core 4, 13:37 to 14:07:** of the earlier lane's runs it touches the start of run 3 (14:01 to 14:09), the run behind "1,607 and 5". Runs 1 and 2 (13:22 to 13:34) were over. Nothing here uses them.
- gcc's times in `limits.txt` are single runs on the shared box.

## Patterns for the suite
`hard.py`'s list, `.rxt` rows by libpcre2. No pattern was found that is wrong today.

## STATE AT HANDOFF
Rulings applied to R-2. OWED: nothing. Not done: the cause of the class that failed (above). The borrowed copies are returned.
