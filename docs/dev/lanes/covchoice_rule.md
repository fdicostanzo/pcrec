# covchoice: the rule, written before any figure that counts

2026-12-31, lane covchoice, tree 4fe853349. Seen before it was written: main's first look
(`covchoice_evidence/main_first_look/`), October's covertime, the verdicts of R-67 and R-68 (a), loopwhy; and this lane's census
(which patterns, which search form; no counts, no times). The named patterns below are therefore SEEN and judge nothing.

## Question
For a pattern that takes the window search today (`RX_DFA_SCAN "cover"`), is that slower on ordinary text than the forward scan of
row 4 (`"unanchored"`), by how much, and does a property of the pattern tell the two apart?

## Population
- All distinct (pattern, encoding, caseless) of `tests/**/*.rxt` that read "cover" by default with `--features all`: 1187 of 7997.
- Out: the 7 whose artifact reads `landmark-walk`, not `unanchored`, when the window search is denied. Left: 1180.
- Many are one program written many ways (`a`, `(?:a)`, `\x61`). The UNIT is the distinct search text (the emitted search function and
  its kit tables): 686 before the 7 go out. Its representative is the pattern with the smallest id (the sha256 of pattern, encoding
  and case flag). A unit's weight is its number of patterns; results are given both ways, by unit and by pattern.
- Form, read from the emitted text: `memchr+literal` (one memchr, then a fixed text or nothing), `memchr+test`, `two-memchr`, `walk`
  (byte loop with written compares), `walk-table`, `hop` (skip table).
- Timed: ALL units of `walk`, `walk-table`, `hop`, `two-memchr`; of the two memchr forms the first 40 each by id. Nothing by hand.
- Beside them, reported apart and judging nothing: the 12 `cover` patterns of capnight's set.tsv (c12 to c23) with groups on the DFA,
  and named ones: `\b\d{4}\b`, `\b(\d{4})\b`, `\b\w\w\b`, `\b\d{6}\b`, `\b[a-z]{3}\b`, `[\xc2-\xdf](?![\x80-\xbf])`.

## Arms
COV today's artifact. UNA the same tree with `--memfn=no-window-search`. UNA2 the same file as UNA, built and run again (the null).
C68 COV with R-68 (a)'s decline (build 86e0f37e2; used only where its `no-skip-floor` text equals COV's). C67 COV with R-67's loop
(build 40810e1a3; only where its `no-walk-loop` text equals COV's; gcc only). C67 and C68 exist only where they differ from COV.
OFF (patterns with a group only): today's default, groups on the VM.

CAUSE arms, one change each to COV's text, never a proposal: ASM an empty asm after the byte loop (it only keeps the compiler from
merging the loop's step with the failed test's step); TAB the loop's compares replaced
by one read of a table, as the forward scan's skip loop does; TA both; HBR the hop's largest skip added as a constant behind a branch, so the next read
does not wait for the table; NOH the hop declined at every width (`--memfn=no-window-skip`). (Added 2026-12-31 05:50, before any timed figure;
only counts and one loaded trial run had been read, whose own null voids it.)

## Figure
User cycles a byte, find-all, on the four natural texts of R-68's bundle (prose, log, source, records). Core 6, every program a new
process. Four code placements (0, 16, 32, 48 bytes); at each the median over rounds; a figure is the MEAN of the four placements.
gcc 15.2 -O2 decides; clang 21 -O2 is read beside it. No match, dense, near misses and short calls are reported, never judged.

## Null
Per text: the 95th percentile over all units of |UNA2 - UNA| in cycles a byte. A text whose null is over 0.15 cycles a byte, or whose
95th percentile of |UNA2/UNA - 1| is over 5 %, is VOID; two VOID natural texts make the leg VOID. The bar on a text is the larger of
its null and 0.10 cycles a byte.

## A loser, a winner
- A text is LOST by a unit when COV - UNA is over the bar and COV/UNA is over 1.05; WON the other way round (under 1/1.05).
- LOSER: at least two natural texts lost and more lost than won. WINNER: at least two won and more won than lost. EVEN: neither.
- A lost text whose sign is not the same at three of the four placements is marked "placement" and counted apart.

## The fact
Candidates, fixed here: (F1) the search form; (F2) the share of ordinary bytes in the set the search stops at (the kit's default byte
frequencies), cut-offs 0.02 0.05 0.1 0.2 0.35 0.5; (F3) window width 1, 2, 3 or more; (F4) a byte beside the window is tested;
(F5) every window position has the same set; (F6) stop share times the chance that the rest of the window fails, cut-offs 0.01 0.02 0.05
0.1 0.2; and any two of them joined by "and". Chosen on units with an even id, judged on units with an odd id.
A fact SEPARATES when, on the odd half, declining cover where it holds (1) takes back at least two thirds of the losers' summed loss,
(2) gives away at most 10 % of the winners' summed gain, (3) is a net gain on all four natural texts. Sums are of COV - UNA in
cycles a byte over the timed units.
A property of the compiler or of one compiler's code is never a fact (D252): if only that separates, the answer is "none".

## What makes the lean "leave it alone"
Any one of these: under 10 % of the `walk`, `walk-table` and `hop` units are losers; or the mean of COV - UNA over those units is not over
the bar; or no fact separates AND the losers' cause is a loop shape that a kit change removes for at least two thirds of them
(then the lean is "mend the loop", and the choice stays). A cause counts only when read from the machine code and shown by changing
one thing.

## Stops
Two arms with different answers on any text: RED, stop, report. `\b\d{4}\b` not slower as COV on two natural texts: the premise
failed; report that first.
