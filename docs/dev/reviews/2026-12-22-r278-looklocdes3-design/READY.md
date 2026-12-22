# READY: critic text, round looklocdes3-design (r278)

## Findings

### READY-1 The owner's question gives a wrong cause for 5 of its 43 losses, and its lead example is wrong
CONFIRMED. doc / design. PAIR, TABLE. Section "Not yet asked", lines 813-821.
(a) The heading of item 1 is "one letter traded for an upper and lower case pair". Lines 821: "in 5 the new and the old are equally common (x1.7 at worst)". In all 5 there is no trade: the searched byte is one byte, the SAME byte at the SAME position before and after. Command: `R/READY/odd.py` (reads R/run/z/pair2_MAIN.pkl and pair2_PHRASE.pkl, then kit.stamps on N:utf8 and PAIR:ub). Cases: German `REQ_RUN @2` byte 195 both; Russian @9 byte 208 both; Greek @13 and @7, byte 206 both; Ukrainian @11 byte 208 both. Ratios x1.08, x1.05, x1.11, x1.72, x1.05. So the cause is something else in the C (not found by the design), as for the 2 it does admit to. The true split is 37 accepted kind, 36 pair, 7 without a known cause (worst x1.72).
(b) "today the search looks for the second byte of `á`, one byte". It looks for 0xC3 (195), the FIRST byte of `á` (`REQ_RUN "48414c4cc381...@4"`, `memchr(..., 195, ...)`). 0xC3 begins every accented Latin letter, which is why it is 1.73%. The second byte of a caseless `á` is itself a pair (0xA1, 0x81), so the sentence contradicts its own point.
(c) "With the UTF-8 table it looks for `h` and `H`, ... 1.45%". The emitted C on PAIR with table (b) searches `b` and `B` (`REQ_RUN "...@6"`, `memchr` for 66 and 98). In the Spanish text `b`+`B` is 1.45% and `h`+`H` is 1.07%, so the figure belongs to `b`.
BLOCKS: no build; it blocks sending the question. Smallest fix: the text under "Answers for main" 3.

### READY-2 PAIR has no timing verdict in its own place in the order
CONFIRMED. design. PAIR. Sections "Timing verdicts" (Population, line 725; row 3) and "Order of the build" (item 3).
PAIR's population is "the 660 fresh caseless searches of `pairb.py`", which are `-e utf8`. PAIR lands before TABLE, and with no rates PAIR moves nothing. `R/READY/ident.py`: 83 of those searches (every 8th) compiled on N and on PAIR in plain `-e utf8`: 0 differ. The design says so itself ("no-rate, 0"), and "a cell whose C differs in the findings stamp only is not timed". So the population is empty.
PAIR also has no named cell, and row 3 needs an old-dense, a new-dense, a real and a random cell. So the result is row 3, no verdict, three times, and then "to main".
With table (b) named by hand on both sides, `R/READY/pairv.py` puts the counted cells through `verdict3.py`: 235 of 660 move (108 commoner, 23 new-dense, 88 rarer, 16 same), 61 lose, mean x0.77. As it stands: row 3. With the missing kinds of cell added as passing: **row 4, STOP**, on one cell whose searched set is the same and which counts x1.07. The 57 byte-mode cells give row 3, or GO with the same addition.
BLOCKS PAIR's landing, and so the go. Not TABLE or SPAN. Smallest fix: name PAIR's cells now; time the population as `--analysis` with table (b) on both sides, plus the 15 byte-mode patterns; say what happens to the x1.07 cell before the timing.

### READY-3 TABLE's list of reds misses one that its own rule causes
CONFIRMED by reading. maintenance. TABLE. "Reds" and "Code" item 3. tests/codegen/run_size_term.sh:184-190.
That test compiles with `-e utf8 --analysis default` and demands exactly one line "analysis 'default' declares no query". Item 3 rules that this very compile prints no note. The test must go red. The stand-in could not show it, because the stand-in still prints the false note there (item 3 says so).
BLOCKS: no. Fix: add the row; its witness needs another analysis that serves byte only.

