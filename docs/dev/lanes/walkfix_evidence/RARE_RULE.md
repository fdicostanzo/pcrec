# Job 122: the question, the marks and the expectation, committed before any cycle is read

**The questions, in cycles** (rulings R-1b, R-4, R-5, R-8 of `../walkfix_rulings.md`).
- R-1a: lists of words in capitals, digits or Cyrillic jump by a table (commit baa52f87d). Without it they keep loops and `switch`, and end as a DFA at 150 to 340 words where main takes 200 to 600. What does a short list pay or gain?
- The start value: from 12 switches on `last` begins as `subject_length + 1` (0c2681341), for gcc's compile time (K294). Does it cost cycles?
- 500 words with any first letter: a DFA by tables here, the VM on main. Which is faster?

**What is timed.** 16 patterns (`job122.py`, ROWS), all `-e byte`: 8 words in capitals, the 8 HTTP methods, 8 numbers, 8 Russian words, 3 words in capitals, each as `^.*(..)`, `(?m)^.*(..)`, `^[^,]*(..)$`; and `^.*(500 words)`.
Arms, each with its twin: main (786e8782c), before the start value (112446e6a), with it and without R-1a (0c2681341), with R-1a (baa52f87d). An arm whose text is another's has that one's numbers.
Texts, 32,768 a cell, each once a round: job 121's (`M L E PM PF`, and `W`, 256 of 2,600 letters), called ORDINARY: prose, and walks by the default rates, where these bytes are rare. And `N` (8 to 60 characters) and `X` (256 of 2,600), called OWN: made of the words' own letters, whole words, cut ones, ones with a wrong letter. Real texts lie between the two.
Twelve placements, every placed function three times at each of 0, 16, 32, 48, asked from nm before any cycle and refused otherwise.

**The marks** are job 121's (`LISTS_RULE.md`): text a against text b over a class of cells is `DEARER` if the median difference is over 2 % and the noise, and over 0.5 cycles and the noise; `CHEAPER` the same downwards; else `even`. Cells with fewer than 1,024 different texts among `M L E PM PF` decide nothing.

**R-1a.** Asked for each set of words twice, over its ORDINARY and over its OWN cells, with R-1a against without. The three capitals are printed and decide nothing (they are the class of F2: three first letters).

| the four sets of 8 words are | said | means |
|---|---|---|
| dearer nowhere | R-1A STANDS | the commit stays |
| dearer somewhere, cheaper nowhere | R-1A FALLS | the commit is dropped; the range comes back by the second way (a second text with tables where the first is over the size limit), which is a piece of work of its own |
| dearer somewhere and cheaper somewhere | OPEN | main rules with the table by set and kind of text; the writer does not know the text. My proposal is then to drop it if the ORDINARY cells are the dearer ones, for the byte rates say that those are the usual texts |

If three capitals are `DEARER` on ordinary text while the eights are not, the commit stays with the condition that the free run has five ways on or is the lead of a letter; main rules on it.

**The start value.** With it against before, without R-1a, over the sets of 8 words: all cells, the short ones, the long ones (`W X`). One `DEARER` is `THE START VALUE COSTS`: then main weighs it against a compile that does not end. Otherwise `THE START VALUE IS FREE`.

**500 words.** The DFA against main's VM, by kind of text: cheaper somewhere and dearer nowhere is `THE DFA`; the other way round `THE VM`, and then the size at which a list should go to the VM is a question for the owner; else `BY TEXT` or `EVEN`.

Against main all classes are printed. A class dearer than main is named in the report, whatever the words.

**Expected, so that it can be wrong.** R-1a: ordinary text 3 to 10 % dearer, for the free run loses its loop and nearly every byte stays; own text 10 to 25 % cheaper, as the lists in small letters. So: OPEN. The start value: free; it is one addition a call. 500 words: the DFA by more than five times on long texts, by less on short ones.

**Control.** `job122.py selftest`: made-up cycles on the real population through the same reader; each word comes out where planted.
