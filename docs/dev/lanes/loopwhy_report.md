# loopwhy: when to keep the byte loop's steps apart

Lane loopwhy, 2026-12-29, off main de9285738. Measured only; no compiler or kit source changed. Scripts and lists: `loopwhy_evidence/`.

## Answer
**One cause, not two.** [WALK-APART]'s loss and most of [WALK-GAIN]'s gain are the same thing: how many jumps the processor takes for each byte. It can take about one jump a cycle. gcc decides the number when it lays out the code, and the C text gives it no hint which way is usual.

**No rule can pick between today's text and the function.** For `[A-C]*\b[a-c]` the emitted loop is identical with and without `-e utf8`, yet gcc takes 1 jump a byte in one and 2 in the other; only the code around the loop differs. pcrec cannot know that when it compiles the pattern.

**There is a better way to write the loop.** One loop instead of a loop inside a loop: a pointer runs to the last place a match can begin; the test "not a stop byte" carries the hint "usual" and goes round; otherwise the window is tested.

    for (; p < last; p++) { if (__builtin_expect(!STOP(*p), 1)) continue;  if (WINDOW) { found = 1; break; } }

Both ways of going on, "not a stop" and "wrong place", then usually cost one jump.

| `\b(\d{4})\b`, cycles a byte | today | function | one loop |
|---|---|---|---|
| no match | 3.01 | 1.01 | **1.01** |
| prose | 3.32 | 1.38 | **1.33** |
| log | 3.86 | 2.66 | **2.21** |
| text full of near misses | 5.00 | 7.00 | **3.21** |

Cycles in this report are evening figures on a shared box (here the lowest of 8 runs over four code placements): hints, not a verdict, unless marked as the quiet night's. Jumps and instructions are exact counts.

**On patterns not used to find it** (a rule frozen before each run, `loopwhy_rule.md`):
- First list, 143 patterns, one to five compares: **the rule failed** one mark. 133 of 143 (93 %) reached one jump a byte on text without a match; 95 % was asked. All ten misses are one class of five separate letters, `[jkxzq]`.
- Second list, 120 new patterns, one to four compares, at five today's text: **the count half holds**, 120 of 120.
- **The cycles half holds too** (quiet night 2026-12-30, 16 min, `loopwhy_evidence/night_verdict.txt`, VERDICT HOLDS): second list, one loop against today, no match 0.79, prose 0.88, log 0.86, source 0.88, records 0.85, near misses 0.85, dense 0.95; ordinary text over 1.10 in 1.2 % of cells. The function fails two of its three marks (near misses 1.07).
- `\b(\d{4})\b`, cycles a byte, today / function / one loop: no match 3.26 / 1.01 / **1.01**, prose 3.58 / 1.39 / **1.32**, log 4.23 / 2.74 / **2.20**, near misses 5.75 / 7.50 / **4.00**.
- **All of this is gcc.** clang gets slower with it (Rule tried, last item).

## Cause
**1. Jumps.** Two steps move the search on by one byte: "not a stop byte" and "a stop byte, but the window fails". Both are `c++`.
- **Today**, gcc joins them and puts the shared step where it likes. Of 109 patterns, 83 take 1 jump a byte on text without a match, 22 take 2, 3 take about 2.7 and `\b(\d{4})\b` takes 3.
- **The function** keeps the finding loop to itself: 1 jump there, but a near miss must leave that loop and enter it again, 2 to 3 jumps.
- So ordinary text gains and near misses lose. `(?m).$` is the extreme: nearly every byte is a near miss.

The function against today, on the quiet night's figures (`u2time`, gcc -O2; `night.py`):

| what changed in the cell | ordinary text: cells, ratio, cycles a byte | near misses: cells, ratio, cycles a byte |
|---|---|---|
| fewer jumps | 106, 0.72, -0.86 | 10, 0.89, -0.28 |
| more jumps | 49, 1.08, +0.27 | 51, 1.19, +0.58 |
| same jumps, fewer instructions | 163, 0.87, -0.24 | 1, 1.00, 0 |
| same jumps, same or more instructions | 122, 0.95, -0.08 | 44, 0.97, -0.07 |

Fewer jumps make 59 % of the gain on ordinary text, fewer instructions 37 %. More jumps make all of the loss on near misses.

