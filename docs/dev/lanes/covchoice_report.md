# covchoice: where the DFA's window search loses to the old skip loop

Lane covchoice, 2026-12-31, tree 4fe853349. Measured only; nothing under `src/`, `cli/`, `lib/`, `memfn/src/` or `tests/` changed.
Rule: `covchoice_rule.md`. Scripts, lists and exact counts: `covchoice_evidence/`.

## Summary
**The timing has not run yet.** It is queued for 07:50 today, about 15 minutes. What follows is known without a clock: which patterns,
which loops, how many instructions and jumps a byte. How many win and lose, in cycles, is the job's to say.

- **The window search is not the wrong idea; its byte loop is written worse than the old one.** The old scan looks each byte up in a
  table: 6 instructions and one jump a byte. The window search compares the byte with each range in turn (5 to 13 instructions), and
  for 15 of 126 such patterns the compiler lays the loop out with 1.5 to 2 jumps a byte. `\b\d{4}\b` takes 3 where the old scan takes 1.
- **Changing only that loop closes the gap in the counts.** With the table lookup and the step kept apart, the window search runs 6.0
  instructions and 1.00 jumps a byte without a match (old scan 6.3 and 1.02) and 15.7 instructions against 26.4 on ordinary text.
  3 of the 126 still run more instructions than the old scan there, and 28 more than today's window search.
- **Where the searched byte is common, the window search does far less work** and should stay: about half the instructions once more
  than a third of the text stops the loop. Patterns found by `memchr` are close to equal on both sides.
- **My lean: mend the loop, leave the choice alone.** A rule that sends some patterns back to the old scan would be a legal one (it can
  read how common the byte is), but it would keep a slower loop alive to avoid fixing it. The job can overturn this; "Choices" says how.
- **Main's two runs that differed by up to 1.8 times are explained:** something ran on the other half of the same processor core. The
  same program reads 1.54 cycles a byte with that half idle and 2.63 with it busy.

## Premise
| check | result |
|---|---|
| `\b\d{4}\b` reads "cover"; the UNA arm reads "unanchored" | holds |
| both give libpcre2's answers | holds, on every text and for 343 of the 353 patterns; libpcre2 10.46 refuses the other 10 (`\p{Block=..}`, `\p{Age=..}`), where all arms agree with each other |
| COV slower than UNA on two natural texts, quiet box | **owed to the job** (its line `PREMISE`). The counts agree: 3.0 to 3.3 jumps a byte against 1.0 to 1.5, more instructions on all four texts |
| the 1.8 times | explained: the sibling thread (core 6 is threads 6 and 14) |

`sibling.py`, prose, cycles a byte, median [min..max]; thread 14 idle (under 10 % busy) against kept spinning:

| program | sibling idle | sibling busy |
|---|---|---|
| `\b(\d{4})\b`, group on the VM | 1.54 [1.52..1.76] | 2.63 [2.62..2.65] |
| `\b\d{4}\b`, window search | 3.41 [3.40..3.43] | 5.60 [5.59..5.60] |
| `\b\d{4}\b`, old scan | 1.58 [1.57..1.65] | 2.70 [2.69..3.20] |

Main's two readings of the first program were 1.56 and 2.49. The job prints thread 14's load for each round. These are the only cycles
in this report taken with the sibling thread watched, on a box otherwise in use: they answer this question and judge nothing.

## Population
1187 of the corpus's 7997 distinct (pattern, encoding, case) read "cover". 7 leave: without the window search they take
`landmark-walk`, not the forward scan. The other 1180 are 681 different search programs; the rest are the same program written another way.

| how the window search finds its byte | programs | patterns | timed |
|---|---|---|---|
| byte loop with compares (`walk`) | 126 | 173 | all |
| byte loop with a table (`walk-table`) | 46 | 76 | all |
| skip table (`hop`) | 28 | 29 | all |
| two `memchr` side by side | 55 | 105 | all |
| `memchr`, then a test | 161 | 210 | first 40 by id |
| `memchr`, then a fixed text or nothing | 265 | 587 | first 40 by id |

