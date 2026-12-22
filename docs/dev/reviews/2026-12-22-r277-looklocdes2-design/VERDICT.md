# VERDICT: review r277, looklocdes2-design

## Findings

### VERDICT-1 Row 7 ("to the owner") can never fire on timing day, and after his yes no loss is too large
CONFIRMED. Severity design. Unit SPAN and TABLE. Section "Timing verdicts" rows 7 and 8, "Predicted verdicts", "Order of the build" 3 and 4 (look_locate.md, STATUS line "WAITS ON"). Left from rev 1 in part (F9: "the owner row has no size limit"). Blocks the build go: yes, a text fix.
- Steps 3 and 4 need the answer to `dense-in-new-byte` BEFORE the build. A no means no build. A yes makes row 7's condition false. So at timing time row 7 is dead, and the text's prediction "all four are row 7, to the owner" is wrong: by the text all four are row 8, GO, and nobody is shown the losses.
- In the other direction row 7 or 8 is chosen by the answer alone: the crafted cells (`((?<=qz)e)\1` on `z~`, x197; `(?<=é)e` on `é~`, x277) always lose, so without a yes row 8 cannot be reached.
- After the yes nothing bounds a loss. My implementation of the text (`R/VERDICT/mine.py`, `sim.py`) gives GO for a real file with O 0.75%, N 0.76% and x500, and for a crafted file with the SAME byte and x500. The class says only "N is above O", not "N explains this much".
- TABLE (a) with 445 of 1,280 words slower (Lao x6.18, Thai x4.56 on average) is GO after the yes.
Smallest fix: row 7 becomes "to the owner: a cell loses by more than he was shown", for example a time ratio above 1.5 times the counted ratio printed in cells.txt / the population tables, or any crafted `same` loss above 1.3; and change the prediction to row 8 given a yes.

### VERDICT-2 The noise rule and the re-read rule stop or void the run by noise alone
CONFIRMED on the bench's own noise; SUSPECTED for the design's paired protocol (needs a null run on a quiet box). Severity design. Unit TABLE most, SPAN also. "Noise and re-reads". New in rev 2. Blocks: yes, a text fix.
- Row 4 stops on ONE cell above 1.05 whose byte does not explain it. A first reading above 1.08 is final: only 1.02 to 1.08 is read again.
- Cells whose true ratio is 1.00 and that row 4 guards: TABLE (b) 955 (951 `same` and 4 `rarer`), TABLE (a) 223, SPAN byte 43. For (b) I compared 40 drawn from the 951: all 40 have the same C but for the findings stamp. They time a program against itself.
- The bench's cells with an unmoved program (`R/six`, long texts): 11.4% (utf8), 2.9% (altwide), 8.1% (litrun), 4.2% (loglines) are outside 0.97 to 1.03, and 1.1%, 0, 0, 1.0% are above 1.08. Resampled through the design's rules, the false-STOP chance is, by set: (b) 1.00 / 0.37 / 0 / 1.00; (a) 0.94 / 0.14 / 0 / 0.91; SPAN 0.42 / 0.02 / 0 / 0.37. With the noise halved, the utf8 set still gives (b) 0.95 and (a) 0.49.
- "If a null cell is outside 0.97 to 1.03, the run has no verdict", with three nulls a file: about 42 nulls for SPAN and 96 or more for TABLE. Chance that at least one is outside: 0.70 to 1.00. At half the noise: 0 to 0.97.
- My own run by the design's protocol (9 alternating pairs, 20 ms) on this LOADED box: 37 of 165 nulls outside 0.97 to 1.03, one at 1.22; one `same` cell read 1.053. An upper bound only.
- The text does not say what follows a "no verdict": how often may the run be repeated?
Caveat: the bench compares two separate runs, so it is noisier than pairs.
Smallest fix: do not time a cell whose C is the same but for the stamp; re-read EVERY cell that would give row 4, whatever its first value; let the noise rule ask for a share of nulls (for example 95% inside) instead of all; name the number of repeats.

