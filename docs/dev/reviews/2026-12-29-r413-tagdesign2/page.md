# Critic page, round r413 (tagdesign2)

## Findings

Scripts (mine, on the committed text files): R/page/recount.py (every figure of lines 20-49), R/page/mydrill.py (15 made-up outcomes and 10 variants of the study's own feed through the committed `rule()`), R/page/sparse.py (the 26 December cycles by number of groups), R/page/sparse_run.py (one match in 4 KB, counted).

### (a) The page

**PAGE-1** CONFIRMED (text against text) | severity: answer | effort small | the question | lines 53-55, with section 5 row 1 and section 10.
Quote: "I ask for an exception because it is also the next shared block for the predicate language: a label's place in the text is the same kind of mark."
The record supports the reason itself: plan row [CHECKERS] says "next U5, tag edges", and checkers.md 7.5 lowers a label to the same kind of mark. But the page leaves out how little of it steps 1 and 2 deliver:
- Section 5 admits a moving group only with "no `&` in the program". So `\w+&~(a+)b` is refused after step 2 exactly as today (run, `--features all,bool-ops`, with and without `--engine=dfa`; "captures need the VM engine, which cannot run '&'"; pattern_language.md 7.13). `&` is the predicate operator that exists today, and there no other engine can help out.
- Section 10: longer lookaheads "do not follow from this page"; a test of a label's text "does not follow"; "set or not" needs a further change (the fact joins the state).
- What follows is one thing: where a label stood, read at the end of the match. The label itself is not built, and the front end is design only.
An owner who says yes FOR the predicate reason would expect `&` with groups to work after step 2. Knowing this he may still say yes, but for the large patterns, not for the predicates.
Say instead: "I ask for an exception because the predicate language needs the same marks to report where a label stood; that is all it gets from steps 1 and 2. A moving group beside `&` stays refused, and tests on a label and longer lookaheads need later work."

**PAGE-2** CONFIRMED (decisions.md, D212 addendum 1) | severity: answer | effort small | the question | line 54.
Quote: "This is new optimization work under your hold of 15 December."
The date and the hold are right; its condition is missing, and the condition is what he has to judge. His words: "We should hold off on certain new optimizations (most) until we understand how predicate impacts it"; his order was "intersection and perhaps conditions before we continue more optimizations so that we can build some representative patterns". Intersection (`&`) became public on 23 December; conditions are not built; none of the 28 patterns is predicate-shaped.
There is a fact on his side of the scale that the page does not use: of 52 predicate-shaped patterns looked at, none has all its groups at fixed places (fixcap_design.md:55-56), so the fixed-group work alone serves none of them.
Say instead: "Your hold of 15 December says: most new optimizations wait until we understand how predicates affect them. `&` is built since then, conditions are not, and none of the 28 patterns is a predicate. What we know: of 52 predicate-like patterns, none has all its groups at fixed places."

**PAGE-3** CONFIRMED (omission; `grep -niE 'effort|days|how large|estimate'` finds no size of the work anywhere in the document) | severity: answer | effort small | the question | lines 48-55.
Quote: "may steps 1 and 2 be built? They change nothing for anyone who does not pass `--engine=dfa`, and wait for no timing."
The page never says what a yes costs or what remains if step 4 is refused. The repository's own rating of this part is "a second large lane; the correctness risk lives here" (dfa_captures_research.md 5.4, stage 2). "Wait for no timing" is stated without its consequence: both steps are built and kept before anybody has timed them in pcrec, and a bad night then stops only the default.
Say instead: "A yes costs one large piece of work, in two landings, with the risk in getting every group right. Nothing is timed before it is built. If step 4 is never taken, you keep `--engine=dfa` with groups, and the default gains nothing. By today's counts the night's rule would just say no: where matches are rare the middle is 0.82, and it asks 0.80."
(If main changes the rule after PAGE-9, the last sentence goes.)

**PAGE-4** CONFIRMED (instr.py, line 60 of the document) | severity: answer | effort small | the question | lines 18-31.
Quote: "**Your bet holds, by count.**" and the column "DFA with groups".
Nothing on lines 3-57 says that no such pcrec exists. The column is pcrec's search without groups plus C written by a Python model of the new part; the sizes on lines 42-44 are the same mixture, and the 2.1 times is a sum (today's bytes plus those of the new part), never a compiled matcher. All texts were made by this lane too, not only half of the patterns, and in the table's texts nearly every line is a match. With one match in 4 KB of prose the same large patterns have the middle 0.82, not 0.38 (my count, PAGE-9); the 26 December study timed about 9 % on ordinary text where dense matches gave half.
Say instead: "Your bet holds, by count, on a trial version: pcrec's own search plus groups written by a model of the new part. The texts are all mine and full of matches. With one match in 4 KB of prose the middle of the large ones is 0.82."

