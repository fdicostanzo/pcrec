# The rule of the one timing of a state of many ways (R-13), committed before any cycle is read

**Arms.** main (d1e7c3b83, abi 123), main again, unit C with the row `way`, unit C again, `table` and `number` (`wide_trial.py`, from 5 ways on). Every arm gives main's answer on every text.
**Patterns.** F1's three forms at 8, 20, 80 words and one caseless at 20: the *lists*. And four *losers*: for `table` `.*&.*ERROR.*&~.*healthcheck.*` and `^\p{L}+`, for `number` `.*&.*ERROR.*&~.*(?:retry|timeout).*` and `^.{2,4}$` (utf8).
**Texts.** `W1` one made-up word again and again; `W2` one piece of prose of 2,600 bytes, called again and again; `W3` 64 different pieces of prose, one call each in turn; `S` 1,024 different short texts from the
pattern's own machine. `W3` is not in the ruling: a processor learns one repeated text by heart, and one shared jump is the form that would hide behind that. Losers have no `W2`.
**A cell** is a pattern and a text: cycles a call, the median over 20 placements in memory of the lowest of 30 rounds of 400 microseconds, arms in turn, one core, gcc -O2.
**Noise** of a cell: the larger of |main again - main| and |unit C again - unit C|.

1. *A loss against main:* more than 2 % of main's cycles, more than 3 times the noise and more than 1 cycle. A gain is the same the other way.
2. *The choice* is asked of the lists' long texts: `number`, unless it is more than 10 % behind `table`. The figure is the median of number / table over the cells. Asked of `W1 W2 W3` together and of `W3` alone; if the two disagree, `W3` decides.
3. *The losers* have no say in the choice. Where a form loses there against unit C (2 %, 3 times the noise, 1 cycle), the row needs a condition beside the number of ways.
4. If number and table are both worse than unit C on the median of the long texts, neither is recommended for speed, and only range and gcc's time speak for them.
5. clang, if there is time, is reported and decides nothing. A run that the limit cuts short counts with the placements it has, if they are 10 or more.
