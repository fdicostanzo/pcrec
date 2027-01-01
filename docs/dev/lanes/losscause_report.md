# losscause: the exact causes of what unit C and its word-list mend still lose

Arms: main c51bc6c0a, unit C b7e608c35, the mend of `freshtext_evidence/mend.diff`, all as job 115 timed them. Evidence: `losscause_evidence/`.
Nothing under `src/`, `tests/` or `docs/spec/` changed.
Timed 2027-01-01, 15:45 to 16:08, on core 4 of the 7700X with job 115's texts and driver, load about 1. Each figure is the median of 8 placements, every arm at offsets 0, 16, 32 and 48 twice, with a twin beside it.
The predictions were committed before the first cycle (4d85dd4b0). Every changed text gave main's answer on every text timed, from start 0.

## Summary

| loss | cause | shown? |
|---|---|---|
| 1. the mend on word lists | gcc aligns every state to 16 bytes, and this processor then cannot tell the states' jumps apart in its history | **yes**, both ways |
| 2. short runs | `'\n'` leaves the skip loop only to come back: one wrong guess each time | **yes** for four of five patterns, both ways on two |
| 2. `^(?:\w+ )+$` | the loop's end, then which byte ended it: two guesses | the guesses yes; 20 of the 30 cycles on L **not explained** |
| 3. `(?m)^.*(8 words)`, `(?i)^.*(8 words)` | cause 1; with `(?m)` also a shared jump, which makes the loss at 32 | **yes** |
| 4. `(?i:\G)*` | a conditional move on the value that the next call starts from | **yes**, both ways |
| 5. short failing calls | the refusal jumps to a shared `ret` where main's falls into its own | **yes** on one pattern, both ways; 16 of 16 others looked at have the same instructions |

**The most useful result is the first: it is not a loss of the mend but luck of main's.** Without the alignment, the mend equals main on the lists where main was lucky. It beats main where main was not: 20 words, long texts, 43,006 to 36,301 cycles; short prose with a match, 371 to 199.

## Causes, one by one

**1. The mend on word lists.** Main and the mend have the same states, jumps and work in each state. What differs is the low four bits of the address of each state's own jump.
- gcc puts `.p2align 4,,10` and `.p2align 3` before every state, and the states' code is nearly the same. So most jumps stand at the same address modulo 16.
- In main's text for the 8 words the first state's jump stands at 2, and none of the 37 others does (30 are at 14). In the mend's it stands at 6 with 32 of the 38 others. For `^[a-z]*(8 words)$` it is 13 with 5 of 34 in main, 5 with 29 of 34 in the mend (`jumps.txt`, all lists).
- The guess for a jump uses the jumps before it, and of their own addresses bits 2 and 3 count, bits 4 and 5 do not: moving the first state by 4, 8, 12, 24 or 40 bytes helps, by 16, 32 or 48 it does not.
- It is the jump's address and not the label's: with all states on 64, a nop that moves only the first state's jump by 8 mends it, and a label moved by 8 with the jump left alike does not (`which191.txt`).
- If all jumps look alike, the processor does not see whether the walk has just been in the first state, that is, whether a word has begun.
- All four offsets of job 115 are multiples of 16, so the loss was there at each of them.

**2. Short runs.** In `^\s*$\n`, `(*UCP)^\s+$`, `^(\s+)*$` and `^[^,]*$\n` the byte `'\n'` stays in the state, but before the last byte of the text it has a meaning of its own.
Unit C therefore takes it out of the loop's set, tests for it behind the loop, and goes back. Main's jump goes to the same place for every byte that stays, so there is nothing to guess.
The count fits: such bytes a call, and job 115's extra wrong guesses:

| | `^\s*$\n` M, L | `^[^,]*$\n` M, L | `(*UCP)^\s+$` M, L | `^(\s+)*$` M, L, PM |
|---|---|---|---|---|
| bytes that leave and come back | 5.08, 1.86 | 0.91, 0.29 | 2.99, 1.40 | 3.80, 1.53, 0 |
| more wrong guesses | 4.85, 2.44 | 1.47, 0.28 | 3.87, 2.36 | 4.43, 2.23, 0.09 |

`^(?:\w+ )+$` has no such byte. It is wordcause's first cause: the loop ends, and then the walk asks which byte ended it.

**3. `(?m)` and `(?i)`.** Unit C's loss is wordcause's two causes (not tested again here); the mend removes most of it on L and PF. What the mend then loses on M and PM is cause 1.
With `(?m)` there is one more. The search can start at many places, so the mend has no entry by address, and gcc makes the entry's jump and the first state's into one, in the function's head.
Each byte that stays there costs three instructions and one jump more. gcc puts the other states on 64 but not the head, so the shared jump moves against them with the offset. That is the loss at 32.

