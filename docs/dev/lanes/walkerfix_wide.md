# A state of many ways: what other forms would give (study, nothing built)

Review r453 F1 (c), second half. The states of `^.*(?:w1|..|wN)` and its like have 15 to 50 ways each. Today each way is a `case` of a `switch`, counted as code;
main's address tables were data. Tried in scratch, as rows of `way_forms[]` in the one writer: `walkerfix_evidence/wide_trial.py` writes the trial, `wide.py` measures it.
Instructions here; cycles are in the last section, which has the final recommendation. All arms gave today's answers on the texts below and on 300 short ones from every start of a find-all.

**The forms.** *table*: a static table of label addresses by class, `goto *to[class]` (main's form). *number*: a static table of state numbers by class, and one `switch (next)` for the whole walk.
*hub*: a state writes only the ways in which it differs from the first wide state, then `goto` that state's own `switch`. Each is taken from 5 ways on, where no way writes.

`^.*(?:N words)`, default limits; the other two forms of the family are alike (`wide.txt`):

| | most N on the DFA | gcc -O2, s, at N = 20 / 40 / 80 / 160 | C at 80, B | code / object at 80, B | instructions on 2,600 bytes, no match / prose, at 8 | at 80 |
|---|---|---|---|---|---|---|
| main | 1,080 | 0.11 / 0.20 / 0.37 / 0.93 | 132,204 | 15,568 / 61,872 | 23,526 / 23,534 | 26,106 / 26,115 |
| unit C, with the row `way` | 361 | 0.23 / 0.85 / 2.00 / 7.20 | 143,980 | 58,112 / 58,336 | 29,704 / 28,171 | 31,909 / 30,503 |
| table | 1,917 | 0.10 / 0.17 / 0.27 / 0.73 | 91,689 | 13,728 / 60,224 | 27,505 / 26,146 | 25,509 / 25,947 |
| number | 1,944 | 0.10 / 0.19 / 0.34 / 0.67 | 85,768 | 31,120 / 31,344 | 30,509 / 28,992 | 34,509 / 32,888 |
| hub | 738 | 0.12 / 0.28 / 0.62 / 2.00 | 65,014 | 23,280 / 23,504 | 30,720 / 29,089 | 38,309 / 34,058 |

gcc's seconds are the lower of two runs on a shared box. More hubs (4, 16) gain 2 to 10 % range and no instruction. Hub and table together: 1,252.

**On the other patterns with a wide state** (`ins.py`; 29 walkers of the corpus and tests/mixed, against unit C; fewer / equal / more instructions, and the worst):
table 16 / 0 / 13, 1.36x; table from 9 ways 9 / 13 / 7, 1.36x; table from 17 ways 0 / 25 / 4, 1.36x; number 5 / 1 / 23, 1.22x; hub 4 / 19 / 6, 1.21x.
The losers of the table are states where most bytes go ONE way, such as `.*&~.*healthcheck.*` and `^\p{L}+`: gcc tests that way first in a `switch`, and a table cannot. So the number of ways is the wrong measure by itself.

**Row P2, a function gcc will not copy.** gcc 15 refuses to copy a function that keeps a label's address in a static table, also as a difference of two labels, and refuses to inline
any computed `goto`, also through a table on the stack (three forms tried with `always_inline`). So *table* brings `not-copyable` back for the artifacts that take it: a fact the writer reports, a layout row that reads it, and no `--part-layout` for them.
*Number* and *hub* have no address and copy like any other text.

**Other target languages (D254).** *Table* exists only where labels are values. *Number* is a byte table and a `switch`: any language has both. *Hub* is "go on in that state without taking the byte", which a loop over a state variable can say too.
**Lines of the writer** (trial): table 8, number 7 and 8 for the shared `switch` and a local in the customer, hub about 45 with the choice of the hub.

**Recommendation before the timing (overturned below): `number`, asked by the machine and not by the state alone, after one timing.** It gives back the range (1.8 times main's) and gcc's time (main's or less), halves the object, needs no row P2 and no label address, and is the smallest to carry to another language.
Its price is known only in instructions, 8 % more than unit C at 80 words and 26 to 32 % more than main, and one shared jump may cost more in cycles than they say: wrong guesses are what a walk over words pays for. *Table* is the faster one in instructions (main's level at 80 words); take it instead only
if the timing puts *number* more than 10 % behind it. *Hub* alone does not give the range back.
The row should be asked only where the text would otherwise be large (the summed `case` labels of the machine), since small machines lose by it and need neither range nor gcc time. That number is not studied here.

## Timed (R-13, 2027-01-01, 03:59 to 04:12, box quiet, one core of a 7700X)

Rule: `walkerfix_evidence/WIDE_RULE.md`, committed (8f015d6f1) before any cycle. Program `wide_time.py`; all cells `wide_cycles_gcc.txt`, `wide_cycles_clang.txt`. 20 placements. main is d1e7c3b83.
gcc -O2, cycles; *noise* is the larger distance of the two twins (main twice, unit C twice).

| | 64 different pieces of prose, cycles a byte: main | unit C | table | number | noise | short texts of about 31 bytes, cycles a call: main | unit C | table | number | noise |
|---|---|---|---|---|---|---|---|---|---|---|
| `^.*(..)`, 8 words | 13.2 | 14.4 | 14.2 | 15.6 | 0.1 | 364 | 313 | 297 | 324 | 1 |
| 20 | 17.1 | 15.2 | 15.2 | 16.9 | 0.04 | 400 | 316 | 306 | 330 | 2 |
| 80 | 16.3 | 19.3 | 18.9 | 21.5 | 0.6 | 501 | 465 | 432 | 487 | 21 |
| `\G.*?(..)`, 20 | 14.9 | 15.1 | 14.8 | 16.9 | 0.1 | 397 | 332 | 302 | 349 | 5 |
| 80 | 16.1 | 19.0 | 19.0 | 20.9 | 0.7 | 545 | 508 | 468 | 541 | 12 |
| `^[a-z]*(..)$`, 8 | 17.2 | 18.9 | 19.4 | 19.2 | 0.3 | 380 | 313 | 316 | 315 | 5 |
| 20 | 17.9 | 20.8 | 20.3 | 22.5 | 0.2 | 353 | 340 | 323 | 340 | 7 |
| 80 | 19.6 | 22.6 | 23.4 | 26.8 | 0.6 | 437 | 459 | 442 | 498 | 6 |

- **Unit C against main on the lists:** faster on short texts (median 0.85 of main's cycles; 7 cells better, 1 worse of 10). On different prose 10 % dearer in the median: 6 of 10 cells worse, by 1.2 to 3.1 cycles a byte; the 80-word lists lose 15 to 19 %. One text called again and again is mostly faster (11,400 to 15,900 cycles against 19,400 to 44,800 on the repeated prose, 1,373 against 3,456 where the match comes early): the processor learns it, and learns main's text less well.
- **The choice by the rule: `table`.** number / table is 1.125 on all long texts and 1.111 on the different prose, over the limit of 1.10, but near it; clang 1.118 and 1.146.
- **`table` buys no speed on the lists:** 0.994 of unit C on long texts, 0.95 on short ones. What it gives is range and gcc's time.
- **It needs a condition beside the number of ways.** Against unit C, where most bytes go one way: `^\p{L}+` 1.01 to 2.01 cycles a byte; `.*&~.*healthcheck.*` 1.6 to 2.2 and, in prose, 2.2 to 2.8; main is at 2.0 and 4.5 / 3.9. `number` loses less there and more on `(?:retry|timeout)` (1.8 to 2.6).
- *clang* (decides nothing): unit C 1.04 of main on the different prose and 0.78 on short texts; table 1.01 and 1.03 of unit C.
- *Noise:* the caseless list is not in the table: its twins differ by 4,930 cycles on the different prose and 20,330 on one repeated text, so its long cells say nothing.

**Final recommendation.** For speed, leave unit C as it is: no form tried beats it on the lists by more than the noise on long texts. If the owner wants the range and gcc's time back, build `table` as a row of `way_forms[]`, with row P2 for the artifacts that take it,
asked only where the machine's `case` labels are many AND no single way of the state takes most bytes. The second half is not measured: both conditions need their number from a census before a build. `number` stays the form for a language without label addresses, at about 11 % more cycles.
