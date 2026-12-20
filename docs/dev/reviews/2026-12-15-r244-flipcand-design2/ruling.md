# ruling findings, r244 flipcand-design2

## r242 status

F3: FIXED - NAMES paragraph plus "arch RM-1"/"kit RM-1" at every use (grep of every RM-1 in the subject: all qualified except the status-block use at line 15, a nit, RULING-3); accessor moved to unit 6, the seed is a walker-kind value (Design summary 5, E section, units 3/6); KR-2 item (2) no longer a separate fact.
F5: PARTLY - LC is named the item's second reader and arch RM-7 rides first, separable, no-mover (summary 2, "THE ITEM AND RM-7", RM-7 bullet, unit 2); but the union is moved OUT of the item and S15 WIDEN is re-labelled "the item exposes its width groups" (RULING-1).
F6: FIXED - H7 "THE ONE-SPAN FORM" matches the owner's words ("foobar" with starting index -3, REQ-LOOKAROUND.md:7-9, verbatim) and D191 item 3 (decisions.md:10189, verbatim); `(?<=item )done` at -5; no two-span design survives (only the withdrawn-reason sentence); the run-recognizer question goes to the kit (KR-1 (3)), no owner question needed since no reason for two spans was found.
F7: FIXED, one text inconsistency - EXACTNESS paragraph, H7 marks, KR-1 EXACT/HULL, MFPRES ctx_exact + fixtures, sabotage row lc-hull-marked-exact; D168, D161 add. 16, D198 (a), D212 cited. The rule contradicts one worked example (RULING-2).
F9: FIXED - "G1 = G3 (the GATE, both halves) > G2 > G4" matches architecture.md:35 and :134; "What is deleted" exists and keeps pick_skip_states (D211 DIS-3).
RULING-2: FIXED - the flip-flag-budget quote is complete and word-for-word equal to D212 and plan.md [FLIP-LOSSES] row; "[FLAG-DEMOTE], scheduled next session" stated; D212 cited for the last three.
RULING-9: PARTLY - the register/roadmap block lists rows 10, 21/30/24, 40, 47, 52, H-SITES, A-KIND, A-PLAN, H-ABI/H-COUNTS; "one event? order vs [FLAG-DEMOTE]?" is asked of the kit, not stated; rows 40 and 47 are labelled differently from the arch note (RULING-4).
RULING-10: FIXED - K < 0 "LC is NOT STATED" (H1); H7 reason (1) cites D161 add. 16 "at K = 0 only" and context-producer-home otherwise.
RULING-11 (a): PARTLY - KR-2 amends R-54 (3) by name; "What is deleted" reports flipcand_arch's stale bullet, "aligned at the landing of rev 2"; the [CLASS-RUN-SKIP] `next:` line ("`pick_skip_states`, 192 rule retires") is not named by the design, the manager's record action. RULING-11 (b): FIXED - "BYTE-IDENTICAL; a mover is a STOP" in the order paragraph, D186 table, units and KR-2.
RULING-13: FIXED - D212 exists (decisions.md:10467-10473) and the design cites it throughout.

## Findings