**4. `(?i:\G)*` on T.** Each call starts where the last one ended. Main guesses past the test `start == -1` with a branch; unit C's text has a `cmove`, so the next call waits for it, 4,453 times a text.

**5. Short failing calls on VM artifacts.** They fail on their length alone. Main's refusal falls through to `ret`; in unit C gcc made the length test and the end test of the first state into one, `ja` to a shared `ret`: one taken jump more, one cycle.
At offset 48 unit C's head, with two moves before the test, runs over the line: the second cycle.

## The one-change checks

Cycles a call, wrong guesses in brackets.

**1** (`r191.txt`, `b191bits.txt`, `l197.txt`, `p2_*.txt`)

| | `^.*(8 words)` W | M | `^[a-z]*(8 words)$` W | PM |
|---|---|---|---|---|
| main | 34,810 (1,066) | 449 (12.1) | 44,746 (1,419) | 221 (3.2) |
| the mend | 40,333 (1,318) | 503 (14.9) | 48,611 (1,605) | 414 (11.5) |
| main, the mend's places | 40,314 (1,316) | 507 (14.8) | | |
| the mend, main's places | 34,987 (1,067) | 450 (12.0) | | |
| the mend, only the first state 8 bytes on | 34,555 (1,052) | 450 (12.1) | 44,020 (1,435) | 223 (3.2) |
| main, its first state's jump brought to the others' | 42,122 (1,327) | 515 (14.5) | 48,534 (1,601) | 409 (11.1) |
| the mend, no alignment between states | 35,013 (1,057) | 448 (11.7) | 42,625 (1,334) | 222 (2.8) |

- Six drawn orders of the states, all on multiples of 16: 40,365 to 40,864 in main's text and 40,406 to 40,681 in the mend's. So main's own places are the exception.
- Two of my ideas were wrong. The order of the states: main's order on multiples of 48 takes 40,523. And the label's address: see above.

**2** (`e*.txt`; the change is one line, the same loop with `'\n'` in its set, up to the last byte)

| | main | unit C | changed | same line, old set | main with unit C's loop |
|---|---|---|---|---|---|
| `^\s*$\n` M | 136 (1.0) | 273 (5.9) | **109 (1.0)** | 243 (5.7) | 226 (6.1) |
| L | 123 (1.4) | 156 (3.8) | **78 (1.2)** | 151 (4.0) | 153 (4.3) |
| `(*UCP)^\s+$` M | 199 (2.0) | 261 (5.9) | **144 (2.0)** | 261 (5.9) | |
| `^(\s+)*$` M | 290 (1.8) | 395 (6.3) | **235 (1.9)** | 358 (6.2) | |
| `^[^,]*$\n` M | 107 (1.0) | 148 (2.5) | **88 (1.0)** | 114 (1.9) | 103 (2.1) |
| `^(?:\w+ )+$` L, one jump a byte | 218 (6.0) | 246 (8.5) | 237 (5.9) | | |
| M | 350 (10.1) | 329 (11.3) | 373 (9.3) | | |
| PM | 192 (5.3) | 146 (3.7) | 194 (4.6) | | |

The control line alone gives cycles too, up to 34 on M of `^[^,]*$\n`; only the new set removes all the extra guesses.

**3** (`p943.txt`, `p945.txt`)

| | M | L | PF | PM | T |
|---|---|---|---|---|---|
| `(?m)`: main | 447 | 322 | 372 | 434 | 76,831 |
| unit C | 523 | 403 | 461 | 403 | 91,463 |
| the mend | 549 | 358 | 416 | 482 | 85,162 |
| the mend, own jump | 558 | 338 | 404 | 513 | 85,238 |
| the mend, no alignment | 584 | 359 | 411 | 467 | 86,171 |
| **both** | **448** | **324** | **373** | **423** | **76,916** |
| `(?i)`: main | 563 | 315 | 366 | 427 | |
| the mend | 708 | 328 | 383 | 492 | |
| the mend, no alignment | 573 | 321 | 372 | 428 | |

With its own jump the mend's extra loss at 32 is gone: L by offset 347, 332, 386, 336 before and 333, 332, 329, 332 after (`e943.txt`).

**4** (`e664.txt`): unit C 49,198, with a branch for the move 43,291; main 44,573, with the move for its branch 51,128. I had predicted 4,450 each way; it is 5,900 and 6,550, so somewhat more than one cycle a call.

**5** (`e6172.txt`, `^(a)(b)(?-1)$`, L): main 10.1, unit C 11.1, the refusal falling through **10.0**, main with a jump 11.1. At 48: unit C 12.0, falling through 11.0, with the two moves behind the test as well **10.05**.

