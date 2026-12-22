# CRITIC RULING: looklocate2 (r271)

## Dispositions checked

- F1 FIXED: "contains" withdrawn (finding 3); the general form has a declared cost row, its witnesses in a table. See RULING-2 for what the row leaves out.
- F4 FIXED: D191 item 3 cited word for word; question 6 publishes one run value with its consumed extent, the second candidate private to the walk's result. This matches the manager's F4 ruling. Checked in code: no reader in src/opt or src/ir; `pcrec_run_pin` takes the one `ReqRun`; `set`, `pieces` and `never` do not depend on `rb_top` (src/facts/req.c, `pcrec_req_walk`).
- F9 FIXED: D160 cited, floor superseded as ruled, `freq` recorded as amending the form, two misses listed. Picks re-run, all as stated (6 of 6). The ruling asks for the misses' stop counts: `qnt-bounded-4b` with the table is "not re-counted", so that count is owed.
- F10 FIXED: D191 addendum 3 cited as a cost ruling, its re-measure condition and the x4.4 cell (x1.29 at T) in decision 9.
- F11 FIXED for the table (question 4, decisions 7 and 8). Its quote is misapplied: RULING-4. The span half has the same gap: RULING-3.
- F13 FIXED: [L3-BOUNDED-RUN-REFINE] and r66 EMIT-1 cited; row text matches.
- F25 FIXED: four texts, the gain rows, 5.6%, x25 against x43 reconciled, question marked answered.
- F26 FIXED: addendum 5's condition stated, the exception marked as the manager's reading, the false owner quote gone.
- F28 FIXED: [LOOK-STARTSET], K189, D186 addendum 3, "designed together", D207 against D160 all present.
- COORD-1 PARTLY: K192 is cited, with a hazard section and a growth check, but only for the span half: RULING-1.
- F8 FIXED: 146/148, 110/114, 0 lost, quoted as ruled. F17 FIXED: a family row is proposed in the register's columns.

## Findings

### RULING-1: the UTF-8 table ALONE turns a linear utf8 search quadratic (K192), so "the table depends on none of these" is false
CONFIRMED. Severity: speed (x270 at 1 MiB) / design. BLOCKS ACCEPTANCE: the note's order lets the table land before the K192 fix. Sections: question 5 item 3; "The hazard"; "must decide" 10; finding 5.
Command: RULING/g.c on tree T, `(?<=ab)ab[a-z]*q` (a corpus pattern), `-e utf8`, subject `abab ` repeated, last byte `q`, one search, instructions:u, process start included:

