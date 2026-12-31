# covchoice: where the DFA's window search loses to the old skip loop

Lanes covchoice and covchoice2, 2026-12-31, tree 4fe853349. Measured only; nothing under `src/`, `cli/`, `lib/`, `memfn/src/` or `tests/` changed.
Rule: `covchoice_rule.md`. Scripts, lists, results: `covchoice_evidence/`.

## Summary
- **The run is void as a judgement** by its own noise limit. What follows is a reading, each program against its own noise (gcc unless said).
- **The window search is worth keeping:** on ordinary text it is on average 3.3 cycles a byte faster than the old scan for byte loops, 3.3 for the hop.
- **It loses on 36 of 126 byte-loop programs**, typically by 1 cycle a byte, at worst 4.5. In 31 of the 36 the byte it looks for is rare (under a tenth of the text).
- **The loops are at fault, not the idea.** Reading a table and keeping the step apart cures nearly all of it, if done only where the byte is rare. That
  cut was found on this data, so it is a lead and needs fresh patterns.
- **Groups at fixed places:** of the 532 patterns only 17 use these loops; 165 use `memchr` and 350 another search. About 6 of the 17 would lose.
- **Recommended:** switch all 532 now, and let those 17 keep the old scan, run by the DFA, by one new row on a fact of the pattern: no place in the match
  is limited to one or two byte values. Mend the loops afterwards and delete the row.
- **What it costs:** the 17 give up the window search's gain (for `([^a-z ])` 6.4 cycles a byte). They need a short timing first: only 2 were timed this way.
- **What stays behind:** `\b(\w\w)\b` may lose 0.7 cycles a byte (gcc), and the night's other losers, `(\p{Lowercase}+)\p{Uppercase}` first, are not touched.

## Premise
| check | result |
|---|---|
| `\b\d{4}\b` reads "cover"; the UNA arm reads "unanchored" | holds |
| both give libpcre2's answers | holds, on every text and for 343 of the 353 patterns; libpcre2 10.46 refuses the other 10 (`\p{Block=..}`, `\p{Age=..}`), where all arms agree with each other |
| COV slower than UNA on two natural texts, quiet box | holds on all four: 3.73 4.23 3.40 4.07 cycles a byte against 1.59 3.14 1.23 2.34 (`ana.gcc.txt`, row n0). With clang it does not: 1.70 2.80 1.42 2.36 against 2.16 3.40 1.81 2.85 |
| the cells files are the run's | `times.gcc.cells.tsv.gz` gives the printed rows of `\b\d{4}\b`, `.` and `[\k<n>]` |
| the 1.8 times | explained: the sibling thread (core 6 is threads 6 and 14) |

`sibling.py`, prose, cycles a byte, median [min..max]; thread 14 idle (under 10 % busy) against kept spinning:

| program | sibling idle | sibling busy |
|---|---|---|
| `\b(\d{4})\b`, group on the VM | 1.54 [1.52..1.76] | 2.63 [2.62..2.65] |
| `\b\d{4}\b`, window search | 3.41 [3.40..3.43] | 5.60 [5.59..5.60] |
| `\b\d{4}\b`, old scan | 1.58 [1.57..1.65] | 2.70 [2.69..3.20] |

Main's two readings of the first program were 1.56 and 2.49. The job prints thread 14's load for each round. This table
was taken on a box otherwise in use and answers this question only. In the timing run itself no round had a busy sibling.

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
Timing run of 2026-12-31, 06:28 to 06:43, 39,760 programs, no changed answer. **VOID by the rule** (three of four texts over the 0.15 cycle limit with gcc, all
four with clang; `ana.gcc.txt`, `ana.clang.txt`): one absolute limit was set over programs that cost 0.05 to 25 cycles a byte. No verdict is read, and
that file's "0 losers" is not a finding. Everything below is a **READING** (`reading.py`, `reading.gcc.txt`, `reading.clang.txt`).

