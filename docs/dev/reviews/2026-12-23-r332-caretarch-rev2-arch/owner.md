# owner, r332 caretarch-rev2

## Status of prior ids

- F8: PARTLY. Lines 272-275 now carry every figure main ruled (largest over all texts, median, over 1.25 and 2, dearer on ordinary text, size). The largest and the description of the losing texts do not hold outside the probe set (owner-1, owner-2).
- F9: FIXED. Line 276 "A public option keeps today's search for a pattern"; S20 adds deny, trace record and listing row; "The switch (S20)" names D195.
- F10: FIXED. "`line-start` keeps today's scan, and a pattern leaves the row only where U-B's rule shows no loss"; the U-B numbers are in the table of (b), and `line-start-go` holds the later question.
- F32: FIXED as ruled: price.py takes `sorted(...)` over ALL census texts and seeds by pattern. Residual is what the text family omits (owner-1).


## Findings

Commands: `R/owner/run.sh NAME PATTERN ENC` is a loop over R/kit/cmp2.sh and its `cmp find P U S N`; q1.sh to q4.sh hold the patterns and texts. Every ratio is NEW/OLD instructions, find-all, byte unless said.

### owner-1 CONFIRMED, speed: "the largest is 3.00 times" is the largest of the probe set, and is beaten easily
Line 273-274. Ordinary-looking patterns of my own (none is in the 54), 8 KiB, same answers in both compilers:

| pattern | text | ratio |
|---|---|---|
| `(?:^|\n)\s*(?:\n|$)` | newlines | **4.77** (4.78 at 256 KiB; 4.28 at 100 bytes; 2.64 at 10) |
| `(?:^|\s)(?:\w+\s)+` | `aa ` repeated | 4.03 |
| `(?:^|\W)\w+(?:\W|$)` | one long word | 3.90 (3.91 at 256 KiB) |
| `(?:^|,)(?:ab)+` | `ab` repeated | 3.76 |
| `(?s)(?:^|,).*` | `,a` repeated, 256 KiB | 3.56 |

price.py measures census.py's texts, which always have an EMPTY prefix (`return [(b"", u, s) ...]`), so "a start, then a long run" was not asked of a pattern with a required start; and only 54 patterns, mostly without a long repeat, were asked. On corpus patterns I did not beat 3.00.
Fix: say the figures are the worst text FOUND for these 54, and give 4.8 for a pattern outside the list.

### owner-2 CONFIRMED, speed: the loss is not confined to "texts packed with matches or near-matches"
(i) The note's own 3.00 is ONE match: `\x00|^\s*$` on 8 KiB of blanks gives m=1, 90,276 to 270,585. The cause fits a long match read twice (forward for the end, back for the start); likewise 2.00 on `(?:^|\s)#\w+` with one long tag.
(ii) For field and word patterns, dense matches ARE the everyday text (`cmp file`, 256 KiB; R/owner/csv.py makes the CSV and the log):

| pattern | documentation | CSV | log |
|---|---|---|---|
| `(?:^|,)[^,\n]*` | 1.11 | **1.84** | 0.30 |
| `(?:^|\W)\w+(?:\W|$)` | 1.86 | 2.03 | 2.07 |
| `(?:^|\s)(?:\w+\s)+` | 1.59 | 0.68 | 0.93 |
| `(?:^|\s)\S+(?=\s|$)` | 1.32 | 1.39 | 1.35 |

So "Five of the 54 do more, at most 1.22 times" is true of the 54 and not of ordinary text in general.
Fix: "It loses where matches are dense or long, because each match is read twice; for some patterns, such as CSV fields, that is everyday text."