### READY-4 With the switch, the note's sentence is false in two cases, and `-e byte` gains a note nobody mentions
CONFIRMED by reading src/parse/rxt_find.c:305-343 against items 3 and 4. doc / contract. TABLE.
(a) `--analysis default -fno-default-rate -e byte`: every link is the built-in default, so by item 4 the note prints "analysis 'default' declares no query under -e byte". It does declare one; the switch silenced it. The same for a bundle A that does `include <default>`. The rule can be decided in the code as it is (each link carries `stop` and `bundle`, and `cx->opt` is at hand); only the words are wrong.
(b) A bundle that serves utf8 only, compiled with `-e byte`, prints nothing today, because the default answers byte. By item 3 it now prints a note. That is a new caller-visible note in byte mode, and neither the spec hunk list nor the briefing line says it.
BLOCKS: no. Fix: a second wording for the switch, e.g. "no rate source is left for analysis 'A' under -e X (-fno-default-rate)"; one sentence for (b) and a test.

### READY-5 PAIR is said to wait on main only; the record makes it the owner's
CONFIRMED against decisions.md. design. PAIR. Header "WAITS ON" (line 7); "Order of the build" item 3; "For completeness" (line 826).
- D186: a trade that cannot be made loss-free is "an explicit EXCEPTION the owner approves". PAIR loses 6 of 57 byte-mode cells on real text, `a[\18]b` x2.44 at worst.
- D186 addendum 4 was "Asked for both halves": SPAN and TABLE. PAIR did not exist. The kind of loss is the same (I re-read all 6: the new single byte is commoner than the old pair), but the yes was not given for PAIR.
- D212 addendum 1 holds most new pcrec optimizations. The kit half of PAIR is outside the hold. Its pcrec half (`pcrec_find_pos_mass`) is not; addendum 4 shows that such small pcrec hunks were put to him by name. Addendum 5's exception names the lookbehind follow-up and the table, not this.
- Addendum 5 also says that the follow-up's build go "is asked on the reviewed design". The order section says "each unit is its own go" but never whose.
So main may accept the DEPARTURE from the note; only the owner can accept the losses and give the go. The question tells him about the 6 losses as a remark and asks nothing.
BLOCKS PAIR's go. Fix: the header, item 3, and a direct request in the question.

### READY-6 The question does not say what a no means, and its closing line is true of only part of its table
CONFIRMED. doc. Lines 807-832.
- Nothing says what happens if he says no. The consequence is in PAIR's section only (207 of 660 slower, not 80). The timing table is silent too: a pair cell that loses as counted ends in row 8, GO, so the table assumes his yes.
- "the losses are under x1.8" holds for the 43 (worst x1.72). The same table's other 37 reach x8.49. He reads one table with 80 and one closing line.
- "which removed most of these": 92 became 43 (my split of the same pickles). A bit over half; give the numbers.
- The 660 are words and phrases with at least one letter outside ASCII. The text does not say so.
- Three requests are packed into "yes to both": the pair losses, the longer comparison, and (unasked) PAIR in byte mode.
BLOCKS: sending the question, no build. Fix: the text below.

### READY-7 Changing a default rate table needs a log, by D186 addendum 2, and the design files none
CONFIRMED. maintenance. TABLE. D186 addendum 2, "Blind compiles use the default": "changing a default prior is a deliberate, logged data event with its census (its log is filed with the first such change: DEFAULTS.log records measurement-set defaults only, D77)". TABLE is the first such change. No log exists (src/findings/ holds default, log and weblog `.rxt` and CLAUDE.md; measure_store/DEFAULTS.log is the other one), and the design names none.
BLOCKS: no. Fix: one line under "Code" naming the log file, its first row (old and new digest, date, D215 addendum 2) and the census it points to.

