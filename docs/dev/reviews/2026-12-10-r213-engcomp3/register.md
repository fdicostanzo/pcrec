# CRITIC register: engcomp3 (r213)

## Findings

### REGISTER-1 (D-3 disposition: PR-F's fired trigger is stated, not acted on) CONFIRMED, design, size S, blast: note text
Manager ruling r211 (18:05): "PR-F's fired trigger is acted on (opened or argued)". Revision 2's PR-F event cell states the fact (I verified 6a86bb830 is an ancestor of T, writes lmwalk_conj[], and that [ROWCONJ]'s plan trigger is "the stage-1 build of [LANDWALK], which writes the fourth member"). Its only argument for not landing it first is "This note lands nothing, so the row is OVERDUE with no carrier here". That is circular: HOW TO USE (2) says a fired row lands first OR the note says WHY NOT, and an architecture note never lands anything. No real reason is given (e.g. no member here edits any of the four copies). "Remodels that land first" and its RM-1..4 table do not list PR-F; the register has no row for [ROWCONJ] and PR-F is only "proposed". Neither opened nor argued. Fix: one sentence with the real reason, PR-F entered in the "land first" table.

### REGISTER-2 (row 19 verdict drops a matched walker; row 46 never looked up) CONFIRMED, doc, size S
Row 19 names the remaining hand first-match walkers as ride-alongs: findings.c, emit_dfa.c `pcrec_revend_form` and `dfa_select`, emit_iter.c `iter_retry_rows`, compile.c `fit_walk`, "entries.c's walker", req.c `RB_ROW_SCAN`. The note's row-19 verdict cites fit_walk, dfa_select, pcrec_revend_form, iter_retry_rows, not entries.c, though S30 touches `entry_rows[]` and the Search line lists entries.c. At T src/gen/entries.c:310: `if (entry_rows[i].entry == e && entry_rows[i].when(s)) return &entry_rows[i];` is that hand walker. Row 19 also "Unlocks register row 46" (event "the next new declared table = row 19's event"); row 46 is never looked up though the note proposes a new row type (PR-F).

### REGISTER-3 (rows 2 and 10 matched by content, omitted or dismissed on a false reason) CONFIRMED, doc, size S
Row 2's WHERE includes `strcmp(..., "all")` compound.c, deletes "the name-string admission". At T compound.c:238 (`a1_attempt_all`) reads `!strcmp(pcrec_cand_plain_selection(cx, CAND_SLOT_BOUND, CAND_ROUTE_ATTEMPT), "all")` and `fit.chosen == ENGM_DFA`. compound.c is S26/PR-J (Search list), but row 2's verdict cites only S1, S16, S28. Row 2's event is A-ENTRY's X15, PR-J's own area: the note should say whether PR-J's compound.c edit is where that reader leaves. Row 10 (WHERE `struct CandRow`) is dismissed as "file-name matches only", but CandRow is a member of S32's `DfaCand` row prefix, the base the general form starts from; the reason is untrue (NOT CARRIED itself stands: [LOOK-LOCATE] unmet).

### REGISTER-4 (tiers 2-3 shapes on touched sites with no row and no proposed row; HOW TO USE (3)) S17 CONFIRMED; S20, S27 SUSPECTED; maintenance, size S each
(a) S17: the char-step fact in three spellings read as bare fields, 42 lines in 8 files: row 6a's shape ("a cross-file reader gets an accessor", WHERE Ctx). Row 6a's verdict lists S9, S12, S13, S18, S23, S30, not S17; no row proposed, though S17 itself says "ACCESSOR ... when the 3.4 island arrives" (that is a carrying event).
(b) S20: the lever column in THREE tables plus the kit's `kit_levers[]` (memfn/src/compose.c:1624): parallel-mechanism shape (goal 1); design question 9 asks but no row carries it; rows 8 and 47 do not match.
(c) S27: the 50 `VM_ONLY` feature-list rows fix the engine; the note cites building_blocks.md section 8 item 2 that this must not hold for predicate programs. Left AS-IS, no row, no event.

### REGISTER-5 (D-5 only partly real: roadmap "Ride-along triggers" quotes wrong or missing) CONFIRMED, doc, size S
Compared with roadmap.md at T. MATCH: A-SEAM, A-HYB, A-DFATOP, A-POSDOM, A-SKIP, A-REV (elided), A-ISL, A-ENTRY, A-VERDICT, A-READS, H-LADDER, H-FLAGS, H-ABI. NOT:
- A-PLAN: the cell "(the kit's planning face moves to architecture)" is the area title. The real line: "[COVER-PRICE-WITNESS]; [PILOT-SIMD]; [PRICE-BAKEOFF]; any R-n that changes how a site is chosen." The note adds a kit stretch ([PRIME-SPAN]) chosen at that crossing; "any R-n that changes how a site is chosen" is undisposed.
- H-SITES: quote ends "..."; real line also has [KIT-VERIFY]; [MEMFN-ENTRYSINK]; [MEMFN-PAIRSTOP]; new [OPT-SIMD] sites.
- H-HEADER: the roadmap has NO Ride-along triggers line there; the quote is its Next step, presented as a trigger line.
- A-KIND (X14): absent, though S36 `site_kinds[]` is its Today. Line: "That proof; any [MEMFN] request that touches site kinds ([MEMFN-REGIME], [MEMFN-POSCOST]); a [MEASURE-SET] re-key."
- A-REC: absent, though row 13 and PR-H's feasibility condition name [VMREC]. Line: "[VMREC]; [ART-TRAIL-ELIDE]; [VM-SAFEPOINT]; [LATCH-HOOK]; [VM-LEN-HOIST]; [READ-BYTES]; [EMIT-ALIGN]; [FREESTANDING]".
- A-REV's "..." hides "a ride-along [VMREC] (b)/(c) may carry" (S2).

