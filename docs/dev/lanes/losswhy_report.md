# losswhy: the cause of each remaining group-timing loss

Lane losswhy, 2026-12-30, off main c1ab07593. Measured only; no compiler or kit source changed. Scripts and raw output: `losswhy_evidence/` (`lw.py` builds, checks every group against libpcre2 and times; `onechange.py` holds each change).

## Answer
**None of these losses comes from reporting the groups.** Each comes from the search in front of them, and the same pattern compiled without groups pays it today too (cause 6 only barely). Seven causes are shown by one change in the emitted C. Three of the seven moving-group losses (`iso8601-moment`, `log-class`, `dots-any-8`) do not repeat: they were one placement of the program in memory.

How to read the table: cycles for one text of about 4 KB, or for one match where marked "/m". "Before" is today's default, "after" is groups on the DFA. Each figure is the lowest of 25 rounds per placement, then the median of 5 placements (17 for the `comma` rows and the three that do not repeat). The box was shared.

| pattern, text | before | after | cause | the one change | cycles after it |
|---|---|---|---|---|---|
| `email-loops`, spoiled | 12,451 (2,300 ns) | 22,332 (4,127 ns) | 1. each byte is read twice | go to the plain forward scan | 12,427 |
| | | | | the same, only once the walks have read 1/32 of the text | 13,427 (2,482 ns) |
| `comma-8-lazy`, match behind prose | 16,895 (3,142 ns) | 17,450, one placement 31,811 | 2. state blocks lie across 64-byte lines | align the blocks to 64 bytes | 14,178, worst 14,625 |
| `comma-8-lazy`, no match | 13,437 (2,501 ns) | 15,881 (2,961 ns), worst 19,808 | 2 | same | 13,249, worst 13,837 |
| `comma-8`, no match | 13,935 (2,599 ns) | 14,140 and 16,169 in two runs | 2 | same | 13,082, worst 13,675 |
| `(\p{Lowercase}+)\p{Uppercase}`, one match | 4,194 (776 ns) | 8,235 (1,521 ns) | 3. two jumps a byte | an empty asm after the byte loop | 4,169 |
| `(b\|c)`, dense | 25.1/m (4.7 ns) | 38.6/m (7.2 ns) | 4. two memchr set up again for every match | one table loop | 15.0/m |
| | | | | test 16 bytes by the table first, then the two memchr | 19.0/m (3.5 ns) |
| `([+-])\d`, dense | 31.6/m (5.9 ns) | 46.7/m (8.7 ns) | 4 | one table loop | 19.0/m |
| | | | | 16 bytes by the table first | 23.0/m (4.3 ns) |
| `(a)++`, dense, copying caller | 50.8/m (9.4 ns) | 69.6/m (12.9 ns) | 5. start and end stored apart, read as one | store both at once | 46.9/m |
| `((?:a(?!b)\|ab)(?:cd){0,3}b)`, one match | 3,382 (627 ns) | 3,576 (665 ns) | 6. a length test repeated at every byte | drop that one line | 3,294 |
| `\b(\w\w)\b`, no match | 5,506 (1,017 ns) | 20,518 (3,789 ns) | 7. the hop waits for two loads | hop becomes one step (known) | 12,338 |
| | | | then the byte test and the jumps | plus a table and a loop that only skips | 4,949 (914 ns) |

## The causes
"Without groups" is the same pattern compiled with `--no-captures`. Counts are corpus patterns whose emitted C has the shape: today's default / without groups, of 7,456 compiled each (`census.py`).