### RULING-1 (design / record; PARTLY applies the F5 ruling) - the union is taken out of the accepted arch note's ITEM, and S15 WIDEN is re-labelled
- Severity: design. Effort: one paragraph, or an arch re-check. Blast radius: RM-7's content, G4's "no second producer" claim, the LC PF_FACT row's inputs. CONFIRMED as a text fact; whether it is a disagreement is for the manager.
- The ACCEPTED arch note (flipcand_arch.md: S15 row; "THE ITEM'S SHAPE CHANGE (S15 WIDEN) is the FEATURE's"; general form 2; H1): the item gains "a SUPERSET form (a per-offset union marked not exact, e.g. `(?<=ab)c?d` across the `c?` gap)"; event "(b)'s design adopts a union"; writers/readers `rb_look_item`, `rb_zero_item_fin`, "every reader that assumes an exact term". General form 2: "Each S_d is D168 add. 4's term: EXACT today; a SUPERSET (union) ... only when (b)'s design needs them".
- Rev 2 ("THE ITEM AND RM-7", summary 2): the item stays EXACT with no superset form; the union lives in LC's own derivation "outside the item"; "S15 WIDEN ... is therefore taken as 'the item exposes its width groups; the reader unites them' ... the arch's general form is unchanged."
- Why it is a re-reading: H1 does let the design decide the superset-form question, so "no superset form in the item" is inside H1's space. But (1) the design presents its choice as a reading of S15 WIDEN with the general form unchanged, when WIDEN IS the superset-form change and the general form puts the union in the item's term; (2) "exposes its width groups" is a shape change the arch note does not list (today the item unites groups: req.c rb_look_item reads `pcrec_pd_tail_head`, "every width group's, united"; D168 add. 4: "united per offset across width groups"), and rev 2 puts it in RM-7, which the arch note gates as "output and every emitted byte identical"; (3) G4 and "What is deleted" claim "no second left-context producer", while a second place now builds union per-offset sets at signed offsets (LC's derivation), stored as its own PF_FACT row beside the stored item. F5's ruling: "A design does not re-read an accepted note by relabelling; a disagreement goes to an arch re-check."
- Fix (text): say "this design decides H1's superset-form question as NO: the item stays exact and exposes its groups; LC's derivation is a reader-local union (D168 add. 4: a reader that narrows does so locally and never writes back)"; add it to the two arch-note disagreements already "reported for the arch note's owner" (S15, general form 2, RM-7's shape-change bullet get amended) or send it to the arch re-check; argue why this is not a second producer (one stored item, one derived fact whose input is the item).

### RULING-2 (doc) - the EXACT rule contradicts the worked example `b?(?<=ab)c`
- Severity: doc. Effort: one sentence. Blast radius: the ctx_exact count and the C-b1 exact/hull split.
- EXACTNESS: "A position is EXACT when exactly one alignment remains". The worked example `b?(?<=ab)c` says "the lookbehind's cursor is AT p in both alignments of `b?`" and gives "LC = (-1 {b}, -2 {a}), EXACT": two alignments remain, so by the rule both positions are HULL, by the example EXACT. Either say "every remaining alignment gives the same exact set" (and the rule then also covers such cases) or mark the example HULL. HULL is the sound default (D168/D212); the choice moves only a pin and a count.
- Confirm: `ctx_exact` for `b?(?<=ab)c` at the (b)1 build.

### RULING-3 (doc) - one unqualified "RM-1" and an unreported third arch-note deviation
- Severity: doc. Effort: two lines.
- Every RM-1 in the file was read: all are "arch RM-1", "kit RM-1" or "your RM-1" in kit-addressed text, except STATUS line 15 ("and RM-1's \"`dfa_form_derive` is touched at its skip-selection call only\""), above the NAMES paragraph that promises none. Write "arch RM-1's".
- flipcand_arch.md:519-521 (and :58, :299, :643) put the image-MEMBERSHIP accessor in arch RM-1's unit; rev 2 moves it to E's wiring (the manager's F3 ruling, correctly). STATUS reports only two arch sentences found wrong; add this third so the arch note is amended.

### RULING-4 (doc) - register dispositions that differ from the arch note's labels
- Severity: doc. Effort: two table cells.
- Row 40: arch "NOT CARRIED: a kit row; H7's request names it"; design "carried: every entry has its own context". If "carried" means "carried to KR-1 (3)", say so.
- Row 47: arch "CONDITIONAL: fires on branch B (the layout event)"; rev 2 takes branch B yet writes "MET by two MF_SITE_ABI layout events, NOT CARRIED by them unless the kit rides it". The disposition should read FIRES, serialised against [FLAG-DEMOTE] (next session).
- r242 RULING-9's residual: whether the two MF_SITE_ABI steps are one event is asked of the kit (KR-1 (5)), not stated; state the default the design builds to (two events), which unit 3 half-says.

### RULING-5 (doc) - D211 DIS-5's "bound" is dropped without saying so
- Severity: doc. Effort: one sentence.
- D211 DIS-5 (i): "the bound rides with its first reader"; (ii): "their own fields on the ADVANCE site, stated by every ADVANCE builder". "THE BOUND (ESTATE-4)" says the bound IS the existing `more` hook, "never a separate fact", so no bound field or unit exists, and KR-2 (2) lists only the walker kind. That is a coherent reading (r242 ESTATE-4, DOC) but the design never says "DIS-5's bound = `more`: no field, no unit, nothing to book".

## Quote verification (this lens alone, word for word, against the frozen record)
- "flip-losses: agree" (plan.md [FLIP-LOSSES] row): EXACT.
- "flip-recovery-shape: proceed but do a precheck ...": the elision of the owner's reason is marked; the primary record is dev_journal.md (denied here); the same words are in flipcand_arch.md:18 and the r235/r237 ruling texts; not independently verified.
- "negspan-design: let's start kit on spans ... It will do the same scalar work to start with anyway": EXACT against memfn/docs/requests.md:1095 and plan.md [CLASS-RUN-SKIP] row; the "..." stands for "Write it up and I'll start kit to take it on." and is marked.
- "flip-recovery-bar: confirm but discuss the narrowing when or if it occurs first": EXACT (D212; plan.md [FLIP-LOSSES] row).
- "flip-verify-home: agree with lean": EXACT (D212; plan.md [FLIP-LOSSES] row); the gloss matches D212's.
- "flip-flag-budget: agree with lean. In particular we should do the flag cleanup next session": EXACT, full (the r242 truncation is repaired; the line break inside "flip-flag-/budget" is typesetting).
- context-producer-home and D191 item 3: EXACT (above). D168 add. 4's two quoted passages: EXACT.
- D211 DIS-1..DIS-6 and row 52: applied as ruled (DIS-1 B pending exit-set-form; DIS-2 C; DIS-3 pick_skip_states kept, 192 leaves, one named UNMEASURED constant with a cited allowlist entry and the trigger; DIS-4 frame waits; DIS-5 unit/carrier split, bound at RULING-5; DIS-6 A with its trigger; row 52 RM-5 before kit RM-1).

## Standing questions
- Sibling of a family: answered. Names COVER's `cover_window` side span ([CTX-SIDES-PRODUCER], trigger at its start, not built), R-53's per-position statement (KR-1 (1)), `kit_pres_picks`, D172's window site, the VM/hybrid consumers (H2, census per consumer). The one gap: the LC union is a second per-offset-union builder beside the item (RULING-1).
- General form + unlocks with triggers: answered. General form = the arch note's pattern fact (H1 CLAIM). Unlocks with triggers: per-branch mandatory-position LC (C-b1), negative width-1 members ([CTX-FACTS-NEG], a census-named loser), the image form (C-E2 non-zero, owner lean first), the cap's per-machine plan call (more than 4 kit-accepted states in the named populations), `reads_table` (first form not reading `stay<K>`), [MEMFN-UNBOUNDED-SPANS] (a mover needing more than 8), the proof reader ([MATCH-KNOWN], helped by the exact/hull marks).

## PROBED-AND-HELD
- D211 DIS-1..DIS-6 + row 52 against the design text: 7 items, all applied. D212 (3 addenda) against the design: 3 of 3 applied. Owner quotes: 11 checked, 0 wording errors (1 not verifiable here: flip-recovery-shape, journal denied). F3 grep: every RM-1 in the file read (13 sites), 1 unqualified. KR-1/KR-2 vs spans_arch RM-1 and R-54: no contradiction. No compiles run (design-text lens).

## End
CRITIC COMPLETE ruling
