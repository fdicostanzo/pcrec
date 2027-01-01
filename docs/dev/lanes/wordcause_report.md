# wordcause: why unit C is slower than main on word lists in varied prose

Brief: `wordcause_brief.md`. Unit C is 24dba90f4, main its base c51bc6c0a. gcc -O2, one core of a 7700X, box shared by day (load 5), nothing built under `src/`.
Program `wordcause_evidence/wc.py` edits the emitted C; `pmu.c` counts; `PREDICTIONS.md` was committed before the cycles of each round. Every variant gave main's answer on every text it was timed on, from the first three starts.

## Summary

**The cause is found: two differences, which add up. Undoing both brings unit C to main's level.**

1. **The skipping loop makes one guess into two.** In the state where no word has begun, unit C passes the bytes that stay in `while (at < end && set[..]) at++` and then jumps on the class. The processor must guess where the stretch ends, and then which letter ended it. Main's one jump a byte guesses both at once.
   At 80 words: 0.60 wrong guesses a byte against 0.50, and 0.18 of them are at the loop, not at the jump.
2. **gcc's `switch` knows its jump later than main's address table.** Between the byte's class and the jump stand a subtraction, a zero extension, a sign-extending 4-byte load and an addition; main has one 8-byte load. Each wrong guess is paid from the moment the jump is known.

**Worse than thought: short texts lose too.** The short texts unit C "wins" are 1,024 texts called again and again, which the processor learns by heart. On 21,000 different pieces of 31 bytes (P31) unit C loses on all ten lists, 13 to 31 %.

**The gain at 20 words was main's bad luck, not unit C's merit.** Main's same text takes 15.0 cycles in some placements in memory and 17.5 in others; on P31, where main's twins agree, unit C loses 13 % at 20 words as well.

## What differs

| `^.*(..)` | main | unit C | table (the earlier trial) |
|---|---|---|---|
| state where no word has begun | one jump a byte | loop, end test, jump | loop, end test, jump |
| the jump | 8-byte address table | 4-byte distances, subtraction, range test | 8-byte address table |
| taken jumps a byte, 8 / 80 words | 1.00 / 1.00 | 1.91 / 1.84 | 1.21 at 8 |
| instructions in the walk, 8 / 80 words | 444 / 2,869 | 597 / 8,280 | 426 / 2,514 |
| landing pads (`mov; jmp` on a way), 80 words | none | 2,203 | none |

Equal in both: the accept record, the end test of every other state, the state numbers. `table` undoes only cause 2, so it could not bring all of it back.

## One change at a time

Cycles a byte; noise is the distance of the twins. W3: 64 pieces of 2,600 bytes.

| W3, `^.*(..)` | 8 words | 20 | 80 | `^[a-z]*(..)$` 80 |
|---|---|---|---|---|
| main | 13.7 | 15.8 to 16.3 | 16.5 | 20.4 |
| main, loop added | 13.6 | 14.2 | **19.1** | **23.1** |
| unit C | 14.5 | 15.6 | 20.7 | 24.9 |
| unit C, no loop | 14.6 | 16.0 | 20.1 | 23.4 |
| unit C, tables | 14.0 | 14.9 | 19.0 | 23.3 |
| unit C, tables, no loop | 14.8 | 14.8 | **16.9** | **20.8** |
| the same, jump known 3 cycles later | 15.7 | 16.4 | 19.0 | 22.9 |
| the same, table of 4-byte distances | 16.2 | 17.3 | 19.1 | 22.0 |
| noise | 0.1 | 0.5 | 0.3 | 0.1 |

(Rows 1 to 6 round 1, rows 7 and 8 round 3, whose own main and unit C are within 0.3 of these, 0.4 at 20 words.)

**Ruled out, by number:**
- *Landing pads* (my second guess): 2,065 of them put into the table text cost 0.3 cycles at 80 words; taking 1,770 out of unit C gains nothing.
- *The range test:* a `switch` with every class a case is as dear as before (20.1 against 20.0). gcc keeps the compare but not the subtraction, so the subtraction alone is not it either.
- *The loop's shape:* with its test at the bottom, 20.9 against 20.7.
- *The address in a register* instead of a jump through memory: 17.2 against 16.9 (one list of ten, `^[a-z]*(..)$` 20, is 2 dearer; not explained).

**One more thing, in the variant and not in unit C:** without the loop, gcc makes the entry's jump and the first state's jump one, at the price of a `jmp` more for each byte that stays (1.69 taken jumps a byte against 1.00). Entering by an address, as main does, avoids it; plain C does it (`goto *(at == end ? &&done : &&s0);`).

## The cause

With both undone and the entry by an address, on short prose that comes once (P31, cycles a byte, 8 placements; twins within 0.6):

