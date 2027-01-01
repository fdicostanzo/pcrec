# Predictions, committed before any cycle of these variants was read

Reading the two texts at 8 words: unit C's `s0` (no word begun) passes the bytes that stay in a loop, `while (at < end && set[..]) at++`, then tests the end and jumps on the class;
main's `s0` is a state like the others: one indirect jump a byte. So where a stretch of staying bytes ends, unit C must guess twice (that it ends, then which letter ended it) and main once.
Every other state is the same in both, but for the kind of jump, which `table` showed not to matter.

Cycles a byte on W3 (64 pieces), gcc -O2. A cause is accepted only if undoing it in unit C gains AND adding it to main loses, each by more than the twins' distance.

| variant | 8 words (main 13.2, C 14.4) | 20 (17.1, 15.2) | 80 (16.3, 19.3) |
|---|---|---|---|
| w: unit C, no loop | 13.3 | 17, as main: it LOSES the gain | 16.5 |
| m: main, loop added | 14.3 | 15.3, it GAINS | 19 |
| r: unit C, loop with its test at the bottom | 14.2 | 15.0 | 19.2 |
| l: unit C, tables (not the cause) | as C | as C | as C |
| x: unit C, tables, no loop | as main | as main | as main |

If the loop is the cause at 8 and 80, w and m must also reproduce the sign at 20. If they do not, the loop is not the whole cause.
Second guess, for the sign at 20: 64 pieces called in turn are partly learnt by heart, and how well differs with the text's layout. W4 (256 other pieces) tells: a sign that turns between W3 and W4 is learning, not the form.
Short texts S: w loses what unit C wins, if the win is the loop's; else the win is from the entry and the end.

## Round 2, written after round 1 and before any cycle of its new arms

Round 1 (round1.txt): the loop is ONE cause, not the whole. At 80 words adding it to main loses 2.7 (noise 0.3), taking it out of `table` gains 2.1, but taking it out of unit C gains only 0.6. At 8 and 20 it does not lose.
Seen in gcc's assembly since: in unit C's text gcc keeps `at` and `at + 1` in two registers, so at 80 words 2,203 ways of the 274 switches land first on a `mov; jmp` of their own (8,280 instructions; `table` and main have none of it: gcc may not put
code on the way of a computed `goto`). At 20 words 109 of them, at 8 words 29. Second cause proposed: these landing pads.
Arms: `a` unit C with an empty asm that forbids the two registers (435 pads left at 80); `b` the same and no loop; `p` C tables no loop, with a `mov; jmp` added by hand on every way.
Predictions, W3, 80 words: a 19.3, b 17.6 (x 16.9), p 19.5 or more. 20 words: a, b within 0.7 of c; p loses 1 or more (it has more pads there than gcc makes). 8 words: a, b within 0.5 of c; p loses 1.
Main at 20 words was 15.0 in half of the placements and 17.5 in the others with the same text: main's 17.1 and unit C's gain there are main's bad placements.

## Round 3, written after round 2 and before any cycle of its new arms

Round 2 (round2.txt) REFUTED the landing pads: 2,065 pads put into the table text (arm p) cost 0.3 at 80 words, not 2.5; taking most of them out of unit C (a) gains nothing.
What is left between `w` and `x` (2.8 at 80; 2.6 on `^[a-z]*(..)$`, where wrong guesses are equal): each wrong guess costs more. Reading the assembly: gcc's switch does, between the byte's class and the jump, a subtraction, a zero extension,
a 4-byte load with sign extension and an addition, and a range test beside it; the table does one 8-byte load. The jump is known 3 to 4 cycles later, and a wrong guess is paid from that moment.
Arms: `y` = x with the address 3 cycles late and nothing else; `f` = x with 4-byte distances (one addition); `n` = w without the range test and its subtraction; `o` = c without them.
Predictions, W3, 80 words: y = x + 1.5 (3 cycles by 0.5 wrong guesses); f = x + 0.5; n = w - 1.2; o = c - 1.2. `^[a-z]*(..)$` 80, 0.68 wrong guesses: y = x + 2.0, n = w - 1.5. 8 words, 0.38 wrong: y = x + 1.1, n = w - 0.9.

## Round 4, written after round 3 and before any cycle of its new arms

Round 3 (round3.txt): y = x + 2.0 and f = x + 2.1 at 80 words: the late address is the second cause. n and o do nothing: the range test is not. (gcc keeps the compare of a full switch anyway; only the subtraction went.)
Control owed: y also puts the address in a register, where x jumps through memory. Arm `z` does only that. Prediction: z = x within 0.3; if z is as dear as y, the second cause is refuted.
And the short texts S (1,024 of them, again and again) may be learnt by heart. `P31`: the prose of W4 cut into 21,000 pieces of 31 bytes. Prediction: at 80 words the loop (m, l, c) loses there as on W4, and wins at 8.

## Round 5: for which lists the loop pays. Written before its cycles

Round 4 (round4.txt, round4_counters.txt): z = x but for one list, so the late address stands. On short prose that comes once (P31) unit C loses on EVERY word list, 13 to 31 %: my prediction that the loop wins there at 8 words was wrong.
S was won because 1,024 texts called again and again are learnt by heart.
Eleven lists of 8 words that differ only in how often a word's first letter comes. p = what the staying bytes weigh, by pcrec's own default rates, among the bytes that do not end the walk.
Prediction: with tables (l against x) and with switches (c against w) the loop loses below p = 0.75 and wins above 0.85.

## Round 6, written after round 5 and before any cycle of its new arms

Round 5 (round5_sweep.txt): the loop against no loop crosses near p = 0.8, as guessed, in unit C's text. But main, which has no loop, is the fastest or equal at every p up to 0.98; x, which should be main, is up to 1.9 cycles dearer where p is high.
Seen in the assembly of x: the walk enters s0 at the text's first byte, gcc drops the end test there and keeps ONE copy of s0's jump for the entry and the state, so each byte that stays takes a direct `jmp` more (1.69 taken jumps a byte, main 1.00). Main enters by an address and is spared.
Arms: `e` = x with the entry by an address; `q` = l with it. Prediction: e = main within 0.5 on all lists and the whole sweep; then main and unit C differ by the loop and the switch's jump, and nothing else. m (main with a loop) against main: the loop pays only above p = 0.9.