335 judged. Beside them, judging nothing: capnight's 12 `cover` patterns with groups on the DFA, and 6 named ones. The id is a hash of
the pattern, so "first 40" is a blind draw.

## Rule
`covchoice_rule.md`, committed (504e1753e) before any count or time. Loser: slower as COV on at least two of the four natural texts, by
more than the noise and more than 0.10 cycles a byte and 5 %, and on more texts than it is faster. A fact separates when, on the half of
the patterns it was not chosen on, it takes back two thirds of the loss, gives away at most a tenth of the gain, and gains on all four texts.

**Changed after that commit:** five CAUSE arms were added (ASM, TAB, TA, HBR, NOH), after I had read counts and two trial runs on the busy
box. They judge nothing; the population, bars, classes and candidate facts did not move.

## Results
**Owed: cycles, winners and losers, the noise.** Job `main-covchoice-timing`.
Exact counts, gcc 15.2 -O2, mean over the programs of a form (clang: `counts_clang.txt`, same picture):

| form | instructions a byte, ordinary text: window search / old scan | no match | programs where the window search runs more, ordinary text |
|---|---|---|---|
| walk | 17.3 / 26.4 | 8.34 / 6.32 | 55 of 126 |
| walk-table | 20.1 / 36.2 | 6.14 / 6.30 | 0 of 46 |
| hop | 7.0 / 18.6 | 1.74 / 6.27 | 0 of 28 |
| two memchr | 3.6 / 6.9 | 0.72 / 5.25 | 2 of 55 |
| memchr, then a test | 0.68 / 1.22 | 0.20 / 0.20 | 1 of 40 |
| memchr, then a fixed text | 0.47 / 0.59 | 0.29 / 0.29 | 1 of 40 |

Fewer instructions is not always faster: the hop runs the fewest and waits the most ("Cause", 3).
The window search's program is also smaller: 4.4 KB against 5.6 KB for `walk`, 5.4 against 5.8 for `hop`.

A full trial round on the busy box is VOID by its own noise (identical programs differ by up to 1.6 cycles a byte) and is not reported as a result.

## Cause
Read from the emitted C and gcc's machine code, one thing changed at a time. The counts below are exact; the job adds what each is worth in cycles.

**1. Jumps.** In `\b\d{4}\b` "not a digit" and "a digit, but the wrong place" both step on by one. gcc joins the two steps and puts the
joined one elsewhere, so each ordinary byte jumps out of the loop, jumps to the step, and jumps back. An empty asm after the byte loop,
which only stops gcc from joining them, takes it to one jump:

| `\b\d{4}\b`, a byte | no match: jumps, instructions | prose | log |
|---|---|---|---|
| window search | 3.00, 10.0 | 3.06, 10.5 | 3.29, 13.8 |
| the same, empty asm (ASM) | 1.00, 7.0 | 1.07, 7.5 | 1.52, 11.0 |
| the same, R-67's loop (C67) | 1.00, 7.0 | 1.04, 7.4 | 1.30, 10.4 |
| old scan | 1.00, 7.0 | 1.09, 8.0 | 1.46, 12.7 |

15 of the 126 `walk` programs take 1.5 jumps or more with gcc, 7 with clang. This is loopwhy's finding again, now against the old scan.

**2. Compares instead of a table.** The old scan's loop is always one table read. The kit writes compares up to five and the table from six:

| compares written | programs | instructions a byte, no match: today | table and step apart (TA) | old scan |
|---|---|---|---|---|
| 1 | 4 | 5.0 | 6.0 | 6.0 |
| 2 | 68 | 7.2 | 6.0 | 6.6 |
| 3 | 22 | 9.7 | 6.0 | 6.1 |
| 4 | 24 | 9.4 | 6.0 | 6.1 |
| 5 | 8 | 12.8 | 6.0 | 6.0 |

The table alone (TAB) does not mend `\b\d{4}\b`: it stays at 3 jumps. Both changes are needed. `WF_WALK_TABLE_CMPS` = 6 was measured
(loopmend, 2026-12-27) with the step joined, so it says nothing about TA.

