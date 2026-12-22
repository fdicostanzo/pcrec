# READY findings, round keep-design (r280)

## Findings

### READY-1 The question's "If no to 3" leaves out the table, and the table brings the skipped check to `-e utf8`
CONFIRMED. Severity: design (what the owner is told) and speed. Unit: TABLE, KEEP. Section "Not yet asked", "Order of the build".
- Input: `(?<=key=)[a-z ]*,`, `-e utf8`, one search of 1 MiB of `key=on `. Command: `kit.ins`, trees N:utf8, N:ub, PAIR:ub, PAIRG:ub (script R/READY/d.py).
- Observed: today 1.98 million instructions; with the table 314.6; table and PAIR 314.6; with KEEP 1.98. So x159. On the key=value file: 0.094, 0.410, 0.410, 0.094 a byte.
- Reach: of the 25 corpus patterns KEEP moves under utf8 with table (b), 22 have the test in today's utf8 build (`REQ_WHY "emitted"`) and lose it by the table alone.
- The question says that a no to 3 stops "the lookbehind change and the double count". It does not name the table. "If you say no to 1" says the table can ship. "Order of the build" says "KEEP can stand alone; the others need it", so the document disagrees with its own question.
- "Today we often skip looking for one first" is also wrong for utf8: without rates today's build looks first on these.
- Blocks TABLE: no, if KEEP lands first, as the order has it. It blocks sending the question.
- Smallest fix: "If no to 3, all three later changes wait: each would bring the skipped check to new places." Add one sentence to TABLE: it needs KEEP, with this pattern as the witness under `-e utf8`.

### READY-2 Point 2 asks the owner to accept a loss that the design knows how to avoid
CONFIRMED. Severity: design (ruling D186) and speed. Unit: SPAN, row 8. Sections SPAN ("Row 8 asks pcrec's own pick") and the question, point 2.
- D186 item 2: "a losing regime narrows the row's condition. A trade that cannot be made loss-free is an explicit EXCEPTION the owner approves". This one can be made loss-free: rev 3's row 8 (a position counts only if a byte search can find it) gives today's C.
- Observed, `(?<=[=:] )host`, byte: tree SPANG (row 8 with that condition) emits today's run and byte. The text's form (PROTO_R8=1, run from R/READY/r.py) keeps searching `h` (104) and compares six positions, not four: x1.09, x1.05, x1.09, x1.07 on C source, JSON, English, web log; x0.98 on key=value. `results4.txt` "r8.log": 24 of 36 cells slower, **0 faster**.
- So the row buys nothing there. It takes the lookbehind's pair as the cheapest position, and the kit then does not search it: estimate and pick part, which PAIR says must not happen.
- "x1.14 at worst" is for the four files. On `= hosx` repeated it is 129.5 to 157.5, x1.22.
- "If no to 2, we must find a condition that keeps today's search in those cases" is not true for these patterns: the condition is known and was dropped to avoid a second copy of a kit rule.
- Blocks SPAN: no, but main must choose before the question goes out.
- Smallest fix, preferred: put the condition back without a copy. PAIR already adds one kit function that pcrec asks (`mf_opt_denied`); a second one, "can a byte search find this position", does it. Then this sentence leaves the question. Otherwise the question must say: "we could avoid this one, at the price of keeping one rule in two places".