| | 8 words | 20 | 80 | `\G.*?` 8 / 20 / 80 | `^[a-z]*(..)$` 8 / 20 / 80 | caseless 20 | `A&~B` | `A&B` |
|---|---|---|---|---|---|---|---|---|
| main | 14.3 | 15.4 | 17.9 | 14.1 / 15.2 / 18.0 | 17.9 / 18.9 / 22.1 | 15.3 | 14.8 | 13.7 |
| unit C | 16.7 | 17.5 | 22.9 | 16.3 / 17.4 / 22.9 | 20.7 / 22.7 / 26.3 | 17.3 | 18.7 | 12.8 |
| unit C, tables | 15.9 | 16.6 | 21.0 | 15.6 / 17.0 / 21.3 | 20.8 / 21.9 / 25.2 | 16.6 | 18.8 | 12.4 |
| both undone | 14.8 | 15.3 | 18.2 | 13.9 / 15.3 / 18.2 | 18.2 / 18.8 / 22.3 | 15.2 | 15.2 | 12.0 |

`A&~B`: `^(?:.*(?:20 words).*&~.*(?:9 words).*)$`; `A&B`: `^(?:.*(?:20 words)&.*[aeiou]{2}.*)`.

**Against the brief's rule.** The loop passes at 80 words: added to main +2.7, taken from unit C -0.6, noise 0.3. The late jump: taken from unit C -1.7; I added it to the variant that equals main (+2.0), not to main's own text.

**Not explained: 8 words on long texts.** There the variant with both undone takes 15.5 to 16.2 cycles against unit C's 15.1 to 15.6 and main's 13.4 to 13.6. It has main's jumps, but 0.52 wrong guesses a byte where main has 0.40. Small machines on long texts swing like that between texts that differ only in registers; I did not find what decides it. P31 does not swing.

## What would mend it

Two rows that go together, asked of a state whose ways are 5 or more **and where no single way, the staying bytes included, takes most of the bytes**:

- `way_forms[]`, a row `table` before `switch`: a static table of label addresses by class.
- `stay_forms[]`, row `way`: its condition becomes this one in place of "at most 2 bytes stay".
- Beside them, the entry by an address where the first state is such a state.

**The number.** p = what the staying bytes weigh among those that do not end the walk, by pcrec's own default byte rates (`src/findings/default.rxt`). Eleven lists that differ only in how often a word begins (`round6_sweep.txt`), main with the loop less main without, P31: +1.6 at p = 0.57, +1.4 at 0.70 and 0.76, +1.2 at 0.83, +0.8 at 0.88, +0.6 at 0.89, +0.4 at 0.92, +0.2 at 0.93, 0 at 0.95, -0.9 or more from 0.98; twins within 0.4.
A limit near 0.9 follows. The word lists are at 0.50 to 0.74.

| who | p, ways | effect, against unit C |
|---|---|---|
| word lists, `A&~B`, different short texts | 0.50 to 0.74, 7 to 13 | 11 to 20 % faster, main's level (`A&B`: 7 %, better than main) |
| 80 words, long texts | 0.50 to 0.67, 13 | 16 to 21 % faster |
| 8 words, long texts | 0.62 to 0.74, 7 | from 11 % faster to 6 % slower, see above |
| short texts learnt by heart | | 8 words up to 36 % slower (309 to 416 cycles a call), 20 words 4 to 20 % slower, 80 words within 7 % either way; that is main's level |
| `^\p{L}+` | 1.00, 29 | keeps today's text. `-e utf8` has no byte rates, so the answer there must be "today's" |
| `.*&~.*healthcheck.*`, `.*&~.*(?:retry..).*` | 0.95, 2; 0.89, 3 | keep today's text: too few ways. Tables would cost the first 27 % |

Cost, at 80 words: gcc 0.24 s (unit C 1.15, main 0.24), C 102 kB (154, 142), object 62 kB (58, 62). The range was not measured here; `walkerfix_wide.md` has 1,917 words for its table against 361.
Writer: about 8 lines for the table (walkerfix's trial) and, my estimate, 20 more for the condition, which makes `state_code.c` read byte rates for the first time, and the entry. gcc will not copy a function with a label table, so `not-copyable` and its layout row come back (walkerfix's row P2).

**The smaller half, if the learnt short texts matter more:** the row `table` alone, the loop kept. On P31 it wins back about a third of the loss at the median (nothing on `^[a-z]*(..)$` 8 and `A&~B`), and it is faster than unit C on the learnt short texts too (289 against 307 to 312 at 8 words, 435 against 480 at 80).

My leaning: both rows. Text that comes once is the usual case for a matcher, and it is where unit C loses on every list.

## STATE AT HANDOFF

STATE: done. Questions 1 to 3 answered; nothing built, nothing under `src/`, `tests/` or `docs/spec/` changed; `lane/walkerc` not touched. No wrong answer seen.
OWED: none.
Not done: clang (not run). Not measured: the range with these rows, and the same limit on real lists with p between 0.75 and 0.95.
For after 01:30, one job, only if the owner wants the figures from a quiet box: `wc.py build` with arms `t,u,m,c,d,l,e,h`, then `wc.py pmu OUT CORE 20` (about 5 minutes).
Patterns for the suite: none was wrong or questionable.
Evidence: `wordcause_evidence/` (`round1.txt` to `round6.txt` cells, `*_counters.txt` and `*_sweep.txt` the processor's counts, `round7_entry.txt` the entry in plain C, `raw*.tsv.gz`).