### owner-3 CONFIRMED, design: the owner's ruling is quoted in half
Line 277. Recorded words (S/docs/design/plan_row_bodies/ARCH-STEP.md:144; also dense_hit_arch.md:34): "It's closer to "no existing regex should get slower" with the caveat that in practice a few percentage on rare forms was ok **and a turn off option was allowed. Plus, it was fully acceptable if default off**". Three allowances. The question quotes the first, says the change exceeds it, and never says the second covers it (the note's own line 36 does) nor that the third is a choice he has.
Fix: quote through "a turn off option was allowed", say the change rests on it, and offer "shipped switched off".

### owner-4 CONFIRMED, doc: the reason given against choosing by a sample does not follow
Line 276: "Looking at a sample of the text would not choose for you: the loss depends on how dense the matches are." A sample could show how dense matches are. The true reason is that pcrec's sample tool counts bytes (T0/analyze/CLAUDE.md:32, "the analyzer counts `freq` only, what the compiler reads"), not matches.
Fix: "pcrec cannot tell how often a pattern will match."

### owner-5 CONFIRMED, doc: facts he would want are absent
What "no" means (nothing changes); that the user must know the option exists; why it loses (two reads); that the answers do not change. "of any length" was measured at 8, 64 and 256 KiB only: the example is a flat 2.52 from 5 bytes to 256 KiB, but `\x00|^\s*$` is 1.59 at 1 byte, 2.09 at 10, 2.80 at 100, 3.00 at 8 KiB. "28 of 54 do more than 1.25 times, 9 more than twice" can be read as 28 + 9; the 9 are among the 28.
Not for him, but open in the design list: `--engine=dfa` refusing a pattern accepted today, and the utf8 ModSecurity rule losing its match-here machine.

### Corrected text, in full (1834 characters; the present one 1,844)

- **`worst-text`: may patterns with `^` on only some branches change to the one-pass search, with a switch to go back?**
  - TODAY. For `(?:^|\s)foo(?:\s|$)` pcrec tries a match at every position in turn. Most other patterns are searched in one pass: forward to where a match ends, then back to where it starts.
  - THE CHANGE. These patterns get the one-pass search too. Patterns with `^` at the front of every branch keep today's code. The answers are the same.
  - HOW MANY. 54 patterns of our tests and realistic list, one of them realistic (a ModSecurity rule).
  - IT WINS where matches are few. On 256 KiB of our documentation the median pattern does 0.38 of today's work, the example an eighth; five of the 54 do more, at most 1.22 times. Some searches whose time grows with the SQUARE of the text no longer do.
  - IT LOSES where matches are dense or long, because each match is read twice. On the worst text found for each pattern the median is 1.26 times today's work; 9 of 54 more than double, up to 3.00. Outside our list we saw 4.8 (`(?:^|\n)\s*(?:\n|$)` on a run of newlines). For some patterns that is everyday text: `(?:^|,)[^,\n]*` on a CSV file does 1.8 times.
  - SIZE. Compiled code: median 1.12 times, at most 1.62; UTF-8 1.18 and 2.05.
  - THE SWITCH. A compile option, per pattern, keeps today's search. The user has to know to use it: pcrec cannot tell how often a pattern will match.
  - IF NO, these patterns stay as they are. Or the change can ship switched off.
  - WHY ASK. Your rule is that no existing regex gets slower, but "a few percentage on rare forms was ok and a turn off option was allowed". The loss is more than a few percent, so it rests on the switch.
  - LEANING: yes, on by default, with the switch. These are instruction counts, not times; a timing, CSV included, comes before it lands.

Figures in it that are mine and not the note's: 4.8 and 1.8 (owner-1, owner-2). The leaning still follows: the usual text gains 2.6 times at the median and the switch meets his rule. It is weaker for field and word patterns, so the timing must include one.

## PROBED-AND-HELD

Sentence by sentence (SAME = reproduced):
- "tries a match at every position": SAME, the example's DFA_SCAN goes `attempt` to `unanchored`.
- "not touched, not by one byte": SAME on 6 of my patterns with `^` or `\A` on every branch, OLD and NEW C compared: `^a|\Ab`, `(?:^a|^b)+`, `(?m)^a|\Ab`, `^a|(?m)^b`, `(^)?^a|^b`, `(?=a)^a|(?!c)^b`. (A seventh, a conditional, was refused by both and shows nothing. `(?:^|(?<![\s\S]))a|^b` moves; one branch there does not begin with `^`.)
- "54", "one realistic", "one in ten": 54 rows in price_byte.tsv; 54 of 525 = 10.3 %. Read from the note and its results, not recounted.
- 0.38, five, 1.22: psum.py on the committed price_byte.tsv prints price_byte.txt byte for byte; the five are 1.11, 1.14, 1.15, 1.16, 1.22. ModSecurity 3,408,147 / 10,118,043 = 0.34.
- 1.26, 28, 9, 3.00: SAME from the same file; 3.00 rerun by me. The sweep itself is the coordinator's.
- "lines of blanks": SAME, 3.00 on newlines, on spaces and on `   \n`.
- The example: rerun, 2.52 on `\tfoo\n` repeated (two blanks between; 1.96 with one), and 0.12 on the documentation, an eighth.
- Size 1.12, 1.62, 1.18, 2.05: SAME from the committed files. 11 patterns of my own: 1.24 to 1.52, inside the range.
- SQUARE: `(?:^a|ab)++c` on `ab`*n + `dc`: 151,213,069 at 8 KiB and 2,416,791,036 at 32 KiB today, 123,874 and 494,818 after. growth.txt has two more.
- The quoted words match the record as far as they go.
- Answers: 300 fuzz texts on each pattern built, 0 different. One DIFFERENT in find mode, `(?<=key=)[a-z]+[^#]*d(?:$|^)` in utf8: today returns -3 at 4,098 bytes and up, NEW finds (4,4098); libpcre2 finds the whole-text match at 1,800 bytes. The note lists it under "Found on the way".
Shortest subject 0 bytes, longest 262,144. No timing was run; whether instructions flatter either scan is unknown.


## End
CRITIC COMPLETE
