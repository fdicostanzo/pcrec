# r370: the architecture note on tied choices (mode ARCH)
Subject: `lane/tiearch` at ab9fe71c3 (unchanged at hand-back): `docs/design/choice_ties_arch.md`, `docs/dev/lanes/tiearch_owner.md`, `tiearch_evidence/`. TREE T d44fb7398; main at the freeze 53ee9f7e7, at hand-back f5dd18d2d (K262 filed from this round's files; no ruling moved).
Lenses, blinded to each other: COUNT (sonnet, second reader without the note or its verdicts), SOUND (opus, conditions opened in a borrowed compiler), FAIR (sonnet: fairness, path, check, owner's page). COORD = the coordinator (opus).
"Re-run" = repeated by COORD. "Read" = COORD opened the cited lines. Otherwise the critic's word, marked so. No `make test`, no timing of record.

RULINGS (main, 2026-12-25): all accepted as proposed. F1 to F9 and F11: revision 2 of the note and the page, by a fresh architect, then a short re-check of F2, F4, F5. F2's warning went to lane k262 as its R-1. F4: the smaller road is written as a full candidate beside the join, neither favoured by the scoring. F5: his option is scored in its best form (named groups, a reason on each pair). F6: captures step 4 (U4d) does NOT wait for the ties; the properties step comes after it. F11: `untie-price` is withdrawn (D186 answers it). Process: opening the condition in a real compiler becomes the standard for an "already allowed" claim (docs/dev/guide/critics.md, with revision 2).

## VERDICT: NOT READY. The direction holds; four claims under it do not.
A choice should depend on data: the second reader agrees (74 of 88 carried, the note says 77), and every wrong result found came from a condition that asked HOW a scan was made instead of whether it is exact.
What must change before the owner reads it: the window search is not "one line" away from the backtracking engine (F1); "exact" is two facts and is missing on five ties (F2); the count and "17 against 1" do not compare like with like, and a simpler step was scored unfairly (F4, F5); the captures work gives no ride (F6). His page repeats F1, F5 and F6.

## Findings
**F1 (design, doc). "One condition stands in the way" is false; there are three. Re-run.** SOUND-1, FAIR-2, COORD.
C1 opened and the match-here machine built, `(cat)` is REFUSED: "internal error: the cover walk's SPAN or NOMATCH is finished by a row that is not `report`/`nomatch`" (`emit_cover`, emit_dfa.c:16682). With that check opened too it compiles; SOUND: 23 patterns moved, answers equal to libpcre2.
So section 5 row 1 ("written: yes"), the short answer 1 and the page's "One hand-written line beside the lists says no" are wrong. findwhy did not show it: it spliced two artifacts' C text.
PROPOSED FIX-NOW: three conditions, named; the emitter's check asks "does some row take this hand". On the page: "three places say no, and one small piece must be built".

**F2 (answer: a give-up). "Exact" is two facts, and five ties lack it. Re-run.** SOUND-2, 3, 5.
(a) Live today: `^(?=([a-z]+)+@)a` on 30 `a` returns -2; without `^`, no match in microseconds. Tie 9 asks "was a COUNT widened" (`prefilter_collapsed`); an erased lookaround also widens. Filed by main as K262 during the round. For its text: libpcre2 at its default limit also stops (-47) from 22 `a`; "no match" is the right answer, not what it returns there.
(b) Opened: `(?=([a-z]+)+@)a(?=(@))` with the window search on the widened scan: 27 ms at 22 `a`, -2 at 30; today 3 us. Only C4's "erased" half holds it. The note lists 31 and 32 without `exact`, and design decision 5 says C4 "could be dropped".
(c) Tie 10 is filed "only a preference is left". It is a claim about what the search proves, so safety.
PROPOSED FIX-NOW: datum `exact` becomes "what was widened: nothing / a count / an atomic group / a lookaround"; add it to ties 6, 9, 10, 31, 32; decision 5 may drop only the evidence half of C4.
Warning for K262's lane: do not swap all readers to `pcrec_cand_lang_exact`. Tie 17 would then lose a first jump that erased scans have today (`REQ_HANDOFF 0` on the pattern in (b)).

**F3 (speed: growth). Tie 6 is not only a price. Re-run, instructions.** SOUND-4.
A scan in front of a pattern that can match nothing makes find-all quadratic when the scan is widened: `(?:(?>(a)|a[^z]*)z)?` on n `a`: 49, 194, 773 million at n = 4, 8, 16 thousand (today 1.1, 2.0, 3.8). `(b)?`, an exact scan, stays linear.
PROPOSED FIX-NOW (text): section 4's row says so; `exact` on tie 6 mends it.

**F4 (design). The simpler step was marked down by the scoring. Read (`forms.py`).** FAIR-7, corrected by COORD.
Form (c) gets the same verdict as (b) on all 51 conditions by construction (`c=b`). Its "37 not carried" are the masks, and step T1 removes 30 of those without any property list. So (c) with T1 carries 71, by an exception 10, by hand 7; (b) carries 77 and 11.
What (b) adds is one place where a method states its answers. The count does not measure that, and it only pays when a second finisher exists.
PROPOSED FIX-NOW: the note compares (b) with "(c) + T1" and says which later method pays for the rest. COORD's leaning: T1, T2, then one named question per datum; "the giver states it" becomes a register row that the split or the moving-groups DFA triggers. It is the same road, stopping one step earlier.

**F5 (design, doc). "17 against 1 and 3" counts lines to READ on one side and rows to WRITE on the other. Read.** FAIR-6, 8, COORD.
The accepted note for that DFA makes it a DFA artifact (`fit.chosen` stays the DFA; `tdfa_arch.md`, "Stage 1's route"). So most of the 17 lines keep a true answer untouched; the lines whose datum is the groups are three (1, 2, 42). Under (b) nine answers must be proved for the same method.
19 of the 22 "value beside the pair" lines count as "carried" under (b), where the same test still has to be written. The "control" of 22 sites counts tag nodes and lowering too, so it does not confirm 17.
The owner's option in its best form (a named group such as "finishers that take start and end", a reason on each pair) was not scored. A group named by what it takes IS the join, which is the honest bridge to his idea.
PROPOSED FIX-NOW: give read / edit / prove for each form; show his option with groups.

**F6 (design). Nothing to ride on. Read (`fixcap_design.md` 4.2, plan.md).** FAIR-9.
T3 "rides captures step 4: each reader is moved once". The readers already got their "who asks" argument in U4a, which is on main. What is left (U4d) changes the accessor's answer, the memo keys and a few sites, not the ~40 lines. T3 is a second touch of its own. T2 and T3 also both edit `cc_finisher` and `lc_finisher`.
PROPOSED FIX-NOW: size T3 alone; order it after U4d; the page drops "so each line is touched once".

**F7 (design). The 88 are not all. Read in part.** COUNT-4 to 8, FAIR-10.
COUNT lists 47 candidates; COORD does not accept them all: the size ladder's rungs (12) mostly undo what a method did. Read and accepted: three choices by a row's IDENTITY through a function pointer (emit_dfa.c:16341 `== emit_rev_end`, :17233 `!= lmwalk_proves`, :18664 `== emit_cover`), `possessify` and `revdet` run only for the VM (select_engine.c:864, 883), and the refusals in `emit_cover` and the landmark walk (:17286-17297).
A refusal is a forbidden pair: F1 is one. About 14 stand in `missed.tsv`, not all read by COORD.
PROPOSED FIX-NOW: a site-map row for refusals and one for identity compares; "all 88" becomes "the 88 listed".

**F8 (design). The check would not see F7. Counted.** FAIR-10, 11, 12.
Its pattern finds 188 lines. Adding the route and engine constants gives 390, and pointer compares are in neither: `s->route != CAND_ROUTE_VM` (tie 23's own line) passes unseen. "The list may only shrink" would refuse a legitimate reader, and the script cited as its model has no such list.
PROPOSED FIX-NOW: widen the pattern, add pointer compares to the plants, allow an addition with a reason.

**F9 (design). Tie 33 is "not written", not "no price yet". Re-run.** SOUND-6. With its condition opened, the compiler dies with signal 11 on `(\d+)-(\d+)`. In class *profit* someone may open it on a timing. PROPOSED FIX-NOW: class *fit*.

**F10 (doc). The second reader's 15 disagreements under (b), of 88.** COORD judged by reading the two notes: 35 and 36 are prices by the note's own definition (36 is "must beat the start search's set"); 25 and 26 are half data, half price; 10 goes the other way (F2c); 2, 4, 8, 17, 28 are the same thing under another word; 12 is OPEN: joined by "looked-for" alone it might drop the test in front of the VM, which is K64's shape (COUNT-9, SUSPECTED, not run). Under (a) the second reader has 53 / 25 / 10 against 64 / 22 / 2.
Three lines of ties.tsv are misdescribed (11, 24, 51). PROPOSED DOC: print both readers' counts; correct the lines.

**F11 (doc). The owner's page.** FAIR-1, 3, 4, 5, 13, 14, 15. PROPOSED FIX-NOW, all text:
- "A pattern with a back reference ... nobody has written that code": `(a+)x\1` already jumps by `memchr`, in its loop too (re-run). Say: "it jumps to a needed word; the searches for the next start are not written for it".
- "Half of it is already built": positions are declared, but 28 of 41 conditions ask for something that is not.
- "is one start tried or many" is declared today (`.one`); take it out of the list of missing facts.
- "That is how we came to have 32 ties with no known reason": 15 of them are pairs, 17 are hand-written conditions.
- "for `(cat)`, but on 8 to 16 of 96 patterns": one pattern is not 96. And those counts are for after the kit's loop mend.
- "past about a dozen": the evidence already names 15 data, 8 of them not positions. State the list and its size.
- His "ok today might not be good tomorrow" gets no direct answer. K262 is the best example there is: a tie judged "needed" and "still true" was wrong.
- `untie-price` is answered by D186 (a choice change needs evidence per regime, no regime loses). Drop it, or ask whether he wants to relax D186. `tie-form` is the right question, with F4's shorter road as a choice.

## What held
- The totals re-add; 88 = 51 + 37; all 37 masks read as listed; 28 repeat their hook, 2 differ.
- Window search in front of the VM on an exact scan, scans in front of nullable patterns, `\G`, `\K`, look-behind, empty matches, find-all, UTF-8: no wrong answer (SOUND, 2,909 to 5,261 checks per artifact, each shown to have moved). The faults are give-up and growth only.
- "Backward search, then the VM: used today" is true. T1 and T2 can land with no byte moved (by reading); 29 sabotage rows sit on the mask table. T3 can too, except tie 9, whose repair moves bytes: K262 lands first, on its own.
- No collision found with backfloor or k261 (hunks read by FAIR). The `^` design's RM-3 asks for two facts that are not on the list (SUSPECTED).
- NOT TESTED: callouts, back references with a scan (refused today, no pair to open), ties 15, 45, 48, `rx_match`.

## For main
Next: a fresh architect revises the note and the page (F1 to F11), then a short re-check of F2, F4 and F5. K262 needs no wait. Critic texts: `review/`; the compiler patch: `kit/lift.diff`.
Process: opening the condition in a real compiler found F1 to F3, reading had not; propose it as standard for any "already allowed" claim.

## Re-check of revision 2 (e10d9d378; one critic, 2026-12-25)

F2 closed but for line 33, F4 closed, F5 partly. Verdict: the question goes to the owner after edits. Ruled by main: all accepted. R1 (at least 4 changed, not 3), R2 (no reading shown to be saved), R3 (his list can stop the build too), R4 (34 repeats, not 36), R5 (the join's event is the start of the moving-groups DFA's design; the first datum is who fills the groups). The page carries the wording P1 to P7; the note carries N1 to N5 as a block at its top, which wins over the text below it.
