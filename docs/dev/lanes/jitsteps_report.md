# jitsteps: why PCRE2's JIT is faster than our DFA on patterns with groups

Lane jitsteps, 2026-12-30, base af1d06e55. Measured only; nothing under `src/` changed. Evidence: `jitsteps_evidence/`.

## Answer
**The suspicion is partly right**: the JIT does combine the steps, walking the match once and writing start, end and groups as it goes, where we read each byte two or three times. But on the `^` patterns with many fields (access log, comma fields, words), which have the largest gaps, most of the loss is how our forward walk takes a byte: it jumps through a table for every byte, and the processor guesses 16 to 20 of those jumps wrong a match, the JIT's none. Changing only that, by skipping a run of same-class bytes in a small loop and testing the other bytes by compares, brings four of the five `^` patterns to between 14 cycles behind the JIT and 211 ahead, and leaves 111 on the access log. On patterns that do not begin at a line start (quoted path, email, user/password) the extra walks count for much of the gap, on two of the three for more than half. With both changes together the record alone is faster than the JIT on every pattern tried.

## Verdict rule (written before any timing, commit ecb40ebca)
Gap = cycles a match of `--engine=dfa` minus the JIT's, on the record alone, for a pattern where the JIT is faster. Every arm is right on all groups first.
- **Confirmed:** combining passes alone, with our step a byte unchanged (one pass in place of two or three: arm `c`), closes at least half of the gap on more than half of the patterns the JIT wins.
- **Refuted:** arm `c` closes under a quarter of the gap on more than half of them, and an arm that keeps all our passes but changes the step (`d`) closes at least half.
- **Partly:** anything else; then each pattern is given its own split.
- A second reading that would confirm it apart from our code: the JIT's cycles a byte of match do not depend on the number of groups, while ours grow by the group walk.

**Outcome: partly.** Arm `c` closes at least half on 3 of 8 patterns and under a quarter on 1 of 8. The second reading holds: a pattern compiled without groups costs the JIT the same instructions for each further byte (6.8 and 6.8 on the access log), and about 6 to 13 cycles less for each group (23 on py-trace); our group walk adds about 1 cycle for every byte (0.7 to 1.6, and 3.6 on comma-8).

## Each gap, by one change at a time
Cycles a match, the record alone; median of 5 placements, core 4. "Noise" is the same program compiled a second time.

| pattern (bytes) | ours | JIT | gap | noise | one pass, same step | same passes, runs | both: takes off | ours then |
|---|---|---|---|---|---|---|---|---|
| log-class (165) | 950 | 314 | 636 | 84 | 8 (1 %) | **525** | 687 | 262 |
| comma-8-class (133) | 1,169 | 339 | 830 | 100 | 218 (26 %) | **816** | 966 | 203 |
| words-16 (91) | 872 | 375 | 497 | 31 | 161 (32 %) | **609** | 667 | 205 |
| comma-8-lazy (133) | 1,103 | 584 | 519 | 124 | 232 (45 %) | **730** | 918 | 185 |
| syslog (50) | 221 | 153 | 68 | 3 | **67** (99 %) | **93** | 127 | 94 |
| userpass (59) | 439 | 183 | 256 | 0 | 93 (36 %) | **208** | 353 | 86 |
| email-loops (29) | 342 | 157 | 185 | 0 | **111** to 256 | **135** | 284 | 59 |
| py-trace (48) | 358 | 249 | 109 | 0 | **225** | 55 (50 %) | 269 | 89 |

- "One pass, same step" is measured from arm `k`, my own copy of today's passes, not from today's artifact, so that only the passes differ. The other columns start from today's artifact. `k` stays near today's on the `^` patterns (between 194 cycles faster and 54 slower) but not on userpass (245 against 439), where today's walk is a table loop and mine jumps.
- email-loops and py-trace: `k` and the one-pass arm with the table step fall into two groups by placement, one wrong guess a match or none; for email the lower figure compares the best placements.
- The two changes do not add up. Once the step is mended, one pass is still worth 163, 150, 58, 188, 34, 145, 149 and 214 cycles, in the table's order.
- An earlier run (12:57, busier box) gives the same verdict on every row. On 4,000 different records in a row, too many to be learnt by heart, runs again take off more than one pass on all five `^` patterns (`summary_13h01.txt`).