### READY-3 The question tells the K199 story as if it were fixed
CONFIRMED (by the design's own numbers). Severity: doc, what a yes accepts. Unit: KEEP. Question, point 3.
- Text: "In one rare shape it is far worse: 12 billion instructions on a text of 64 KiB, where about ten thousand would do. We now always look first."
- `results4.txt` "last.log": with one `d` at the end of the text the same pattern takes 12,270 million instructions before and after KEEP. A second missing byte (`...d[^#]*;(?:$|^)`) also stays at 10,737 million.
- The design and K199's newest entry agree with each other on this. Only the question leaves it out.
- Blocks the question; not the unit. Fix: add "This cures that text only. If the byte does occur near the end, the same pattern is as slow as before. That is a separate open bug."

### READY-4 The opening says the worst counted is x46; he was shown about x400
CONFIRMED. Severity: doc. Question, first paragraph, against D186 addendum 4.
- The record: "He was shown: ... x12 on indented JSON, about x400 at worst". The question: "I showed you x12 on JSON; the worst counted since is x46".
- Read plainly, that says x46 is the worst case. It is the worst on a real JSON file.
- Fix: "I showed you x12 on JSON and about x400 on text made of nothing but that byte. On real JSON the worst counted since is x46."

### READY-5 The lead example of point 1 still loses after the cure, and the text reads as if it did not
CONFIRMED. Severity: doc. Unit: PAIR. Question, point 1.
- `(?i)hallábamo` on the Spanish text: 0.880 a byte today, 1.415 with the table, 1.415 with the double count, 1.415 with everything. x1.61 in all three.
- The bytes named are right: 0xC3 today, then `b` and `B`. The text then says "So we now count such a pair double", which suggests a repair.
- Fix: "This word stays slower even so; the double count repairs others."

### READY-6 "Five of the 660 lose this way" gives the wrong cause
CONFIRMED on a fresh draw; the design's own five cells are not in the evidence I may read. Severity: doc. Question, point 2.
- Fresh draw: 495 caseless words and phrases, 11 languages. 69 slower, 106 faster, mean x0.88: commoner byte 36, pair 24, same byte 5, no cause 4. The shares agree with 37, 36, 5, 2.
- In the five "same byte" cells I read the C. None has a lookbehind. The same byte is found and then a **different** stretch is compared, 8 or 9 bytes where it was 8 (for example eight bytes in one word become one set test and two 4-byte words). The table's rates choose the stretch. x1.05 to x1.08 here; I did not meet the design's x1.7.
- So this is TABLE's loss, not the lookbehind change's, and the lookbehind switch does not undo it.
- Fix: "then compares other bytes, or more of them". Say that for the five the table's switch is the one that helps.

### READY-7 Point 3's price is softened in four places
CONFIRMED. Severity: doc. Unit: KEEP. Question, point 3.
- "We now always look first" and "Today we often skip": 29 of 6,262 corpus patterns change in byte mode.
- "text that matches every few bytes ... x1.08 to x1.10": x1.08 is matches back to back. x1.10 is a match every 60 bytes or so (`results4.txt`, "spaced").
- Not said: a bound set beforehand (mean at most x1.02 on every file) is missed on JSON by the plain reading, x1.023, and met only if tiny cells count as even. The design's own go list asks for this sentence.
- Not said: the price when each line is its own search. That is a database's normal case. `kit.costl`, N against G, six patterns I chose, five files: `(?<=ab|b)a` x1.04 to x1.16, `(?<=ab|b)\d*e` x1.07 to x1.12, `port= +"(?:\s|^)` x1.18 on the web log and x0.37 on key=value lines; `foo\d*,` and `(?<=key=)[a-z ]*,` gain, x0.72 to x1.00; one does not move.
- It is also not said that these patterns can lose and never win where the byte is always there.
- Fix: the replacement text below.

### READY-8 The recount gate still runs the script of the test that left SPAN
CONFIRMED. Severity: doc. Unit: SPAN. Section "Order of the build", item 2 (subject line 964).
- The gate names `keep.py`. That script measures `PROTO_KEEP`, rev 3's kept test, which rev 4 removed. It says nothing about KEEP.
- The gate has no script for KEEP's own numbers either.
- Does not block. Fix: replace `keep.py` by `last.py` (the four patterns), `movg.py` and `gen.py`.

### READY-9 KEEP's status under the rulings is not stated
CONFIRMED (by reading). Severity: design. Unit: KEEP.
- D186 asks every change to name its kind. KEEP is a new row that can be slower, so it is a CHOICE change and its losses need the owner's exception. The text never says so. The question does ask for it, which is right.
- D203: K199's entry files the dropped test as one bug class and calls KEEP "the general cure ... prototyped". KEEP cures the linear member (`(?<=key=)[a-z ]*,`, x160) and one text of K199. A bug is never sized down to its easy part, so K199 must stay open with its own fix, as the design says. KEEP is not its fix.
- D212 addendum 1 (the hold): the kit's work is outside it. KEEP also has a pcrec row, `lone-test`, and addendum 4 shows that small pcrec hunks of kit work were given their own exception. Addendum 5's exception covers the lookbehind change and the table; KEEP also moves patterns that have neither (`foo\d*,`).
- Does not block the design. Fix: one line in KEEP, and main names the exception when asking for the go.

### READY-10 KEEP's and PAIR's build lists miss two registrations
CONFIRMED (by reading). Severity: maintenance. Unit: KEEP and PAIR.
- registry.md §6¶8b: "`memfn` section floor: 17" must be raised in every change that adds a kit row: 18 with KEEP, 19 with PAIR. Forgetting it turns no check red, because the check asks only for "not under the floor".
- plan row [KIT-DENY-CLASS] has the trigger "the next `MF_OPT_DENY` row". Both new rows fire it. Answer it in the commit, as `pres-ctx` did.
- Does not block: a text fix.

## PROBED-AND-HELD

- **Numbers of the question against `results4.txt`:** 160 times (15.0 over 0.0938); 12 billion and about ten thousand (12,270 million; 0.01 million); 207/200 x0.95; 80/146 x0.87; 49 at a price of four, x0.85 against x0.87, English phrases x0.225 against x0.213; 13 patterns, 26 faster, 6 slower, x2.44; x1.005 over 203 cells; x1.26; x1.20. 37+36+5+2 = 80.
- **`(?<=Content-Length: )\d`:** same byte (`C`), then the header compared: 355.3 to 406.0 (x1.14) in byte, to 452.8 (x1.27) in utf8, on `Content-Length: ~`. On `Content-Length: ` alone byte mode reads x1.27 too. Faster on C source (x0.74) and the web log (x0.80).
- **Owner quotes:** "lets go with b" and "absolutely. We are only providing defaults. Users have the tools to analyze their subjects." match D215 addendum 2 and D186 addendum 4 word for word. The three things the exception does not cover are stated as recorded. "Neither is a build go" is right.
- **Switches:** each change has one: `--memfn=no-lone-byte`, `--memfn=no-pair-price`, `-fno-lookbehind-scan`, `-fno-default-rate`. "A caller can switch each change off" holds.
- **Option bits:** 37 positions used in lib/pcrec.h, 27 not, one of them (55) the kit's: 26 free, 24 after the two new bits. 59 to 63 were never used; three are left after. The trigger is 4. KEEP and PAIR take no bit: they are rows 18 and 19 of the kit's table, reached by one string, and I found no limit on that table.
- **Movers:** 44 and 41 for SPAN with KEEP and without; 13 for PAIR; 29, 63, 25 for KEEP: all as printed.
- **Spot checks with KEEP on both sides:** PAIR: `(ab|cd)e` x0.96, `(?i)ab(?-i:c)` x1.50, `(?:x(?<=ax)|y)cd` x1.10. SPAN: `(?<=status=)failed` x0.17, `(?<=key=)[a-z]+` x7.6, `(?<="engine": ")vm` x46.9, `(?<=: )true` x2.62, `(?<=item )done` x1.87 (predicted x1.77; I did not look into the difference), `(?<=foo)(?i)bar` x0.86. Answers equal in all. The text's row 8 and tree SPANG give the same stamps and counts on these six.
- **`AXES_PIN`:** the prototype already lists `lone-test` under `req-admit`, and `suites4.txt` has the registry suite green on it, so the pin need not move for that row.
- **What left SPAN:** no test, plant, spec line, switch or stop number still relies on the kept test or on the findable copy, but for READY-8. Row 8 can be decided without them.
- **Rulings:** D207 (no abi step), D195 and D212 addendum 3 (kit rows for the two denies), D191 addendum 2 (the list of refactors in the go briefing), D191 addendum 3 (a new addendum is filed), D215 addenda 1 to 3: held. K199's entry and the design agree.
- **Build order:** RM before SPAN; KEEP before PAIR (`(?i:t)e +y`, 0.09 to 17.0) and before TABLE (READY-1); SPAN and TABLE can swap.

## Answers for main

**1. Is the question complete, true and plain?** Not yet. The figures are right. READY-1 to READY-7 are text fixes, and READY-2 needs main's choice first. The three points can be answered separately only in part: a yes to 1 needs a yes to 3. Text I would send, if main puts row 8's condition back (else add the sentence of READY-2):

> **`pair-and-longer-compare`: may some searches get slower for three reasons you have not seen yet?**
>
> You accepted that a search may lose on text full of the byte it newly looks for. I showed you x12 on JSON and about x400 on text made of nothing but that byte; on real JSON the worst since is x46. Three other causes are left. All figures are counted work, not times.
>
> **1. Looking for a letter in both cases.** With the new UTF-8 table, `(?i)hallábamo` looks for `b` and `B` where today it looks for the first byte of `á`. The pair is rarer, but two bytes cost about twice as much to look for, so it runs 1.6 times slower.
> We now count a pair double when we choose. Over 660 caseless words and phrases, the table alone makes 207 slower and 200 faster; with the double count, 80 slower and 146 faster. That example stays slower.
> Of the 80, 37 are the kind you accepted. 36 are this kind, x1.7 at worst. 5 belong to point 2. For 2 I have no cause, x1.6 at worst.
> Without the table it changes 13 of 6,262 test patterns: 26 runs faster, 6 slower, x2.4 at worst.
>
> **2. The same byte, then a different or longer comparison.** `(?<=Content-Length: )\d` looks for the same byte as today, then compares the whole header name. The two real files I read got faster. Text made only of near misses got up to x1.27 slower. The 5 searches from point 1 are at most x1.7 slower.
>
> **3. One extra check.** `(?<=key=)[a-z ]*,` can only match where there is a comma. For some patterns we skip looking for one first, and a text without a comma then costs 160 times the work it needs. We would now look first.
> It changes 29 of the 6,262 patterns. The price is one short look for each search. On whole files the average is x1.005. On text full of matches it is about x1.1, x1.2 at worst. With each line searched by itself, the few I tried ran from x0.4 to x1.2. On one JSON file the average just missed a limit I had set (x1.023 for x1.02).
> It does not cure everything: one rare shape takes 12 billion instructions on 64 KiB, and still does if the byte appears at the end. That is a separate open bug.
>
> **If no to 1,** the table can ship without the double count, with the 207 slower searches. **If no to 2,** the lookbehind change and the table wait until we find a rule that avoids those cases. **If no to 3,** the double count, the lookbehind change and the table all wait, because each would skip the check in new places. So a yes to 1 needs a yes to 3.
> A caller can switch each change off, or supply their own rates.
> **My leaning: yes to all three.** The gains are larger and more frequent than these losses.

**2. Verdicts.** See below.

**3. What each go briefing must add.** KEEP: it is a choice change with an owner exception; the exception to the hold; K199 stays open; the price a line. PAIR: it needs KEEP; the lead example still loses. SPAN: which form of row 8; the JSON figures (7 of 8 slower, x46); 19 of 59 patterns slower on key=value lines, x7.6. TABLE: it needs KEEP under utf8 (22 of 25 patterns lose a test today's utf8 build makes); the five "same byte" losses are its own.

**The departure (KEEP).** From my lens I recommend that main accept it: TABLE, PAIR and SPAN each drop a needed test without it, and TABLE does so where today's build has the test.

## Verdict

- **The owner's question:** not ready to send. Ready with the text above once main has chosen on READY-2.
- **PAIR:** ready with listed text fixes (READY-10).
- **SPAN:** ready with listed text fixes (READY-8), after main's choice on row 8 (READY-2).
- **TABLE:** ready with listed text fixes (READY-1: it needs KEEP).

## Not checked

- The design's own 660 cells one by one: the word list is not in the evidence. My 495 are another draw, with words taken from the searched half of the text.
- The x1.7 of the five "same byte" cells, and the two without a cause.
- KEEP's utf8 figures for dense text (278 cells, x1.088 and x1.073): `results4.txt` prints 107 cells, x1.069 and x1.091, for utf8 with the table. I did not look for the source of the 278.
- TABLE's movers (898, 890, 902), its suites and its code hunks beyond the names; SPAN's and PAIR's lists of red suites. No suite was run.
- KEEP's row against the flag prototype (the coordinator's), its price and its rows beyond the question.
- Every tree but N's family: I did not repeat counts on M.
- The per-line costs rest on six patterns I picked, not on a draw.

## End
CRITIC COMPLETE
