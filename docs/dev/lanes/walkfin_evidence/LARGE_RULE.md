# Job 143: what is read, written and committed before any cycle

**The question.** Lane walkfin writes a walk of more than 48 `switch`es or 256 tests with jumps by tables throughout, for gcc's time (ruling R-1, steps 2 and 3). What does that do to matching? And would it be better with ONE state, the one most jumps lead to (the walk's home), left as a `switch` (of the states whose own text ends in a jump by a table), which gcc takes no longer for?

**What is timed.** 17 patterns (`large.py`, `lists`): 12 to 130 words in capitals, 40 numbers, 488 common words, `^(?:\d{1,N}[;,])*` with N of 60 and 200, lines of up to 400 bytes, 512 states of a and b, a literal of 300 letters, a letter and a digit under utf8, English and Russian words under utf8, and the two patterns of review r458's F1 and F5.
Arms: main (786e8782c) twice, before (626e5ea31), now twice, and now with its home as a `switch` (`large.py home`, by the text). 12 capitals are 61 switches, the smallest list over the number.
Texts, each once a round: of lists, prose with a word in it (P) and without (F), prose of 2,600 letters that ends in a word (W), and text made of the words' own letters, 8 to 60 (N) and 2,600 (X). Of the others, their own text, N and X.
Eight placements, every arm twice at each of the offsets 0, 16, 32 and 48, the cheapest of eight rounds a placement, the median over placements.

**The marks.** One arm against another in a cell (pattern, text) is `DEARER` if it costs more by over 2 %, over half a cycle a call, and over the larger of the two twins' differences; `CHEAPER` the same downwards; else `even`.

| asked | said | means |
|---|---|---|
| the home as a `switch` against tables throughout | `THE HOME AS A SWITCH` if it is cheaper in more than half of the lists' cells and dearer in no cell of any pattern; else `TABLES THROUGHOUT` | the first: a proposal to main for a row of `way_forms[]`; the writer stays as it is until main rules. The second: the question is closed |
| 488 words, F1, F5 (a DFA now, the VM before) on the long texts W, X | `THE DFA` if cheaper in all, `THE VM` if dearer in all, else `BY TEXT` | `THE VM` for 488 words goes to main with the number of cells. F1 is main's engine and stays whatever is said |
| now against main, now against before | every cell that is `DEARER` is named | for main's list of losses (D233). The numbers 48 and 256 rest on gcc's time and do not move by this job |

**Expected, so that it can be wrong.** Against before, lists in capitals cost 0 to 10 % more on prose, for the loop over the free run is kept and only the jump behind it is another; on their own text they gain 5 to 15 %. Against main they gain on prose. The home as a `switch` is even: one jump of many. `\d{1,N}` is even within 5 %. The DFA of 488 words beats the VM by more than five times on long texts.

**Control.** `large.py selftest`: made-up cycles on the real list of cells through the same reader; each word comes out where planted.