## What a mend could be

Proposals, none built. Counts are of the 703 patterns.

**A. States reached through a table of addresses: no alignment between them, and the first state's jump its own.** This belongs to the row `table`, in any walk that uses it.
- In C, `__attribute__((optimize("align-labels=1", "align-jumps=1", "align-loops=1")))` on the walk's function does it for the nine lists tried that do not begin with `(?m)` (`p2_*.txt`, "packed by gcc"), at the cycles of the edited assembly or a little better.
  The spellings `no-align-..` do nothing. It asks for a GNU attribute, so it has to stand behind `__has_attribute`.
- **It does not work where the search starts at many places** (`(?m)`): 37 of 38 states stay on 64, and the walk gets dearer still (M 554 to 665). There I have no C spelling, neither for the alignment nor for the state's own jump.
- Moves: the 16 patterns that the mend moves. Gain over the mend: nothing at 80 words, where gcc does not align; 11 to 18 % at 8 and 20 words on W; up to 47 % on PM.
- Cost: none seen on the three other patterns of the 16 that I timed, except `^(?:[x\n]|aa|..)*$`, 3 to 5 % dearer with the attribute.
- Shown on one processor (Zen 4) and with gcc only. clang keeps 2 jumps in the whole walk of the 8 words; not timed.

**B. The loop holds every byte that comes back to the state without a write, up to the last byte but one.** A row of `stay_forms[]` before `loop`, for a state whose own way holds such bytes.
- Ten patterns have the shape (`shapes.txt`; two more write on that way and stay as they are). It must not apply to all ten (`cb.txt`):

| patterns | share of the coming-back bytes, by default rates | changed against unit C |
|---|---|---|
| the three over `\s` | 0.07 | M -40 to -65 %, L -42 to -51 %, the rest at most 3 cycles dearer, mostly better |
| `^[^,]*$\n`, `^[^,]*$`, `^[^x]*(?:$x)?` | 0.016 | the first M -40 to -47 %; the other two from 5 cycles better to 18 dearer |
| `^(?:\w+\b\W*)+$` | 0.05 | 5 to 11 % dearer |
| `(?s)^x(?:(.))*$`, twice | 0.015 | 15 to 45 % dearer |
| `^(?:[x\n]\|aa\|..)*$` | 0.78, seven ways on | 0 to 8 % dearer |

- So: at most one way on beside it, and a share of 0.06 or more. That takes the three over `\s` and leaves `^[^,]*$\n` with its loss on M. **The limit rests on ten patterns, 0.05 against 0.07; it is a guess, not a measured number.**

**C. Accept the rest, as the price of larger gains:**
- `^(?:\w+ )+$`: unit C loses 28 cycles on L and wins 21 on M and 45 on PM. One jump a byte would turn that round.
- Short failing calls: 1 cycle in 10 on 61 cells. The same patterns gain 10 to 12 of 38 cycles when they fail on a byte. An early `return 0` in C mends 3 of the 10 patterns tried with the loss and none of the other 7 (`t5.txt`): gcc decides the shape.
- `(?i:\G)*` on T: one pattern, 10 %; its single calls are a cycle cheaper.

**D. The mend's own condition takes two patterns too many.** `.*&.*ERROR.*&~.*healthcheck.*` gets 2 tables in 29 states and is 5 to 18 % dearer than unit C (M 109 to 129, T 29,450 to 32,599), the one with `retry|timeout` 0 to 4 %.
A condition on the walk, not on the state (most of its states are `spread`), would leave both alone. I did not try one.

## Not explained

- `^(?:\w+ )+$` on L: with the guesses at main's level 20 cycles remain (237 against 218).
- Loss 4: about 1,500 to 2,100 cycles a text more than one cycle a call.
- `^(?>(?:kern|user|..)\.(?:emerg|..` (VM, moved by the mend) and `^(?:\S{8,64}&.*\d.*&..)$` (L 128 to 168): not looked at.
- Why bits 4 and 5 of a jump's address do not count. It is what the counts say; I know no document for it.

## STATE AT HANDOFF

STATE: done. Nothing built under `src/`, nothing queued, not pushed. OWED: none.
Rulings file: none. Patterns for the suite: none; every pattern named here is in the population, and no answer was wrong or questionable.
Run again: `layout.py 191 W,M,PF 4`, `places.py 191 W,M 4 bits`, `lowbits.py 197 W,M,PM 4`, `which_bits.py 191 W,M 4`, `jumps.py`, `packed.py N KINDS 4`, `edits.py 146 4`, `comeback.py 4`, `toolong.py N.. 4`, each under `scripts/boxlock run`; they read `scratch/placed/prog` and `scratch/freshtext/prog`.