### VERDICT-3 The owner question understates the largest loss by half: about 400 times, not 200 and 280
CONFIRMED. Severity doc (the owner decides on it). Units SPAN and TABLE. "Questions for the owner", bullet "How large can it get?". New in rev 2. Blocks the QUESTION: yes, a text fix.
The bullet says "On text made of nothing but the new byte". The measured text is the byte and `~` in turn, so half of it. `kit.ins`, 1 MiB, N to S4 (or to TBb):
| pattern | half the byte | nothing but the byte |
|---|---:|---:|
| `(?<=status=)failed` on `=` | x201 | x403 |
| `(?<=key=)[a-z]+` on `=` | x207 | x414 |
| `café`, `-e utf8`, on `f` | x207 | x414 |
Fix: "about 400 times for either half".

### VERDICT-4 The owner question gives no frequency for the table half, nor for utf8, though one yes covers both
CONFIRMED. Severity doc. Unit TABLE most. Bullets "How often?" and "Leaning". Left in part from F7. Blocks the QUESTION: yes, a text fix.
- "How often?" gives only the lookbehind change in byte mode (25 of 255; holds on S4). Missing: SPAN under `-e utf8` with (b): 61 of 343 slower, mean x0.48 (same file set plus Russian and Japanese; most are tiny). And TABLE: (a) 445 of 1,280 words slower, 596 faster, mean x0.88; (b) 27 and 292, x0.74; ASCII patterns 20 of 171.
- So the yes is worth a different thing depending on `table-order`: with (a) it also accepts 17 languages slower. The question does not say that the two answers depend on each other.
- "the gains on real text are larger and more frequent than the losses" is false for (a) in those 17 languages (Lao, Thai, Sinhala, Georgian, Hebrew and so on).
- "at most 1 on any other real file" is true of the lane's four other files. JSON and HTML were not measured, and there the quote and `>` are the common bytes. On mine, up to 3 of 14 lose on a file: `(?<="kind":")compile` x12.0 on indented JSON (0.20 to 2.44 instructions a byte) and x3.2 on compact JSON; `(?<=<p>)The` x5.0 on HTML; `(?<=: )error` x2.6 on JSON.
Fix: add one line for the table, one for utf8, one JSON example, and "if you choose (a), this yes also covers its losses".

