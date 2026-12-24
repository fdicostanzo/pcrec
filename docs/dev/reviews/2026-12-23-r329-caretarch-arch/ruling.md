# CRITIC ruling: caretarch (r329)

## Findings

### RULING-1 (CONFIRMED; speed; effort S; the `line-start` and `pinned` rows) two scan-choice rows, read as written, take patterns that have no start anchor
Note, "The scan-choice table (S2), first match": `pinned` = "every match begins at the start, or the caller asked for one attempt"; `line-start` = "every start after the first follows ONE byte value".
Both properties are true of patterns on the ordinary scan today. `R/kit/pc.sh T`: `(?<=,)x` and `(?<=\n)x` are `RX_DFA_SCAN "cover"`, `(?<![\s\S])abc` is `"unanchored"`. Every start of `(?<=,)x` follows `,`; every match of `(?<![\s\S])abc` begins at the start. First match sends both to the attempt scan, although row 4 says it takes "all patterns without a start anchor" and RM-1 says no byte moves.
So the exclusion is stated by a property, but the property is not the rule meant. D228 asks for "a general rule, not a list"; the rule needs its scope.
FIX: "Every row before `ordinary` applies only to a pattern that holds a start anchor (RM-1's first question); a pattern without one is `ordinary` by the first row of the table."

