# Findings: census

## Findings

Note: none of the 39 frozen lines was counted, and `cells.py census` was not run. Everything about size below comes from programs I wrote with other words
and bounds, or from the committed stacks.txt. Scripts and outputs: census/p*.sh, p2.out. WARNING to the reader: CENSUS-1 amounts to a prediction of the frozen
outcome. Correct the text's "what is known" column from it; do not change the thresholds or the 33 lines after reading it, or the freeze is lost.

**CENSUS-1. CONFIRMED (analogues), design. §census, size verdict rows 3-5: the last column says "open", but the outcome is close to decided, at the STOP line.**
Programs of the same shape as lines of `many` (SEARCHED, `cells.py` single runs):
| my program | search states | result | line of `many` it stands for |
|---|---|---|---|
| `[!-~]+` & length 8..30, upper, lower, digit | 28,839 | 129,290 mandatory cells, just fits | length 10..64, same three: larger |
| `[!-~]+` & length 6..30, upper, lower, digit, symbol, not `secret` | past 32,000 | over | length 8..32, same five |
| `.+` & not `%`.., `FIXME`, a digit, length 1..60 | past 32,000 | over | 1..100, `TODO` |
| `[^" ]+` & `ftps?://`, a suffix, not `..`, not `private`, length 1..120 | past 32,000 | over | 1..200, `https?` |
| `[a-z0-9.-]+` & a suffix, not `.`.., not `--`, not `.-`, length 4..60 | past 32,000 | over | 4..63 |
| JSONL, five fields with my own keys and values | 4,047 | 217,764 mandatory cells, over (even at 6 bytes per cell) | JSONL 5; JSONL 6 is larger |
That is 7 of 13, exactly the STOP number. The other shapes fit (3,600, 9,280, 1,476 and 6,878 cells). The step from the analogue to the listed line is reasoning
(a larger bound or one more field keeps every state and adds some), not a count.
- "otherwise: GO on size", at most 3 of `many` over: not reachable by any reasonable reading. JSONL 5 and 6 alone use two of the three, and the committed file
  already shows it: mandatory cells 6,188 / 15,904 / 40,393 / 96,254 for 1 to 4 fields, a factor of 2.4 to 2.6 per field, so 5 fields is about 230,000 against 135,000.
- The STOP row's "Open: JSONL 4 is known to fit" leaves out that same reading of the same file.
- The verdict is set by the list's mix: five of the ten written lines carry a length cap that overflows the 32,000 states.
The rule therefore CAN fail, and probably does. Smallest fix: in the last column write "JSONL 5 and 6 are over by the growth of 1 to 4 (about x2.4 per field); a length cap of 60 or
more beside two or more filters that wait for something is over in every example so far (`length <= 80`); STOP is the likely outcome", mark the GO row "not expected", and tell the owner before the hour is spent.

**CENSUS-2. CONFIRMED, doc (weakens a stop reason). Row "5 or more of the 20 `three`": "unlikely: about four lines count to 30 or more".** There are FIVE, exactly the STOP number:
`\w{1,31}`, `{4,63}`, `{32}|{40}`, `{12,64}`, `{1,100}` (read from census_family.txt). The sentence's own argument then no longer says "unlikely". My analogues: `{1,60}`, `{4,60}` and `{30}|{38}` are past 32,000; `{1,30}` on `\w+`
(1,610 cells) and `{10,64}` with a digit and a symbol (17,640) fit. So 3 of 20 is the likely count, which is row 4, not row 2. Fix: "five lines count to 30 or more; two of them are expected to fit".

**CENSUS-3. CONFIRMED, doc. The reach population is not complete against its own rule** ("every `&`/`~` program .. no label, capture, group question or count"). The extractor missed spans broken across lines and some prose:
| missing | verdict by the refusal table |
|---|---|
| core.md 2802-2803 `/[a-z]+/ & ~/[A-Z]+/` under `(?i)`, "holds on `BLAH`" | refused, row 2 |
| library.md 684 `/\d\d/ & text.padded(range(1, 12))` | works |
| library.md 684 `/\d{1,2}/ & range(1, 12)` | works |
| core.md 1841 `/x/ & ("Frank": /F.*/)`, printed answer | a constant test: neither column fits; say so or exclude "a condition on a value" |
Also "Three programs that core.md itself calls compile errors are left out" is short: 565 (`"x" .. ^~/\d/`), 2196 (`/\d+/ & !/7\d*/`) and 2257 (`"x" .. ~^/\d/`) are three more with no label.
With the first three added: 23 of 38 work, 15 refused, row 2 = 11. The verdict does not move. Fix: add the lines and the numbers, or say "35 found by the script, 4 known missing, none moves the verdict".

