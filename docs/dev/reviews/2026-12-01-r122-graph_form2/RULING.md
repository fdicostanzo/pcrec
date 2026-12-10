# RULING critic, round graph_form2 (r122)

## Findings

### RULING-1 — the e2-placement LEANING's reasons contradict endmark.md §R.2/§4.1 and D164 add. 4/add. 5 (CONFIRMED from the texts and code; design; effort S; blast radius: owner question 3, S6, S26, PR-2)

The LEANING (note:398): "a row of the one table. It reuses the built end-mark machinery (S26: the variant machine set, its swap and its `drop-end-mark` rung) and needs no checker component in the state key".
(a) THE REUSE CLAIM IS FALSE AS STATED. endmark.md §R.2 (design of record, :159-160): "(Multi-character trailing lookaheads, E2, stay an AST rewrite: they have no "today's machine" to keep.)"; §6 E2 = "the pass ON for L7 over `A_LOOK`" over E1's `A_ENDMARK` node (§4.2), and `grep -rn 'A_ENDMARK' tree/src` = 0 hits (E1 unbuilt). The built swap is the rev-end form's: `revend_choose_form` (compile.c:570) runs only `if (pcrec_revend_form_asked(&cx))` (:3278) and swaps only `if (job->revend_form != RF_TAGGED) return;`; the rung's `fit_end_mark_applies` is `revend_form == RF_TAGGED` (:1121) and its verb is "retry with the rev-end walk's two-seed form (no match-end mark)" (:1756). An E2 artifact has no view-based set to swap back to (dropping the mark = the VM). What E2 does reuse is B3's ACCEPT VALUE (`Dfa.tagged`, the tagged anchored scan, emit_dfa.c:15409; endmark.md §R.8 unlock (D): "E2's forward `ACC(b)` rides the same accept value").
(b) PER ARTIFACT, NOT PER NODE. D164 add. 4 (Frank): "if a pattern uses it twice, include it in both places"; add. 5 Q3: "Addendum 4 is PER ARTIFACT over the machines that answer the end from an automaton (forward, reverse, anchored DFA)". A lowering-table row chosen per node (E2 for one lookahead, product/A_CTX for another, the view for a `$` in the same artifact) is the mixed artifact add. 4 rules out; the note raises add. 4 only for the PRODUCT (S26, note:121, :358), not for its own leaning.
(c) POSITION. endmark.md §4.1 places the E2 pass "after `pcrec_discharge_atomic` and before `pcrec_callgraph_build`"; the note puts S6's rows at PR-2's window, "before ... `pcrec_discharge_atomic` (:2932)" (note:231), and calls a later position "its own unit". The leaning does not say which governs E2.
FIX: restate the leaning's reasons: E2 reuses B3's accept-value distance and needs E1's node and pass; its choice is artifact-scoped under add. 4/5 (a `$` in the same artifact lowers too); name its position against PR-2's window; drop "its swap and its `drop-end-mark` rung".

### RULING-2 — R2 (b) drops r121 F4's REQ-OPEN clause and states minus-i-over-result as settled (CONFIRMED from the texts; design; effort S; blast radius: R2, S5's design-step line, owner record)

r121 F4's accepted wording: "the place-walk widens (`i`) or narrows (`-i`, back to S4's as-written set) `open`/`file` edges, and any explicit record at a place marks the result's edges decided so an outer place stops; what `-i` over an `&`/`~` result does stays REQ-OPEN minus-i-over-result (category 2)". The note (note:265 (b)): "a place's explicit `i` widens, edge by edge, only the `open` and `file` edges of the operator's RESULT, and an explicit `-i` narrows them, back to S4's as-written set": the subject of "narrows them" IS the operator's result, i.e. exactly minus-i-over-result, and the REQ-OPEN clause is gone. note:351 (S5 design step) repeats it: "widening (`i`) and narrowing (`-i`) of `open`/`file` edges of a result". Against note:43 ("only `-i` over the result of `&`/`~` is unruled (minus-i-over-result, category 2)") and note:82 (REQ-OPEN minus-i-over-result). A restated sentence with its exclusion dropped.
FIX: append r121 F4's last clause to (b) and to note:351 ("what `-i` over an `&`/`~` result does stays REQ-OPEN minus-i-over-result").