| build of T, `-e utf8` | 256 KiB | 512 KiB | 1 MiB |
|---|---:|---:|---:|
| no table (today's default) | 9.7 M | 19.2 M | 38.3 M |
| 30% table | 658 M | 2,604 M | 10,361 M |
| 30% table, `-fno-req-handoff` | 8.2 M | 16.2 M | 32.3 M |

Mechanism, seen in the emitted text (kit/pc.sh base utf8): without rates the pre-check has only `memchr 98`; with the table it adds the necessary byte 113 as a gate, and the re-entry repeats it. That is K192's shape. No span change is involved.
Rulings: K192's record says it is "fixed first" for [LOOK-LOCATE]; D212 addendum 5's reading puts the whole follow-up, table included, after unit 4. Question 5 puts unit 4 and K192 "Before the span half" only, and frees the table of both. Requirement 10's growth check covers only the span unit's moved patterns.
FIX: item 1 becomes "before EITHER half: unit 4 (the ruling's order) and the K192 fix (the table widens it too)"; item 3 says the table is independent of RM and the span unit only; the hazard section gains this row; decision 10's growth check also runs the table's movers under `-e utf8`.


### RULING-2: the cost row covers 11 of 139 patterns; the other 128 take a known losing regime with no row, which D186 allows only as an owner-approved exception
CONFIRMED (text and the note's own numbers; I did not re-measure them). Severity: speed / design. Does not block acceptance if the text is fixed. Sections: "The general form", Goals ("Traded against"), "Open questions".
- D186, choice change: "no regime loses beyond noise; a losing regime narrows the row's condition. A trade that cannot be made loss-free is an explicit EXCEPTION the owner approves."
- The note states the wide span whenever it holds the consumed landmark, and gives a cost row only where it does not (11 of 139 byte-mode DFA patterns of T). For the rest it already measures a loss: `(?<=qz)e`, `z`-dense, 0.085 G to 4.054 G (x48). It also says "every pick change loses on text dense in the newly picked byte".
- So the owner's part is not conditional on the design's numbers: he must approve an exception or a narrowing. The note names only the discussion before a narrowing. D212's text for that discussion is scoped to [FLIP-LOSSES] (b) and (E), so D186 is the governing record here. D212 addendum 6's reason (degenerate subject, `--analysis` cures it) is precedent and, by its own reading, "does not replace that discussion".
- "None" is right for questions that must be answered before the design starts. It is wrong as a statement that nothing is owed.
FIX: say in the general form that the contained case is also a D186 choice with a known losing regime; change "None" to "None before the design; one comes with it: a D186 exception (or a narrowing) for text dense in the newly picked byte, with `(?<=qz)e` x48 as its example".

### RULING-3: the span half has no off switch, and the note does not say one is owed
CONFIRMED (kit/pc.sh). Severity: design. Does not block acceptance; one line in "must decide". Sections: question 4 "Separating the two effects", decision 7, Requirements row D195.
- The note reads D195 as "a mechanism that can be slower gets a public deny" and applies it to the table only. The span half can be slower (x48 above, x6 on `(?<=the )e[0-9]{1,3}xqz`).
- No existing flag gives today's pick back. Wide build, `(?<=qz)ef\d`: `-fno-req-handoff` still searches `z`; `--memfn=no-pres-ctx` still searches `z`; `-fno-req-run` drops the run check and searches `q` from the start row. Today's build searches `f`.
- "Each has a switch today" lists the span's switch as "the binary, before and after", which is not a switch a caller or a test has.
- Records that pull apart: span_arms.md §3.7 shipped L3 on the coarse `-fno-req-run` and "adds no bit"; that was acceptable while D191 addendum 3's rule kept L3 at "no loss against the merge base". The span unit removes that rule.
FIX: add to decision 7: the span unit's deny, public by D195 or argued against it, and what it restores (the consumed landmark).

### RULING-4: the owner's off-switch words were said of the pattern-based form, which is not built
CONFIRMED (plan.md [UTF8-RATE], `utf8-weighting`). Severity: doc. Does not block.
His sentence in full: "We have the pattern, can we just use that to fudge the generic table? Use one of the optimization flags you freed up to turn it off but based on the pattern, fudge structural bytes". "It" is the pattern-driven raise. The later `utf8-table-form` ruling chose the fixed table, and the row says "(the pattern rule is not built)". The note cuts the quote after "turn it off", calls it "the owner's words on the table", and uses it to close an owner question ("already in his words on the table"). The row's "a public deny bit if it ships as default" is the filer's gloss, outside the quotation marks. The conclusion stands on D195 alone.
FIX: rest the switch on D195 and the row's gloss; give the quote whole, or drop it.

## PROBED-AND-HELD

- Quotes against their records, 9 match: D191 items 2 and 3, addendum 2 (order, go briefing lists the remodels), addendum 3's "each re-measured against the base it then has" and the third trigger in the code comment (src/facts/req.c), D160 and addendum 1, D186 addendum 3, D212 addenda 5 and 6, `context-producer-home`, the r268 rulings F4, F8, F9. The one misapplied quote is RULING-4.
- Question 5's inner order (census, RM, span unit; a stopped span unit lands no RM) agrees with D191 addendum 2. K192 before the span unit agrees with the r268 ruling. What fails is the table's place: RULING-1.
- D212 addendum 1's hold: the exception is correctly marked as the manager's reading, and the build go is still asked on the reviewed design.
- One run value: no conflict found with D191 item 3 or the F4 ruling (F4 above). Compound artifacts are untraced, and the note says so; not checked here.
- Floor cells under the 30% table, utf8: `😀` 128, `😀{2,4}` 128 with the loop 159 to 128, `Straße` 83, `@é` 64, `user@例え.jp` 64, `(?i)abc` 66/98. All as the note states.
- Rulings in force that disagree: D160 "an abi event when built" against D207 (the note says so, and D207 is later); D160 addendum 1's floor against the 30% choice (ruled, r268 F9); D195 against span_arms §3.7 (RULING-3). No others found.
- The movers count (1,893 of 13,175, 14.4%) matches u8rules_report.md. The census rows were not re-run by me.
- Not checked: the instruction counts in the note's four-text and `qz` tables, and RM's site list (the other critic's).
- Leak: the session's git-status header showed recent commit subjects; not used.

## End

CRITIC COMPLETE
