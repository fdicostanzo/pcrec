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