### RULING-3 — owner question vm-fallback-regex-text: TODAY and EXAMPLE show a module refusal, not the size cap it asks him to confirm (CONFIRMED by run; doc (owner question); effort S; r120 F15/RULING-8 not fully fixed)

The question (note:399): "Confirm that a regex-text pattern keeps today's behaviour at the size cap ... TODAY (run at T, C-30): `(?<=foo)bar` compiles to the VM under the default engine and is refused under `--engine=dfa`." Run at T: `(?<=foo)bar` -> `RX_ENGINE_WHY "(\?<=...) at pattern offset 0"`, and `--engine=dfa` -> "(?<=...) requires the VM engine, which --engine=dfa excludes": the lookbehind's module stamp, no cap involved. The EXAMPLE ("the same today for any pattern whose product would exceed the state cap once [ENG-LOOK] lowers its lookaround") is a restatement, not an example. A true cap instance at T: `(?:a|b)*a(?:a|b){20}` -> `RX_ENGINE "vm"`, `RX_ENGINE_WHY "dfa overflowed: >32000 states at pattern offset 0"`; with `--engine=dfa`: "pattern too complex for the DFA engine (>32000 states; try --engine=vm)", rc 1. r120 RULING-8 faulted rev 0's example for showing no cap; rev 1 shows none either.
FIX: TODAY/EXAMPLE = the overflow probe above (both engines' outputs), stated as what a lookaround product that overflows would do.

### RULING-4 — the [NEVER-MATCH] unlock quotes half its trigger; the fired half and the filed sibling [NEVER-DEAD] are omitted (CONFIRMED by plan text and run; design; effort S; blast radius: unlock list, S12, family list)

note:316: "trigger [NEVER-MATCH]'s own D77 clause, "a corpus count of provably dead patterns/branches that shows in size or compile time"". The row (freeze plan.md :791): "trigger: (D77) a corpus count of provably dead patterns/branches that shows in size or compile time, or span_arms L1's landing (its DEAD bit makes the whole-pattern case nearly free)", and its NOTE (2026-11-19): "the L1 half of this trigger FIRED with L1's build; its first measured case is filed as [NEVER-DEAD]". [NEVER-DEAD] (plan.md :1237, "`never_matches` names a pattern the run walk lists `dead`") is the note's own population: run at T, `--emit-facts` on `ab(?<=cb)`, `(?=ab)ac`, `foo(?=bar)baz` each print `req_whole_run ... dead` (owner src/facts/req.c) beside `never_matches ... no`. So "lookaround-dead" already has a BUILT prover (span_arms L1, D191's build go) and a filed row; the product's emptiness would be a second home for the same fact, and the family/sibling lists do not name req.c's dead run.
FIX: quote the whole trigger, name [NEVER-DEAD] and req.c's `dead` run as the sibling, and say whether product emptiness joins that fact (one home) or the unlock is [NEVER-DEAD]'s.

### RULING-5 — "open and file" vs the recorded "only the open edges": the note states both two lines apart with no reconciliation (SUSPECTED; doc; effort S; for the predicate manager to confirm)

