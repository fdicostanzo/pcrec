# CRITIC RULE: looklocdes-design (r275)

## Findings

### RULE-1 SPAN already fails goal 3 and the frozen STOP row, and no owner question covers it
CONFIRMED (design text against itself). Goal 3: "no more than 5% worse on common text". Verdict table: "STOP: a common text ... loses more than 5%". The design's own counts ("Cost by regime"): 8 of 30 byte-change movers are worse than x1.05 on English-like text, 7 at +6 to 8% and `(?<=ab)(?i:cdef)` at x3.8. Yet the cell table predicts that cell "0.8 to 1.5" and the predicted verdict is "to the owner, then GO". The verdict table times only three named common cells, so the other losers are never measured. Also the "byte stays" group has 3 of 21 worse on text dense in the picked byte (x2.2, `(?<=a)a(\w)\1`): that regime has no verdict row (it falls to GO) and is not in the question. D186 (and add. 2): a losing regime narrows the row, or the owner approves an explicit exception. The one question asks only about "dense in the NEWLY picked byte". Smaller: goal 3 says "at least x5", the verdict passes when only half the cells reach it.
Severity: speed / design. Unit: SPAN. Sections: Goals, Cost by regime, Timing verdicts, Questions. look_locate.md goal 3; "Cost by regime"; verdict table.
Smallest fix: narrow row 9 (margin) until no common-text loser remains, or put the common-text and same-byte losers, with numbers, in the owner question; correct the predicted verdict; add a verdict row for dense-in-picked.

### RULE-2 Goal 5 is false under `-e byte`: `-fno-default-rate` does not give back the pre-unit C
CONFIRMED. `kit.py c RULE M byte 'foo\d+bar'` against `PROTO_NODEF=1 kit.py c RULE TB byte 'foo\d+bar'`: M has `REQ_BYTE "98"`, `REQ_RUN "[30-39]626172"`, `FINDINGS "byte-rate=default:1822..."`; with the switch `REQ_BYTE "111"`, `REQ_RUN "666f6f[30-39]@2"`, `byte-rate=none`. Byte compiles had a default table BEFORE the unit, so the switch removes something the unit never added. Goal 5 ("with the off switch set, the C is byte-identical to the C before the unit") holds only for utf8. D195's deny is meant to undo the slower mechanism; this one also adds a new, unmeasured behaviour on every byte compile. The departure's argument ("findings.md §2¶3 forbids testing the encoding next to a rate") does not force this: the switch could refuse a block by a property the DATA declares (the new block says it is deniable), which tests no encoding.
Severity: design / answer-identity of the deny. Unit: TABLE. Sections: departures row 3, "Off switch"; goal 5. src/core/findings.c `find_derive_byte_rate_status`.
Smallest fix: key the switch on the new block, or state the byte-mode behaviour in goal 5, the spec hunk and the owner briefing (it is a second, different flag meaning).

### RULE-3 The table's gate on `six-table-run` (or a ruling to go without) is dropped, and the owner is not asked
CONFIRMED (text + record). Arch note item 7 and "Order": "The table's numbers wait on `six-table-run` or a ruling to go without" (REQ-OPEN). The design says only "Numbers can be swapped" and "No result is recorded"; its Order section lets TABLE land with no condition; "Questions for the owner: One" omits it. I checked pcrec-bench outbox_to_pcrec.md: newest entry O-130 (12-15), no u8 table result; the window was granted by I-194. The owner asked for that run (utf8-table-form: "perhaps we get bench to run the utf with a variety of fixed utf freq tables. I'm curious if there are unintended changes"). The plan row [UTF8-RATE] `next:` also says read the result, THEN design.
Severity: design. Unit: TABLE. Sections: TABLE "Numbers can be swapped", "Order", "Questions".
Smallest fix: state the gate in the TABLE unit, or add the second question ("ship 30% without the six-table result?").

### RULE-4 Goal 4 is false with the shipped table, and the note's "known misses" are dropped
CONFIRMED. Goal 4: "the first searched byte is no longer a script's shared lead or continuation byte". `kit.py c RULE TB utf8 '😀'` emits `memchr(..., 128, ...)` (REQ_BYTE "128", run f09f9880@3); `'😀{2,4}'` the same at +3/+7; `'Ā'` searches 128 (run c480). 0x80 is a continuation byte. The note ("Known misses, recorded") says lit-1ch-4b and qnt-bounded-4b still search 0x80 and that the latter's stop count "with the table is owed". The design mentions neither.
Severity: design / doc. Unit: TABLE. Sections: goal 4, TABLE. look_locate_arch.md question 4.
Smallest fix: narrow goal 4 to the lead-byte case (K189), copy the known misses and the owed count into TABLE.