**PAGE-5** CONFIRMED (recount.py; the FEW list in drill.py; today.txt) | severity: doc | effort small | the question | line 18.
Quote: "28 patterns with many moving groups"
Seven of the 28 have two or three groups (`(\w+)=(\d+)`, two comma fields, `(?:(a+)+b|(a+)c)`, `(?:(\w+)=(\w*);?)+`, the three nested loops, the Python trace line, user/password). Section 6 itself calls "many" four or more, and puts these seven on the other side. The bet does not suffer: the 21 others have the middle 0.38 on find-all and 0.38 one record a call; the 20 of them that can also back up, which is what he bet on, 0.37 and 0.37.
Say instead: "28 patterns, 21 of them with four or more moving groups; those 21 have the same middle, 0.38."

**PAGE-6** CONFIRMED (section 4, section 5, today.txt) | severity: doc | effort small | T2 and later | lines 15-16.
Quote: "Everywhere, the backtracking engine stays for backreferences, recursion, `\K`, callouts, atomic groups, a group inside a lookaround, and three rarer shapes (section 4)."
Read as the full list, it is short by two that he would meet. (1) Patterns too large: the nginx line with its six real optional parts is refused as a DFA (section 2). (2) By default a pattern that can match the empty text cannot move at all, whatever the night says: that is the web address, a row of his own table, whose 0.62 he can only get with `--engine=dfa` ("By default 27 of the 28 can move", line 280).
Say instead, after "(section 4)": ", and for patterns that grow too large. By default also for patterns that can match the empty text, such as the web address below."

**PAGE-7** CONFIRMED (arithmetic on ana_instr.txt / ana_time.txt and first_look.txt) | severity: doc | effort small | later | lines 33-34.
Quote: "The gains of 5 times and more survive that; the middle may not stay under 0.5."
The four pairs are printed rightly. Of the gain counted they gave back 29 %, 26 %, 47 % and 16 %; so a count of 0.2 ("5 times") becomes 0.33 to 0.58 in time: still a gain, no longer 5 times. The better evidence for the large ones is on file and not on the page: the times of 28 December. Also `(\w+)=(\d+)` is 0.65 in the table and 0.76 four lines later (other texts), which a reader will take for a slip.
Say instead: "Those texts were others than the table's. The four gave back a sixth to a half of the gain, so a count of 0.2 may be 0.6 in time. The very large gains are safe: on 28 December the access log took 37 times as long with groups as without."

### (b) The timing rule (touches T4 only; no finding here stands in the way of T1 or T2)

**PAGE-8** CONFIRMED (mydrill.py) | severity: design | effort small | later | rows 4 and 7, lines 303-306; drill.py `len(T)>=MIN`.
Quote: "in a decided regime with at least 10 patterns with matches the middle ratio is over 0.80 ..." / "otherwise | ON".
A group can be switched on with no gain at all. Row 2 counts the patterns of the GROUP (declined ones included), row 4 those left in the REGIME; a regime under 10 is judged for its middle by nobody. Three inputs, all ON in text and code: 12 patterns of which 3 are past the size limit, the other 9 at 1.04 in every regime; the same with 3 where today gives up; the three long-match regimes with 9 patterns at 1.04.
It is not far-fetched: in this study's own feed the large group has 9, 8 and 1 patterns in the 4 KB, 64 KB and separator regimes, so those middles are judged by no row; with a third of the gain given back the 64 KB middle is 0.84, over the bar, and nothing says so.
Say instead (row 4, added): "A regime with fewer than 10 ratios left is printed as NOT JUDGED with its middle; if no regime with matches has 10, the group is REPORTED (row 2)."

