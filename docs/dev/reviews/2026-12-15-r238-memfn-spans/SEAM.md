# SEAM findings: r238 memfn-spans

## Findings

### SEAM-1 (DIS-2): the define/defined pair cannot carry a decline or a cross-state pick; the note gives two readings where there are at least three, and its body already decides one
- CONFIRMED. Severity: design. Effort: S (note text) / the design's H1+H2. Blast radius: RM-1, FU-2, register row 12 (A-PLAN), DIS-2.
- Note: DIS-2 (spans_arch.md:458-462), register row 12 A-PLAN (:247), RM-1 (:289-293), Seams STAY row "new calls" (:392).
- Both texts quoted correctly: flipcand Seams STAY row (flipcand:641) "none new (gen states facts; the kit renders)" and its A-PLAN reading (flipcand:451) "FIRES for R-54 (the kit's planning face takes the skip-or-step row)": both verbatim in DIS-2. FAITHFUL on the quotes.
- What the code at T says about the note's reading:
  (1) A define cannot DECLINE. memfn.h:1547 `mf_art_end`: "fails if a defined handle was never used (§14.0 item 1)". Defining every ELIGIBLE state to learn which ones the row keeps leaves a defined, never-used handle for each declined state, and the art fails. `mf_define` is also not pure: it writes file-scope text and registers a handle (memfn.h:1572; memfn_sites.c:923-947).
  (2) The existing calls take ONE `mf_site`. Today one STAY site is one state (`dir_fwd_skip`/`dir_rev_skip` build one `PcrecAdvance` per chosen K, emit_dfa.c:10542-10588). RM-1 asks the kit's first row to reproduce "greedy by count, lowest index on ties, at most 4" (:293-294). That is a choice ACROSS states (pick_skip_states:5509-5566 compares every state per pass). No per-site call (`mf_define`, `mf_ask`, `mf_wdecide`) can make it. It needs either a per-MACHINE statement (a new site shape, an `MF_SITE_ABI` seam event) or a per-state verdict, with pcrec then ordering and capping. So at T the "kit ROW event if the existing vocabulary carries the eligible set and the reply" branch (:295) is empty for the reading where the order moves. `mf_result` has no field for an ordered state list: `form_id` is "opaque; consumers never parse it", `row` is "never a selection input", `moved` is "never a pcrec guard input" (memfn.h:1408-1432).
  (3) The note omits the PURE calls that exist today. `mf_ask` (memfn.h:1624-1638, "THE DEFINE-TIME QUERY ... PURE: it writes no text, defines no handle ... Asked and never defined, a site leaves nothing behind") has 5 pcrec callers at T (known.c:462; emit_dfa.c:8033, 9514, 9928, 12780). `mf_wdecide`'s NONE call is "the decision only" (memfn.h:1837-1858). `mf_class.exists` = 0 already means "a form that searches nothing (NONE)" (memfn.h:1321-1323). So a PER-STATE skip-or-step verdict can ride an existing call with no new seam call: a kit ROW event, no MF_SITE_ABI. The ORDER and the CAP then stay pcrec's, which is DIS-3's question.
  (4) Ruling fit. The roadmap's A-PLAN end state is "ONE plan per site ... a pure function" (roadmap.md:464-466; next step "a plan call (facts and frame in, one plan out)", :468). D186 Relations: "The choice table is the kit's PLANNING face (... A-PLAN)" (decisions.md:10106). A pure ask fits that end state. Define-then-read does not: it is the define half of the EMIT face.
- R1 compliance: R1 says "do NOT resolve it in the kit note". The note's body already resolves DIS-2. Register row 12 says "the STAY choice is asked through a define-then-read call (...) ... never through the one-call door" (:247), and RM-1 says "(A-PLAN's define-then-read shape for this site)" (:293).
- What each reading costs. (A) flipcand, "none new": the choice cannot be known before pcrec writes the tables and check (b) (`mf_emit` returns no reply in a product build: memfn_sites.c:978-990 passes `res` NULL outside PCREC_CAND_TRACE), so it is unbuildable as stated unless pcrec still pre-picks. (B) the note, define/defined: fails at `mf_art_end` on any decline; cannot see across states. (C, unlisted) a per-state `mf_ask` verdict: pure, existing call, ROW event; the order and the cap stay pcrec's. (D, unlisted) a per-machine plan call: a new call and a seam event, the true A-PLAN shape; it reproduces "greedy top 4" inside the kit.
- Fix shape: DIS-2 lists (A)-(D) with this evidence and couples them to DIS-3. Register row 12 and RM-1 state the call as OPEN rather than define-then-read.

