# CRITIC PERF: looklocdes-design (r275)

## Findings

### PERF-1 The design's own counts already give SPAN the verdict STOP, but it predicts "to the owner, then GO"
CONFIRMED. Severity: design (the go would be asked on a wrong prediction). Unit SPAN. Section "Timing verdicts", look_locate.md:355, 364-365, 374-375, 252.
- The fourth verdict row says: any "common" cell over x1.05 is STOP. No "at risk" class exists in that row.
- The design's own counts for two of its three "common" cells: `(?<=ab)c` English x1.06 and `(?<=ab)(?i:cdef)` English x3.80 (`reg2_byte.log`, first line; u30 x3.87). Feeding these to `verdict_drill.py` returns "STOP a common text loses".
- The predicted range of `(?<=ab)(?i:cdef)` is printed as "0.8 to 1.5" (line 364) while line 258 reports x3.8 for the same cell and text. No argument is given for time being 2.5 times kinder than the count.
- Goal 3 (line 18, "no more than 5% worse on common text") is likewise missed by the design's own table: 8 of 30.
Fix: state the predicted verdict as STOP on today's evidence, or change row 9 now (real text reads better: PERF-9), or ask the owner for the common-text loss too. Print x3.8 as the prediction.

### PERF-2 A whole measured text class was dropped from "Cost by regime": lookbehind present, match absent
CONFIRMED. Severity: design/doc. Unit SPAN. Section "Cost by regime", look_locate.md:246-259. Source `reg2_byte.log` lines "LB-only" and "CONS-only", `regS2_byte.pkl`, `regS2_u30.pkl`.
- `reg.py` measured five texts. The table prints three. The two missing ones, byte mode:
  - byte changes, LB-only (text = the lookbehind's bytes + `~`): 30 patterns, 6 better, 1 same, 23 WORSE, median x128, max x233.
  - byte changes, CONS-only: 29 patterns, 24 better, 4 same, 1 worse: `(?<=ab)c|(?<=ca)b` x5.02 (18.9 M to 94.7 M).
  - byte stays, LB-only: `(?<=Content-Length: )\d` x1.14 (u30: x1.27), `(?<=a)a(\w)\1` x2.18.
  - byte stays, CONS-only: 3 worse, max x1.61.
- The text says "Texts are ..." and never says two were left out. LB-only is the realistic loss: a key that is frequent and a value that is not (`key=` lines).
- The utf8 run (`reg2_u30.log`) is not reported at all, though it was made.
Fix: print all five classes for both encodings.

### PERF-3 TABLE makes half of ordinary Russian words slower on ordinary Russian text; no non-Latin script is measured or mentioned
CONFIRMED. Severity: speed + owner question. Unit TABLE. Sections TABLE "What moves" (131-141), verdict cells 369-372, question 400-401.
Command: `R/PERF/pool.py` (18 Cyrillic and 10 CJK words drawn with a fixed seed from the bench's own `pool_cyr.tsv` / `pool_cjk.tsv`; trees M:utf8 vs M:u30; find-all over 1 MiB; text = the bench's generator and a hand-written Russian / Japanese paragraph repeated).
- Russian, 18 words: 9 slower, 5 faster, 4 same, on both texts. Median x1.13 and x1.10. Max x11.7 (`наконец`; x8.95 on the bench text), `ночь` x6.2, `глаз` x4.0. Six more hand-picked: ALL slower, `который` x5.9, `сегодня` x4.9, `(?<=в )городе` x1.51.
- CJK, 10 words: 2 slower, 4 faster, 4 same, median x1.00; `東京` x2.2, `文化` x1.94.
- Cause: `emit` searches 0xBE for most of them (stamps: 0xB9 -> 0xBE in `который`). D0 BE is `о`, the commonest Russian letter. In the table the bytes 84..BF differ only by how many code points are ASSIGNED: 0xBE is 0.88%, 0xB9 0.89%, 0xB0 1.73%. The order among them says nothing about any script's text, so "strictly the rarest" is a coin toss there, and today's "rightmost byte" is a word ending, which is often better.
- So this is not a text "full of" the byte by accident. It is the script's own prose. The owner is only shown `é`-dense text.
- The rule and the 30% are ruled ([UTF8-RATE]); this does not argue them. It argues that the design must report the cost.
Fix: add Cyrillic and CJK prose cells to the regime table, the verdict cells and the question. A cheap shape to consider: among non-ASCII bytes, rates closer than some factor count as a tie and keep today's rightmost pick.

### PERF-4 The owner question shows a favourable, artificial loss and leaves out three kinds of loss
CONFIRMED. Severity: design (a yes would not cover what ships). All units. Section "Questions for the owner", 396-406.
What a yes/no needs and does not get:
- (a) Typical SPAN loss: a key that is common and a value that is not. `(?<=status=)failed` on `key=value` log lines (16% of lines match): x3.18 instructions, x2.5 to x3.9 cycles; per line x1.97. `(?<=user=)\w+`: x5.3 on HTTP headers, x2.5 on HTML (neither text holds `user=`). Reason: SPAN picks `=`, which the byte prior rates rare (0.33%), and key=value text has 7 per line. This is the main everyday use of a lookbehind. The question shows `(?<=qz)e` on text full of `z`, which reads as contrived.
- (b) Common-text losses (8 of 30 on the design's sentence, one x3.8): not in the question, though D186 needs an owner exception for them or a narrowed row.
- (c) Same-byte losses: `(?<=a)a(\w)\1` x2.2 is in the table, but it is not dense-in-a-NEW-byte, so "yes" does not cover it.
- (d) TABLE on Russian prose (PERF-3).
- "The loss is bounded: the search stays linear" says no quadratic growth. It does not bound the factor, which is what the owner would read. Seen: x329 (instructions, `(?:(?<=xw)a|(?<=yw)b)cd`), x546 M / 2 M = x273 in the design's own example. State "up to about x330 seen, per byte cost still constant".
- The gain should be told honestly too: over 9 everyday lookbehinds on 9 realistic texts (81 cells, byte mode) 56 are faster, 18 slower, 7 even (`R/PERF/sum.py`). That is a better basis for his yes than the present examples.
Fix: replace the examples by `(?<=status=)failed` on log lines and one Russian word, add (b) and (c) as separate lines, reword the bound.

### PERF-5 The verdict table lets a cell be classed after the data, and the class decides STOP or GO
CONFIRMED. Severity: design. All units. 345-372. Drill: `R/PERF/vd.py` (my version from the text, and theirs).
- "Common" and "dense in the newly picked byte" are not defined by a test. `(?<=status=)failed` on `key=value` text at x2.5 is both. Classed common: STOP. Classed dense: to the owner, then GO. Same for Russian prose under TABLE. "French text", "English" and "English log" name no file.
- No size limit on the dense class: after a yes, x1.06 and x300 both give GO.
- No "same byte" class. A x2.2 same-byte loss put in under its own regime name returns "OWNER ... new-byte", then GO: it is silently ignored, in the text and in the drill.
Fix: define the class by a number computed from the text before timing (share of the newly picked byte against the old one), pin each cell's text file, add a same-byte row (a loss over 5% is STOP), and print the worst factor in the owner row.

### PERF-6 No noise rule, and single cells decide
CONFIRMED. Severity: design. All units. 347-358.
- Repeats, interleaving, min or median, and what is timed (whole-buffer find-all, first match, per line) are not stated anywhere in the document. With no rule, one RM cell at 1.06 stops RM, an answer-identical unit whose C is the same bytes, so any RM reading over 5% IS noise.
- `(?<=ab)c` is predicted at 1.00 to 1.08 against a limit of 1.05: a coin toss by design.
- "Fewer than half the cells" is applied to one dense-old cell per unit. x0.25 on that one cell is STOP. "Half" and "x5" have no argument; the design's data would support them (28 of 29 gain far more than x5) and should be cited.
Fix: state repeats and a re-read rule for any cell inside twice the noise, more than one cell per class, or drop RM timing (its C is byte-identical).

### PERF-7 Cells missing: VM, utf8 for SPAN, random-like text, same byte, short subjects, many matches
CONFIRMED (by reading the cell list, 360-372). Severity: design. SPAN and TABLE.
- 15 of SPAN's 55 movers are VM patterns by row 6 (`no-scan`). No timed cell is a VM pattern. No SPAN cell is `-e utf8` with the table (53 movers).
- D186 addendum 2 makes it a condition: "every choice row's D186 evidence includes a random-like regime". SPAN is a choice change with new rows. The document has no random-like text at all.
- No cell for `no-landmark` (row 7), the row with the realistic losers of PERF-4.
- TABLE has one pattern for three of its four regimes.
Fix: add one cell each: a VM mover, a u30 mover, random bytes, `(?<=user=)\w+` on key=value text, a short-line subject. My counts say random bytes and the VM pass (see PROBED-AND-HELD), so this costs little.

### PERF-8 TABLE's flagship prediction and "ASCII never loses" are not safe
CONFIRMED. Severity: speed/doc. Unit TABLE. 19, 369, 372.
- `(?<=é)e`, French, predicted under 0.5. Find-all counts, M:utf8 vs M:u30: x0.83 (cycles x0.48) on a French paragraph; x1.38 (cycles x1.39) on the bench's Latin text (772 matches). It searches 0xC3 (195), the lead byte shared by every accented French letter, which is what goal 4 says it will not do.
- ASCII, 14 ordinary patterns on 8 realistic ASCII texts (112 cells): 60 faster, 11 slower, max x4.0. `x86_64` x1.47 on English docs (it searches `x`, was `4`); `status=5\d\d` x2.56 on key=value logs, x2.7 on C source; `key` x4.0 on CSV; the design's own `foo[a-z]+bar` x1.18 on C source and x27 on hex digits. Goal 4's "no loss over 5% on ASCII text" and "at most 1.00" hold for the one chosen cell only.
Fix: word goal 4 as what the prior can promise; add `x86_64` English and one log cell; correct the French prediction and say which search (first match or find-all).

### PERF-9 "English-like" is one 70-byte sentence, and it misleads in both directions
CONFIRMED. Severity: design. SPAN. 246-258, 364-365.
- The sentence has one `b` and no `f`, so it alone makes `(?<=ab)(?i:cdef)` x3.8 and `(?<=ab)c` x1.06. On 0.8 MB of real English (the repo's guide and docs) the same two read x0.49 and x0.49; on C source x0.38 and x0.44; on logs x0.58 and x0.58.
- "2 M both ways" for `(?<=qz)e` means both bytes are absent from that sentence, so nothing was measured.
Consequence: with the sentence as the timing text SPAN is stopped for a loss real text does not show (PERF-1); with real text the at-risk cells pass and the key=value cells are the ones to watch.
Fix: re-count the regime table on real files and pin those files as the timing texts.

## PROBED-AND-HELD
- The printed regime rows equal `reg2_byte.log` on every number checked (ENGLISH, NEW-dense, OLD-dense for "byte changes"; ENGLISH, NEW-dense for "byte stays"). The defect is omission (PERF-2), not a wrong number.
- Row 6 on the VM gains on real text: 4 patterns, 11 texts, 44 cells, 0 slower in instructions (max x0.65). `((?<=qz)e)\1` x0.01 to x0.20. Texts are 1 MiB; no short witnesses were searched for.
- Random bytes and random printable text, SPAN: 9 patterns, 18 cells, worst x1.05 instructions.
- Short subjects (one search per line, lines of about 60 bytes), SPAN: English 9 patterns, 0 slower. `key=value` lines do lose (PERF-4).
- `verdict_drill.py` agrees with the text on 13 of my 14 outcomes. The one difference: RM at x0.951 is STOP in the drill (1/1.05 = 0.952) and GO by the text's "5% either way". Trivial; pick one.
- Match counts equal before and after in every cell I ran.

## Not checked
- Real timing. Mine are user-mode instruction counts, with cycles as the minimum of 3 to 7 runs on a shared box: signs only.
- Subjects under 60 bytes; SPAN under u30 on realistic text; TABLE and SPAN in one binary (none exists); Greek, Arabic, Hebrew, Korean.
- Patterns were hand-picked except the 28 pool words and the design's own mover list. Counts of "slower" cells are not corpus rates.

## End
CRITIC COMPLETE