### RULING-2 (CONFIRMED; speed; effort S; the owner question) `worst-text` tells him the loss needs "a short text"; it is 2.5 times at every length, on a plain word list
Note, "Open questions for the owner": "on a short text built to be worst for one pattern it can cost up to 2.55 times more". Goals served says "short adversarial texts".
RUN (`R/ruling/worst.py`, the note's own text choice, then longer): `(?:^|\s)foo(?:\s|$)` on `foo\n foo\n ...`: 282,032 -> 711,500 at 8 KiB, 36.1 M -> 91.0 M at 1 MiB, 2.52 at all of 8 K, 32 K, 128 K, 1 M. `(?:^|[^\w])foo(?:[^\w]|$)` on `foo, foo, ...`: 2.55 at all four. 8 KiB was the probe's length, not a property of the loss; the text is a list of the searched word, that is, many matches.
Also absent from the question, all in the note's evidence (`two_byte.txt`, `two_utf8.txt`, class `some`): 5 of 54 get dearer on ORDINARY text (up to 1.22; `(?:^|\b)foo` 1.15, `\x20*|^x+` 1.16); 7 of 54 cost over 2 times on their worst text; object size median 1.12 and up to 1.62 in byte, 1.18 and up to 2.05 in utf8 (the note never gives a maximum or the utf8 figure); "54 of the 1,048 patterns with `^`" counts 601 that take no attempt scan or are refused: of the 447 that take one it is 54, 12 %.
HELD: 1.17, 2.55, 2.5 times and 54 are the evidence's numbers.
FIX: "On text dense in matches or near-matches, of any length (a list `foo, foo, foo`), 7 of the 54 cost 2 to 2.55 times more, median 1.17; on ordinary text 5 cost up to 1.22 times more; the object grows by a median of 1.12 (up to 1.62; utf8 1.18, up to 2.05)."

### RULING-3 (CONFIRMED; design; effort S; the owner question and tier 1's gate) the gate's own allowance, a slowdown the user can turn off, is never named
architecture.md tier 1, gate: three allowances: "a few percent on rare forms; a slowdown the user can turn off; anything that is off by default". The question offers only the first and says itself it is not met. `grep -niE 'deny|-fno|D195|flag' caret_scan_arch.md`: no hit about an off switch. D195's rule (2026-10-29): a public deny flag for a mechanism that can be SLOWER on real input; this one can (RULING-2). The tier-2 rule "Decisions are declared tables" also asks for "a per-row deny". The attempt route stays in the tree anyway, so the row's deny is cheap in U-A.
Also missing: his standing bar (D221 addenda 1, 2: a named cell above x1.65 goes to him before landing, given for the search-choice work) and whether a subject analysis repairs the loss (his lean there; "say whether an analysis of its text repairs it, by a run"). Here it should not: no byte rate chooses between the scans (SUSPECTED, not run).
FIX: "The `ordinary` row's `^` population carries a public deny (D195), which keeps the attempt scan; the owner is asked to accept the loss WITH that switch, and told that an analysis does not repair it."

### RULING-4 (CONFIRMED; speed; effort S; "What is deleted", U-B) deleting the newline jump at U-B slows two patterns the note says stay
Note (e): "Two of the 36 line-start patterns also hold `\G` and stay for that reason"; "What is deleted", U-B: `mline_find_of`, NEXT row `pred-memchr`, kit site MLINE. Both patterns USE that jump today: `pc.sh T '(?m)^a|\Gb'` and `'\Ga|(?m)^b'` print `RX_DFA_SCAN "attempt"`, `RX_DFA_PREFILTER "memchr"`.
RUN: `(?m)^a|\Gb` with the jump cut from today's C by hand (R/ruling/j2), find-all over docs/spec/match_api.md: 329,155 -> 4,743,166 instructions, 14.4 times; answers the same.
D63 foresaw it: when `^` moves, "the prefilter's other instances (D8 shape, partial \G) remain its customers". The gate's CHECK fails here, by the note's own plan.
FIX: "`pred-memchr`, `mline_find_of` and MLINE stay for a `\G` beside line starts; U-B removes only the `line-start` ROW, or the two patterns are put to the owner as accepted losses."

### RULING-5 (CONFIRMED; design/speed; effort M; section (b), the table, U-B) the note removes the losers' safe route while losers remain, and does not ask the owner
D228: "The patterns that lose by it (some `(?m)^`) keep today's route by a general rule". The note: "`line-start` ... the row is deleted when S9 and S10 land", "then it moves too". Its own table still has losers then, and its best row is "the better of the two, per pattern", a choice no rule makes yet (design item 6). From `line_jump.txt` and `park_line.txt`, best of the two per pattern, 34 patterns: ordinary text over 1.05 for 24, `(?m)^[^c]*` 2.69; WORST text (not in the note) median 1.13, over 1.25 for 9, `(?m:^)(?:.*&.*ERROR...)(?m:$)` 3.27, `(?m)^(?:a|bb)?catdog` 1.85; object up to 1.70.
`worst-text` speaks of the 54 only, so nothing tells him about these 34.
FIX: "`line-start` is deleted only for the patterns the design's rule shows do not lose; the others keep the row. Their losses (2.7 on ordinary text, 3.3 on worst text) go to the owner with U-B's design."

### RULING-6 (CONFIRMED; design; effort S; U-B) U-B builds a held row without the owner's word
[LINE-START-LOCATE]: "not started; UNSCHEDULED (D212 add. 1 holds new optimizations)", "starts on the owner's word". D228's exception to the hold is for "`^` on the ordinary scan ([ENG-ABS-CARET])". D212 addendum 4 lifts the hold for the pcrec hunks of the KIT's spans steps up to U5: that covers S10, not S9, which is a pcrec start skip in no spans step, and which the note widens to `(?<=,)x`. The note cites addendum 4 and lists [LINE-START-LOCATE] as a requirement, and never says the row waits for his word. "REQ-OPEN: none" is therefore wrong.
FIX: "REQ-OPEN `line-start-go`: U-B carries [LINE-START-LOCATE], which waits for the owner's word (D212 addendum 1). Question: does it ride with this feature?"

### RULING-7 (CONFIRMED; design; effort M; S9, S10, S12, design item 6) a home for "every start follows one of these bytes" is already ruled, and the note builds beside it
Others cite this. Answer to "does a producer or home exist?":
- WHICH SCAN: no table exists; the fork at src/core/compile.c:4088 is the only chooser. The new table is the first home. HELD.
- EVERY START IS PINNED: yes, `pcrec_fact_start_anchor` (src/facts/facts.c:728), a fact; the machine's answer is `pcrec_dfa_interior_dead`. The note names both. HELD. [START-D2B] (plan) records it blind through a non-recursive call; the note does not cite it.
- EVERY START FOLLOWS ONE BYTE: ruled, half built. D168: ONE producer of per-offset sets at negative offsets, each record {set, includes-absent, exact}. Built as the lookaround item (src/facts/req.c, `rb_zero_look_pos`), which takes `A_CTX` rows NEXT and PREV only; `(?m)^` is declined because "an absent cell [is] not built until a reader needs [it]" (D168 addendum 4). This feature IS that reader. In the machine the same question is answered by `cand_from_live_seeds` (src/gen/emit_dfa.c, `attempt_cand`).
- WHICH SIDE TO SEARCH: ruled. [LINE-START-LOCATE]'s general form: every such anchor "states "position 0 or the byte before is in S" to the one locate choice". [LOOK-LOCATE] (build go D221; SPAN is that step) sends the lookbehind's bytes to the kit as part of the span, and the kit chooses.
The note cites none of [LOOK-LOCATE], [CTX-FACTS-NEG], D161, or D221; it gives the choice to pcrec (item 6, "which of the two cures a pattern gets") and puts the search in a new parked-state skip (S9). That is a second locate choice beside the ruled one, and S12 (`cover`, which serves `(?<=\n)x` today) shows the effect.
Tier 1 rule 1 CHECK ("show the grep for an existing answer; there is none, or the new code replaces it") is not answered for this question.
FIX: "The `line-start` property is D168's record at offset -1 with its absent bit, which gets its first reader here; search-the-newline against search-the-body is the kit's span choice ([LOOK-LOCATE] SPAN), not a pcrec rule. S9 is only the re-entry of that search in the parked state."

### RULING-8 (CONFIRMED; design; effort S; section (c), requirements) the plan row's decision rule and its one bench witness are missing
[ENG-ABS-CARET]: split against absorb "to be compared on SIZE before either is built"; the only bench witness is `wild-waf-crs-942360-concat-sqli`; [MATCH-SPLIT] records the split object at 0.92-1.21x for it and its trigger as "met as written" by that same pattern. The note says a start arm beside a free arm "needs no split any more" and gives no comparison; `grep -c sqli` on the note: 0. It is the "1 realistic" pattern of table (e).
Its numbers are in the note's own evidence (`two_byte.txt`): object 197,784 -> 266,422, 1.35 times, above the split's 1.21; ordinary text 10.1 M -> 3.4 M; worst text of the parked form 2.22 times (`park_some.txt`). Gaining 3 times on text is a good answer, but it must be said, and [MATCH-SPLIT] then loses its trigger's witness.
FIX: "Size, as the row asks: on concat-sqli absorb is 1.35 times today's object, the split was 0.92 to 1.21; absorb is still chosen because it is one mechanism and also cures K199 and K238. [MATCH-SPLIT]'s trigger loses its witness and is restated at landing."

### RULING-9 (CONFIRMED; speed; effort S; section (d), answer 2) K238 is NOT cured for the one realistic pattern in utf8
Note: "(d) K238. Cured for these patterns by S2 and S3 themselves: they get a match-here machine like any other"; answer 2: "match-here stops at the first wrong byte".
RUN: concat-sqli, `-e utf8`, `cmp2.sh T ROW ... match 78`: today 606,286 at 16 KiB and 2,424,911 at 64 KiB; with the row 213,113 and 852,089: still the whole subject. ROW prints `RX_DFA_MATCH "search-filter"`, `RX_ENGINE_SEL "size-cap-retry"`, and pcrec's note: the size cap "dropped the optional anchored match-here machine" and the premultiplied table. The row is in `two_utf8.txt`. It is the only one of 41 (byte) and 40 (utf8) DFA patterns, but it is the realistic one.
So the move also pushes a pattern over the emitted-size cap that today is under it; design item 5 asks only about context sets.
FIX: "K238 is cured wherever the match-here machine fits: in utf8 concat-sqli passes the size cap, loses that machine and still reads the subject. The design counts the patterns that newly reach a size rung."

### RULING-10 (CONFIRMED; speed; effort S; (a), Unlocks) K199 stays open on `\G`, and the note says so only of K238
`(?:\G|b)[a-c]+\d` on `bbbb...`: 67.2 M, 1,074 M, 17,181 M instructions at 4, 16, 64 KiB, and the same with the row: x16 per four times the text. The note lists `\G` on some branches as keeping K238; it is silent on K199, whose cause ("the attempt scan starting again at every position") is this. K199's fix shape (needed bytes REQUIRED on the attempt scan, `req_pres_spans`; "every reader of `PCREC_ENG_ATTEMPT`") is not mentioned either, though the attempt scan survives.
FIX: "K199 closes for `^`. For `\G` on some branches (24 corpus patterns) and, until U-B, line starts, it stays quadratic; K199 is re-scoped to them and keeps its fix shape."

### RULING-11 (CONFIRMED; answer; effort S; S11, "Found on the way") K242 does not wait for U-B, so S11 is not AS-IS
K242 (filed after the note): "The feature ... removes this jump later; the bug does not wait for it." The note: S11 "AS-IS until S9 and S10 land", "U-B fixes it". By RULING-4 the jump also survives U-B for `\G`. K242's class, "every row that moves the start by a search", covers S9's new jump too.
FIX: "S11 changes first, by K242's own fix (the start test belongs to the act that moves the start); S9 is a new member of that class and carries its test: ill-formed text from every position, against match_api.md 9.5."

### RULING-12 (CONFIRMED; maintenance; effort S-M; Seams, S13) tier 1 rule 3: selection asking the driver's table is a call UP the layers
Note, Seams: "selection asks the table (driver layer, downward)". src/CLAUDE.md, the layer order: `... ir -> facts -> opt -> gen -> driver`, "A file may depend on anything to its LEFT". Selection is src/opt/select_engine.c (`island_excls[]` :474, `attempt-look` :586); the table is placed in the driver (S2, src/core/compile.c). opt calling driver is upward. Rule 3's CHECK: "a call from a lower layer to a higher one ... If so, the note or design argues the module split, or writes the edge down". Today the shared question is an inline in core/internal.h, which both may call.
FIX: "The table lives below selection (src/ir or src/facts, over the tree facts, since `pinned` is known before any machine), and the driver and selection both ask it."

### RULING-13 (CONFIRMED; doc; effort S) smaller gaps against the rulings
- D-rows with a consequence that the note omits: D8 (its revisit condition fires; D8 must be marked at landing); D63 (RULING-4); D163 (the split is a compound whose Q is `^` neutralised: S7, S8's design of record); D147 ("Every acceptance reading for a change that touches searching reports BOTH layers", SIMD off and on: standing question 1 names timing only); D191 addendum 2 (the small refactors are LISTED in the pre-go briefing: RM-1 to RM-3 are not in the owner's section). D168 is cited without its content (RULING-7). The architect skill asks for a "Rulings this note crosses" line; there is none.
- D66 is cited as binding; D168 addendum 2 declares D66's dependency "stale and void". Its direction stands. Say which half.
- The owner's words: the note puts "a few percent on rare forms" in quotes; he said "a few percentage on rare forms was ok". The guide's text is the paraphrase. All other quotes match.
- search_reread.md 5.2 says this feature "does nothing for ... K202"; the note finds the line-start case cured at U-B. True by `growth.txt` (8,592 M -> 0.79 M), but D228 ruling 2 and K202's own STUDY line say otherwise: name them for correction at landing.
- The 1,048 of table (e) includes 508 patterns on no attempt scan and 93 refused; the plan row's bar was "2.3 % of DFA artifacts" (83 of 3,587). Not restated.

## PROBED-AND-HELD

- D228's four demands: general form (one row, `present`), no build before he has seen it (no build proposed), scan memory left out, exclusion by property: kept, except RULING-1 and RULING-5.
- D42.7 (absorption re-homed), D81 (the scan stamp stays unconditional), D80 (S17 carries the spec text), D203 (the found bugs are not sized as plan items), D207 (abi only for interface or scaffolding), D210 (no SIMD form offered as a cure), D137 (row under [OPTLOOP]), D156 (nothing in it is contradicted), D225 (the attempt engine stays; its reason, branch prediction, supports timing before any verdict): no breach found.
- D228 and [LINE-START-LOCATE] quotes checked letter for letter: match.
- Numbers of `worst-text` and answer 2 recomputed from the result files: 0.38 median ordinary, 1.17 worst, 2.55 maximum, 1.12 object, 54 patterns: right for byte. Split group: median 11,511 on find-all, 31 of 31 dearer: right, and it is protected (S7, RM-3), so it need not be in the owner's question. Table (b) best-of-two recomputed: median 1.11, 2 over 1.25: right.
- cmp2 fuzz, T against ROW on `(?:^|\s)foo(?:\s|$)`: 4,310 questions, 0 different.
- Tier 1 rule 2 (accessors): the parked state and the pin go through an accessor; no new direct field read proposed. Rule 4 (register): see register.
- The two "decide" risks: the note leaves the parked definition, the cure choice and the VM input to the design. It decides without the design or the owner only the deletion of `line-start` (RULING-5) and of `pred-memchr` (RULING-4).

## End
CRITIC COMPLETE
