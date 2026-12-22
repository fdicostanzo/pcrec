# Question `span-size-limit`: what size limit should `A & B` have, if any?

**ANSWERED 2026-12-22 (D219): no limit of its own.** The page below is the question as it was put.

For the owner, 2026-12-22. This follows D213: "can we study at which point a dfa starts to stutter due to cache problems or other problems?" The study is
`docs/dev/lanes/dfacost_report.md`, reviewed as r279.

**In plain words.** `A & B` finds text that matches both A and B. pcrec builds one table for all the parts together, and the table grows with every part.
Other patterns that grow too large can fall back to the slower backtracking engine; `&` cannot, so past a limit the compile is refused. Size is counted in cells
(table entries). Should `&` get a limit of its own, or only the limits every pattern already has?

**Recommendation: no limit of its own.** Keep the general limits, and have the refusal name the limit that was hit and the option that raises it, if one does.

## What today's limits already do

They stop a pattern at 32,000 states while its table is being built, or at 1,000,000 bytes of C source. The second works out to about 135,000 to 190,000 final cells.

| searched pattern | final cells | today |
|---|---|---|
| `\d+&~7.*` | 12 | builds |
| `[!-~]+&.{8,}&.*\d.*&.*[a-z].*&.*[A-Z].*` | 480 | builds |
| the same with `.{8,20}` | 37,665 | builds |
| the same with `.{8,30}` | 129,290 | should build, just under the estimated limit |
| the same with `.{8,64}` | unknown | refused: 32,000 states |
| a one-line JSON object with 4 required fields (`"level":"error"`, `"code":5\d\d`, ..) | 96,254 | builds |
| the same with 5 fields; with 6 | 222,629; 463,129 | refused: source size |

An upper length limit costs far more than another condition.

## How slow can a table get within those limits?

Searched tables that today's limits let through, with the loop pcrec emits. A small table takes about 1.1 ns a byte (900 MB a second).

| table | cells | ordinary text | text built to hurt it |
|---|---|---|---|
| the `.{8,20}` filter above | 36,945 | 1.3 ns | 1.3 ns |
| the `.{8,30}` filter above | 128,170 | 1.9 ns | 2.1 ns |
| a list of 800 words | 88,182 | 2.2 ns | 2.7 ns |
| `[ab]*a[ab]{13}` | 73,728 | 1.8 ns | 3.3 ns |

So the worst measured is about 2 times slower on ordinary text and 3 times on hostile text. Most of that is not the cache: above 65,535 cells pcrec itself
switches to a loop that costs about 1.5 times more.

## What each choice refuses

Counted on the design's own list of 33 searched programs: 20 with three filters, 13 with four to six.

| choice | three filters | four to six | example it decides |
|---|---|---|---|
| **no limit of its own** | 3 of 20 | 8 of 13 | |
| 65,535 cells in any one table | 3 | 8 | also refuses `.{8,30}` above, which is not on the list |
| 16,384 cells, final tables | 4 | 9 | also refuses `.{8,20}` and JSON with 4 fields |
| 16,384 cells, counted while building, as for lookarounds | 4 | 12 | also refuses a date, `ERROR` and `payment` without `test` or `healthz`: 2,660 final cells, 143,526 on the way |
| source cap raised (`--max-emit-bytes`) | 3 | 6 | admits JSON with 5 fields (about 1.2 to 1.6 MB of C) and 6 (about 2.5 to 3.4 MB) |

A caller can raise the source cap today, for one compile. Raising it for every `&` would admit larger tables than the speeds above cover. Nine of the 11 refusals under
the general limits are for states; no cell limit or source cap changes those.

## Against the recommendation

- **Size.** A filter near the limit is about 1 MB of C; a 1,000-word list of that size compiles to 373 KB. Many of them in one program compete for the same cache, which the study did not measure.
- **No way to ask for less.** These limits can only be raised. Someone who prefers a refusal to a slow filter would need a new option.
- **Cells do warn of a slowdown today**, at 65,536, because of the loop change. A note at that size would be honest; a refusal would rest on something we can fix.

None of these points to a particular number.

## Not known

- No real `&` matcher exists. The cell counts come from the design's model, and the speeds from the study's copy of pcrec's loop.
- The reverse pass, which finds where a match starts, is in no figure. Text that matches often will be slower than shown.
- Searched JSON filters were counted but not timed.

Later work, not part of this question: 32-bit table offsets would remove the slower loop above 65,535 cells. Ordering the states by a sample of real text would make some large tables faster.
