# CRITIC register: caretarch (r329)

## Findings

All paths under R/T unless said. "Note" = R/subject/caret_scan_arch.md. "Guide" = docs/dev/guide/architecture.md.

### REGISTER-1 CONFIRMED. The roadmap ride-along line that names this feature is not looked up. (design; effort S; the note's register section and its "lands first" list)
- `docs/design/stream/roadmap.md`, A-DFATOP: "**Ride-along triggers.** [OPT-REVEND]; [REVBLOCK-VIEW]; [OPT-ENDTERM]; [OPT-3-RUNEND]; [ENG-ABS-CARET]; [OPT-ENDWIN-ENC]; [EDGE-STAMP]." This feature IS [ENG-ABS-CARET]. The area's "Today" covers `emit_unanchored`'s top level and the forward match in emit_dfa.c.
- Observed: `grep -n -i 'roadmap\|A-DFATOP' caret_scan_arch.md` has no hit. Guide row 12 makes the areas register rows by reference ("each area's next step, ridden by the opt or feature lane that touches the area"), and the architect template (SKILL.md step 3) requires reading them. The note's header says "REGISTER READ: ... register @T" only.
- Fix: "A-DFATOP names [ENG-ABS-CARET] as a ride-along trigger. Its next step (P-b, the DFA top level as records, size L, after P-c, needs the owner's go) is NOT CARRIED because <reason>; U-A/U-B add nothing that P-b has to undo (or: they add X)."

### REGISTER-2 CONFIRMED. Other hub and area lines that fire are not disposed. (maintenance; effort S)
- H-COUNTS: "the next change that re-pins any of them" (`tests/startset/manifests/manifest_s3_dfa.tsv`, the codegen stamp manifests). The feature moves 54 patterns' strategy and stamps. Note item 8.3 names "bytes, stamps, size log", no pins. Which pins move is SUSPECTED (confirm: the manifest runners on ROW).
- H-SITES: declared shape "a new site appends one DELEG_SITE row ... nothing else"; U-B DELETES "kit site MLINE" (`src/gen/memfn_sites.def:75`, 2 lines in tests/memfn/site_manifest.tsv). §2 calls any other touch a cross-part event. Not mentioned.
- H-ABI: "Every byte-moving change" fires. Note item 8.3 answers by D207 ("abi event only if scaffolding changes"); the hub line says a byte-moving change bumps. One sentence should say D207 governs and the hub text is stale.
- A-ENTRY: trigger line lists [MATCH-SPLIT]; its Today is compound.c `split_conj[]`, which RM-3 edits. Weaker (this feature does not build [MATCH-SPLIT]), but it wants one "not carried" line: X15 (the retry rows) is untouched.
- Fix: add these four lines to the register section, each rides / not carried.

### REGISTER-3 CONFIRMED. Row 19's event fires and the note has no row 19. (maintenance; effort XS-S; blast: compile.c)
- Row 19 event: "the next new declared table"; status: "remaining hand first-match walkers, each a ride-along on its file's next edit ... compile.c `fit_walk`".
- The feature adds a declared table (the scan-choice table) AND edits compile.c (RM-1). `fit_walk` (`src/core/compile.c:1923-1931`) is still a hand for-loop.
- Fix: "row 19: RIDES FIRST for `fit_walk` (no-mover), or not carried because <its label/deny filter does not fit the macro>; the scan-choice table walks with PCREC_FIRST_ROW and ends in an undeniable row (tests/core/first_row_check.py)."

