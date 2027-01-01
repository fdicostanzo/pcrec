# Lane walkmend: two mends of the DFA writer, unit C ready to land

Charter: `walkmend_rulings.md` (R-0, the owner's "agree and I accept losses 3&4"), losscause_report.md "What a mend could be" B and D, freshtext_report.md "The trial arm". Evidence: `walkmend_evidence/`. Arms everywhere: main 786e8782c (abi 124), unit C alone 97c4f6dde (that main merged into it), the final text.

## Summary

- Both mends are built, as one row each of the writer's tables (`src/gen/state_code.c`). No answer differs from main or from libpcre2.
- **Lists of words** jump by a table of label addresses. All ten lists of the population have it; the two line filters that the trial also took (`..&~.*healthcheck.*`, `..&~.*(?:retry|timeout).*`) do not.
- **The newline** that comes back to its state stays in the loop, up to the last byte but one. The share the trial guessed (0.05 to 0.07) decides nothing; what decides is how often the newline comes back before the walk goes on to another state.
- Of the 703 timed patterns 15 move: the ten lists with `(?m)` and `(?i)` beside them, and `(?s)^x(?:(.))*$`, `^(\s+)*$`, `^[^,]*$` with their like.
- A table of addresses cannot be copied by gcc, so the part layout's row P2 (`not-copyable`), which unit C had removed, is back, for lists of words alone.
- The timing job 120 is queued and not read.

## The two rows as built

**`table`, in `way_forms[]` before `switch`.** A walk is a list of words when, in more than half of its states, the next byte is hard to guess: five ways on or more, none of them writing, and none of them, nor the bytes that stay, over 0.9 of the expected bytes. Such a state then has no loop (row `way` of `stay_forms[]` takes whatever stays as one more way) and jumps by the table.

| constant | rests on |
|---|---|
| 5 ways | wordcause_report.md: patterns of two and three ways lose by the table; lists have seven and more. Nothing was measured between, so 5 is a place in a gap |
| 0.9 | the same report: a loop in front costs 0.4 cycles a byte where the likeliest way takes 0.92, nothing at 0.95, and gains from 0.98 on |
| half of the states | a place in a gap: over the 18,827 patterns (`states.txt`) lists have 0.97 to 1.0 such states, every other pattern 0.28 or less. One state alone does not tell: the two filters have 2 of 29 and 9 of 32 |
| byte rates needed | nothing was measured without them; `-e utf8` has none by default, and there every pattern keeps unit C's text |

**`loop-back`, in `stay_forms[]` before `loop`.** A newline has a way back to its own state where the text's last newline has a step of its own. The loop now holds it, up to the last byte but one, and one more test takes the last byte. The row fires where the way back writes nothing and the walk has no way on, or has one and the newline is at least a fifth as frequent as that way's bytes. The tests behind the loop still have the way back, since a range may end before the text does.

| constant | rests on |
|---|---|
| a fifth | this lane's timing, next but one section |
| at most one way on | nothing was measured with two and more, so they keep the loop (R-1) |
| byte rates, where there is a way on | as above: not measured without |

**One more line.** gcc takes a jump by a table for one that may go to every label, and warns that a register of the group step may be read unwritten. Where there is a table the registers are declared `= 0` (`emit_finish.c`). The trial text had that warning too; nobody had compiled a group step of it with `-Wall`.

Every artifact is one text for every compiler; no compiler is in a decision. The table is the GNU form main's walker used.

## What moved

@MOVED@

## The newline share

Job 115's method on one core: fresh texts, every arm equally often at 0, 16, 32, 48, twins; the expectation was committed before each round (`NEWLINE_EXPECTED.md`). Three rounds: 56 walks, 28, and the 5 walkers among the moved patterns (six of the 28 have two ways on or more; the row was not written there, so they say nothing of it). Arms: main, unit C twice, the row written everywhere in two spellings.

**Where the walk cannot go on, the row pays at every share tried, 0.010 to 0.37.** `[^,]*` (0.010): 17 to 21 cycles less of about 90. `^[ \n]*$`: 67 to 128 less. On texts where no newline comes back it costs up to 4 cycles (`^[a-z\n]*$`, 41.1 to 45.2; main 55.4).

**With one way on, the newline's weight against that way's decides:**

| newline / way on | M and L, final text less unit C |
|---|---|
| 0.08 and less | dearer, up to 44 cycles, 20 % |
| 0.105 to 0.172 | by class: `[ \n]` and `e` gain 9 to 18 %, `A-J` loses 12 to 17 %, `0-9` between -1 and +11 % |
| 0.223 | no class loses: `A-J` -1.7 and +0.9 %, the others 17 to 24 % better |
| 0.247 and more | all gain, 27 to 58 % |

So the limit is a fifth: above every loss seen, below the first value without one. My expectation was half right. Right: the share does not matter, the returns a visit do. Wrong: I expected the turn at a weight of one, then at 0.10 to 0.13.

Of the two spellings the single test behind the loop was taken. A second loop is up to 20 cycles better on some matching texts of `..$\n` and worse where no newline comes back.

**Round 3, the moved patterns of the corpus** (cycles a call, main / unit C / final):

| pattern | M | L | fails at once (E) | prose, no match |
|---|---|---|---|---|
| `^\s*$\n` | 135 / 273 / 96 | 123 / 156 / 89 | 40 / 39 / 35 | 26 / 20 / 21 |
| `^(\s+)*$` (VM) | 306 / 411 / 247 | 138 / 155 / 76 | 55 / 46 / 44 | 38 / 27 / 29 |
| `^[^,]*$\n` | 104 / 146 / 69 | 102 / 89 / 61 | 35 / 30 / 24 | 108 / 82 / 60 |
| `^[^,]*$` | 111 / 88 / 71 | 134 / 87 / 66 | 32 / 26 / 23 | 119 / 65 / 55 |
| `(?s)^x(?:(.))*$` (VM) | 131 / 87 / 68 | | 23 / 12 / 16 | 23 / 12 / 16 |

losscause's own trial edit had made the last one 15 to 45 % dearer; this text does not. It does cost it 4.5 cycles against unit C on a text that fails on its first byte, where the loop is never reached; I did not look for the cause. It stays under main.

## Checks and planted bugs

@CHECKS@

## The timing job

@JOB@

## STATE AT HANDOFF

@STATE@