**2. One change at a time.** An empty asm after today's loop takes `\b(\d{4})\b` from 3.02 to 1.01 cycles (3 jumps to 1). Over the 109 patterns, no match: the one loop without the hint costs 1.28 of today (85 patterns take 2 jumps); with the hint and nothing else changed, 0.79 (4 patterns).

**3. Two smaller costs, both gcc's choice** (`model.py`; loops with one jump a byte, median cycles a byte):

| up to 4 arithmetic steps, inside one 64-byte line of code | 5 steps | 6 or 7 steps | across two lines |
|---|---|---|---|
| 1.01 | 1.56 | 2.01 | 2.01 |

- With an index, gcc often keeps an index AND a pointer, which is the fifth step. For `\d{16}`, switching off that gcc pass (`-fno-ivopts`) took the hinted loop from 1.56 to 1.01 wherever it sat in one line. The pointer form does not need the switch.
- The line crossing is code placement. No C text controls it; it explains single cells that read "twice as slow" in one build.

**4. Why five separate letters fail.** gcc folds five separate compares into one bit test and the hint is lost there. With that gcc pass off (`-fno-tree-reassoc`), the two of the ten that I tried return to one jump, at twice the instructions. `[+*/=-](?=[0-9])` in the first 109 has the same shape and is the form's one steady loser (1.1 to 1.3 on ordinary text).

## Rule tried
"One to four compares: the one-loop form. Five: today's text. Six or more: the table, as now." It needs only the compare count, which the kit has.

| second list, 120 patterns, against today | no match | near misses | prose | log | source | records |
|---|---|---|---|---|---|---|
| jumps, one loop | 0.88 | 0.82 | 0.89 | 0.86 | 0.89 | 0.88 |
| jumps, function | 0.88 | 1.18 | 0.91 | 0.92 | 0.91 | 0.96 |
| instructions, one loop | 0.91 | 0.89 | 0.92 | 0.92 | 0.92 | 0.92 |
| cycles, one loop (hint only) | 0.79 | 0.84 | 0.87 | 0.85 | 0.89 | 0.84 |
| cycles, function (hint only) | 0.80 | 1.07 | 0.88 | 0.89 | 0.90 | 0.89 |

- All arms give the same matches on both lists and on the first 109. On text packed with matches the one loop runs 8 % more instructions and 15 % fewer jumps.
- **If built:** the named step is then the whole window search, not "find the next stop byte", so D240's macro would hold more text, and the vector form (its own function) would stay a separate text.
- **clang gets slower with it** (first 109 patterns, hint only: 1.10 to 1.24 of today on no match, 1.07 to 1.15 on ordinary text), because clang adds an index beside the pointer. Today's text would have to stay for clang. gcc -O3 reads like -O2 (0.81 on no match, 0.85 on near misses).

## What is not explained
- `\d{16}` and its kind on ordinary text: the function is 6 to 11 % slower with the same jumps and fewer instructions (1.22 to 1.29 cycles a byte on source). The one loop is about 8 % slower there too; its wrong guesses rise from 7 to 13 per 1,000 bytes, which would account for it at about 15 cycles each. For the function they hardly rise, so its loss stays open.
- Some four-compare patterns, `[(){}]{3}` and `[(){}][A-Z][a-z]`, read 1.1 to 1.2 on log and records with equal counts. Placement is likely, not shown.
- Other processors and other gcc versions were not tried.

**Patterns for the suite** (no `pattern` line of their own today; no wrong answer seen): `[+*/=-](?=[0-9])`, `[jkxzq]{5}`. `fresh.tsv` and `fresh2.tsv` hold 260 made ones.

## STATE AT HANDOFF
- **OWED: queue job `290-loopwhy-timing`** (not before 01:20, about 7 minutes, cap 10). It judges part 2 of the second rule and reports the first list and `\b(\d{4})\b`. Read `/var/tmp/pcrec-pcrec/scratch/loopwhy/verdict.txt`; its last line is `VERDICT HOLDS`, `FAILS` or `VOID`. Raw figures: `night.out` beside it.
- The job runs prebuilt programs in that scratch folder: do not prune it before the job is read. Then commit `verdict.txt` and `night.out` (compressed) here and correct the Answer.
- No `make test`: no product file moved. Premise test passed on today's main (3 jumps a byte; 1 with the empty asm).
- Rulings file: empty.