### SEAM-2 (DIS-3): DIS-3 quotes flipcand's weakest sentence; flipcand's own text says the cap LEAVES pcrec; D157, D149 and D198(c) bear on both readings, and a third reading is missing
- CONFIRMED. Severity: design. Effort: S (note text). Blast radius: H1, P-1, S2/S3, FU-2.
- Note: DIS-3 (:463-466), H1 (:416-422).
- Faithfulness: DIS-3 quotes only flipcand H12 (flipcand:722-724, "the 4-state cap's readers (`skip[4]`, `nskip`) once the choice is the kit's"), which could even be read as compatible with the note. flipcand's explicit statements are not quoted. Scope (flipcand:35-37): "the M2.1 stay skip's CHOICE (`pick_skip_states`, its 192-of-256 rule and 4-state cap) is delegated there (R-54 (3))". What is deleted (flipcand:652-653): "`pick_skip_states`, its 192 rule (`bestcnt = 191`) and its 4-state cap leave pcrec; the `skip[4]` choice becomes the kit's reply". NOT FAITHFUL at full strength. A related difference the note does not flag: flipcand deletes `pick_skip_states` whole, while the note's RM-1 deletes only "`pick_skip_states`' choice half" (:405) and keeps an eligibility half in pcrec.
- Code at T:
  - scanedge.c:224-229: "each edge WAS a compare against the state variable on the loop's generic path, which is what made it 'the same kind of budget `pick_skip_states` spends four of'". Stay arms still ARE per-step compares: emit_dfa.c:15076-15081, `kw` = "if"/"else if" per `f->skip[k]`; `dir_fwd_skip` emits `if (<state> == K)` (10545-10546). The cost the 4 protects is pcrec's emitted dispatch, which SUPPORTS the note.
  - The precedent the note leans on (H1, "a `limits.def` row like `PCREC_MAX_SCAN_EDGES`") reads at limits.def:397: "selection knee ... since [OPT-EDGE] STEP 1 an edge costs NO compare on the emitted loop's generic path ..., so this is an emitted-bytes budget awaiting a measured re-choice". It is an unmeasured row whose hot-path reason has died. The stay 4 is a bare literal in three places (`out[4]`, `pass < 4`: 5505-5509; `skip[4]`: 6363), not a limits row.
- Rulings: D157 Why (decisions.md:9406): "any rule about which or HOW MANY positions to use is a method, and choosing methods is the kit's job". By analogy a pcrec "budget" of how many states is a pcrec method, which is against the note. D149 (:"Tuning constants are suspect") and the owner in D198(c) ("why any bound at all? why the artificial constraint?" ... "avoid arbitrary tuning constants like that") bind the 4 in EITHER home: measured, derived or labelled.
- Third reading, unlisted: pcrec states the per-arm dispatch COST as a FACT (one compare per step per arm until P-1), and the kit's row decides the count. That is D157-shaped. It keeps the (a) rule below: equal statements give equal picks, because the cost is stated. P-1 then changes a stated fact rather than deleting a budget row.
- Costs. flipcand's reading: the kit's row reads an UNSTATED pcrec cost, so after P-1 the same statement needs a different pick (it breaks the equal-statements rule), and `skip[4]` either widens or silently bounds the reply. The note's reading: a new caller-visible limits row (D80 spec hunk, `--list-limits`) for a constant whose only reason P-1 deletes, plus a pcrec "how many" in tension with D157. Coupling: under SEAM-1's reading (C) the order and the cap stay pcrec's by construction, so DIS-3 is decided by DIS-2.

### SEAM-3 (DIS-1): quotes faithful; the CONFIRM is well grounded, but two attributions are loose and R-53's own two-form wording is not disposed
- CONFIRMED. Severity: doc. Effort: S. Note: Requirements read (:88-93), DIS-1 (:454-457), `exit-set-form` (:474-482).
- flipcand's quote in DIS-1 matches flipcand:641 (the elided text is "(every state pcrec's soundness exclusions admit, not the at-most-4 it chooses today)"). FAITHFUL.
- D187 record (decisions.md:10125-10133):
  - The owner's verbatim words are "If possible, in the end, I'd like all positions to come through the normal general set form and be converted (back) into cubes for optimization." The note's substring holds.
  - "a cube is DERIVED from the set where an optimization wants it, never carried beside it" is the filer's **Meaning:** line, NOT the owner's words, yet the note attributes both quotes to "D187 (owner, END STATE, 2026-11-04)" (:89-91).
  - The Meaning line does answer the question: "every position ... crosses a seam in the general set form (256-bit) ... so two shapes of one position cannot disagree".
  - D187 is "END STATE, not a build order", so asking as a CONFIRM is correct. The seam at T is not at that end state: `pcrec_memfn_wpos_cube` states a window position as a cube (memfn_sites.h, "Position `j` ... or the cube {x : (x & mask) == byte}").
