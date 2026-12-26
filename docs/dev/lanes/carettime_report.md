# Lane carettime: the one-pass `^` search, its page brought up to date and its timing made ready

Branch `lane/carettime`, off main 8145518cc (which holds the final code, ca2022d0a, off). 2026-12-26. No change in `src/`. Nothing has been timed.

## Summary

- **The page** is `carettime_owner.md` (40 lines). Every named text repeats on today's main. Marked worse than he saw: a short pattern's code in UTF-8, 2.68 times (2.6); two made-up patterns on ordinary text, 2.1 and in UTF-8 3.3 (1.2). Marked new: a log file (0.43 where he was told 0.4), a pattern added to the lists since (1.3 to 1.4), calls that give up (4.2), compile cost of the made-up patterns (2.2 to 2.5 at the median).
- **The rule** is `carettime_rule.md`, frozen by f267570b3 before the timing driver first ran.
- **The job** is `carettime_evidence/290-carettime-timing.job`, not queued. 523 patterns, 9,518 cells, about 6 minutes, cap 15, one process on core 6.
- **To know before the night:** the 0.4 has little room. Counted at 64 KiB the median is 0.37 on the specification (mark 0.45) and 0.43 (UTF-8 0.41) on the log (mark 0.5). A step of the new search that takes a quarter more time per instruction than today's would send it back to him.
- **Compile and size** (counts): listed patterns 1.37 and 1.36 at the median, largest 5.28, or 5.83 where both artifacts are built (the firewall rule in UTF-8); object 1.12 and 1.19, largest 1.60 and 2.05. Full table: `carettime_evidence/cost.txt`.

## Decisions

- **0.4 is read as "below 0.45", without the quarter.** His page puts the quarter on the texts; the design had put it on the median too (0.475). For the source file and the log, which he was not told of, the quarter is given (0.5). Main may want this put to him if it fires.
- **UTF-8 limits are UTF-8's own figures** also where his page shows only the byte one (long, short, no match), as r378 finding 3 ruled: the stricter reading.
- **Time decides, instructions explain.** Over in time and within in instructions is OVER.
- **A cell is judged against two copies of today's code.** If they disagree about the limit it is OPEN and timed again, in the same run.
- **First search on a text with no match is not run:** it is the find-all.
- **71 cells are counted only:** one pass takes over 200 million instructions (made-up patterns that are quadratic today). Their 4 KiB cells are timed.
- **Added to the brief's list:** the 31 patterns of our lists that move and are newer than the page, and all 270 made-up ones, find-all only, since "no other text" is only as strong as the texts tried. The controls are 20 patterns in each encoding.
- **Design's second set with the vector forms on is not run** (D210; it decided nothing). **Its "twice the text takes twice the time" control** is not run either: both lengths are in the data.
- **3 rounds of 7 samples of 0.3 ms:** rounds are separate processes, so memory placement varies between them; the last night run with 3 rounds had a null arm of 0.8 to 4.4 % at the 95th percentile. More would lengthen the night without moving a limit that is 25 % away.

## Checks run

| check | result |
|---|---|
| build and counts, default against the lever, over 9,589 cells | 0 answers differ, 0 where only the new search gives up |
| patterns that must not move (20 in each encoding) | 40 of 40 have today's C |
| listed patterns that move | 53 of 54 in each encoding; the other is one attempt |
| the page's named texts, counted again | every one within 0.1 of his figure or under it; one match 8.87, lines 7.62, "exactly here" 137.5 and 179.7 |
| `ana.py --selftest`, on made-up times over the real cells | 17 cases as wanted, every outcome of the rule reached; the limits read back from the rule's text: 17 of 17 equal (`selftest.txt`) |
| the driver, a trial of 53 s, one round, on 303 of the patterns | 0 failed runs |
| the job's `--dry-run` and `--ready` | resolves; refuses a loaded box |

Of the trial I read run counts, exit codes, wall time, and one line I had not meant to print: how many programs would be timed again (25 of 303, from one round on a box in use). It names no cell and no figure; the rule was frozen before it and has not changed.
One fault found by the build: two of the review's texts shared a pattern and so a folder. Merged; the population was built again.

## State at handoff

- Rulings file: no entry for this lane (its header only).
- **Main's:** queue the job in a cleared window, after 01:00: `scripts/boxqueue add --name 290-carettime-timing docs/dev/lanes/carettime_evidence/290-carettime-timing.job` (add a `not-before` line for the night). Then `python3 -B docs/dev/lanes/carettime_evidence/ana.py`, which prints the outcome.
- **Do not prune** `/var/tmp/pcrec-pcrec/scratch/carettime/b` or this worktree before the run: the programs and texts are there. If they are gone the dry run refuses; `289-carettime-build.job` makes them again in 3 minutes.
- If a cell is OVER, its cause is owed before it goes to him (D233). The analysis prints cycles an instruction and mispredicted branches for each such cell; the known causes are in `caret_scan_design.md`, "What it does to the moved patterns".
- Not mine: the state line of the plan row, the journal, his question list.