**3. The hop waits for its table.** `\b\w\w\b` runs half a jump a byte without a match, yet main read 5 cycles a byte there. My reading: each
hop's next address comes out of a table read, so the processor cannot start the next one early. HBR adds the usual skip as a constant instead;
if that is the cause it gets faster with MORE instructions (10.0 against 9.0). **Not shown until the job runs.** R-68 (a)'s decline touches 5
of the 28 hop programs (windows of two); `\b[a-z]{3}\b` keeps the hop under it.

**The same loss on another route today:** yes. The byte loop is the kit's, and other searches than this one use it; I did not count them.

## What separates them
**Owed: the judged answer** (the job's `FACT` line). In the counts one property of the pattern stands out: how common the searched byte is.
Byte-loop programs (`walk` and `walk-table`), by the share of ordinary text in the searched set (the kit's default byte frequencies):

| share | programs | patterns | instructions: window search / old scan | runs more instructions | more jumps |
|---|---|---|---|---|---|
| under 2 % | 32 | 37 | 8.4 / 6.5 | 25 | 3 |
| 2 to 10 % | 52 | 72 | 10.4 / 11.4 | 25 | 18 |
| 10 to 35 % | 31 | 47 | 15.7 / 23.0 | 5 | 5 |
| over 35 % | 57 | 93 | 31.7 / 60.9 | 0 | 3 |

A rare byte means the time goes into the loop, where the old one is better written. A common one means it goes into matches and
near misses, where the old scan starts the automaton each time. This is a fact of the pattern (D252 allows it). The three-jump layout is
not: it is gcc's choice, and no property of the pattern predicts it (loopwhy).

## Choices for main
| | what | for | against |
|---|---|---|---|
| **A. mend the loop** (my lean) | the kit writes this search's byte loop as the old scan does: a table read, the step kept apart (TA) | one jump a byte without a match for every `walk` program, and a table's 6 instructions; no new choice in pcrec; also mends today's group-free patterns | a kit change that needs its own rule and fresh patterns; R-67 and R-68 (a) both failed theirs; 28 of 126 run more instructions on ordinary text than today (42 with clang); 256 bytes of table; the empty asm must be shown harmless on clang |
| B. a row that declines | "cover" declined where a byte loop looks for a rare byte (cut-off near 2 to 10 %) | small, a declared row on a site fact; no kit change | keeps the slow loop for everyone else who uses it; gives up the wins on match-dense text; the cut-off is one more tuned number |
| C. R-67's loop | the finished branch, on or behind a flag | exists | failed its frozen verdict; still writes compares (8.6 instructions a byte) |
| D. leave it | nothing | no risk | fixed-place groups by default would slow `\b(\d{4})\b` and its kind |

For the hop, wait for the job: R-68 (a) stays as judged, and HBR is a test of the cause, not a proposal.

**How the job settles it** (`ana.gcc.txt`, section `cures`):
- TA is a loser against the old scan nowhere, or nearly so, and is rarely slower than today's: A.
- TA still loses in a third or more of today's losers, and `FACT` says SEPARATES: B.
- Under 10 % of the byte-loop and hop programs are losers, or the mean difference is within the noise: D, by the rule.
- `PREMISE FAILS`: report that before anything else.

## STATE AT HANDOFF
- **OWED: queue job `main-covchoice-timing`** (120-main-covchoice-timing; not before 07:50, about 15 minutes, cap 1790 s; 16 rounds gcc, 8
  clang, 39,760 programs). Results in `/var/tmp/pcrec-pcrec/scratch/covchoice/`: `ana.gcc.txt` (decides), `ana.clang.txt`,
  `times.*.cells.tsv` (every cell with its spread). Complete when the log ends `ALLPROGRAMS 39760 bad 0`; readable when `ANA COMPLETE`.
- For the fresh agent: read noise first, then `PREMISE`, the table by form, `FACT`, `cures`; fill Summary, Premise, Results, Cause 3 and What
  separates them; commit both `ana.*.txt` and the two `cells.tsv` compressed.
- The job reads this worktree's `covchoice_evidence/` and the scratch folder (785 MB of built programs): keep both until it is read.
- Not run: `make test` (no product file moved). Patterns for the suite: none; no wrong answer seen, and all judged patterns are in the corpus.
- Rulings file: empty at every reading.
