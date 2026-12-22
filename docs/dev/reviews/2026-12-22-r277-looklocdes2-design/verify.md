# verify: review r277, looklocdes2-design

## Verdicts

Scripts and texts are in `verify/` (`v3.out` holds the 12 non-Latin languages; `v3.tsv` was overwritten by the German and Polish run). All patterns, words and texts are mine unless a line says otherwise. Counts are `instructions:u`.

### 1. SOUND-2: HOLDS. Doc, linear. The fix is right and the smallest.
- `(?<=id=)up[a-z ]*,` on `id=up ` for 1 MiB: N searches 0x70, then 0x2C, and stops: 2.0 M. S4 has one search left (0x3D): 419.4 M. Same for `(?<=k=)to[a-z= ]*,`. With `;`, `#` or `!` as the last byte the test stays and nothing is lost.
- **Not superlinear in a find-all.** Four patterns, five text shapes (no match; matches then none; many matches; matches with dead stretches; the comma only at the end), at 16, 64 and 256 KiB: instructions a byte are flat on both sides. The lost test costs only in the search that finds nothing, and a find-all has one of those. Worst with matches present: 27.8 to 36.5 a byte.
- **Size told to the owner:** x211 lies near "about 200" and inside VERDICT-3's corrected 400. The *cause* is not covered: here the loss comes from a dropped test, not only from the denser byte. The text fix is needed.

### 2. SOUND-3 HOLDS. SOUND-4 HOLDS.
- SOUND-3: `rs_holds` reaches `return b < 0` only with `!c->whole_len`. `rs_no_landmark` (span2.diff) has then already answered yes for an empty set, because its loop finds no member. Dead branch.
- SOUND-4: `(?<==)strategy(\w)\1` on `=`: 8,185 loads to 73,647, x9.0. `(?<=q)abcdefghijkl(\w)\1` on `q`: x9.0. `(?<==)abcd(\w)\1`: x5.0. All linear. "Up to x3" is wrong; say x9.

### 3. TABLE-7: PARTLY. The direction holds; "about twice as fast" for long words does not.
Own draw: 12 non-Latin languages, seed 4711, shuffled lines, 263 words, own text. (a) against no table, lose / gain:

| kind | n | (a) | (b) |
|---|---:|---|---|
| short (2 to 4 characters) | 96 | x1.24, 44 / 29 | x1.00, 0 / 0 |
| middle (4 to 7) | 60 | x1.23, 26 / 26 | x1.00 |
| long (8 or more) | 66 | **x0.90**, 23 / 34 | x1.00 |
| two-word phrases | 41 | x0.48, 10 / 25 | x0.71, 1 / 8 |

- The critic's x0.53 for long words did not repeat. Long words still lose in Thai (x5.08), Hindi (x1.19), Greek (x1.14), Russian (x1.10) and Arabic (x1.04). The gain is Tamil, Japanese, Amharic, Hebrew. Short words gain in Hindi, Tamil, Korean, Arabic, Russian.
- **The design's own evidence shows the same trend**, `tab_cv.tsv`, non-Latin: 2 to 3 characters x1.55 (100 lose, 45 gain); 4 to 5 x1.22; 6 to 7 x1.19; 8 to 10 **x0.99** (58, 89). The critic's "6 to 10 about x1.10" agrees.
- **The tie on the mean:** on non-Latin text alone, over all four kinds: (a) about x0.98, (b) about x0.95. In German both are the same in every kind; in Polish they differ in one kind (x1.41, x1.46). So the tie holds on this draw too. It is a tie of unlike things: (a) is large wins and large losses, (b) mostly no change.
- The mean depends on (1) word length, (2) the share of phrases and other patterns with a space or ASCII in them, (3) which languages, Thai and Lao above all, (4) distinct words or words by use.
- Better fix than the critic's: "Outside Latin letters, (a) makes short words slower by about a quarter on average; long words come out about even to twice as fast, depending on the language; phrases gain under both, more under (a). The averages depend on the words drawn." Severity: a text fix, as filed.

