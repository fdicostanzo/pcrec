# Job 121: the question, the expectation and the marks, committed before any cycle is read

**The questions, in cycles** (review r457 F2 and F3, which had instructions only).
- F2: in a list whose words begin with three or four letters, the deep states jump by a table and the start state, where the walk spends its time, keeps loop and `switch`. Is that dearer than unit C's text? The fix (`f2.diff`): no list where a state that the start enters is not itself `spread`.
- F3: `(?m)^[^,]*(8 words)$` and its class: the free run holds the newline, and `$` stands behind the list. Is the list's text dearer than main's there?

**What is timed.** 89 patterns (`job121.py`, ROWS): three sets of words, by the number of first letters, in five forms, and F3's class with the same lists without the `$`. Two words (no list in any arm) are the control.
Texts as job 115: 32,768 a cell, each once a round; `M L E` from the walk, `PM PF` pieces of 31 letters of prose, `T` find-all, `W` 2,600 letters of prose with a word at the end. All with `-e byte`.
Arms, each with its twin: main (786e8782c, the source of c51bc6c0a for these patterns), unit C alone (97c4f6dde), 5f2d750ff, and 5f2d750ff with `f2.diff`. An arm whose text is another arm's gets no program of its own: its numbers are that arm's.
Twelve placements, every placed function three times at each of 0, 16, 32, 48, asked from nm before any cycle and refused otherwise.

**Seen before this was written:** the results of jobs 112 and 115, which have lists of 8, 20 and 72 words with many first letters; the critic's instruction counts. No cycle of a list of 3 to 6 words, and none of F3's class.

**The marks.** A cell is the median over the placements; an arm's value is the mean of its twins. Over a class of cells, text a against text b is `DEARER` if the median difference is over 2 % and over the noise in percent, and over 0.5 cycles and over the noise in cycles; `CHEAPER` the same downwards; else `even`. The noise is the median distance of the twins, the larger of the two arms.

Cells with fewer than 1,024 different texts (every `E`, about half of `PM`) are printed by themselves and decide nothing: the processor learns them.

**F2.** Asked of the cells that the fix moves, 5f2d750ff against the fix, for each number of first letters: all its cells, and its cells by kind of text.

| each number of first letters is | said | means |
|---|---|---|
| dearer somewhere, cheaper nowhere; or even | F2 STANDS | the fix stays |
| cheaper somewhere, dearer nowhere; or even | F2 FALLS | the commit of the fix is dropped |
| even throughout | OPEN | cycles do not decide. My proposal is then to keep the fix: fewer instructions, smaller objects, no relocations (walkmend's R-1: what the evidence does not decide keeps its text). Main rules |
| one number for the fix and another against it, or one of them both dearer and cheaper by kind of text | NARROWER | the limit goes between the two numbers if the numbers differ; if the texts do, main rules with the table by text: the writer does not know the text |

The classes by form, by number of words and against main and unit C are printed and decide nothing. A class in which the text that stays is dearer than main is named in the report, whatever the word.

**F3.** Asked of the cells of the three forms whose free run holds the newline and that end in `$`, with five first letters or more: 5f2d750ff against main, all of them and by kind of text. One `DEARER` is `F3 IS A LOSS`: then the cause is looked for (D233), and a rule proposed, in a lane of its own; nothing in this job decides which rule. Otherwise `F3 IS NONE`.
The owner's accepted loss covers the 8-word lists on long texts (kind `W`) only.

**Expected, so that it can be wrong.** Three first letters: the text of 5f2d750ff is 5 to 15 % dearer than the fix on `T` and `W`, where the walk stands in the start state for most bytes, and within 4 % on the short kinds. Four: the same sign, half the size. So: F2 STANDS. F3: within 5 % of main on the short kinds, for wrong guesses outweigh the one or two instructions a byte; 5 to 15 % dearer on `W` and `T`. So: F3 IS A LOSS, on long texts only.
If three letters come out even, the instruction counts say nothing about time on this machine, and the same doubt then falls on F3's.

**Control.** `job121.py selftest`: made-up cycles on the real population through the same reader; the four words for F2 and the two for F3 each come out where planted.
