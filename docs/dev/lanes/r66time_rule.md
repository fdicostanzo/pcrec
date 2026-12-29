# The rule that decides the timing of R-66 (a repeated prefilter `memchr` looks at its own byte first)

FROZEN 2026-12-27 by its own commit, before any time was measured or looked at. It was written knowing the counts (`r66time_evidence/build.py`: looks, how many find the byte, instructions, answers) and no time. After the freeze only a script that fails to carry it out may be repaired, and the report says how.

**The question.** Do patterns WITHOUT `^` get slower, by how many cycles, and is that no more than the one compare that was announced?

**The two arms** are one compiler build (lane/memfn-r66, c5e381605): `before` = `--memfn=no-pf-own-byte`, `after` = the default. gcc -O2, no `-march`, default options (D210). `build.py` refuses a program whose two C texts differ in anything but the look, or whose answers differ.

A **look** is one run of the changed line. A **cell** is a pattern, a text and a call: `A`, find-all over the whole text, one `rx_search` a match; `P`, the text cut into 48-byte subjects, one `rx_search` each.

## Population

| group | what | texts |
|---|---|---|
| shape | the kit's shapes 1 to 8 | `given`: the kit's short period, 64 KiB; `random`: gaps drawn at random, 256 KiB; `mixed`: the same with some empty gaps, so the look sometimes finds the byte and cannot be guessed, 256 KiB |
| back | the kit's 9 and 10 and its supplement 11, 12 (the row that looks at `subject[start]`), reported apart | the same three |
| control | the kit's C, `(?:a+\|\b)+x` on `x`; `((?!a)z)` on `z` | the look nearly always finds the byte |
| ordinary | 12 patterns without `^`: R-66's byte movers in the order of `random.Random(66).shuffle`, the first 12 with 1,000 looks or more in one `A` pass of at least one text | specification, C source, log, 64 KiB each |
| caret | 3 patterns with `^` under the one-pass `^` search (D243), where the call moves nowhere | `xqa;qqq..`, `=a=a..` |

Four of the kit's texts do not reach the changed line as written (1, 9, 10, 11), and 8 leaves it early; `pop.py` changes them and says how. A shape, back, control or caret cell with under one look per 200 bytes (call `A`) makes the build red.

## Figures

- User-mode cycles on one pinned core, with ns, instructions and mispredicted branches beside them. **Cycles decide, alone.** Every figure is printed before, after, difference and noise, in cycles and in ns: per match for `A`, per byte where nothing matches, per call for `P`.
- **Layouts.** The same object files are linked 24 times with a pad before each arm (the four places in a 64-byte line, random above that); the driver's and the linker's order of the arms go through their six orders. One process a program and layout, 5 samples, the median. An arm's figure is its mean over the layouts.
- **The null arm:** `before` is in every program twice. D = `after` less the mean of the two copies.
- **Noise N** of a cell = the larger of: the difference of the two copies; twice the standard error of D over the layouts.
- FASTER: D < -N. SLOWER: D > N. Otherwise SAME.

## Limits

| group | limit on D | why |
|---|---|---|
| shape, back | 5 cycles a look | a compare, its load and a guessed jump are 1 or 2; a jump guessed wrong is 13 or more |
| ordinary | the larger of 5 % of `before` and 0.05 cycles a byte | the price reported before the build was 3 to 4 % where the call does move on |

OVER: D - N is above the limit. HELD: D + N is not above it. Otherwise OPEN. Every cell that is not HELD gets 24 more layouts in the same run, and then all 48 count.
SLOWER and HELD is reported by name with its cycles; it does not stop the change.

## Outcome, first match (the others that hold are printed too)

| # | if | outcome |
|---|---|---|
| 1 | an answer differs, a cell or a layout is missing | RED: no verdict |
| 2 | a control cell of call `A` is not FASTER; or over 5 % of the readings shared the counters | NO VERDICT: the run could not see it; again on a quiet box |
| 3 | an ordinary cell is OVER, or the 36 `A` cells together cost over 4 % (the mean of D / `before`, less twice its standard error over the 12 patterns) | ORDINARY TEXT SLOWER: R-66 does not land on this; back to main, then the owner, with the cause |
| 4 | over 10 % of the shape and back cells, or of the ordinary cells, stay OPEN | TOO MANY OPEN: no verdict; again on a quiet box |
| 5 | a shape cell is OVER | MORE THAN A COMPARE: held until the cause is read (below) |
| 6 | a back cell is OVER | THE BACK ROW: the same, for the back row alone; rows 1 to 8 may land without it |
| 7 | a caret cell of call `A` is not FASTER | THE GAIN IS NOT THERE: back to main |
| 8 | otherwise | LAND: patterns without `^` pay at most the compare |

A cell still OPEN under 10 % is listed with its figures and stops nothing.

## The follow-up of a loss (D233), fixed now

Every OVER cell is timed, in the same run, with ONE change: the look marked unlikely (`__builtin_expect(.., 0)`; the same compare, its jump out of the way), 24 layouts. The first line that fits names the suspect; the emitted assembly must then be read to confirm it.

| # | if | suspect |
|---|---|---|
| 1 | over 8 more instructions a look | gcc emitted more than a compare |
| 2 | 0.05 or more mispredicted branches more a look | the look's jump cannot be guessed; checked by the same pattern on `given`, where it can |
| 3 | the change takes away half of D or more | where gcc put the jump |
| 4 | otherwise | not shown: by hand |

Whether the same loss exists today on another route (the kit's other `memchr` writers look nowhere) is answered with the cause, by the lane that reads it.

## The five stale rows of `measure_store/zen4-grid3/1`

The second stage re-times jobs J2 and J3 of that set's own harness (`docs/design/memfn/span_cards/slot/run.py`, 7 launches of 7 rounds). They hold the five `libc` rows with their unit, bases and controls. The numbers go to scratch. They decide nothing here, and the committed set is not touched.