**PAGE-9** CONFIRMED (R/page/sparse_run.py -> sparse_run.txt; mydrill.py, last four lines) | severity: answer | effort small | later, and it bears on the question through PAGE-3 | line 321.
Quote: "Fed with this study's counts, also with a third of every gain given back, the group of large patterns reads HIS ... So the night will bring him that question, not a silent yes."
The feed has no cell for one of the rule's six regimes with matches, "one match in 4 KB of prose", and nothing says so. I counted it with the study's own arms and driver (gcc -O2, user instructions; 4 KB of APPROACH.md, lines that match by themselves taken out, one record of the pattern's own text at the end; 20 of the 21 large patterns, the web address left out since it matches everything): 0 answers differ; middle 0.82 (17 patterns with exactly one match: 0.824; all 20: 0.823), 0.88 with a third given back. There the search, not the groups, is most of the work.
Put into the committed `rule()`: expected HIS, observed **STAYS** ("4: sparse middle 0.82 over 0.80"), in all four variants. So by this design's own numbers its rule says no for the large patterns, before he is asked anything. (Cycles may differ from counts; on 26 December the six timed patterns with four or more groups had 0.77 there.)
"A third" is also not the worst give-back seen (47 %, PAGE-7).
Main has a choice to make before any data, not after: keep the bar in every regime and expect a no; or judge the 0.80 where matches are frequent and only "not slower" where they are rare. The second is what goal G1's words ("groups cost a DFA walk") can promise.
Say instead: "Fed with this study's counts, the large patterns read STAYS: with one match in 4 KB of prose their middle is 0.82, over the bar of 0.80. Without that regime they read HIS."

**PAGE-10** CONFIRMED (mydrill.py) | severity: design | effort small | later | row 5, line 304; drill.py's control clause.
Quote: "or TODAY2 times 1.06 does not read slower"
Text and code differ. By the text "slower" means over 1.044 AND over the regime's floor; the code compares with 1.044 only. Input: TODAY2's middle 0.996, floor 1.058: 0.996 x 1.06 = 1.056 is not over the floor, so the text says UNDECIDED; the code says ON.
And row 5 asks a middle of regimes too small to have one: the dense-separator regime of the large group is one pattern, and if that pattern's own second TODAY arm reads 1.2 % off (the usual 95th percentile on 26 December) the whole group is UNDECIDED.
Say instead: "or TODAY2 times 1.06 is not over both 1.044 and the floor", the same in the code, and "row 5 looks only at regimes with at least 10 patterns; in a smaller one only row 6 speaks".

**The goals (lines 71-78) against page and rule.** They agree in substance. G1 (0.80 at the middle for four or more groups) is row 4's bar, with PAGE-8's hole, and by count it is missed where matches are rare (PAGE-9); G2 is the page's "nothing for anyone who does not pass the flag" and T1 to T3's gates; G3 is row 1; the non-goal "small patterns" is the page's "that stands", and the rule still times them, which is right since `groups-default-scope` offers them. One loose end: the second choice of that question ("only where today's engine can try another split") is not a group the rule judges for four or more groups, where backing-up and not are pooled; the night's report must print the two apart if he is to choose it.

**May the page go to him: AFTER THE TEXT FIXES of PAGE-1 to PAGE-7 (PAGE-1, -2, -3, -4 are the ones that bear on his answer); no re-design and no further run is needed for the question. Main should settle PAGE-9 with them, since the page may only promise the night the rule gives; PAGE-8 and PAGE-10 can wait for step 4.**

## By r412 id

- F8 CLOSED: the page gives 384,912 against 3,426 and "21 of the 28", both as in miss.txt; `groups-match-here` is gone.
- F9 CLOSED: both sizes on the page (middle 0.57, largest 1.60; with the program kept 1.08 and 2.14), recomputed; that the second is a sum is PAGE-4. The night has no match-here arm.
- F10 PARTLY: the control now multiplies TODAY2, all patterns judge, small groups are REPORTED, give-ups and size have rows; the 17 committed outcomes re-ran as written. Open: PAGE-8, PAGE-9, PAGE-10.
- F11 CLOSED: two defaults under one deny, T4 after U4d-iv (section 7); the page's step 4 says so.
- F12 CLOSED: third choice "four or more moving groups", known before anything is built.
- F13 CLOSED: "the number of states no longer explodes ... The matcher's text still changes", 55 and 7,812 as in ratio.txt and sizes_other.txt.
- F20 PARTLY: least gains, the four timed patterns and the item he named are there; "all texts are the lane's own" is still missing (PAGE-4), and "many moving groups" is wrong for 7 of 28 (PAGE-5).
- F23 PARTLY: the hold and an exception are named, its condition is not (PAGE-2), and the reason promises more than steps 1 and 2 bring (PAGE-1).

## PROBED-AND-HELD

- Every number of the table; 0.38, 0.40, 0.40, 0.83; the origins 14 and 14; group counts; "least gain of the large ones" (0.62): recomputed from the instr files, as printed.
- The 32 long cases: 6 give-ups; of 26: 21 less, two at 1.01, one 1.07, two at 1.21 and 1.23. "Eleven saved positions": 11 registers.
- Sizes: 24 of 28 smaller, 0.57, 1.60; with the program kept all 28 larger, 1.08, 2.14. The four timed pairs as in ana_instr.txt and ana_time.txt. "Up to 2.3 times" as in fixcap_design.md.
- "They change nothing for anyone who does not pass `--engine=dfa`": holds by the text of T1 and T2 and by the code read at fb81e1f89. The places in select_engine.c that ask for LIVE or FIXED (:614, :735, :1710, :1834, :1882) are all in section 5's table with an answer that keeps the default; the full move, which also fires without the flag where no VM can run, is restricted to the flag there. All 28 are refused under the flag today, so nobody's present matcher gets worse either.
- "Gave up" on 30 a's and a c: first_look.txt.
- The rule: 0.80 / 0.801, 1.044 / 1.045, 9 / 10 patterns, 5 / 6 of 20 too large fall as written; red comes first; a decided loss beats a noisy regime. A verdict exists for every outcome tried (25 of mine, 17 committed).
- Can the night answer ON for the large patterns? Not by count: STAYS once the missing regime is in (PAGE-9). Without that regime HIS, and ON only if also the comma-only text and the twelve-word 64 KB text do better in time than in count.
- Coordinator's re-runs (R/STATUS): every instr file, miss, today, cost and drill identical (one cell 0.535 for 0.534). `--engine=dfa` refuses `(\w+)=(\d+)` today; the web address has `RX_VM_PREFILTER "none"`.
- My own compiles: about 50 by pcrec and 100 by gcc. No answer fuzzing (the other critic's), so no witness length to report.

## Patterns for the suite

None wrong. `\w+&~(a+)b` (bool-ops) must stay refused with captures named, also after T2 (oracle: none, a refusal; pattern_language.md 7.13).

## End

CRITIC COMPLETE