### 4. TABLE-10: HOLDS, and it is more common than filed.
- 45 drawn non-ASCII words each in Czech, Polish, Turkish and Portuguese, `(?i)`, no table against (b): 148 move, 77 lose, and **32 of the 77 lose while the new pair is no commoner** (cs 9, pl 12, tr 8, pt 3). `(?i)poprawić` C4 2.46% to P/p 2.06%, x1.75. `(?i)görebilir` C3 2.85% to B/b 2.49%, x1.81. `(?i)Přijď` x1.71.
- Class "rarer" plus a loss is row 4, STOP. By the text it fires only if such a cell is timed. No named cell and no population word is of this kind today, so the run as designed would not stop. The sentence "in every loss the new byte was commoner" is false, and it is in the owner's question.
- **SPAN: not the same.** Row 8's second half refuses a trade from one byte to a pair. 10 lookbehinds with a caseless letter, byte and (b): 5 of 20 compiles move, all by `no-landmark`, where nothing was searched before, and all gain. (That row skips row 8, but there is no search to lose.)
- Fix: limit the sentence, and make "one byte to a pair" a class of its own that goes to the owner's row, not to STOP. Naming the cell alone would make the run stop.

### 5. TABLE-6: HOLDS.
- `\b[a-y]{10}\b` and `\b[a-z]{12}\b`, `-e utf8`: no shift table without rates; `_sh[256]` with (a) and with (b). The only macro that differs is `FINDINGS`. 19.2 to 4.8 and 16.9 to 4.1 instructions a byte.
- `(?<!\w)[a-p]{8}(?!\w)` stays off under both tables and is on in byte mode: 15.8 against 3.1. So the 3.6 times scale also keeps a gain away.
- It is a gain, so it blocks nothing. The trigger in the text ("a loss on a pattern whose stamp shows one") can never fire for HORS_MIN. The fix is right.

### 6. TABLE-1, TABLE-2, TABLE-8: the numbers HOLD, two small corrections.
- TABLE-1, own reader of the store, long texts: `utf8` 20 patterns, x0.78; `litrun` 243 cells, 82 slower, 12 faster, x2.37, worst x302.6; `loglines` 36 cells, 0 slower, 29 faster, x0.26; `altwide` two forms, x0.96 and x0.97. Correction: "9 patterns of 28" and "3 of 22" count forms. It is 9 of 14 patterns and 3 of 11. `litrun`'s texts are made of near misses, so say so beside the x2.37.
- TABLE-2: 17 harmed under (a), of which ar 0.80, el 0.89, pl 0.86, vi 0.56 have a mean under 1; 13 have a mean above 1. (b): Polish only, x0.91; none above 1.
- TABLE-8: `(?i)москва` timed x18.34 on the Chinese-Japanese text, x2.87 Latin, x1.83 ASCII; x0.09 on Cyrillic. `ruci` (a): 5 gain, 14 even, 1 loses (x1.05), x0.61. All as filed.

### 7. VERDICT-1: HOLDS. Severity as filed; the proposed number needs care.
- Order of the build, 3: "Needs `dense-in-new-byte`"; 4: "Needs `table-order` and `dense-in-new-byte`". Row 7: "any cell loses, **and** `dense-in-new-byte` is not answered yes". Timing comes after the build. So row 7 cannot fire, unless a build went ahead without the answer, which the order forbids. "All four are row 7" is what `verdict2.py` prints with `answered=False`; at timing time it is row 8.
- After a yes, no size of a single loss stops the unit. Row 4 looks at the class, not the size. The only other brake is row 6, the population's mean, and the crafted and named cells are not in it.
- The smallest fix is right in kind. But "any crafted `same` loss above 1.3" sits next to a predicted 1.27, and times run a little above counts on dense text, so it could fire on the predicted value. Use one rule, time ratio above 1.5 times the counted one.