**CENSUS-4. CONFIRMED, doc. core.md 2069 is refused by row 1, but it has a working translation.** `(($0: ~contains("7")) .. /\d/ .. ";")+` is `(?:(?:\d;)*&~(?:\d|;)*7(?:\d|;)*)\d;` (`$0` is everything matched before this pass, so there IS a left operand).
`cells.py programs` on that line: `3;7;4;` gives `3;7;`@0 in all three arms, the printed answer. Row 1's message ("every part here is a complement") would be false for it. 22 of 35 work, 13 refused.
Fix: move the line to "works", or state that a translation may not restructure the program.

**CENSUS-5. CONFIRMED, design. What a "hand translation" may do is not stated, and it is applied two ways.** core.md 2810 (the outer literal under `i`, C under no flag) works because its outer text was recased by hand (`[iI][dD]-(..)`), leaving the default off.
The same freedom, or simply row 2's own advice ("write it inside each operand"), answers five of the ten row 2 programs: 2568, 2570, 2808, 2813, 2814. I ran them so: 5 of 5 give the printed answer in all three arms.
So "10 of the 14 refusals are row 2" counts programs whose author can follow the message and build. The GO condition stands (R-3), but its reason column overstates the loss.
Fix: one sentence defining the translation (structure kept, flags kept), and "5 of the 10 can be written inside each operand today; 2567, 2560, 2809 and the two `any_case` calls cannot by that rule alone" (the last five not tested by me).

**CENSUS-6. CONFIRMED by reading, maintenance. The instrument prints no verdict, and there is no outcome for a run that does not finish.** `cells.py census` prints one line per program: no count per group, no exit code, and it does not require `calib` first. The person running it counts by eye,
and the fitting lines say "ok, over 16384", so a search for "over" miscounts (the marker of a refusal is `REFUSED:`). The state cap bounds each machine, and my largest runs took 4 to 23 s, so not finishing is unlikely; but a worker that raises ends the run part way, and verdict row 1 covers only "cannot be read".
Fix: two tally lines (`three N of 20`, `many N of 13`), and row 1 reads "`calib` differs, or a listed program cannot be read or does not finish".

**CENSUS-7. CONFIRMED, doc (small).** "at 6 it would be 164,000": 1,000,000 / 6 is 166,667; 164,000 is the refused pattern's 6.1. `/[a-z]x/ & /[A-Z]x/` (2556) has only a printed WHOLE answer ("`C` as a program: WHOLE `ax` FAILS"); `ax AX` SEARCHED is not printed anywhere, so 17 printed SEARCHED answers plus one inferred, not 18.

## PROBED-AND-HELD

- **Verdicts re-derived**: 35 lines, written to census/my_verdicts.txt from columns 1-3 before the verdict columns were printed (I had already read the prose tally 10/2/1/1). 34 agree, verdict and row; the one difference is 2069 (CENSUS-4). 2565: the backreference (row 10) is named before the captures; right. 2560: row 2 before row 7; right.
- **Row 9 for 2123 and 2124**: I expected a harmless cut (`\w\w` has one path). Today's compiler keeps `(?>\w\w)c?bb`, `..\w`, `..\z` on the VM and `--engine=dfa` refuses them (3 patterns), so row 9 is right.
- **Prose counts against the file**: 21, 14, 40%, 10/2/1/1, 18 run, "4 more of the 35" (18 of 35 is the first count above half): all right for the file as it stands. `cells.py programs`: 0 wrong of 18.
- **Translations**: all 21 read against their programs (precedence, `B & c` order, canonical numerals for `<20`, `<100`, `range`); same meaning. 2810 only in the sense of CENSUS-5.
- **Rows disjoint and complete** under first match, both tables: yes. 5 of 20 = one in four; 7 of 13 is the first count above half; 13 = 10 + 3; 20/13/6 lines parse.
- **"over" as computed**: search and reverse only, built states x classes against 2,000,000, minimized x classes against 135,000, match-here excluded, SEARCHED: matches the text. `calib` re-run: 0 of 8 differ.
- **135,000**: 1,000,000 / 7.4 is right. Fresh compiles: 122,975 cells with 5 classes = 788,602 bytes (6.4 per cell); 147,594 cells with 6 classes = 940,556 (6.4), builds under the default cap, as the text allows ("a program between the two may still build"). With 3 classes 73,773 cells = 558,705 (7.6), above 7.4, but 3 classes cannot reach 135,000 cells under 32,000 states.
- **The reach table's other rows** cannot occur any more; the text says so ("counted, not to be run"). Not a finding.
- **The GO condition** is real: M-23 point 2 is on file in from_main.md; to_main.md holds no answer in this tree; the owner's acceptance is the second way. Only gap: "Questions open" files it under the predicate manager, so the owner is not directly asked.
- **"Not blind"**: consistent with the tree (JSONL 4 in both places). What r266's and r270's critics ran is denied to me, so not checked.

## End
CRITIC COMPLETE