**How it is read.** Cycles a byte, mean of the four natural texts. A program's own noise is the largest of: the difference between its two identical
UNA runs; half the spread of the compared difference over the four code placements; 0.05. "Slower" means by more than that.

**Today's window search against the old scan, natural texts**

| form | programs | slower: programs (patterns), median, worst | faster: programs, median, best | mean |
|---|---|---|---|---|
| walk | 126 | 36 (39), +1.01, +4.46 | 66, -6.36, -15.67 | -3.29 |
| walk-table | 46 | 1 (1), +0.57 | 45, -3.86, -13.48 | -4.79 |
| hop | 28 | 0 | 27, -3.77, -5.85 | -3.27 |
| two memchr | 55 | 1 (1), +0.31 | 49, -1.07, -2.99 | -1.00 |
| memchr, then a test | 40 | 0 | 12, -0.24, -4.16 | -0.19 |
| memchr, then a fixed text | 40 | 0 | 5, -0.15, -0.72 | -0.05 |

Summed over the 126 `walk` programs: 41 cycles lost, 458 gained. clang: 26 slower, median 1.01, worst 4.72, mean -3.31; hop 2 slower, worst 0.30.
`\b\w\w\b` is a named pattern, outside this table, and does lose: +2.05 on natural text, +3.87 without a match.