### REGISTER-4 CONFIRMED. `line-start` and its private newline jump are kept "for now" with no noted-deviation or open row. (design; effort XS)
- Note: "`line-start` ... the row is deleted when S9 and S10 land"; S11 "AS-IS until S9 and S10 land, then deleted"; "U-B waits for the kit's U5; U-A does not." RM-1's third row "at first reads 'any start anchor'".
- So after U-A, `(?m)^` on every branch keeps a second route with its own skip (`mline_find_of`, NEXT `pred-memchr`, kit MLINE) beside the start skip S9 widens. Note's own costs of staying: K238, and the match_api.md §9.5 breach ("U-B fixes it"). U-B depends on another manager's unit, so the wait has no date.
- Guide: goal 4 allows implement-then-replace only "with an open register row"; HOW TO USE: "A change that goes against a goal for now adds its noted-deviation row in the same change (the note proposes it)". The one proposed row is about the table's existence, not this.
- Fix: propose: "NN | NOTED: the line-start start set keeps the attempt scan's own newline jump beside the ordinary scan's start skip | Build the general form; One question, one primitive | compile.c scan-choice row `line-start`; emit_dfa.c `mline_find_of` :9828; memfn_sites.def:75 MLINE | U-B (parked-state skip + the kit's U5) | small: no new mechanism, today's path kept | row `line-start`, `mline_find_of`, `pred-memchr`, MLINE | noted".

### REGISTER-5 CONFIRMED. The seam table calls an upward call "downward"; a tier-2 layering breach with no row. (design; effort S; see aggregation for the seam's shape)
- Note, Seams: "scan choice | ... | selection (S13), driver, emitter, compound | ... | selection asks the table (driver layer, downward)".
- `src/CLAUDE.md` / `src/facts/CLAUDE.md`: `lib -> core -> enc -> parse -> ir -> facts -> opt -> gen -> driver -> dump -> cli`; "compile.c is the DRIVER ... sits above every stage it drives". Selection is `opt`, the emitter `gen`: both BELOW the driver. A call from S13 or the emitter into a driver table is a new wrong-way call.
- Guide "Layering holds at the call level": "a function that lower layers call lives at their level"; a known wrong-way call "is written down by name". The note's S13 row is this feature's own.
- Fix: "the scan-choice table and its question live at the lowest layer that asks it (opt or below); the driver calls it" (or propose the noted-deviation row naming the edge).

### REGISTER-6 CONFIRMED. Row 52 is disposed "rides with the S9 unit, not before", against HOW TO USE (2). (maintenance; effort S)
- Guide: "each matching row's remodel lands FIRST, as its own answer-identical unit (or joins the abi event in flight)". The note lists no unit for it in RM-1..3 or in U-B's text, and gives no reason for "not before".
- Row 52's RIDE-ALONG (r246): "at the next unit that touches scanedge.c's self-loop test or ... move `dfa_edge_stays` to ... internal.h and route scanedge.c's three remaining spellings through it"; else "any other change to those readers". The note's design item 3 and Seams make the scan-edge pass a reader of the parked state. The emit_dfa.c half already has the primitive (`dfa_edge_stays` :5832, used by `cand_from_escapes` :5096, `stay_set` :5843, `pick_skip_states` :5813), so what is left of the row is small and no-mover.
- Also `dfa_s0_reentered` (:10805) does not ask the pure-stay question (it asks "does any step target s0"), so the note's reason "S9 changes dfa_s0_reentered..." does not show row 52's question being re-asked. The evidence instrument park_patch.py grew a second copy of that walk (`park_in`), which is the shape S9's "one accessor" must absorb.
- Fix: "row 52's remainder RIDES FIRST in U-B (no-mover)", or "not carried: scanedge.c's self-loop test is not touched".

### REGISTER-7 CONFIRMED. Row 17 "closes at landing" is not true of the plan the note gives. (design; effort XS)
- Row 17: event "an [OPTLOOP] cycle selects it by measurement (D119/D137)"; deletes "the `^` special path".
- The note keeps `emit_attempt`, `pinned`, the split's start arm and (until U-B) `line-start`: after U-A the `^` special path is not deleted. "Landing" does not say which unit. The event as written is not what happened either (D228 is the owner's charter).
- Fix: "row 17: riding [ENG-ABS-CARET] at U-A; closes at U-B; its `deletes` narrows to `^`'s routing fork (the pinned and split attempt arms stay, by row)".