### VERDICT-5 The timing files are not all fixed in committed text, and ordinary landings void the run
CONFIRMED. Severity design. Unit all timed. "Files". New in rev 2. Blocks: no, but fix before the build.
- `cells.txt` prints hashes for 9 of the 32 language files of TABLE's population. The other 23 have none, nor have SPAN's utf8 population files `russian` and `japanese`.
- Those two are not Common Voice, as the text says: `spanreg.py` takes them from `tables.draw`, which reads the box's `/usr/share/locale/*.mo`. A system update changes them.
- `csource` is `src/gen/emit_dfa.c` and `english` is README.md, CONTRIBUTING.md and docs/guide/*.md, read from the lane's scratch tree N. Main's `emit_dfa.c` already hashes differently today (334b032c... against 98723138...). A build that reads main voids its run by the text's own rule.
- The hash printed is its first 16 digits, though the text says sha256.
Fix: take the repo files with `git show` at a named commit; hash all 32 language files, the word lists and the two others; replace the .mo texts with Common Voice.

### VERDICT-6 "The utf8 run under (b) reads the same on these files" covers two files that were not run
CONFIRMED. Severity doc. Unit SPAN. "Cost by regime", the line under the first table. New in rev 2. Blocks: no.
The table has seven files. `spanreg.py` removes `random` and `randprint` when the encoding is not byte, and `realsum.txt` has no such utf8 rows. D186 addendum 2 asks each choice row for a random-like regime; for SPAN under utf8 the only one is the named cell `(?<=ab)c` on random printable, x1.06. Also undisclosed: four movers (`(?<=ab)(?<!b)c`, `\b(?<=bc)d`, `(?<=abc)(?<!c)d`, `(?m)(?<=\n[ab])$[ab]+?`) are dropped from all these counts because they cost under 0.001 instruction a byte.
Fix: say "on the first five files", run the two, and name the dropped four.

### VERDICT-7 The same-byte loss is still not in the owner question
CONFIRMED. Severity doc. Unit SPAN. Left from F7. Blocks: no.
`(?<=Content-Length: )\d` on text full of its near miss keeps its byte and loses x1.14 in byte mode (x1.27 under utf8, regsum.txt). The question is only about "the byte it newly looks for", yet row 7 sends this cell to it and a yes lets it pass. Rev 1's example `(?<=a)a(\w)\1` is cured: its C is N's. One clause is enough.

## Prior findings

- F5: fixed. Real files, computed classes, and the counted losses are consistent with the prediction's cells; what remains is VERDICT-1 (the predicted row).
- F6: fixed in part. All five crafted classes and both encodings are printed and match regsum.txt; the utf8 random files are claimed but not run (VERDICT-6).
- F7: fixed in part. The key=value and non-English examples are there; size, table and utf8 frequency, and the same-byte loss are not right or not there (VERDICT-3, 4, 7).
- F9: fixed in part. Classes, order, thresholds, repeats and population are numbers now; the owner row still has no size limit (VERDICT-1), the noise rules cannot be met (VERDICT-2), the files are not all pinned (VERDICT-5).

## PROBED-AND-HELD

- Text against `verdict2.py`: my implementation, written from the text before opening the script, agrees on 200,000 of 200,000 random outcomes, all of rows 3 to 8 reached, borders 5%, a tenth of O, 1.05 and x5 included. One reading had to be chosen: row 3's "real" means a NAMED cell on a real file; the text should say so. Rows 1 and 2 by the lane's drill.
- Row 5 on the real population, by counts: all 72 old-dense cells of (a) and all 67 of (b) gain x5. No surprise STOP there. Row 4: 0 unexplained losses in (a), (b) and SPAN.
- S3 against S4: 42 of 42 byte movers, 39 of 39 (b), 40 of 40 (a), and all 13 / 14 / 14 everyday patterns emit the same C on S3 and S4; the two others equal N on S4. So the real-file and crafted counts hold on the final build. 25 of 255 and x0.40 reproduced from the tsv.
- Times against counts, SPAN byte, 165 real-file cells, loaded box: mean x0.37 by time, x0.40 by count; 15 lose by time, 14 by count; all 3 old-dense cells gain more than x5 in time; 0 of 103 rarer cells lose. Dense-byte losses are somewhat larger in time (x1.58 for a counted x1.30). memchr does not hide a loss here.
- My own text and patterns: 45 lookbehinds, 10 files (Common Voice English, Python, syslog, compact and indented JSON, CSV, query strings, web requests, HTML, logfmt; the last two partly generated) and 5 language files for utf8. Byte: 200 cells, 14 lose, mean x0.30. utf8 with (b): 420 cells, 28 lose, mean x0.35, worst x7.6 (`(?<=ü)r` on Russian, 0.09 to 0.71 instruction a byte). Match counts and spans agree in every cell. In every losing cell the new byte is commoner than the old: "in every loss counted on real text" holds. SPAN's gain is at least as good as the design says.
- `(?<=\$)\d+`, `(?<=@)\w+`, `(?<="name": ")[^"]+`, `(?<=href=")[^"]+` do not move.
- The owner's quotation is word for word D212 addendum 6, and "a precedent, not a standing yes" is a fair reading. An owner-approved exception is what D186 asks for.

## Not checked

- Timing on a quiet box; 90 of the 255 real-file cells (time limit), any utf8 or TABLE time.
- Table content, growth, answers beyond the span hashes above. No hybrid was timed or counted here, and neither named table has a hybrid cell, though 6 hybrids move by `no-landmark`.

## End

CRITIC COMPLETE