**The cause of the `^` losses, shown with one change.** Arm `dl` adds only the loops to `k` and leaves every other byte on the table's jump: 758 to 410 (log-class), 1,111 to 349, 926 to 326, 1,065 to 332. On words-16 both run the same number of instructions (1,708 and 1,707), so the 600 cycles are the wrong guesses, which go from 11 to 23 a match to none on all four. The table-driven search already has such loops ("scan edge"); the walker that starts at one place and jumps state to state (`RX_DFA_SCAN "attempt"`) has none.

**Where the walk is a table loop** (userpass, email, py-trace, kv) there are no wrong guesses. There each step waits for the last one's table read, and the bytes are read two or three times: 5 to 9 cycles for each further byte on kv and email.

## Our time by step
Cycles, the record alone, by arms that leave a step out (`run_steps_left_out.txt`). F forward walk, B backward walk, W group walk.

| pattern | call | start search | B | F | W | times a byte of the match is read |
|---|---|---|---|---|---|---|
| log-class | 9 | 12 | none | 770 | 165 | 2 (and a search for `] "` in front) |
| comma-8-class | 8 | 10 | none | 932 | 126 | 2 (and a search for `,`) |
| words-16 | 9 | 0 | none | 758 | 156 | 2 |
| comma-8-lazy | 8 | 9 | none | 888 | 154 | 2 (and a search for `,`) |
| syslog | 8 | 22 | none | 154 | 36 | 2 (and a search for `:`) |
| userpass | 8 | with B | 39 | 293 | 98 | 2; up to its first `=`, 3 |
| email-loops | 8 | with B | 56 | 199 | 80 | 2; up to the `@`, 3 |
| kv | 9 | with B | 20 | 32 | 11 | 2; up to the `=`, 3 |
| py-trace | 8 | with F | 138 | 135 | 77 | 3 |

W here is "with groups" less "without"; on the first four its error is as large as the noise column above. The JIT's own fixed cost is higher than ours: a four-byte match of `\b(\d{4})\b` takes it 64 cycles and us 8.

**For each further byte** (fields 8 to 16 times as long), cycles, with instructions beside them:

| pattern | F and B | W | both changes made | JIT |
|---|---|---|---|---|
| log-class | 2.1 (8.6) | 1.1 (3.8) | 1.7 (6.1) | 1.2 (6.8) |
| comma-8-class | 4.0 (9.8) | 1.1 (4.4) | 1.4 (5.3) | 1.6 (6.1) |
| words-16 | 1.9 (8.9) | 1.2 (5.7) | 2.1 (7.4) | 1.4 (8.0) |
| email-loops | 8.7 (18.8) | 1.2 (7.1) | 1.6 (9.8) | 2.9 (15.1) |
| py-trace | 3.0 (14.7) | 1.1 (5.1) | 1.3 (8.1) | 3.2 (11.5) |
| comma-8 | 2.4 (12.0) | 3.6 (11.0) | 2.1 (7.2) | 60 (291) |

The JIT takes one jump a byte on the class patterns: one walk. On py-trace it takes 1.7, because `.*` runs to the line's end and comes back.

## Where the JIT is not faster
- **comma-8** 1,348 against 11,058; **path-ext** 146 against 254: `(.*)` runs to the end of the line and gives back; 291 instructions for each further byte of comma-8. One pass with runs takes ours to 303 and 82.
- **Fixed places:** `(\d{4})-(\d\d)-(\d\d)` 22 against 80; `\b(\d{4})\b` in dense text 447 against 724. Our groups are an addition (1 cycle more than without), and the JIT's call costs more.
- **kv** 72 against 74, a tie: our two extra passes over ten bytes cost what the JIT's call does. One pass with runs: 24.

