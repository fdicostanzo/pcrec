# A state of many ways: what other forms would give (study, nothing built)

Review r453 F1 (c), second half. The states of `^.*(?:w1|..|wN)` and its like have 15 to 50 ways each. Today each way is a `case` of a `switch`, counted as code;
main's address tables were data. Tried in scratch, as rows of `way_forms[]` in the one writer: `walkerfix_evidence/wide_trial.py` writes the trial, `wide.py` measures it.
Instructions, not cycles. All arms gave today's answers on the texts below and on 300 short ones from every start of a find-all.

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

**Recommendation: `number`, asked by the machine and not by the state alone, after one timing.** It gives back the range (1.8 times main's) and gcc's time (main's or less), halves the object, needs no row P2 and no label address, and is the smallest to carry to another language.
Its price is known only in instructions, 8 % more than unit C at 80 words and 26 to 32 % more than main, and one shared jump may cost more in cycles than they say: wrong guesses are what a walk over words pays for. *Table* is the faster one in instructions (main's level at 80 words); take it instead only
if the timing puts *number* more than 10 % behind it. *Hub* alone does not give the range back.
The row should be asked only where the text would otherwise be large (the summed `case` labels of the machine), since small machines lose by it and need neither range nor gcc time. That number is not studied here.
