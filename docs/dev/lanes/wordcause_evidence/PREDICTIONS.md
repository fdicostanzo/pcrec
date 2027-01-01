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
