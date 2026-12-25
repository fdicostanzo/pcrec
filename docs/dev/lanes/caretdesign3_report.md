# caretdesign3: revision 3 of the design of `^` on the ordinary scan
STATE: complete. Lane caretdesign3 (opus), 2026-12-25, on branch lane/caretdesign2. Base of every new figure: lane/landstack10 at 6cc00e993.

## Summary
The design (docs/design/caret_scan_design.md, rev 3) answers every finding of r368. Its rules were tried on scratch copies. No answer differed, no pattern outside the moved set changed, and no loss grows with the text. The largest loss found is 8.87, where one match covers the text; revision 2 with the same probe showed 734. The owner's page is `caretdesign3_owner.md`, question `caret-price`.
Not shown by this lane: any time. No src/ change is on the branch.

| r368 | where fixed in the design | tried |
|---|---|---|
| F1 to F3 | "Unit U-F", marked BUILT with what it did | r371 |
| F4 | "The two cells", the `run` cell (interim; goes with K249's repair) | `(?:^\|,)a.*zz` 783 to 1.00; `(?:^\|x)[^#]*##(?=;)` 531 to 1.00 |
| F5 | fixed on the base (K261); `\w$\|^x\s\b$\|\s$` is in the gate | compiles in 6 option sets |
| F6 | "When the machines do not fit": the held artifact | both witnesses constant: 145 and 180 at 1, 16 and 256 KiB |
| F7, F8 | same section: the bit reaches a part; the bound's answer noted before the fork | the witnesses are today's bytes |
| F9 | plan line under [COMPOUND] | - |
| F10, F12 | the page; a limit for each named text in "The timing" | `verdict.py`; each row fires on a planted cell |
| F11 | gone from the question | - |
| F13 | "The units of the feature": U-A1 to U-A4, a lever each | U-A2's lever over 6,543 patterns, both encodings: byte-identical |

## Decisions
1. **F6 is carried out as "held", not as a plain end.** The run that loses its match-here machine finishes, today's compile runs, and the one-pass artifact ships only if today's match-here is a search too. A plain end would leave the web-firewall rule 942360 in utf8, the pattern that opened [ENG-ABS-CARET], on today's search: with "held" its ordinary text costs 0.35. The ruling's reason is kept: no constant cost becomes one that grows. Price: a second compile, 6 times today's for that rule. **For main to confirm;** the plain end is one word in the column.
2. `size-term-trial` is "no" in the column: a failed trial must not throw away a result that fits.
3. The `run` cell covers the landmark walk only. The window search, which also leaves out a test, costs 1.00 to 1.14 on partial runs.

## Figures over a limit
Before the owner's answer the limit is noise (1.03). Over it: 16 named-text cells and 3,744 of 13,672 cells in all kinds. Largest by kind: one match covers the text 8.87; back to back 5.49; between words 4.83; the end missing or in part 4.75; blank lines 4.77; quoted CSV 1.80 (utf8 3.22); CSV 1.84; ` foo ` 2.44; ordinary text 1.21. No limit was moved.
**Cause (D233),** read in the emitted C and checked by taking out one thing at a time. Of the largest's 71 instructions a byte (today 8), 22 are the start state's search at every false start, 24 the backward pass, 25 the forward loop. The other kinds divide the same way. A pattern without `^` pays 50 on that text on main today.

## Checks run
- Sweeps, 6,543 patterns, byte and utf8: row denied = base to the byte; 54 and 54 patterns change their search.
- Answers against libpcre2: 877,966 questions on the movers, 124,294 on the witnesses, 0 different.
- Loss probe: 540 patterns (bodies ending in a byte, a run, a set) and 180 of fixed width, both encodings, three sizes. 0 answers different, no growth.
- Limits: 24 patterns by 9 option sets; none refused that compiles today.
- lane/k262: its diff applies to the trial. It touches one place, which test runs in front of a hybrid; no circle ("Order").
- The first oracle run on the witnesses read the wrong column and asked about the pattern `-`. It was caught and repeated; the figures above are the repeat's.
- Not run: any timing, make test, mech, axes. Doc lints (plan, census, CLAUDE.md size, summary drift): no red from this lane.
- lanecheck passes against caretdesign2_deliver.txt, which names the old report; no caretdesign3_deliver.txt exists, so this report was not checked by it.

## State at handoff
OWED: none. Last ruling read: R-1 (caretdesign_rulings.md).
- Sweeps ran as at most 2 nice processes outside the box lock, on the brief's BOX line; for about a minute at the start of the first chain there were 4.
- Commits are on lane/caretdesign2, not merged. The three borrowed copies are returned; the trial is rebuilt from the patches named under "Commands".
- For main: the re-check of revision 3, decision 1, then the page to the owner.

## Edits of r378
Lane caretpage3 (sonnet), 2026-12-25. Documents and probes only; no src/ change.

| what | done |
|---|---|
| P1 to P7 | on the owner's page, word for word (0e2846432); rows 2 to 4, the question and the leaning replaced with them |
| F1, match-here | a point and a table under "What it does to the moved patterns"; the old row says it was one text; kind `match-here` in `verdict.py` (138 byte, 180 utf8); a timing row; `mh_missing.cells` and `results/mh_missing.txt` |
| F2, kinds | `loss.py` reads each cell's kind from the match count (none; one or a few; many long; many short), has two texts of 78-byte lines, and counts cells with no reading (0). The whole probe was run again with arm `held`, both encodings, both body sets |
| F3 | `KIND` in `verdict.py` is per encoding; a planted utf8 cell of 7.5 now fires V3 (`results/verdict_planted.txt`) |
| F4 | U-A2 lands with "moved" answered by its lever; the bound's note, its clearing and `to_ladder` are U-A3's |
| F5 | compile times in milliseconds (r378's figures, not re-measured) |
| F6 | go list and fail-fast census under "Order" |

**Figures** (instructions, trial rebuilt from `trial.patch` + `held_patch.py` on 6cc00e993). Largest, byte / utf8: one match 8.87 / 5.62; many long 7.49 / 5.10 (the design holds byte to r378's 7.59, found at 64 KiB); many short 3.16 / 2.96; none 3.35 / 3.19; match-here 138 / 180. 0 answers different. No ratio grows from 4 to 64 KiB over 1.1 times (0 of 2,952 cells). Fixed width: at most 2.96. **No figure on the owner's page changes** beyond P1 to P7.
`verdict.py`: V2 16 cells and V3 2,239 of 3,683 before his answer; with `--answered` it lands, by construction.
r378's own figures, not re-run here: the census line (36, 8, 10, 4 of 54), the milliseconds, "none of the 54 loses at match-here".