**By how common the searched byte is** (`walk`; share of ordinary text by the kit's default frequencies)

| share | programs | slower: programs, sum | faster: programs, sum | mean |
|---|---|---|---|---|
| under 2 % | 28 | 13, 13.7 | 1, 0.4 | +0.54 |
| 2 to 10 % | 44 | 18, 19.7 | 16, 21.8 | -0.04 |
| 10 to 35 % | 20 | 5, 7.4 | 15, 39.9 | -1.62 |
| 35 to 70 % | 7 | 0 | 7, 45.4 | -6.48 |
| over 70 % | 27 | 0 | 27, 350.6 | -12.99 |

So main's glance holds: the average gain comes from patterns that stop often. It hides that under 10 % the window search is no gain on average.

**Made texts.** No match: 49 of 126 `walk` slower, median 1.0, worst 2.5; 4 of 28 `hop`, by 2.3 to 4.0. Dense: no `walk` slower, all faster (median 12).
Text made only of near misses: every form has losers, the `memchr` forms too (8 of 38 `memchr+test`, worst +17.5). No such loss shows on natural text.
Short calls: 47 of 126 `walk` slower, median 14, worst 36 cycles a call.

## Cause
Read from the emitted C and gcc's machine code, one thing changed at a time. The counts are exact; the cycles are readings (gcc).

**1. Jumps.** Worth 2 cycles a byte in `\b\d{4}\b` without a match (3.26 to 1.26 with the empty asm alone). In `\b\d{4}\b` "not a digit" and "a digit, but the wrong place" both step on by one. gcc joins the two steps and puts the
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

**3. Wrong guesses, new, and the largest losses.** For a set of scattered single bytes gcc turns the compares into a range check, a jump, then a
bit test. In `[\k<n>]` (`<`, `>`, `k`, `n`) the range `<` to `n` holds more than half of the letters of a text, so that jump cannot be guessed. Read from the
machine code of `[\k<n>]`; the only thing changed is the table (TAB):

| prose, cycles a byte (wrong guesses a byte) | today | table only | empty asm only | old scan |
|---|---|---|---|---|
| `[\k<n>]` | 11.91 (0.45) | 3.14 (0.05) | 11.94 (0.45) | 3.65 (0.06) |
| `[aeiou]\d` | 12.82 (0.46) | 8.23 (0.25) | 12.12 (0.43) | 8.42 (0.24) |

The empty asm mends cause 1 and not this one; the table mends this one and not cause 1. TA has both.

**4. The hop waits for its table.** Confirmed by HBR: `\b\w\w\b` without a match goes from 5.01 to 2.08 cycles a byte with one instruction MORE.

**The same loss on another route today:** yes. Group-free patterns run these loops by default now. Other searches also use the kit's byte loop; I did not count them.

## What separates them
The rule's own search for a fact gave none: in a void run it had no losers to work on. As a reading, the share of the searched byte separates who loses (table above).

**The cures against TODAY, natural texts, gcc**

| cure | programs | slower than today: programs, median, worst | faster: programs, median, best | mean | still slower than the old scan |
|---|---|---|---|---|---|
| R-67's loop (C67) | 118 | 31, +0.47, +1.00 | 40, -0.60, -3.88 | -0.15 | 25 |
| empty asm (ASM) | 126 | 24, +0.36, +1.00 | 7, -0.52, -1.10 | +0.07 | 32 |
| table (TAB) | 126 | 47, +0.91, +2.03 | 37, -0.96, -4.81 | -0.06 | 9 |
| table, step apart (TA) | 126 | 38, +1.05, +2.10 | 43, -0.99, -4.80 | -0.09 | 4, worst +0.45 |
| hop, usual skip constant (HBR) | 28 | 0 | 17, -0.28, -1.38 | -0.22 | 0 |
| hop declined (NOH) | 28 | 22, +5.30, +10.10 | 3 | +3.89 | 13 |

- Main's counts (52, 27, 33, 1) use the void run's shared limit; with each program's own noise they are 38, 31, 24 and 0.
- TA's losses sit where nearly everything matches: `[^abc]` 10.5 to 12.6, `.` 11.1 to 12.2 cycles a byte. Without a match TA is slower than today nowhere.
  Why a match costs 1 to 2 cycles more with the table I did not trace.
- clang: TA slower than today on 27, worst +1.20, mean -0.36; HBR slower on 4 of 28, worst +0.41.

**One site fact for the loop's form?** Nearly. TA where the fact holds, today's loop elsewhere (`cut.gcc.txt`, `cut.clang.txt`):

| fact | take TA | slower than today, natural | no match | dense | slower than the old scan, natural |
|---|---|---|---|---|---|
| none (today) | 0 | 0 | 0 | 0 | 36, worst +4.46 |
| **share under 10 %** | 72 | 1: `b\|[cd]` +0.16 (noise 0.09) | 0 | 27, worst +2.5 | 9, worst +2.69 |
| the same, or 5 compares and share under 35 % | 76 | the same 1 | 0 | 28, worst +2.5 | 6, worst +1.33 |
| 3 compares or more, share under 10 % | 30 | 0 | 0 | 9, worst +2.0 | 13, worst +2.69 |
| 3 compares or more | 54 | 8, worst +1.97 | 0 | 19, worst +2.0 | 8, worst +1.17 |
| share under 30 % | 90 | 9, worst +0.50 | 0 | 37, worst +2.5 | 4, worst +0.45 |
| always | 126 | 38, worst +2.10 | 0 | 63, worst +2.5 | 4, worst +0.45 |

- **On ordinary text the 10 % share does it but for one program.** clang: 10 slower than today, worst +0.26. On match-dense text no fact does: the loss
  there belongs to the text. Those programs stay faster than the old scan.
- The kit already ranks a window's places by this same share, and the fact names no compiler (D252).
- **This is a LEAD.** I tried nine rules and fourteen cut values on the data they are read from. The test: about 30 new patterns for each of 2, 3, 4 and 5 compares, shares spread from 1 to
  40 %, half of them one byte wide, none from the corpus; natural, no-match, dense and near-miss texts; both compilers; the cut frozen first, with a noise
  limit per program. R-67's 120 patterns were never run with TA and could serve.

## Choices for main
| | what | figures | leaves behind |
|---|---|---|---|
| **A. mend the loops** (still my lean for the search itself) | byte loop: table with the step apart where the searched byte is rare, today's loop elsewhere; hop: HBR | losers against the old scan 36 to 9; one program 0.16 slower than today; HBR slower nowhere on natural text | 27 programs up to 2.5 cycles a byte slower on dense text; a frozen rule and fresh patterns come first |
| B. a row that sends rare-byte patterns to the old scan | the window search declined under a share of 2 % | gives up almost nothing (1 program, 0.36) and mends 13 of 36 losers | the 18 losers from 2 to 10 %, `\b\d{4}\b` among them; at a 10 % cut it also gives away 21.8 cycles of gain |
| C. R-67's loop | the finished branch | 31 of 118 slower than today, 25 still slower than the old scan | does not mend cause 3 |
| D. leave it | nothing | 36 losers, median 1 cycle a byte | today's group-free patterns keep their loss |

**Is a second, judged run needed?** Not to choose a direction. These are far beyond any noise seen: the gain on common bytes (6 to 16 cycles a byte), the losses of
`\b\d{4}\b` (+1.78, noise 0.53) and `\b\w\w\b` (+2.05, noise under 0.3), the wrong guesses in cause 3. A judged run on fresh patterns IS needed for the cut's
value and for "TA costs nothing under it": many of those differences are 0.1 to 0.3. The 17 patterns below need their own short timing.

## Fixed-place groups
Lane capu4d4 makes the DFA end the search by default when all groups sit at fixed places; today the VM does, behind the old scan (arm OFF). 532 corpus patterns move.

**What they would search with** (`groups.py`, `groups.tsv`, `landmark.txt`; compiled, not timed)

| search | patterns | the kit's byte loop or hop? |
|---|---|---|
| window search by `memchr`: fixed text 117, a test 32, two side by side 16 | 165 | no |
| window search by byte loop (12), byte loop with a table (4), hop (1) | **17** | yes |
| not the window search: forward scan 166, start-anchored 93, from the end 71, landmark 10, never matches 10 | 350 | no |

**The 17, cycles a byte** (`groupcost.gcc.txt`; night = `night_2026-12-30/verdict1.txt` of lane capu4d4, 4 KB without a match). OFF was timed for two; for the others the
old scan on the DFA (UNA) stands in. On the 13 timed both ways OFF and UNA differ by at most 0.06 on natural text, but for `\b(\d{4})\b` (OFF +0.23) and `\b(\w\w)\b` (OFF -0.75).

| pattern | today's route, natural | on the DFA, today's loops | with the cure | reading |
|---|---|---|---|---|
| `\b(\d{4})\b` | 2.30 | 3.87 | TA 2.26 | loses 1.57 (noise 0.49); no match 1.27 to 3.26; clang no loss |
| `\b(\w\w)\b` | 8.39 | 11.10 | HBR 10.29; hop declined 8.49 | loses 2.71 (0.18); HBR leaves +1.90; clang the same |
| `([aeiou])[bcdfg]...`, 3 patterns | not timed | not timed | the night's cure run: table loop equals today | night 1.7 to 2.0 times; one neighbour, `[aeiou]\d` in its 5-compare form: 4.80 to 7.49, TA 4.58 |
| `([.!?])\s` | not timed | not timed | the same | night 1.59 times |
| `([^a-z ])` | 14.70 | 8.29 | TA 8.74 | gains 6.4; no match loses 0.5 (night 1.98 times) |
| four with `\d{2}` twice | 1.87 | 1.63 | TA 1.89 | no loss |
| `(\d)(\d)(\d)`, `([[:upper:]]{2})\b` | not timed | not timed | - | neighbours `\d{4}`, `[A-Z]{2}`: even |
| `(\w+?(?:\b\|))`, `(?<g>\b\w)(?&g)*` | 16.69, 10.32 | 12.06, 8.10 | - | gain 4.6 and 2.2 |
| two strings of 28 to 32-byte sets | not timed | not timed | - | night: no loss |

So with today's loops about 6 of the 17 lose on ordinary or match-free text (the first four rows), and `([^a-z ])` on match-free text only. On dense text all timed ones gain: 14.14 to 3.80, 11.40 to 5.30.

**The `memchr` ones:** of 135 such programs timed, one is slower on natural text (`a[*/]b`, +0.31). The eleven group patterns timed against OFF are never slower there, and 6 to 23
cycles a byte faster on dense text. The night still has `(b|c)` (1.55 times) and `([+-])\d` slower on its dense text; I did not look into why.

**The fact.** "Some place in the match allows at most two byte values" is true for every `memchr` form and for no byte loop or hop: all 182 patterns here, and all but one
of 1187 in the corpus (`\d*(?<=a)\w`, whose single byte stands before the match). `setfact.py`, `setfact.txt`. It is read from the pattern's own machine, so it names neither the kit's loop nor a compiler.

**The ways forward**

| | what | gains now | leaves behind |
|---|---|---|---|
| (a) mend first, then switch all | kit change, frozen rule, fresh patterns, then the night again | nothing until then | `\b(\w\w)\b` at +1.90 even with HBR |
| (b) switch now, the 17 stay on the VM | the row `split` of `finisher_rows[]` reads the fact | 515 patterns | the 17 as today, dense gain included; a second compile for each |
| (c) switch all, accept the losses | nothing | 532 | about 6 patterns lose 0.6 to 3.5 cycles a byte, `\b(\d{4})\b` among them |
| **(d) switch all, the 17 search by the old scan on the DFA** (recommended) | one row in `cover_conj[]` (src/gen/known.c): declined where the pattern has groups to fill and the fact is false | 532, no VM in any search; dense `\b(\d{4})\b` 14.14 to 9.15, not 3.80 | the window search's gain for the 17; `\b(\w\w)\b` +0.75 (noise 0.37) with gcc, none with clang |

- **Why (d) and not (b).** `finisher_rows[]` is asked before the machines are built, and the byte sets come from the built machine (`PcrecCover.sets`). So (b) needs a
  late refusal: `split` struck and the pattern compiled again (the retry `decline-split`). `cover_conj[]` is asked after, holds the sets, and is already a
  first-match table of reasons. This is read from the code of lanes finc and capu4d4, not built.
- **(d) compiled for all 17:** the search stays on the DFA in each; 15 read "unanchored", 2 "landmark-walk". Timed for two only.
- **The weak point of (d):** a pattern with groups would search differently from the same pattern without. If main prefers one rule for both, dropping "has groups" is
  choice B with a wider net, and over the 200 loop and hop programs gives up 770 cycles of summed gain to save 41. Hence the condition, to be deleted when the loops are mended.
- **Before (d) lands:** time the 17 against OFF, natural texts and the night's 4 KB, both compilers.
- **No way here touches** the night's `(\p{Lowercase}+)\p{Uppercase}` (1.95 to 1.98 times; landmark search, no kit loop in it), `(b|c)`, `([+-])\d` on dense text, or
  `((?:a(?!b)|ab)(?:cd){0,3}b)` (5 %). They stand before the owner under every way; the first needs its cause.

## STATE AT HANDOFF
- Last ruling applied: R-2 (R-1 and R-2, both). The rule was not amended and no second run was made.
- OWED: none
- Not judged: everything timed here is a reading. Not timed: 8 of the 17 patterns in any form of this run, and way (d) for 15 of them.
- Main's glances: confirmed for the average and for who loses; corrected for the cures' counts (above).
- Evidence added: `ana.*.txt`, `times.*.cells.tsv.gz`, `reading.*`, `cut.*`, `groups.*`, `groupcost.*`, `setfact.*`, `landmark.*`. `setfact.py` used the trace build
  of R-68 (a)'s run directory; the other scripts read the scratch folder's raw output, so a re-run needs it rebuilt by `census.py`, `build.py` and the job.
- The built programs are no longer needed; the scratch folder can go.
- Not run: `make test` (no product file moved). Patterns for the suite: none; no wrong answer seen, and all judged patterns are in the corpus.