### 8. VERDICT-2: HOLDS on the bench's noise; unproven for the paired protocol. Severity as filed for TABLE, lower for SPAN.
- Bench cells with an unmoved program, long texts: outside 0.97 to 1.03 11.4 / 8.1 / 4.2 / 2.9% (utf8, litrun, loglines, altwide); above 1.08 1.1 / 0 / 1.0 / 0%.
- Resampled through the text's rules, false STOP for 43 (SPAN) / 223 ((a)) / 955 ((b)) cells: utf8 0.41 / 0.94 / 1.00; loglines 0.37 / 0.91 / 1.00; the other two 0. At half the noise: utf8 0.11 / 0.45 / 0.92, the rest 0.
- "No verdict" with 42 / 96 nulls: 0.70 to 1.00 at full noise; at half 0 to 0.97.
- **Where each rule becomes unsafe** (normal noise, s = spread of one 9-pair median): the null rule fails 1 run in 10 at s = 1.0% with 42 nulls, 7 in 10 at 1.2% with 96. The false STOP starts at about s = 2.0% for (b), 2.5% for (a) and SPAN. So the null rule breaks first, and real noise with rare large outliers breaks row 4 earlier than this model says.
- **The population is to be timed whole.** "Population (row 6 ...): TABLE, the 1,280 drawn words on their own language's file", "A cell is the median of 9 before/after pairs". Nothing in the text allows a sample. At 20 ms a run that is only about 8 minutes, so cost is no objection. The text can be read as "row 4 is for the named cells only", but its prediction says "Row 4 finds no cell in the whole population of either unit", and `verdict2.py` applies it to `pop` cells.
- 951 of (b)'s 1,280 cells keep their pick; of 25 I drew, 25 have the same C but for the stamp.
- **The fix can be smaller.** Re-reading every cell that would give row 4 brings the false STOP to 0.007 / 0.036 / 0.14 at worst. Add "a cell whose C is the same but for the stamp is not timed" and (b)'s part is gone too. The null rule needs its own change (a share of nulls).

### 9. VERDICT-3: HOLDS for both halves.
1 MiB. `(?<=id=)up[a-z]+` on `=`: 1.98 to 797.7 M, x403; on `=~`: x202. `fée` on `f`: x393 with (a) and (b); on `f~`: x196. `père` on `p`: x393. "About 400 times for either half" is right. The text's x277 is `(?<=é)e` on `é~`, where a third of the bytes are the new one.

### 10. VERDICT-4: HOLDS, and stronger on a real file.
- Real JSON, this repo's `docs/dev/optloop/wf/wf_census.json`, first 1 MB, byte mode, 8 everyday lookbehinds, all move: **7 of 8 lose**. `(?<="engine": ")vm` x45.8 (0.11 to 4.93), `(?<="kind": ")compile` x14.6, `(?<="type": ")word` x13.1, `(?<=": )true` x9.1, `(?<="status": ")failed` x6.4, `(?<=: ")both` x5.9, `(?<=: )false` x1.8. One gains: `(?<="name": ")[a-z]+` x0.49. The quote is 12.8% of the file. None of the eight has a match there, so this is the search that finds nothing.
- Generated JSON, HTML and CSV, 13 patterns, 9 move: 3, 3 and 2 lose. HTML: `(?<=<td>)The` x2.69, `(?<=<b>)Price` x2.59.
- "At most 1 on any other real file" is true of the four files measured, and misleading: JSON is a common subject, and there the losses are the rule. This is the strongest argument against "the gains on real text are larger and more frequent". **I would raise it: the owner should see a JSON line before he answers.**
- The dependence on `table-order` and the missing table and utf8 figures: read, true.

### 11. VERDICT-5: HOLDS, one detail corrected.
- `cells.txt` has 24 FILE lines, 9 of them Common Voice; 23 of the 32 languages have no hash. Hashes are 16 digits.
- `spanreg.py:17` takes `russian` and `japanese` from `T.draw`, which reads `/usr/share/locale/*/LC_MESSAGES/*.mo` (`tables.py`, `LOC`).
- Main's `emit_dfa.c` is 334b032c754f4f1a (1,045,268 bytes). The `csource` file is the first 1 MiB of tree N's, 98723138ccc6bb3c; N's whole file is cfe1bf09ff1e797d (1,055,287 bytes). So the hash is of a cut, not of the file, but the point stands: main's file gives another hash, and SPAN itself will edit that file.