### REGISTER-6 (a stated DEVIATION has no noted-deviation row; closing sentence overstates) CONFIRMED, doc, size S
Seams, "pcrec -> kit, EMITTING face": "DEVIATION, stated: today ONE crossing call ..."; other Seams rows say NOT FINISHED with clause (N) failing. architecture.md "Judgement" (c): NOTED has one home, a register noted-deviation row; only 6c and 30 are cited. The register section ends "recommends going against no goal, so it proposes no noted-deviation row", contradicting a Seams row that labels a deviation. The roadmap A-PLAN "Today" is not a noted-deviation row. Needs a proposed row, or a sentence on why the A-PLAN home suffices.

### REGISTER-7 (PR-D binder grouping, sub-part (b) C-1) CONFIRMED, doc, size S
PR-D: "S3797, S3798, S3834, S3911, S3912, S4439 (N1 and the priming charge), S4438, S4440, S4436, S4437 (cells)". S4439 (dfa.c prime_walk_body 1880/1893; SAB_BEFORE `look_cells_charge(cx, pm->optional, ...)`) is a CELLS charge, not N1; it sits in the N1 group. Move it to the cells group.


## PROBED-AND-HELD

- D-1: PR-B events real (checkers.md "AFTER U3 lands, BEFORE U4"; U4 end-mark; [SIZE-ISLANDS] design); none adoption-shaped. HELD.
- D-2: PR-I (row 6a's event; [RUNG-HYB-GROW] build) and PR-J (A-ENTRY "further [COMPOUND] clients") are events that can fire. HELD.
- D-3: fact (6a86bb830 ancestor of T, lmwalk_conj[] at T) true; D204 citation dropped; but see REGISTER-1 (not acted on).
- D-4: row 1 rides tagged-dfa-registers' landing with `CAND_SLOT_RECOVER` named; its event is its own. HELD.
- D-6: rows 6b/7a/9/22 carry reasons; row 21 read against the 3.4 resume; row 47 looked up (S20 deny_map). HELD (6b's "reason" is its event text).
- D-7: [DEC-RUNG], [ENG-ISL-S2], [ISL-PRICE] quotes match plan.md at 795607a08; u4 (elements, "over x5.70") and u5/u2 triggers match checkers.md. HELD.
- D-5 (b)/(c): A-SEAM/A-POSDOM/A-ENTRY/A-VERDICT quotes match; [CAND-SPAN] consistent. HELD. (a): partial, see REGISTER-5.
- Noted-deviation rows 6c, 30 cited; 31/32/49-51 are kit-only, untouched. Row 12 events and rows 1,3,6a,6b,7a,8,9,13,15,20,21,22,30,47 dispositions true.
- (b) anchors vs anchor_map_T.tsv: PR-C S3792 (dfamemo.c:76 data row, entry check pcrec_build_min_dfa unplanted: true), S3855/S3926 decline_framed, S647/S4441/S4442 fit_rungs rows, S4411 pcrec_nfa_cap_decline, S259 fit_labels, S421 fit_rung_denied all in the stated place; S651/S649/S623/S624 are fit_record/compile_driver/fit_trace_labels (witnesses, true). Unplanted fit_sel1_eligible (1317-1322), fit_sel1_collapse/drop/product/trial: no anchors inside (true). (Aside: fit_decline_dfa_applies has S4390 at 1336, neither binder nor unplanted; not a PR-C claim.)
- Row 19: no anchor inside fit_walk (1607-1615); S647/S4441/S4442/S421/S259 as stated. HELD.
- PR-D: S3797/3798/3834 subset_charge, S3911 build_dfa_body, S3912 near_table, S4438/S4440 look_cells_charge, S4436/S4437 look_lb_pass: as stated. Unplanted: restore statements (compile.c 484/540, 555/566; anchors S890/S884/S885 lie in the revend window but not on the restore), memo replay (dfamemo.c:494), trace readers, intern cells charge (dfa.c:2917; intern's anchors S3870/S3934/S3797 are on other lines): true.
- PR-G: vm_isl_build has 7 `return false` (4436,4440,4441,4502,4580,4625,4634), S1991 at 4580: 6 unplanted true. vm_isl_words has 12 `return false`; S1990 (4215) and S366 (case A_WCLASS, its `!split` return) bind two: 10 true. S1882 vm_isl_set_split true.
- PR-H: S1894 fit_islands_applies, S164 vm_plan 10896 (before isl_over_cap write at 10910 and vm_islands write at 11883): unplanted true.
- PR-I: all listed anchors in the stated functions (S1711 is the `if (whole)` write itself; S739's second anchor 1194 in emit_req_handoff_rest, its first at cand_finish_of). pf_emit_handoff (8836), req_use_whole (10110), the kit gate (1858/1880/12628): no anchors: true.
- Stray: I created and removed an empty /tmp/dummy_unused by a command slip; no other writes outside the round dir.

## End

CRITIC COMPLETE
