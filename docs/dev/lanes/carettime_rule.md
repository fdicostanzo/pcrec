# The rule that decides the timing of the one-pass `^` search

FROZEN 2026-12-26, by its own commit, before any timing. After it only the script that carries it out may be repaired, and the report says how. Nothing here is adjusted to the data.
It was written knowing the counted instructions of every cell (`carettime_evidence/build.py`; they repeat the owner's page) and no time.

## The marks, in his words, and the cells they become

D237: "ON BY DEFAULT only if the timing confirms the page: 0.4 on ordinary text; each named text at most its own figure plus a quarter; no other text over its kind's largest plus a quarter. Anything above goes back to him."
A **cell** is one pattern, one encoding, one text, one length, one kind of call. Its **ratio** is the new search's time over today's.

**M1, "0.4 on ordinary text".** The page's patterns (54 in each encoding), find-all over our specification text at 64 KiB: the text the 0.4 was counted on. The median of the 54 ratios, for each encoding by itself, must be below 0.45, that is, still read as 0.4. The same median on a C source file and on a log file must be at most 0.5 (0.4 and a quarter): he was told "ordinary text", not "our specification".

**M2, a named text: its own figure plus a quarter.**

| text on his page | byte | limit | UTF-8 | limit |
|---|---|---|---|---|
| one match covers the text | 8.9 | 11.1 | 5.6 | 7.0 |
| long matches, one a line | 7.6 | 9.5 | 5.1 * | 6.4 |
| short matches, back to back | 3.2 | 4.0 | 3.0 * | 3.7 |
| no match, the end missing | 3.4 | 4.2 | 3.2 * | 4.0 |
| blank lines | 4.8 | 6.0 | 4.8 | 6.0 |
| CSV, quoted fields | 1.8 | 2.25 | 3.2 | 4.0 |
| CSV, short fields | 1.8 | 2.25 | 1.8 | 2.25 |
| the text ` foo ` | 2.4 | 3.0 | 2.4 | 3.0 |
| the text `ab,cd` * | 1.6 | 2.0 | 1.6 | 2.0 |
| "exactly here?", the needed byte missing | 138 | 172 | 180 | 225 |

\* not on his page but in the design; the stricter of the two is taken.

**M3, any other text: its kind's largest plus a quarter.** The kind is what the text holds, counted, not what it is called.

| kind | how a cell gets it | limit, byte | limit, UTF-8 |
|---|---|---|---|
| ordinary | a pattern of our lists on the specification, the source or the log | 1.5 | 1.5 |
| listed worst | one of the 54 on its worst, its densest or its no-match text | 3.75 | 3.75 |
| one match | under one match per 200 bytes | 11.1 | 7.0 |
| long matches | one per 40 to 200 bytes | 9.5 | 6.4 |
| short matches | more often | 4.0 | 3.7 |
| no match | none | 4.2 | 4.0 |
| exactly here | every other match-here call | 172 | 225 |

For one search the text counted is what it had to cover, up to the end of its match. The reviews' patterns and the hand-made ones are held by match count on ordinary text too, as his page says since 2026-12-26.
**Not judged:** a cell where a search gives up (the page has no figure for it; it is listed, and if ONLY the new search gives up the run is red); the texts named as gains (listed); the 20 patterns that do not move (they measure noise).

## Instructions on the page, time in the run

The page counted instructions, the run measures time: processor cycles in user mode on one pinned core, with instructions and mispredicted branches beside them. **Time decides, alone.**

| instructions | time | the cell |
|---|---|---|
| within | within | held |
| within | over | OVER. The quarter was the allowance for this difference; there is no second one. Reported with both figures and its cycles per instruction |
| over | within | held; listed |

## Noise

- **The null arm:** today's C is built twice into each program, under two names. The two do the same work, so how far their ratio is from 1 is the noise of the cell. The noise of a kind is the 95th percentile of that distance over its cells, together with the 20 patterns that do not move.
- **The noise floor** is that figure, at least 3 %. A ratio inside the floor around 1 means "no difference" and is never called a gain or a loss.
- **A limit gets no allowance for noise.** A cell is judged against both copies of today. Over the limit against both: OVER. Within against both: held. Otherwise OPEN.
- A cell that is OVER or OPEN is timed again in the same run, three more rounds; all six count.
- A kind whose noise is over 10 % has no say.

## The outcome, first match

| # | if | outcome |
|---|---|---|
| 1 | an answer differs, only the new search gives up, a cell is missing, or a pattern that must not move did | RED: no verdict; find out why |
| 2 | a kind has no say, or over 5 % of the cells shared the processor's counters | NO VERDICT: the same run again on a quiet box |
| 3 | a cell of M2 or M3 is OVER | BACK TO THE OWNER, by the text's name, with its cause (D233) |
| 4 | a median of M1 is over its mark | BACK TO THE OWNER: the gain he was told of is not there |
| 5 | a cell is still OPEN | NO VERDICT for it: that cell again |
| 6 | otherwise | ON by default: the unit that turns it on may start |

A figure read before the run is complete, or from a trial of the driver, counts for nothing.
Vector forms are off, as in the default (D210); no second set is run.