### RULE-5 "D160 is amended in form" understates it
CONFIRMED (text). D160 "Shape": continuation bytes rated common; lead bytes get structural shares "by sequence length, not by script"; add. 1 wants 2-byte lead > continuation > 4-byte lead. The G1+G2 table weighs code points equally (so large repertoires, CJK above all, set the lead shares) and rates 0x80 at 3,977 ppm under 0xF0 at 76,187 (note's numbers). The owner's "fixed table 30%" authorises the table, so no new owner ruling seems needed; but the record must say the Shape paragraph and add. 1's order are superseded, not only `cpfreq` -> `freq`. The note said the floor is superseded by a manager ruling; the design does not carry that.
Severity: doc. Unit: TABLE. Section: "Spec hunks ... Decision".
Smallest fix: write the D160 addendum naming both superseded parts and quoting the owner's ruling.

### RULE-6 "Closes: [SPAN-PICK-UTF8]" drops half of that row
CONFIRMED (plan.md). The row: "Under `-e utf8` the blind pick is NONE today; the byte-encoded-over-UTF-8-text gap has no prior"; its trigger is a priced two-member row that must serve BYTE-encoded compiles on UTF-8 text, or a priced row on NONE. TABLE serves only `when utf8`, so byte compiles over UTF-8 text are unchanged, and `-fno-default-rate` keeps NONE. The note says "answered by this table", which covers only the first half.
Severity: doc / maintenance (a lost row). Unit: TABLE. Section: TABLE "Closes".
Smallest fix: re-scope the row to the byte-encoded half rather than closing it.

### RULE-7 Departures from the accepted note that are not in the departures table
CONFIRMED (text). (a) Note register rows 31/32: "At its landing main files a kit request to re-read both"; design says only "fires the triggers", no kit request. (b) Note question 6 constraint 1 lists what the choice MAY read (engine verdict, primed, K's sign, two candidates, options); rows 5 and 9 also read the byte rates (item 1 says so, without flagging it). (c) Note "General form": each artifact states "the widest span its machine can restart from that still holds the consumed landmark"; row 9 `nothing-rarer` states the narrower run although the wide one holds the landmark. The note allows a D186 refinement, so this is defensible, but it should be in the table with its reason. The three listed departures are fair in substance; row 1 puts words in quotation form ("a second freq block needs no code") that the note words as "The format, resolver, digest and kit offer need no code".
Severity: doc / maintenance. Unit: SPAN, TABLE. Section: "Where this design departs".
Smallest fix: add rows for (b) and (c); put the kit request in TABLE's landing list.

### RULE-8 Row 9 decides by pcrec's prediction of the kit's pick
SUSPECTED. Row 9 asks `pcrec_run_scan_index` which position of the wide run is rarest. The tree says the kit's scan position "is the kit's reply, and may differ from it" (src/facts/req.c, comment on `pcrec_req_pick`; match_api.md §6.3.7¶7a). D157/D161: the pick among positions is the kit's. If they differ, the wide run is stated and the kit scans a consumed byte (paying only a longer compare, the 73-pattern loss row 9 exists to remove), or is withheld although the kit would have gained. Confirm by: for every mover and every nothing-rarer pattern, comparing the emitted memchr offset with the row's assumption, under byte, u30 and a custom --analysis, with fold/class positions.
Severity: maintenance / speed. Unit: SPAN. Section: table row 9.
Smallest fix: a check asserting agreement on the movers, or state in row 9 that it is pcrec's admission estimate and name the K35 population that guards it.

### RULE-9 The owner's acceptance on `(?<=é)x` is reported short
CONFIRMED. The question says "He accepted the same kind of loss on `(?<=é)x` (D212 addendum 6), but for that pattern only." D212 add. 6 (manager's reading): the stated reason is GENERAL (a loss that needs a degenerate subject and that `--analysis` cures is acceptable), brought to a later flip-recovery-bar discussion as precedent, which it does not replace. "For that pattern only" drops the precedent; the discussion is still owed.
Severity: doc. Unit: all. Section: Questions for the owner.
Smallest fix: quote his words ("someone wanting to search something as degenerate as a subject full of x's has to provide some assistence like an analysis") and say it is precedent, not a standing yes.

## PROBED-AND-HELD
- D191 item 2 (REQ_BYTE stays a consumed byte) under SPAN: `(?<=qz)e` keeps 101, `(?<=é)x` keeps 120, `(?<=abc)\d` and `(?<=\x00\x01)[a-z]+` keep "none" (S2, byte). 4 witnesses, shortest 5 pattern bytes.
- F-1 cases move as the note said (`no-landmark` row): 2 witnesses.
- Two new public bits are allowed: D212 "no public flag bit at design time" is FLIP-LOSSES's (its add. 3 reads it so), [FLAG-DEMOTE] has landed, D195 wants a public deny for a can-be-slower mechanism. Never-used bits follow D195 add. 1. The owner's "Use one of the optimization flags you freed up" is attached to the pattern-driven raise (note, question 4), which is not built.
- D212 add. 1 hold: add. 5 excepts "[LOOK-LOCATE] together with the [UTF8-RATE] table", so RM, TABLE and SPAN are all covered (manager's reading, labelled as such in D212). Add. 6 keeps it.
- D207 (no abi step), D195 naming/deny rule, D191 item 3 (one run value; second candidate private), D186 add. 3 (regime rows only; no conflict): held on reading.
- Owner quotes "fixed table 30%" and "It should be based on all utf, whatever that means" match plan.md.
- Standing questions: the choice table is a sibling of rn_choice_rows/rb_top_rows and joins the shared walker (RM commit a): held. General form and unlocks are the note's (exact-context scan row, [LOOK-STARTSET]); no new finding.
- The D160 amendment does not by itself need the owner (RULE-5).

## Not checked
- English-like counts in "Cost by regime" were not re-run (RULE-1 rests on the design's own numbers).
- RULE-8 not probed (compile cap 30; about 14 used).
- Plan rows other than those naming look-locate, byte rate, utf8 prior, flag bits, --analysis were not read in full.
- cli.md / match_api flag lists for the two new switches (READY's ground).

## End
CRITIC COMPLETE