### READY-8 TABLE's switch arm has no floor in the list, and the free-bit count hides which bits are free
CONFIRMED. maintenance. "Registering the two switches"; "Bits".
- scripts/emit_sweep.py:2468 reports "NO DIFFER FLOOR PINNED" for an arm without a `DIFFER_PINS` row, and existing switches have rows per encoding and engine (`-fno-req-run-fold`: 4). SPAN's reds name this; TABLE's and the registration list do not. TABLE's switch needs rows for byte as well, since it moves byte mode.
- 24 free after two switches is right (37 of 64 keyed in lib/pcrec.h, bit 55 is the kit's, 26 free today). But only 5 positions were never used (59 to 63). A third switch leaves 2. After that a new bit costs an abi step (D195 addendum 1).
BLOCKS: no. Fix: add the file to the list; add the sentence.

### READY-9 Small text errors
CONFIRMED. doc. None blocks.
- Line 805: "The owner was told ... about JSON". The record (D186 addendum 4) says he was shown "x12 on indented JSON". The design's figure is x46. Say both.
- Line 30: the pattern-driven raise was "ruled out by the owner". His words were "fixed table 30%"; "the pattern rule is not built" is the row's own reading (plan.md, [UTF8-RATE]).
- `src/findings/default.rxt`'s `description` line says "prefix_k.c's hand-assigned byte table, byte-identical". It becomes false for a bundle with two blocks, the generator keeps it, and the list of texts names only the header.
- Code item 5 is larger than it reads. `Bundle` (analyze/analyze.h, `blocks[KIND__COUNT]`) has one slot per kind; a second `freq` block is ADDED into the first (`kind_block_add_freq`), it does not replace it. Keeping every block changes the structure that `--check`, `--merge` and the renderer also read (analyze/main.c). Say what those three do with two blocks of a kind.

## PROBED-AND-HELD

- **Timing table, text against script.** `R/READY/v.py`: the table written again from the text, 200,000 random outcomes, all eight rows reached, 0 differ from `verdict3.py`.
- **Named cells.** `R/READY/cells.py`: 66 printed rows. Every class follows from the rule. Two rows look wrong on the rounded shares (`(?<=ab)c` on random printable, 1.05 to 1.05, "commoner"); they rest on the unrounded shares, which the file's hash fixes. No predicted cell gives row 4.
- **A real loss as GO:** a loss passes as GO only where its byte is commoner or it is a pair, and it is within 1.5 times its count. That is what the owner accepted, except pairs (READY-6). **Noise stopping a good unit:** a `same` cell on a real file read at x1.06 gives STOP, but every such cell is read again with 27 pairs. Accepted as designed.
- **Table (b).** `R/READY/tab.py`, my own code from the text's three steps: 154,935 characters, 562,349 bytes, 407,414 continuation; 4,895, 7,228 and 76,187 ppm; 72.2%; both letter lists; 256 of 256 rows equal to the bundle the counts used.
- **The question's counts.** `R/READY/cause.py` on the coordinator's re-run: 207/200, 80/146, 37 + 36 + 5 + 2 = 80, worst x1.70, x1.72, x1.59 and x1.05. 57 byte cells: 32 faster, 6 slower. x1.14 and x1.27 (`kit.ins`, 355 to 406 and 355 to 453). x211 (1.98 to 419).
- **The include-default rule can be decided in the code as it is.** The built-in default is always the last link that answers, since it includes nothing, so one test after `pcrec_find_chain_answer` is enough. `pcrec_find_resolve` has the options.
- **Order of SPAN and TABLE.** I expected the 21 blinded rows to change run or K when TABLE lands after SPAN. `R/READY/l3.py`: 8 plain default-engine utf8 rows of l3, 0 differ.
- **Cites on `R/tree`:** `AXES_PIN` 317; the 376 floor; `freq` AT_MOST_ONE in rxt_schema.def; the 15 sabotage rows named under TABLE exist; every findings.md, tuning.md and match_api.md paragraph id I looked up exists; `--list-products` feeds the uprops sandbox, which lacks `src/findings`, as the text says; `analyze/count.c` does lose the split between two blocks of a kind.
- **Owner quotes.** "lets go with b" and "absolutely. We are only providing defaults. Users have the tools to analyze their subjects." match the record word for word. The scope sentence after the second is a fair paraphrase of addendum 4.
- D207 (no abi step), D157 (rates are facts, the kit picks), D146, D191 addenda 1 and 2 (census done, refactors listed), D216: consistent.

## Prior findings

- **F2** (figures of `dense-in-new-byte`): fixed in part. 400 and 46 are now in the text; what he was told about JSON is not stated right (READY-9).
- **F3** (timing verdict table): fixed for SPAN and TABLE. Not for PAIR, which is new (READY-2).
- **F4** (figures of `table-order`): fixed. Word length and the tie on the mean are stated.
- **F8** (TABLE's reds, what ran): fixed in part. What did not run is stated, and the full suite is the first step. One red is missing (READY-3).
- **F9** (build texts, identity rule): fixed in part. The rule is decidable and has two test cases; its sentence is wrong with the switch (READY-4).

## Answers for main

**1. TABLE ready?** Yes, with text fixes READY-3, 4, 7, 8 and 9. Its first step, the full suite on the stand-in, is where any further red shows. It needs the owner's go, and his answer on pairs first.

**2. A switch for PAIR?** Yes. D195's rule is that a public off switch is for a mechanism that can be slower on real input, and PAIR is (x2.44 on C source). D195 asks for the switch, not for a bit of the flags word: D212 addendum 3 ruled that a kit `--memfn=` row is outside the word and follows the same rule. PAIR's price is the kit's, so my recommendation is a kit row, e.g. `--memfn=no-pair-price`, with pcrec's estimate reading the same setting. It costs no bit. The one thing to settle in the design is how pcrec's estimate reads it. If that proves awkward, a bit is affordable (26 free, 5 of them never used).

**3. The owner's question.** Not complete, not fully true, mostly plain. Send this:

> **`pair-and-longer-compare`: may some searches get a little slower for two reasons you have not yet accepted?**
> You accepted that a search may lose on text full of the byte it newly looks for. Two other causes are left.
>
> **1. An upper and lower case pair in place of one byte.** `(?i)hallábamo` in Spanish text: today we look for the first byte of `á`, which most accented letters share (1.73% of the text). With the UTF-8 table we look for `b` and `B` (1.45%). That is rarer, but looking for two bytes costs about twice as much, so it runs 1.6 times slower.
> The cure is to count a pair double when choosing. Over 660 caseless words and phrases with accented or non-Latin letters:
> - the table alone: 207 slower, 200 faster, average x0.95
> - with pairs counted double: 80 slower, 146 faster, average x0.87
>
> Of the 80, 37 are the kind you accepted (x8.5 at worst). 36 are this pair case (x1.7 at worst). 7 have a cause we have not found (x1.7 at worst).
> Counting pairs double also changes 15 ordinary byte-mode patterns of our corpus: 32 runs faster, 6 slower, `a[\18]b` x2.4 at worst. Those 6 are the kind you accepted, but for a change you had not seen.
>
> **2. The same byte, then a longer comparison.** `(?<=Content-Length: )\d` looks for the same byte as today and then compares the whole header name. On text made only of near misses it is x1.14, or x1.27 under `-e utf8`. No real file we tried got slower this way; C source runs x0.73.
>
> **If you say no to 1:** the table ships without the cure and the first line above stands (207 slower), or caseless patterns keep today's choice, which we would have to design. **If no to 2:** such lookbehinds keep today's search and lose the gain.
> A caller can always switch it off or supply their own rates.
> **My leaning: yes to 1, including the byte-mode change, and yes to 2.** You can answer them separately.

(It gives `b` and `B` because that is what the emitted C searches; see READY-1 (c).)

**4. The go briefing.**
- RM: already given.
- PAIR: a departure from the note; the kit request; 15 byte-mode corpus patterns move, 6 of 57 runs slower; the switch; the timing cells of READY-2; that its criterion was not passed by the letter and it is main's judgement.
- SPAN: the move of `req_k_reentry_sound` (answer-identical); losses to x400 on dense text and x46 on JSON; four blinded contract rows change first; reaches byte mode only until TABLE lands; the kept test; a new switch.
- TABLE: about 890 utf8 patterns move; the switch also changes `-e byte`; the note's new words, and the new note under `-e byte`; `pcrec-analyze` changes; D160 superseded; the default-rate log; Polish loses (17 of 40 words); (b) has never been timed; a new switch.
- For all: the full suite has not been run on any prototype.

## Verdict

- **TABLE: ready with listed text fixes** (READY-3, 4, 7, 8, 9).
- **Timing table: ready for SPAN and TABLE; not ready for PAIR** (READY-2).
- **PAIR, from this lens: not ready.** Its timing cells are missing and its losses are the owner's to accept (READY-2, 5).
- **The owner's question: not ready to send** (READY-1, 6). The text above can go.

## Not checked

- Why the 7 losses of unknown cause lose. Five keep the same searched byte and two trade it for a rarer pair, so the cause is in the rest of the emitted search.
- No suite was run. READY-3 and READY-4 are read from the code and the text, not from a build with the new note.
- The `(b)` mover counts (898, 890) and the 1,280-word table were not recounted.
- The 32 language files' addresses were not fetched.
- The utf8 rows of l3 with `-i`, forced VM or hybrid settings.

## End

CRITIC COMPLETE