## Left unexplained
- log-class and words-16 with very long fields: even with both changes the JIT is ahead (4,077 against 2,785 cycles on 2,370 bytes; 2,567 against 1,926 on 1,231). We run fewer instructions there. I did not find why.
- py-trace and comma-8-class: the JIT needs more cycles with groups than without for each further byte (3.2 against 2.2) at equal instructions. Probably where its loop lies in memory; not tested.
- Why the table's jumps are guessed so badly when the same record is matched again and again. That the jumps are the cause is shown; the processor's reason is not.
- `k` and today's artifact differ by up to 192 cycles (log-class) with nearly the same instructions: the number of wrong guesses moves with placement.

## What follows (no design)
1. **Runs in the state-to-state walker.** Needs only a state that steps to itself on several bytes, which the table search already asks. It has nothing to do with groups: of 492 default artifacts with this walker, 59 have a loop over two bytes or more and 51 over ten or more (corpus, 8,004 patterns). With moving groups under `--engine=dfa`: 14 of 33.
2. **Groups in the forward walk.** Needs a known start. The group walk's machine is already a full matcher from a known start: it kept the state count of the machine without groups on 377 of the 403 patterns the study model reads, up to twice on 20, more on 6. On 35 of 403 a position must be saved when the walk goes on past a possible end; on 368 not.
3. **No backward walk.** Of 427 patterns with moving groups, 150 have a known start today (63 are tried from one start at a time, 61 pinned, 20 by landing, 6 by a fixed width), 4 are compounds, 273 walk back. A start mark in the forward scan (planned: `captures_tdfa.md`, START tags) stays under 400 states on 259 of the 264 of these that the model reads. It is not free: without its `^`, comma-8-class grows from 8 states to 257, and userpass needs 2,419. There I tried an attempt from each possible start instead, which can take quadratic time on hostile text.

**Does the finisher table stand? Yes; unit C can be built as designed.** Who finishes stays one choice: the DFA finishes in every combined form. What changes is who fills the groups, and the table has that column (`fills`: none, addition, walk). Combining adds a fourth value, "in the scan", and a row above `group-step`; no new column. Three things to know before building:
- **Falling back.** If the machine with groups in the scan is too large, the next choice is the walk, not the VM. As a row of its own, marked strikable, first match does that by itself. But the design says only a row for the search alone may be strikable, and `group-step` serves both entries, so the new row would be for the search alone.
- **Order.** "In the scan" must be known before the search machine is built, and the choice of scan must read it. Today `fills` is read only when the walk is attached. Selection already runs first, so this is a new reader, not a new moment.
- **Readers of `fills`** should test for the value they mean ("is it the walk?"), never "not addition".

Where the start comes from is the scan's choice (`RX_DFA_START`), not the finisher's, and needs no column here.

## How it was measured
- `steps.py OUTDIR PATTERN ..` (with `LEFTOUT=1` for the steps left out) builds each arm by changing the emitted C; `drv.c` checks and times in the same program. The one-pass machines are the tag study's (`tagmodel.py`) written out as C, so they show what is possible, not what pcrec would emit.
- Every arm gives libpcre2's groups on every text by find-all in all 5 placements, and in one placement from every start of all texts but the longest. The arms `nc`, `jn`, `c0` and `ss` report only the whole match and are checked on that; `c0` and `ss` only on the record alone.
- Cycles are the lowest of 25 rounds a run, at least two runs a placement with the core's other thread idle, then the median of 5 placements. Load was 1.3 when the 13:01 run started; other lanes were compiling during the 12:57 run, which had no arm `dl`. Tables: `summary.py RUN`; corpus counts: `census.py`, `census.txt`.
- One processor (Ryzen 7 7700X), gcc 15.2 -O2. No vector code was added; libc's memchr is where today's artifact has it.
- The JIT was timed and counted only. How it works is from the reader agent's note `/var/tmp/pcrec-pcrec/scratch/pcre2notes/jit-passes-with-groups.md` (one forward walk, groups written at entry and exit). No further question for it.

**Patterns for the suite:** none new; no wrong answer was found. The big patterns are in `tests/captures/finish_big.py`.

## STATE AT HANDOFF
- OWED: none. No conclusion waits for a quieter box.
- Rulings file: empty at every reading.