- Not disposed: R-53's own fact wording, "each S_i given as a 256-entry membership table OR a short byte list" (requests R-53, Semantic operation), crosses D187 the same way on the k-family side (S10, P-3). The note quotes R-53 (:84) without that clause.
- R1: "This note states the STAY set ONCE" (:91-92) resolves DIS-1 in the body. The CONFIRM mitigates this, but under R1 the wording should be "proposes".
- Costs: set-once means one statement, and the kit derives EXIT and |EXIT| (one popcount) where a form wants them. R-54's literal wording means a second shape and an agreement check per state (D187's hazard).

### SEAM-4 (a): the seam's text round trip is overstated. Callbacks, an opaque pointer and C-text hooks cross today and still cross after FU-1. flipcand says so and this note does not (candidate DIS-4)
- CONFIRMED. Severity: design/doc. Effort: S. Note: Seams table rows 1-2, column "text round trip" (:392-393); FU-1 (:314-320); H2 (:423-427).
- What crosses at T on STAY/EDGE/VMSPAN/VMSTRIDE (memfn_sites.c:1058-1090):
  - `.member = adv_member`, a FUNCTION POINTER (memfn.h:1147, `const char *(*member)(void *u, uint32_t term, const char *byte_expr)`), which ignores the kit's byte expression (`(void)byte_expr`, :1050).
  - `.u = u`, an opaque `PcrecMfU *` holding `Ctx *cx`, the site and pcrec's own `PcrecAdvance` (memfn.h:1158; memfn_sites.c:1081-1082).
  - `.s/.more/.peek/.step/.cursor/.count`: C expression TEXT in pcrec's naming, e.g. "scan_position + 1 < subject_length" (emit_dfa.c:10555-10556). That is a target-language assumption.
  - `member[0]` = "<p>_<m>_stay<K>[peek]", pcrec's table name in C (emit_dfa.c:10524).
  - The FIND seam adds the `table_name` callback (memfn.h:1148; find_hooks `.table_name = find_table_name`).
- After FU-1: "the range as values (cursor, subject, end, holdback, direction)" can only be hook TEXT plus an integer. A cursor and a subject are runtime objects, and `PcrecFind`'s own "values" are `.s = f->subject, .n = f->len, .lo = f->pos` strings (emit_dfa.c find_hooks) plus `end_back`. H2 keeps "the hooks for pcrec-spelled forms". So the frame still fails principle 9 ("no pointers, callbacks, shared state or assumptions about the other side's language", manifesto.md:126) after FU-1/FU-2/RM-1.
- The note's column says "THE FACTS: yes (sets, an enum, bounds)" and is silent on the frame. flipcand:641 says "THE FRAME: no (hooks)". The two notes differ on this seam fact, and DIS-1..3 do not list it.
- Fix: the column states FACTS yes / FRAME no, and names the callback, the opaque pointer and the C-text hooks that remain.

### SEAM-5 (a): the new UP fact is decided by inputs the down-facts list does not state (the tie/order key, the budget)
- CONFIRMED. Severity: design. Effort: S. Note: Seams STAY row, "facts down" (:392); FU-2 (:321-322); H1.
- What decides today's pick (emit_dfa.c:5505-5568):
  - the three soundness declines (`exclude` = s0 under `prefilter_owns_start`, `state_acc_varies`, `scan_span != 0`): pcrec's, stated as eligibility, OK;
  - the stay count = popcount of STAY, derivable from the stated set, OK;
  - the 191 threshold: the kit's row, OK;
  - the TIE key and the OUTPUT ORDER: strict `stay > bestcnt`, so the LOWEST STATE INDEX wins a tie, and `out[]` order is the `if`/`else if` order, i.e. emitted bytes (15078-15079);
  - the cap 4.
