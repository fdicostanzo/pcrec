# The marks of job 112, committed before any cycle of it is read

The marks are `../walkerc_evidence/VERDICT_RULE.md`'s, by its classes. New: the texts, the arm with the mend, and that the noise comes from the twins of both texts.

**Seen before this was written:** wordcause's rounds (lists, `A&B`), and the cycles of main and unit C on four patterns of this population (`learn.txt`: numbers 12, 58, 87 and 191, one list), which were needed for the number of texts.
Unit C was the faster one on three of them and lost on the list. Nothing else of the population.

**What is timed.** `fresh.py build BASE UNITC MEND OUT` with 32,768 texts a cell: every distinct pattern of `kinds.py` whose main artifact holds the walker. Main is c51bc6c0a, unit C the source of b7e608c35, the mend that source with `mend.diff`.
Arms: main twice (t, u), unit C twice (b, c), and where the mend moves the text, the mend twice (m, n). Where it does not, unit C's numbers stand for the mend.

**A cell** is a pattern and a kind of text: `M L E` from the pattern's own walk, `PM PF` prose that matches and that does not, `T` find-all, `W` long texts of the lists. Each call gets another text. A kind with fewer than 8 different texts is no cell; one with fewer
than 32,768 is filled by drawing again, and counted. Where a pass over 32,768 would take main more than 20 ms (the VM's tries, as in `^(?=([ab]+)+#)..`) the cell has as many texts as 20 ms allow. The value is the median over 10 placements in memory of the cheapest of the rounds.

**Noise.** Of a cell: the largest of 3 cycles, the distance of the twins of main, that of unit C (of the mend, when the mend is asked), and today's cycles times the 95th percentile of the twins' relative distance. Of a class: the larger, over the two
twin pairs, of the median distance in it, in cycles and in parts.

**A class** is asked as before: the median of new less main, less the same for main's twin. It
- `holds` if that is at most 0.5 cycles and at most 2 %, or within the class's noise (each mark by itself);
- is a `LOSS` if it is over 2 % and over the noise;
- is a `loss under 2 %` if only the mark in cycles is broken. A call costs up to three times more here than on learnt texts (`learn.txt`), so this can be a small thing; it is not called "holds".

**GATE, the corpus patterns.** Cells better are at least 10 times cells worse, and the summed cycles (each cell capped at 200) are under main's; and every class of 20 cells or more, and of every two facts together, holds. D255's exception stays: the 13
short failing calls on VM artifacts may lose 1.5 cycles and have no percent mark, the DFA cells of that class are asked by themselves, the class as a whole is not. One of the 13 that has no cell here is named, and is no failure.
**KINDS, the patterns beside the corpus.** Each kind of pattern is a class of any size, and so are all of them by kind of text; short failing calls on VM artifacts are asked by the exception's limit.

**The verdict, the first line that holds:**

| | said | means |
|---|---|---|
| 1 | UNIT C STANDS | unit C passes GATE and KINDS: the go rests on texts that come once too; the mend is not needed for speed |
| 2 | UNIT C WITH THE MEND STANDS | unit C does not, the mend passes both: unit C should not land without the mend |
| 3 | OPEN | the mend (or unit C) has no `LOSS`, and only classes with a loss under 2 %, or too many worse cells, stand against it: they are named, main rules |
| 4 | UNIT C STANDS BUT FOR KINDS | GATE has no `LOSS` with the mend, KINDS has: the kinds are named with their cycles, and it is the owner's |
| 5 | UNIT C FALLS | a class of the corpus is a `LOSS` with the mend too: D255's go does not hold on texts that come once |

A `LOSS` is delivered with its cause, read from the emitted C and shown by changing one thing (D233); the reader prints wrong guesses and instructions beside each, which say where to look. The verdict does not wait for that, the landing does.
The mend is a trial: lines 2 and 4 ask for a build go, they are none.

**Control.** `ana.py selftest OUT` puts made-up cycles on the real population, with no cell of the run read: each of the five lines has to come out where it was planted.