case-flag-by-spelling as recorded (COND-FAMILY.md :13713 heading, :13722-13723): "an explicit `i` widens only the open edges"; "An explicit `i` at a place widens only the open edges." The note quotes that (note:265) and then states (b) "widens ... only the `open` and `file` edges" (r121 F1/F4's wording, accepted). The `file` half rests on hole-flags ("replaces what was in force") and the manager's answer at explicit-case-category (:13878-13882: "the file's `i` is weak (the `file` mark), so `-i` at the hole narrows it"), which the note does not cite at (b). Under the ruling's words a `file`-marked case-sensitive edge would NOT widen under an explicit `i`; under (b) it does: two answers on a program with `@options` sensitive and `/(?i)${X}/`. Confirm with: the predicate manager's reading of "open" in that ruling (does it include `file`?).
FIX: cite hole-flags and the explicit-case-category answer as the source of `file` in (b), or ask the predicate manager to record that "open" in case-flag-by-spelling covers `file`.

### RULING-6 — e2-placement's EXAMPLE is hand-worked where the ruling asked for "an example run"; the answer both lowerings must keep is runnable today (CONFIRMED by run; doc; effort S)

r120 Manager rulings, F6: "the revision frames it as an owner question with TODAY, an example run, and a leaning". note:398 EXAMPLE: "(hand-worked from D164 and endmark.md, not run: neither lowering exists)". TODAY is run; the example's observable is too: `bar(?=baz)` `--emit-main`, `./e barbaz` -> `match 0 3` (VM at T), the span E2 and the product must both report. PARTLY applied.
FIX: add the run line (`match 0 3`) beside the hand-worked description.

### RULING-7 — "timing is free" restated with one of r121 F5's two conditions (CONFIRMED from the texts; doc; effort S)

r121 F5: record under R2 "timing is free provided the product carries per-edge marks and formability is judged at the definition (question 3)". note:274: ""Timing is free" holds on condition (a): the product carries per-edge marks"; note:265: "With (a)-(e), WHEN pcrec builds the operator is free." The formability condition appears only as collision 2's separate fact (note:266). A dropped condition in a restatement (small: collision 2 states it unconditionally).
FIX: "... on condition (a) and formability judged at the definition (collision 2)".

### RULING-8 — two quotations attributed to the wrong source (CONFIRMED by grep; doc; effort S)

(i) "members of existing record lists" is cited to arev.md three times (note:111 "arev.md §2.3's part", note:207 "(arev.md §2.3, "members of existing record lists")", note:333 "arev.md: ..."); `grep -n 'existing record' docs/design/stream/arev.md` = 0 hits; the words are roadmap.md:256 (A-REV area: "called by MEMBERS of existing record lists"). Inherited from rev 0 (:93, :209, :260) and re-used in rev 1's NEW register-row-13 verdict (note:207). (ii) note:43 puts the explicit-case-category Class line in quotation marks as the ruling; it is the record's statement of what was asked, his words being "i agree with your lean" (COND-FAMILY.md :13873-13878). Content matches the Class line word for word.
FIX: (i) cite roadmap.md §A-REV (S3); (ii) say "(the record's statement of the ruled lean)".

## PROBED-AND-HELD


Disposition table (r120 as the manager ruled it, line 310; r121 all accepted). "applied" for F1/F2/F3/F5/F7/F8/F9/F10 means PRESENT only (correctness: first-unit and family lenses).

| finding | disposition | where |
|---|---|---|
| r120 F1 | applied (present) | PR-2 shape: window before callout_sites/altcls/discharge, "lacks the call graph", "After the call graph MOVES AN ENGINE", AGREE/DIFFER list incl. co_choice/co_at and anf_head SUSPECTED (note:231); S18 "NOT PR-2's home" (:113) |
| r120 F2 | applied (present) | "Remodels that land first: None" (:239-241); PR-1/PR-2 rows (:230-231); complete/complement/product feature pieces (:241, :356); automaton type open with [AUTOMATON-KIT]'s words (:356); pruning-off, A&B width/req-run, place-walk moved to design step (:351, :356, :362) |
| r120 F3 | applied (present) | PR-1/PR-2 gates = emit_sweep + test-axes; REACH_POP; 7 laport rows; Hopcroft hazards (:230-231, :35) |
| r120 F4 | applied | S6 action record + chosen row on node (:101); S7 CHAIN->TABLE retiring the CALL_SPLICE test (:102); S14 ROW (:109); S8 (:103); seam back-flow (:330) |
| r120 F5 | applied (present) | S13 per-variant (:108); S26 SHARED (:121); S21 nine rungs + 6c (:116, :204); H-LADDER (:219); add. 4 question in design step (:358); guide KINDS OF ROW lists 6c (architecture.md:601) |
| r120 F6 | applied; question PARTLY (RULING-1, RULING-6) | S26 + placing table "RULED, designed, NOT built" (:121, :254); add. 1 capture clause (:280); question e2-placement (:398) |
| r120 F7 | applied (present) | truth-function general form (:278); A_CTX stays (:128, :344); [CLASS-SETOPS] parse-time (:282); D168 add. 1/3 cited (:10, :12) |
| r120 F8 | applied (present) | S27-S31, S34, S10's four partitions, D193 clients row (:122-129, :105, :257) |
| r120 F9 | applied (present) | S5 WIDEN, third/fourth consumers (:100) |
| r120 F10 | applied (present) | S3's 13 arms, S32, S12 three layers + reachable-only, C-27, emit_vm.c:11663 (:98, :127, :107, :159, :109) |
| r120 F11 | applied | one verdict (H-FLAGS interim, S13 :108; A-REV NOT CARRIED :216); P3 dropped (:235); Q1 no longer says "remodels the form needs" |
| r120 F12 | applied | A-FACTS -> [KIND-FACT-GK] (:217); rows 5/13/14/16/19/23 verdicts (:202-212); 6 free/4 trigger + row 15 (:118, :205, :209); row 1 (:198); A-VERDICT D80 (:218); H-HEADER (:222); PR-3 event re-stated, cstart excluded (:232); P2 dropped (:235) |
| r120 F13 | applied | D194 + addendum, "Right time" (:23); [FACT-READS] (:308, :114); D62 field-unless-argued (:96); ENG-LOOK acceptance test (:35, :249; verbatim plan.md [ENG-LOOK] body); D64/D67 triggers (:224) |
| r120 F14 | applied | node row "Lands WITH or BEFORE [ENG-LOOK]" (:376); M-4 difference line (:392) |
| r120 F15 | applied, Q4 PARTLY (RULING-3) | Q1 CONFIRM with all four omitted records (L3 close-out, 2026-11-06 GO, D194 S4, stage 2's re-check round) (:396); Q2 restated as ruled (:397); Q3 routed (:401); Q4 CONFIRM, cap half routed (:399); Q5 dropped (:401) |
| r120 F16 | applied | PR-4 (:233); place-walk in the AST area (:28); up-call + contract/test (:29, :329); round trip, shared Ctx, heap tab, Ast* body (:329-331) |
| r120 F17 | applied, NEVER-MATCH trigger PARTLY (RULING-4) | unlocks (:316-318) |
| r120 F18 | applied | D196 add. 2 quoted in two verbatim pieces (:40); D193 add. 6 cited (:10, :22) |
| r121 F1 | applied | (a), (b), (e) (:265); S4 (:99); S9 + design step (:104, :354); and-edge-mark same place (:82) |
| r121 F2 | applied | (c) with the length-2 witness (:265) |
| r121 F3 | applied | origin field (:96, :349); (d) (:265); ahead-placement REQ-OPEN (:82) |
| r121 F4 | applied WRONGLY in part (RULING-2) | (b) (:265), :351 |
| r121 F5 | applied; restatement PARTLY (RULING-7) | ruling recorded (:43); set-1 marks, category 2 plugs in (:265); Q5 dropped (:401) |
| r121 F6 | applied | mechanism / engine-move split (:377-378); written `&` row (:384) |
| r121 F7 | applied | tagged-checker row (:280); dependency rows name tag-edges (:377, :382); R6 "share S9 and the first-path rule" (:270); unlock (:321) |
| r121 F8 | applied | S9 design step (:354); R6 merge (:270) |
| r121 F9 | applied | R6 evidence (:270); op-list line (:355) |
| r121 F10 | applied | R3, R7, general-form limits (:267, :271, :280) |
| r121 F11 | applied | Q4 regex-text half only (:399) |
| r121 F12 | applied | S21 line (:363); R3 qualified (:267) |
| r121 F13 | applied | (:280) |
| r121 F14 | applied | seam row both sites (:329); collision 2 (:266) |
| r121 F15 | applied | mode-driver AS-IS, label values S15/S9, several/zero at S17 (:312, :112) |

Owner questions: 4 asked (2 CONFIRM, 1 restated, 1 new) + 2 routed/dropped, as ruled; each has TODAY, EXAMPLE, LEANING, Records; slugs lookaround-pause-lift, compare-means, e2-placement, vm-fallback-regex-text are plain words. Examples run at T (6 compiles + 3 gcc runs): `(a)(?<=\1)b` refused with the quoted message (Q1 true); `a|ab` / `ab|a` on `ab` -> `match 0 1` / `match 0 2` (Q2 true); `bar(?=baz)` vm "(\?=...) at pattern offset 3" (Q3 TODAY true); `(?<=foo)bar` vm and refused under `--engine=dfa` (Q4 TODAY true but off-topic, RULING-3).

Quotes verified word for word against the record (24): the six properties; "Design it with captures in dfa as a target ... it will be harder to retrofit"; proposal-to-proceed's "integrated into the pcrec compiler such that they can benefit the compiler itself"; M-4's request (elisions marked; "what level ... ast, graph, textual, or other?" :13612-13613); "graph-arch-start: yes" / "lookaround-pause: yes"; who-orders-shared; zero-in-set-one's mechanism reading; effects-capture-category; explicit-case-category's Class line (RULING-8 (ii)); case-flag-by-spelling's two sentences; one-scope-rule; resolve-then-insert line 4; hole-flags' "replaces what was in force"; BB checker-product "a product region's edges keep their case mark"; D64 and D67 revisit lines; D164 add. 1 ("Captures inside ...", "the forward DFA for trailing lookaheads (2 bench / 22 corpus VM->DFA)") and add. 3 ("where it pays: rev-end (B3), the VM, and the forward DFA for bounded trailing lookaheads"); D168 "READS A_CTX nodes and lookbehind bodies"; D193 add. 6 (both pieces); D194 S4 and the 2026-11-12 addendum; D196 add. 2 (two pieces) and add. 1-2's "Surface syntax is a separate, optional front-end unit, decided later"; [ENG-LOOK]'s acceptance test (plan.md [ENG-LOOK] body); [STREAM]'s GO and "built only on Frank's go"; [REQ-LOOKAROUND] next; [VLOOKBEHIND] waits; the plan rows' "waits: [GRAPH-FORM]'s architecture note ..."; [DFA-MIN-FAST]'s census and Frank 2026-11-13; [AUTOMATON-KIT]'s three phrases; the goal-2 owner addition (architecture.md:96); H-LADDER's and H-FLAGS's interim shapes (roadmap.md:513-515, :538-539). Defects: RULING-4 (truncated trigger), RULING-5, RULING-8.

D-row vocabulary grep (awk over freeze decisions.md for lookaround/A_CTX/intersection/checker/graph form/end mark/product): 41 rows hit; cited by the note: D23, D62, D64, D67, D70, D77, D153, D164, D168, D185, D189, D193, D194, D195, D196 (+ D80, D157, D158, D174 in passing). Uncited rows read: D18/D20/D88/D115/D116 ("product" = option product or artifact composition, not bearing), D55/D59/D66 (superseded by D67/D168 add. 2), D130 item 6 (A_CTX under [UCP] before the island: consistent with S27/S33), D151/D156/D161/D170/D172 (search rows, not bearing), D191 (span arms build go: bears through L1's DEAD bit, RULING-4). No in-force ruling contradicted beyond RULING-1 (D164 add. 4/5).

Fix-induced (b), greps over the whole revised note: RM-1/RM-2 (4 hits, all marked as withdrawn: :8, :241); "lands first"/"land first" (8 hits: :8, :22, :30, :239, :241, :267, :407 the empty set; :208/:217 register-row ordering, not remodels); P2/P3 (only :235, marked dropped); when-means-scope (:265, :401, both as dropped); "A_CTX deleted" (:344, marked withdrawn); the evaluate-by-kind wording: S1, R2 (d) and the design step read ORIGIN (:96, :265, :349), no surviving by-kind reader. RIDES FIRST on register rows 3/5/19 (:200, :202, :211) are conditional per-pass ride-alongs carried from rev 0, not remodels landing first. PR-3's event no longer fires on the toolkit's reachability (REGISTER-10 fixed). The new case-mark sentences agree with each other except RULING-2 and RULING-5.

## Out of my lens
- FIRSTUNIT/FAMILY: the E2 pass position (endmark.md §4.1, after the discharge) vs PR-2's window may be a second lowering-decision site if E2 is placed as a row (RULING-1 (c)).

CRITIC COMPLETE