- The down list says "the ELIGIBLE states ... each with its STAY set; the range ...; the walker kind; the run bound". It names neither the state identity or order key that byte-identity needs, nor the budget that H1 leans to stating. Under the note's own leaning, two compiles with equal stated facts but different pcrec budgets (before vs after P-1) need different picks.
- Trace: the only record on this path today is MFROUTED (memfn_sites.c:796-803, through `pcrec_memfn_emit`'s trace branch, 984-987). It names the site, the kind and the row, NOT the statement or the chosen list. The kit's `mf_ask` has an `MFTRACE ASK` line (memfn.h:1630). No emitted comment, legend or stamp names the stay-skip states (the legend footnotes only scan edges, emit_dfa.c:5825-5833). H10 should name the record's fields, including the order key.

### SEAM-6 (a): "ONE seam fact UP" undercounts; a kit form that does not read `stay<K>` needs the existing per-site `reads_table` reply, which forces define/use on STAY whatever DIS-2 rules
- CONFIRMED. Severity: design. Effort: S. Note: header FORM (:4-5, "ONE seam fact sent UP"), FU-2, Seams STAY "facts up" (:392).
- `mf_result.reads_table` (memfn.h:1413-1416): "pcrec emits the site's table iff this is 1". That is PF's actual product read (find_define, emit_dfa.c:7917-7925, `d.reads_table = r->reads_table`).
- Today STAY's tables are written unconditionally (table loop, emit_dfa.c:14861-14863), and STAY goes through the one-call door, which returns no reply in a product build (memfn_sites.c:978-990).
- Any form that tests the set itself (a memchr on |EXIT| = 1, [OPT-NEG], U-1) makes `stay<K>` dead text unless pcrec reads `reads_table`. So a SECOND up fact appears, per site rather than per machine, and STAY must move from `pcrec_memfn_emit` to define, then locals/use. That is a call-pattern change on STAY independent of the choice.
- Emitted-text consequence: the stay table and its bytes disappear per chosen form (an abi/H-ABI event, D207).

### SEAM-7 (b): ruling census. C19's "No other D-row names `pick_skip_states`" is false (D81), and five rows that bind the feature are omitted or misdescribed
- CONFIRMED. Severity: doc (D169: design). Effort: S. Note: RULINGS THIS NOTE CROSSES (:104-114).
- Command: awk over $R/tree/docs/dev/decisions.md, per D-row hits for pick_skip_states / stay skip / negated class / R-53|R-54|CLASS-RUN / PRIME-SPAN / mf_define / choice row / memchr / skip eligib (SEAM/dgrep.txt). Results:
  - pick_skip_states: D13, D81.
  - choice row: D165 (false positive), D186.
  - negated class: D23 (case-fold of negated classes, not relevant).
  - define: D143 (false positive `#if defined`).
  - memchr: 27 rows.
- D81 (decisions.md:5832-5834): "NEXT stamp candidate ([DD-13]): the M2.1 self-loop skip (`pick_skip_states`), a per-state activity count — family (b), naming decision owed". An owed stamp for the very choice that moves. Once the kit chooses, any such stamp is an interface event (D207). Not carried in H9/H10.
- D169 is misdescribed. Its ADDENDUM (decisions.md:9936) REVERSES the base: "when the subject is not known, a set-FIND site uses the WALK; V1 or a wider mask form is chosen only where a measured or caller-stated regime says the stops are sparse or irregular". That is the standing default for R-53 k = 1's set forms. By the note's own composition (R-54 = FIND over EXIT) it is also the default for every |EXIT| > 1 class-run form. The note's line "(no choosing by subject at compile time)" misses the binding consequence. H6/H8 should carry it.
- Omitted rows that bind:
  - D176 (PAIRSTOP's origin, which R-53 asks to fold). Its Standing rule: "Any new find/scan/skip/verify method adds its measurement card in the same change".
  - D148 (START-SET: S10/S12's `cand_rows[]` rows and the deliberate single deny `-fno-start-set`, Q3). It bears on RM-2 and H9.
  - D190 ("libc memchr supplies only one-shot"; search/stream/check). It bears on U-2.
  - D197 (the kit's fused one-member finder row is "an UNPICKED MEASURING INSTRUMENT ONLY"). It bears on R-53 k = 1's scalar form.
  - D149 and D198(c) for the 192 and the 4 (SEAM-2).
- D82 is misdescribed. The quoted "axis-I addition ... own stamp value, deny/force flags" is the [OPT-NEG] plan row's text ("under D82"), not D82. D82 rules that gcc compile time is acceptable for layered, selected representation objects (decisions.md:5872-5913), and D146 does not supersede it.
- D13 misquoted. "Do not re-attempt without measuring the REVERSE machine specifically" is emit_dfa.c:5502-5503's comment, not D13's text. D13's text has a binding consequence RM-1's checks omit: "`tests/codegen/run_codegen_tests.sh` now asserts the state stays skip-INELIGIBLE" (decisions.md:392-393). The kit's first row must keep that assertion true.
- D157 is cited for "pcrec's facts are main's". D157 is the RQ-2 ranked-rarity ruling; its relevant sentence is the "which or how many" method rule (SEAM-2).
- The note's "owner 2026-11-02 'basic units'" is a paraphrase: D186 Relations reads "the owner's same-day direction to the kit, one shared set of 'find the span' choices with scenarios composed from basic units (memory pcrec-kit-basic-units)". There is no verbatim owner record at T.

### SEAM-8 (b): `prime-span-in-unit` is NOT answered by the records it cites, and it quotes the owner with words that are main's
- CONFIRMED. Severity: doc/design (a CONFIRM that is really an open question). Effort: S. Note: Open questions (:483-491).
- "your 2026-12-15 `negspan-design` starts the kit on spans 'for this unit'": the owner's verbatim words (requests R-54) contain no "for this unit". It is main's gloss: "This LIFTS the 2026-10-11 ... ruling FOR THIS UNIT; the rest of [SPAN-ISEL] stays unscheduled".
- That gloss names [SPAN-ISEL], not [PRIME-SPAN]. [PRIME-SPAN] is its own row (plan_rows_at_T).
- [PRIME-SPAN]'s own 2026-12-13 line is open: "UNSCHEDULED stays (owner); the owner is to see the witness before deciding whether it stays so".
- R-54's Customer lists [PRIME-SPAN] as one of the five places the mechanism appears, and [CLASS-RUN-SKIP]'s refs list it as an "instance".
- So the later owner word ("let's start kit on spans", 2026-12-15) has no carve-out, and the record does not settle whether [PRIME-SPAN] is in or out. It is a QUESTION, not a CONFIRM.
- `exit-set-form`: answered in substance by D187's Meaning line (SEAM-3), so it is a legitimate CONFIRM.

## PROBED-AND-HELD

- Owner quotes, word for word against requests_R53_R54_at_T.md, plan_rows_at_T.md and decisions.md at T (8 checked, 8 hold): the R-53 note "the R53 item has a suggested approach of looking at the negative class but consider it a suggestion."; `negspan-design` "let's start kit on spans. Write it up and I'll start kit to take it on. It will do the same scalar work to start with anyway"; `flip-recovery-bar` "confirm but discuss the narrowing when or if it occurs first"; D210 "we pull out at the end when our competition is ourselves" (decisions.md:10451); [PRIME-SPAN] "the general case and a census" (a substring of the owner's filing words); the D187 owner sentence (a substring, missing only "to"); the D187 addendum-1 heading "lossy cubes are a reader's method, never a second shape"; the [FLIP-LOSSES] status "arch note flipcand_arch.md rev 3 ACCEPTED (r235, r237)". R-54's fact list and its ask (3) are quoted exactly (:79-83). The R1 ruling is paraphrased, not quoted, and the paraphrase is accurate (it adds S16/S29 to R1's "seams section, RM-5, H12").
- D11 rule 1 (decisions.md:209), relied on for the holdback: agrees. D91 budget 2 "INSIDE THE PATTERN" (:6460-6463): STAY/EDGE/VMSPAN are DELEG_LOOP, agrees. D146 (facts down, kit forms): agrees. D147, D207 and D210: agree. D195 handed to H9, D200 the arch step, D77 for P-1/P-3: no conflict. D186: the note's "the delegation is no choice change" holds as a byte-identical move. It is not an optimization, so D186's "a change fits neither kind" revisit trigger is not fired.
- D139 item 2: "relied on where pcrec still spells a member" holds. At T the STAY member is a raw `stay<K>` table, not T4 (integration.md:4446, 4605). The filed, unscheduled "stay set through T4" item (integration.md:5194) is a D139-shaped sibling. It is site-list territory, out of my scope; noted only.
- The `pf_define_find_at` precedent is real as a product READ of a define reply (find_define reads `reads_table`, emit_dfa.c:7924). PRE goes further (`pre->run = r->cls.run`, emit_dfa.c:1782-1788). Both are single-site and per-site, which is SEAM-1's point.
- Fourth disagreement, searched across flipcand's S16, S29, RM-5, H12, A-PLAN, What is deleted and Seams against the note:
  - eligibility: flipcand S16 "as stated facts, never as a pick" vs flipcand Seams "per ELIGIBLE state", the same as the note's H1 leaning. Not a disagreement.
  - walker kinds: flipcand adds "seed image" under its image form. Conditional, not a seam conflict.
  - gate kind (ROW if the vocabulary carries it, else SEAM): identical in both notes.
  - Found: the round-trip verdict on the frame (SEAM-4) and the whole-function vs choice-half deletion of `pick_skip_states` (SEAM-2). Neither is listed.
- Compiles: none run (0 of 40). Every claim above is a read of code or records at T.

## End

CRITIC COMPLETE