1. **Landmark walk reads twice.** The search finds `@`, walks back to the start of the word, then checks forward from there. In the spoiled text every record has an `@` that fails, so nearly every byte is read back and then forward. The program already counts what the walks read, but uses the count only to look once for a needed `.`; the `.` is there, so the walk goes on. Without groups: pays it (22,373). Count: 65 / 93. Repair: when the count passes its limit and the needed byte is there, hand over to the forward scan already in the program; the good case (one match behind prose) stays at 448 cycles against 446.
2. **Where gcc puts the state blocks.** The search has one small block of code per state. With one extra line in front (a memchr for `,`) gcc packs the blocks 40 to 48 bytes apart, so some lie across two 64-byte lines, and the processor's front end leaves up to 1.7 times as many slots empty (`comma-8`, `counters.txt`). Jumps and instructions are equal. Dropping that memchr also restores the spacing (`comma-8-lazy`, no match: 13,739). Without groups: pays it (same row: 15,760, worst 19,638). Count of the search kind: 492 / 498; of 116 sampled without groups, gcc packs 88. Repair: ask gcc for 64-byte alignment of these blocks; this needs a wider timing first, because `iso8601-moment` read slower with it (27,838 against 24,400).
3. **gcc folds the byte loop into the loop around it.** The loop that looks for the landmark by a table then costs two jumps a byte instead of one, plus a store. This is lane loopwhy's cause in another loop. Without groups: pays it (8,232). Count: 11 / 14. Repair: write the find as its own one-jump loop.
4. **Two memchr on dense text.** The search for two bytes keeps one memchr cursor for each. A new search call starts both again, so matches two or three bytes apart pay two set-ups each. Without groups: pays it (39.6/m and 45.7/m). Count: 86 / 109. Repair: look at the first 16 bytes by a table before calling memchr; on text without a match that costs 352 cycles against 336, where today's default takes 4,145.
5. **Two stores, one read.** The search writes start and end as two 8-byte stores. This caller reads them as one 16-byte value, which must wait until both stores have left the store buffer: about 20 cycles a match. A caller that reads only the end is faster with groups on (33.6/m against 44.0/m) and loses 7.8/m of that if both are stored at once. Without groups: pays it (69.6/m). Count: every search on the DFA that hands its span to the caller, 4,234 / 5,304. Repair: none proposed; the two callers want opposite stores, and D245 reports the copying caller only.
6. **A repeated length test.** "Are two bytes left?" is asked at each byte the scan reads in its start state, about nine for each `b` in the text: 1,940 extra instructions. Without groups: carries the same test (15,687 instructions) but read only 3,407 cycles. Count: 66 / 121. Repair: ask it once after each jump to a landmark.
7. **The hop.** Each two-byte hop loads the byte, then loads the hop length by it, and the next hop cannot start before that: 10 cycles for two bytes. A step of one byte does not wait. The rest is the four range compares and gcc's jumps, and it takes both to cure: a table beside the step gains nothing (12,318) until the loop only skips; the table with the hop kept gains nothing either (20,521). Without groups: pays it (20,515). Count: 29 / 31. Repair: for windows this short, use a table loop that only skips.

## Losses that do not repeat
Cycles over 17 placements each (`walkers_17_placements.txt`, `dots-any-8` in `walkers_17_placements_first.txt`; `luck.txt` has the night's own objects):

| pattern | night, ns | before, median (range) | after, median (range) |
|---|---|---|---|
| `iso8601-moment`, spoiled | 3,660 -> 4,767 | 23,314 (17,813..28,639) | 24,400 (21,700..28,353) |
| `log-class`, match behind prose | 1,610 -> 1,744 | 8,619 (8,279..9,829) | 8,518 (7,783..9,305) |
| `dots-any-8`, no match | 1,095 -> 1,352 | 5,612 (5,592..5,699) | 5,620 (5,572..5,711) |

The night linked each program once, so one placement stood for the pattern. A rerun should link several, as the fixed-place night did.

## Open
- `iso8601-moment`: 5 % of the median may be real. Its blocks are packed as in cause 2, but aligning them does not help. Not pursued.
- `comma-8` varies between runs (14,140 and 16,169); the aligned program does not.
- One processor and one gcc (15.2, -O2). clang was not tried, and loopwhy found it can turn the other way on causes 3 and 7.
- Each repair was timed on the texts above only; none is a build proposal.

**Premise test:** passed within 3 % for `email-loops` and all fixed-place rows. It failed for the rows that depend on placement: `iso8601-moment`, `log-class` and `dots-any-8` (above), and the "after" of `comma-8` (2,642 ns, night 3,138) and of `comma-8-lazy` behind prose (3,245 ns, night 5,175; the slowest placements read that high).
**Patterns for the suite:** none new; every pattern here is already in the corpus or in `tests/captures/finish_big.py`, and all arms agreed with libpcre2.

## STATE AT HANDOFF
- OWED: none
- Rulings file: empty. No product file moved, so no `make test`.
- `scripts/lanecheck losswhy` cannot pass: `losswhy_deliver.txt`, the manager's file, has no `report:` line (rc 65). I did not edit it. It needs `report: docs/dev/lanes/losswhy_report.md; files: docs/dev/lanes/losswhy_evidence/`.
