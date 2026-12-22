# TABLE: review r277, looklocdes2-design

## Findings

Rank by weight: TABLE-7, TABLE-2, TABLE-3, TABLE-1, TABLE-10, TABLE-6, TABLE-8, TABLE-4, TABLE-9, TABLE-5. None blocks a build; 7, 2, 3 and 1 should be in the text before the owner is asked.

### TABLE-1 The bench timed the table on four pattern sets; the design reports one
CONFIRMED. design (owner question) / speed; unit TABLE, both tables; section "The bench's own patterns" and `table-order`; new in rev 2; blocks the build: no, but it should be in the owner's text (a text fix).
The run of 2026-12-17 also covers `litrun`, `altwide` and `loglines`. `R/six/per.py` prints them. The design prints only the `utf8` set and says "the bench timed (a) ... it settles the note's six-table-run".
Command: `R/TABLE/six/lit.py` (reads the same store with cmp.py's loader), long texts, table u8g2s30 against no table:
- `litrun`: 9 patterns of 28 move, 243 cells: 82 slower, 12 faster, geometric mean **x2.37**, worst x302 (`abcd`, `req_byte` d to b, 395 ns to 119 us). `abcdefgh` x9.14, `abcdefg` x5.80, `foo.x|foobar|foo.` x4.04 (means). The texts are tiled near-misses, so this is the "text full of the new byte" case.
- `loglines`: 3 of 22 move, 36 cells: 0 slower, 29 faster, geometric mean **x0.26**.
- `altwide`: 1 pattern in two forms, about x0.96 long.
These patterns are ASCII, so (a) and (b) should do the same. It cuts both ways: the best gain on real log lines and the worst loss are both missing, and `dense-in-new-byte` could cite times for it instead of counts.
Smallest fix: add three lines (one per set) under the bench table, and the two numbers to the owner's text.

### TABLE-2 "Hurts 17 languages" hides that searches get faster on average in four of them
CONFIRMED from the design's own `cvsum.txt`. design (owner question, fairness to (a)); unit TABLE; sections "What each does to ordinary text" and `table-order`; new in rev 2; blocks: no, a text fix before the owner reads it.
"Harmed" is "more than a quarter of the words lose", whatever the rest gain. Under (a) four of the 17 have a mean under 1: Vietnamese x0.56 (17 lose, 21 gain), Arabic x0.80, Polish x0.86, Greek x0.89. The same page lists Arabic as "gains only (a) gives". And (b)'s one harmed language, Polish, has a mean of x0.91.
The owner's text says "(a) hurts 17 languages, (b) one" with no rule given. By mean, (a) makes 13 slower and (b) none.
Smallest fix: "in 17 languages more than a quarter of the words get slower (in 13 the average search does); under (b) one, Polish, and its average still gets faster".

### TABLE-3 The owner's text never says that these are instruction counts, or that (b) was never timed
CONFIRMED by reading. design (owner question); unit TABLE; `table-order`; new in rev 2; blocks: no, a text fix.
"20 times slower", "11 times faster", "445 slower" are instructions per byte. The bench has run no table with equal continuation rates; every number for (b) is a count. Where both exist the size differs: `(?i)москва` x0.60 timed, x0.84 counted; `Straße` x0.12 and x0.16.
Smallest fix: one sentence: "Counts of work, not times; the bench has timed (a) only".

### TABLE-4 Step 2 of the recipe can be read two ways, and one gives another table
CONFIRMED. doc; unit TABLE; "How (a) is computed", and the property check; new in rev 2; blocks: no, a text fix.
"The largest count among the continuation bytes that can follow it". Read as the byte right after the lead, 0xED and 0xEF get 17449898344 and 17664827186 for the shipped 18199244845: 254 of 256 rows. Read as any later byte of the character: 256 of 256 rows, both tables (`R/TABLE/derive.py`, written from the text before opening mkflat.py).
Smallest fix: "among the continuation bytes of any character that starts with it", in both places.

### TABLE-5 The list of what moves leaves out stamps the lane counted
CONFIRMED from `stamps.txt`, `trans.txt`. doc; unit TABLE; "What moves"; new in rev 2; blocks: no.
Missing, (a)/(b): `REQ_WHY` 164/156, `DFA_PREFILTER_OFFSETS` 146/138, `REQ_HANDOFF` 139/131, `RUN_WORDS` 15, `DFA_START` 2, `DFA_TABLE` 2 (indexed to mixed and back), `ENGINE_WHY` 2. `REQ_HANDOFF` matters most: 139 patterns change whether the forward scan jumps to the landmark. The emitted size is not mentioned.
Smallest fix: add the rows.

### TABLE-6 The kit's threshold HORS_MIN does flip under the table, no stamp shows it, and the trigger for re-fitting it can never fire
CONFIRMED. speed (a gain) / design; unit TABLE, both tables alike; "Two fixed thresholds"; new in rev 2; blocks: no (text and named cells).
The design says "No flip of HORS_MIN was looked for beyond the kit stamps above", and sets the trigger "a timed utf8 loss on a pattern whose stamp shows one of them". The flip moves no stamp: on `\b[a-z]{8}\b` the emitted search changes from a byte-by-byte scan to a shift-table skip (`rx_mf1_sh[256]`), and the C differs in nothing else but the findings text. memfn/src/finder.c:679, plan_cost.def:62 (145,822 ppm).
Mass of the stop set, no rates / byte / utf8 table: `[a-z]` 101,562 / 663,413 / 184,485: turns ON. `[0-9a-f]` 62,500 / 284,434 / 79,097: stays off; 284,434 is the ONE measured cell the constant was fitted on.
Instructions per byte, find-all (`R/TABLE/hc.py`): `-e utf8` without a table, with one, and `-e byte`:

| pattern | English | web log | C source |
|---|---|---|---|
| `\b[a-z]{8}\b` | 21.3 to 7.1, x0.34 (byte 7.1) | 15.1 to 4.3, x0.28 (byte 4.3) | x0.30 |
| `\b[a-z]{20}\b` | x0.16 | x0.14 | x0.14 |
| `\b[0-9a-f]{8}\b` | 16.0, x1.00 (byte 2.3) | 17.6, x1.00 (byte 3.2) | x1.00 |

So the table brings a gain of 3 to 7 times the design does not claim, and the hex shape stays at 5 to 7 times byte mode's work because of the scale (70% of the characters, 27.8% of the bytes). The corpus cannot show it: of 188 utf8 corpus patterns with a repeated class none flips.
Smallest fix: correct the sentence; name the emitted `_sh[256]` table as the sign, not a stamp; add these two patterns to the named cells.

### TABLE-7 The owner is not told that (a) hurts SHORT words and helps LONG ones; on another draw the two tables tie on the mean
CONFIRMED. design (owner question, fairness to (a)); unit TABLE; "What each does to ordinary text" and `table-order`; new in rev 2; blocks: no, but the picture given for the choice is one-sided without it.
The design's x0.88 against x0.74 comes from distinct words of at most 10 characters (2 to 6 in the scripts without spaces). I ran `R/TABLE/sweep.py` with other lines or Tatoeba, seed 90210, up to 200 KiB a text. The 32 languages (bn, be and fi were run too and are left out here), 31 patterns each: 12 words drawn by use, 4 long words, 4 two-word phrases, 5 caseless words, 3 classes or alternations, 3 mixed with digits or punctuation. My mix of kinds is a choice, so the overall mean is not "the" mean either; the split is the point.

| population, own text | cells | (a) lose / gain, mean | (b) lose / gain, mean |
|---|---:|---|---|
| all | 992 | 267 / 499, x0.66 | 25 / 252, x0.69 |
| 23 non-Latin languages, words by use | 276 | 123 / 101, **x1.23** | 0 / 0, x1.00 |
| the same, long words | 92 | 21 / 55, **x0.53** | 0 / 0, x1.00 |
| the same, two-word phrases | 92 | 34 / 48, **x0.60** | 0 / 16, x0.77 |

Long words gain under (a) in 16 of the 23 (Tamil x0.11, Georgian x0.12, Telugu x0.14, Marathi x0.15, Hindi x0.16, Khmer x0.17); Thai x2.23 and Lao x3.03 still lose. The design's own cells show the same trend, weaker: its 3-character and shorter non-Latin words have a mean of x1.55, its 6 to 10 character ones about x1.10. Reason: a longer word gives (a) more bytes to choose from, while (b) stays on the last byte.
What stands: (a) harms many languages and (b) almost none; common short words lose under (a); (b) never loses on a pure non-Latin word. What does not: "x0.88 vs x0.74" as the summary, and "(a)'s extra gains are Korean, Persian, Tamil, Japanese and Arabic".
Smallest fix: one row in the owner's table and one sentence: "Short words get slower under (a), by about a quarter on average outside Latin letters; long words and phrases get about twice as fast. Under (b) both mostly stay as today". Say that the averages depend on the words drawn.

### TABLE-8 `(?i)москва` is shown to the owner only at its best
CONFIRMED. design (owner question, fairness to (b)); unit TABLE; `table-order`; new in rev 2; blocks: no.
The table says "(a) 11 times faster" on Russian. That holds here too (x0.10). But the bench timed the same pattern **18 times slower** on Chinese and Japanese text, x2.87 on Latin text and x1.83 on ASCII (`per.py`; from very little to little); I count x13.9 on Japanese. And it is not typical: in the design's own 20 caseless Russian words 5 gain, 14 are even, 1 loses (`tables_result.txt`, `ruci`, mean x0.61); the design's text does not give that count. The caseless gain is also missing from "What only (a) gives".
Smallest fix: "5 of 20 caseless Russian words get faster, one 11 times" in the owner's row; add the caseless line to "What only (a) gives".

### TABLE-9 Private-use characters: the search moves TO the shared lead byte, it does not "still" search it
CONFIRMED. doc / speed (small); unit TABLE, both tables; "Private-use characters"; new in rev 2; blocks: no.
Today U+E0A0 (EE 82 A0) is searched by its last byte. With either table it is searched by 0xEE, which has no row and reads as the rarest byte: `REQ_RUN` for U+E000 goes from `ee8080@2` to `ee8080@0`. On a prompt log full of icons that is x1.94 (`\x{E0A0}`, `R/TABLE/named.py`); on ordinary text it is even or a gain (x0.27 on Japanese). The design calls it an unchanged limit, "decided now or not at all".
Smallest fix: "now searches its lead byte: faster on text without icons, about twice the work on text full of them".

### TABLE-10 "In every loss the new byte was commoner" is false for caseless words, and such a loss is a STOP by the verdict table
CONFIRMED. speed / design; unit TABLE, both tables; "No loss is unexplained", `dense-in-new-byte` ("In every loss counted on real text, the new byte was commoner"), verdict row 4; new in rev 2; blocks: no, but fix row 4 or the class before the timing run.
A caseless ASCII letter is a search for two bytes, which costs more than one byte at the same share. `-e utf8`, own text, no table against (b):
- `(?i)všech`, Czech: C5 (2.75%) to 56 or 76 (2.74%), 1.27 to 2.16 instructions a byte, **x1.70**.
- `(?i)panną`, Polish: C4 (2.50%) to 50 or 70 (2.39%), **x1.65**.
- `kdyby\s\w+`, Czech: 64 and 79 (4.01%) to 6B (2.45%), x1.46. The Telugu alternation `పోవె|ఇవాళ`: x1.48 (cause not traced).
9 of my 113 losing (b) cells are of this kind. N is not above O, so the class is "rarer", and a rarer cell that loses is STOP in row 4. The design's population holds no caseless word and no alternation, so its statement is true of what it counted only. The prediction "row 4 finds no cell" would fail on such a cell.
Smallest fix: limit the sentence to plain words; in the class, count a two-byte search as its own class, or name caseless words as an accepted loss; add `(?i)všech` as a named cell.

## Prior findings

- F3: fixed. Losses are told, both tables are measured on 32 languages and put to the owner. The picture still needs TABLE-7, 2, 3 and 8.
- F4: fixed in part. The bench run is cited and its `utf8` numbers are right; three of its four pattern sets are not mentioned (TABLE-1).
- F8: fixed. `x86_64`, `second` and the French cell are corrected and hold on my texts (`(?<=é)e` French x0.55, predicted 0.50); goal 4 names the lead byte.
- F12: fixed, but for one ambiguous phrase (TABLE-4). Scale, rounding, 30% of characters, 72.2% and 0xF0 all check. D160's supersession is recorded.
- F17: fixed. Goal 5 and the switch's effect on `-e byte` are stated; `😀` is named under goal 4; [SPAN-PICK-UTF8] is re-scoped.
- F18: fixed in part. The reader list is complete; the threshold claim is wrong for HORS_MIN (TABLE-6), the mover list is short (TABLE-5), the icon sentence is off (TABLE-9).

## PROBED-AND-HELD

- **Recipe.** My script from the text gives 256 of 256 rows of both tables, 154,935 characters, 562,349 bytes, 407,414 continuation bytes. ppm 3,371 to 7,228, 4,895, 7,228, 76,187, 72.2%, and all four letter lists: right. (b) is the stated rule, with no measured input. The digests were not recomputed: the coordinator reproduced them.
- **In kind, 32 other draws.** Harmed languages: (a) 14 of 32, (b) 1, Polish again (the design: 17 and 1). Bengali and Belarusian, not in the design, are also harmed under (a) only. Worst (a) x72 (Lao), (b) x14 (`büyük 2026` in Turkish).
- **"Under (b) these stay at x1.00."** 0 of 276 words by use and 0 of 92 long words in non-Latin scripts moved, on own text. Shortest word: 2 characters.
- **Losses explained by the byte.** 104 of the 113 losing cells of (b) (32 languages, 3 texts) search a byte or pair that is commoner in that text than the old one. The other 9 are TABLE-10.
- **Mixed text.** On the same words in HTML markup (b) loses 50 of 992, in mostly English text with one native line in ten 38 of 992; (a) 291 and 261. Among non-Latin languages (b)'s losses are words next to ASCII (`v2 если`), at most x5. So (b) has more losses in markup than the design's one-language picture, but no new kind.
- **ASCII under utf8.** 31 English patterns on Tatoeba text: 0 lose, 23 gain, x0.47. ASCII words in Thai or Russian text and `href` in markup: x1.00. `second` x1.99 on the web log (the design: x1.95). `café` English x8.0, French x0.62; `ตลาด` x19.0; `日本語` x1.93; `Straße` x0.19; `porzuć` x5.7; `Москва` x1.38: all near the design's.
- **Bench table.** Every value, the "9 faster, 7 slower", x0.78, 17 of 19, and the 133-cell counts (38 lose x0.83; 8 lose x0.76) match the store and `tables_result.txt`. The sums 445/239/596 and 27/961/292 match `cvsum.txt`.
- **Readers.** Every reader found by grep in src and memfn/src goes through `find_derive_byte_rate_status` or the analysis object it fills, and falls in a row of the design's list. Bytes with no row get a floor of 2 ppm, never zero, so no landmark is admitted as "never seen": checked on `a.*\\x{E000}` and `a.*\\x01`.
- **Size.** 188 utf8 corpus patterns with a repeated class, 30 move under (b): C changes from -10,431 to +1,388 bytes. No refusal.
- **`adaptive-dense`.** `dense10.txt` agrees with the text. One of the 8 that byte mode sends the same way costs x4.75 on the synthetic log, `(?>a|ab)c+|abcd`; the design quotes only the other two's x1.12.
- Answers: 0 differences between the three arms in 35 languages x 3 texts (match count and span hash).

## Not checked

- Times: everything here is `instructions:u`. No timed run of (b) exists.
- `--emit-facts` and `--list-analysis` output, and a caller's own analysis that falls through to the default: by reading only (findings.md 2 para 6: every chain ends in the default, so a named analysis that serves only `byte` now gets the default's utf8 rates; the design's note text says so).
- How the landmark admission's K limit moves with ASCII read 3.6 times rarer: read, one pattern probed (`#.{1,40}t`, x1.00), not swept.
- The size and stamp movers over the whole corpus were not recounted; the lane's `stamps.txt` was read.
- Text under 50 KiB for Telugu, Khmer, Sinhala and Chinese (mainland): small files, weaker cells.

## End

CRITIC COMPLETE