### REGISTER-8 CONFIRMED. Row 2's reason "not carried: other files" is false as written. (doc; effort XS)
- Row 2 counts "64 hits emit_dfa.c"; emit_dfa.c is the file of S6, S9, S10, S11, S15. The true reason: no function the feature edits there reads the engine (I checked unanch_start, pf_open, dfa_s0_cell, pick_skip_states, dfa_s0_reentered, mline_find_of, cand_bound_bot_applies: no `fit.chosen`/`cand_route_of`; emit_attempt has one `cand_finish_of` test at :17934, row 1's set, and is AS-IS).
- WHERE drift not reported (template step 3): compound.c's strcmp is at :247, the register says :210. The same conjunct (:245-247) also reads `fit.chosen == ENGM_DFA` and `pcrec_cand_body_route`: say whether RM-3 removes all three or only the name string.

### REGISTER-9 CONFIRMED (omissions; none changes what lands first). (doc; effort XS)
The note says "Search run: the register for each file in the site map and for 'deviation'". Matching rows absent from its table:
- row 3 (`compile_driver`, compile.c): event "the next force flag": not fired, since the note names none. (If the design adds a deny/force flag for this, row 3 fires.)
- row 16 (A_BOL/A_EOL into A_CTX): its A_BOL half is already done at T (internal.h:1345 "former kinds A_BOL"), the register is stale; A_EOL remains (:1317) and is the neighbour of the "mirror, no character AFTER" the general-form section leaves outside. Cite it there.
- row 22: named only in the pair "21, 22", and the reason answers only 21's question; its event (dense-hit feature, K105) is not this one.
- noted deviations 30 (emit_dfa.c landmark-move emitters) and 53 (dfa.c `Dfa.tagged`): same files, other functions: not on touched sites. Only 6c is listed.

### REGISTER-10 CONFIRMED. The proposed row is not in the register's columns and its event is circular. (doc; effort XS)
- Columns are `# | remodel | shape | where | event | size, gate | deletes | status`; the note gives six cells, no `#`, no `status`.
- "event: this feature": it is RM-1 itself. Template: a unit that lands first gets a row only if it stays open after the feature. D228 allows the work to stop at design, and then "this feature" never fires.
- Size "S" against RM-1's "S-M". `where` has no line (the fork is `src/core/compile.c:4088`).
- Fix: drop it, or: "NN | 'Which scan' is one declared table | ... | compile.c:4088 | [ENG-ABS-CARET]'s build, else the next edit of that fork | S-M, no-mover | the fork's boolean | open".

### REGISTER-11 CONFIRMED. S4 (SHARED) and S9 (WIDEN) are under neither "Remodels that land first" nor any register row. (maintenance; effort XS)
- Template self-check: every CHAIN->TABLE/SHARED/ACCESSOR/WIDEN row "appears either under 'Remodels that land first' or as a register row". RM-1..3 cover S1, S2, S5, S7, S13. S4 and S9 are folded into feature units U-A/U-B. S9 is the one that matters: it is a widening of the start skip's state ("a shape states the inputs it covers: ... widened first, as its own unit").
- Fix: make S9's widening (the parked-state accessor, answering s0 on every machine today, byte-identical) a unit before U-B, or say why it cannot be separated; same sentence for S4.

## PROBED-AND-HELD

- Row 1: no new recover or finish act (S14's `verify-at` exists); event not fired. Held.
- Row 10: the look one byte back is a seed read; `CandRow` offsets untouched. Held on the note's own design (not checkable against a built S9).
- Row 21: the parked-state skip is none of the row's three re-entries; event not fired. Held.
- Row 54: no new recorded value or analysis row. Held. Row 6c: no new emitter-to-driver write proposed. Held. Row 6a: no new emitter-to-driver flag. Held.
- Row 2 compound.c slice: the name-string admission is real (compound.c:247) and riding it first is right.
- Rows 4, 5, 9, 20, 23-27, 55, 57, 58 and kit rows 31-51: events not fired by the site map as written (checked by row text; row 58 would fire only if `line-start` became a third "refuse until the machines are known" fact).
- Roadmap areas A-SEAM, A-HYB, A-POSDOM, A-SKIP, A-REV, A-ISL, A-KIND, A-VERDICT, A-FACTS, A-REC, A-READS, A-PLAN and hubs H-LADDER, H-FLAGS, H-HEADER: no trigger tag on their lines is this feature or a tag the note names (A-PLAN's "any R-n that changes how a site is chosen" would fire only if U-B files a new kit request).

## End
CRITIC COMPLETE