### 12. READYRS-1, 3, 4, 6: all HOLD.
- **READYRS-1.** `PCREC_FIRST_ROW` returns the last row untested (`internal.h:548`). `RB_ROW_SCAN` tests every row, skips `arm & restored`, and gives the row count when none holds; its comment says "A table holds no CATCH-ALL row". Four uses, each with its default after the scan. **A builder cannot do commit (a) from the text without a choice the text leaves open:** a second policy in the shared walker, or a fallback row in each of four tables, which that comment forbids for a table with arms. The answer exists in register row 19 ("one walker parameterised by fallback policy, LAST-ROW-UNTESTED or NONE"), so one sentence is enough. The note's "the row's fallback-row check comes due with them" is not in the design. I would not call it a wrong-pick risk: the identity sweep would catch it.
- **READYRS-3.** No mechanism is named. `PCREC_CAND_TRACE_REC` is compiled out without `-DPCREC_CAND_TRACE`; run_facts_checks.sh has only `pcrec` and `pcrec-harness`; a lever needs a `harness_levers.def` row. Either works; the text must pick one.
- **READYRS-4.** The only core test that seals facts is `product_check.c:1886`, E1 only. No core test calls `pcrec_facts_seal_e2`. With `fit` unset the guard's first condition is false, so the check would pass without the guard, or fail for want of an error, depending on how it is written. Say which fit to set.
- **READYRS-6.** S3677's AFTER is `return !w->fwd_reentry || ...`; RM deletes the field, so the plant no longer compiles. The design does say S3677 must be re-aimed and that `[SABAFTER]` is red until then; only the new text is missing. The proposed test of `w->cx->opt->engine` compiles in principle (`RbWalk` has `cx`), and the plant's witness runs with `--engine=vm`. Not built. Minor.

### 13. READYT-4 and READYT-5: both HOLD.
- **READYT-4**, own bundles `vplain` (serves byte only) and `vinc` (the same with `include <default>`), `grün`, `-e utf8`, on TBa and TBb. Same C and same stamp for both: `default:dfd2...` / `default:6811...`; with the switch, `none` for both. By `rxt_find.c:278-287` `vinc` gets no STOP_DEFAULT link, so the design's rule prints the note for `vplain` and not for `vinc`. With the switch, `vinc` then has no rates and no word about it: that is the real gap. Without the switch, silence for `vinc` can be defended, because the caller named the default. The prototype prints the note in all cases, and still in the old words.
  Smallest fix: with the switch on, the note counts every built-in default link as not answering. The other half is a choice; the text should state it.
- **READYT-5.** `default.rxt` has one `freq` line (line 54), and the text says the generator "refuses a file that does not hold exactly two". So the first run refuses. The property check has no suite in the text; the digest pin has no place. Both are text fixes.

### 14. Contradictions
- **TABLE-7 against its own "about twice as fast":** my draw gives x0.90 for long words, not x0.53. Use the wording under item 3.
- **TABLE-10 against VERDICT's "Row 4: 0 unexplained losses in (a), (b) and SPAN":** no contradiction. VERDICT read the design's population, which has no caseless word.
- **VERDICT-4 against VERDICT's held line "SPAN's gain is at least as good as the design says":** true on its texts, false on the real JSON above (7 of 8 lose).
- **SOUND-2 against VERDICT's "in every losing cell the new byte is commoner":** both hold. In SOUND-2's cell the byte is commoner too, but most of the loss is the dropped test.
- **VERDICT-1 and VERDICT-2 together:** after a yes, noise can stop a good unit while a real loss of any size passes. Fix both in one edit of the verdict table.
- No held claim about answers was contradicted; my only answer check was equal match counts and span hashes over the three arms in item 3's 263 non-Latin and the German and Polish cells.

### Not verified
- READYT-1, READYT-2, READYRS-2 and SOUND-1: settled elsewhere. READYRS-5, 7, 8, 9, READYT-3, 6, TABLE-3, 4, 5, 9, VERDICT-6, 7: not asked, not read closely.
- Times: none run. The noise of the paired protocol on a quiet box is unknown; a null run would settle item 8.
- Table (b) on Lao, Burmese, Khmer, Persian, Urdu, Sinhala, Telugu, Marathi: not in my draw.

## End

VERIFY COMPLETE
