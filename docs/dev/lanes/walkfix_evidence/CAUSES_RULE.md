# The causes' job: what is read, written before any cycle

Programs: `why.py build`, frozen. Every arm stands twice at each of the offsets 0, 16, 32 and 48; the cheapest of eight rounds a placement, the median of eight placements. "main" and "today" stand there twice, so that the twins give the noise.

**A cause is shown** in a cell where the one change takes away at least two thirds of what today's text costs over main, and that cost is over the twins' difference and over 2 %. It is **half shown** from one third on, else **not shown**.

| pattern | the one change | wrong guesses, read already (main, today, changed) | expected |
|---|---|---|---|
| `^.*(8 words)`, `(?i)` of it, the two `^(?:.*(8 words).*&..)$`, M and PM | no alignment between states | M 11.8, 14.1, 11.6; 13.1, 16.7, 12.6; 13.1, 18.1, 11.7; 14.6, 22.5, 15.0 | shown in all |
| `(?m)^.*(8 words)`, M, PM, T | the first state its own jump, and no alignment | T 2,127, 2,108, 2,117: no guess is lost; 67,962, 77,636, 73,705 instructions | shown on T only with both, as in `losscause_report.md` (job 115's text) |
| `(*UCP)^\s+$` | no loop, each `switch` a table | M 2.0, 5.9, 2.0; L 1.6, 4.0, 1.6 | shown |
| `^(?:\S{8,64}&..)$` | each `switch` a table | L 2.5, 4.9, 2.7; M 4.1, 6.4, 4.0; PF 1.8, 2.6, 1.8 | shown |
| the three newline lists | no loop | L 9.0, 14.9, 7.3; 7.4, 11.1, 5.5; 5.0, 9.1, 4.6 | shown, and below main |
| `(?m)^`, T | a branch in place of a conditional move | equal within the noise | shown: each search waits for the last one's result |

**Lists over the size limit** (200 words in capitals, 400 of digits, 300 with a capital first) ship as tables, which no job has timed at this size. Read: today against main, which has tables too, and against the VM, where they would go without the row `walker-tables`. The row **stands** if today is below the VM on W and X of each list; else the list is named to main. Today against its own `switch` text says what the limit costs; it decides nothing.

No selection of the writer changes by this job. It is for the owner's list of causes (D233).
