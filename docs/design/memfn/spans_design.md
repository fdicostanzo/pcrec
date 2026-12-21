# R-54 [CLASS-RUN-SKIP] with R-53 at k = 1: the class-run skip and the one-set find (the kit's design)

STATUS: PROPOSED rev 4.1 (rev 4: lane spansdes5, opus, 2026-12-20, from review r263's ruled findings; rev 4.1: lane
spansu1, r264's text fixes F106-F110). U1 re-checked at rev 4 by r264; U2-U7 not yet reviewed at rev 4.
Rev 0 (lane spansdes) was reviewed by r259 (docs/dev/reviews/2026-12-20-r259-memfn-spans-design.md, ruling + ERRATUM):
NOT READY. Rev 1 (lane spansdes2) was reviewed by r260 (docs/dev/reviews/2026-12-20-r260-memfn-spans-design2.md, ruling
+ ERRATUM + ERRATUM 2): NOT READY for a U3+ build go. Rev 2 (lane spansdes3) was reviewed by r262
(docs/dev/reviews/2026-12-20-r262-memfn-spans-design3.md, Manager's ruling): NOT READY as written. Rev 3 (lane
spansdes4) was reviewed by r263 (docs/dev/reviews/2026-12-20-r263-memfn-spans-design4.md, Manager's ruling): NOT READY
as written; U1 one paragraph from ready (F84 = r260 F40 RE-OPENED); U3 needed Q-9 RE-RULED (shape (iii)).
U1 IS NOT CLEARED. The owner's build go ("spans u1 go: go", via main, 2026-12-20) was conditioned on rev 2 passing
r262 with no new U1 finding; it failed (F76). Main ruled that it RE-ATTACHES when "a short re-check confirms F40-F46 +
F76"; r263 did NOT confirm F40 (F84), so the condition is NOT met and U1 does not build on rev 3 or on this text until
a re-check confirms it. MAIN (2026-12-20, this lane's rulings file): "The U1-only re-check of rev 4 is r264: 0 movers
at both bases and U1's plant red. The owner's go re-attaches on it." R4P-U1 shows both on the Mac
(spansdes5_evidence/u1/, with the patch and commands to rebuild it); r264 is the re-check.
REV 4.1 (lane spansu1, 2026-12-20): r264 (docs/dev/reviews/2026-12-20-r264-memfn-spans-u1check.md, Manager's ruling)
found U1 READY WITH LISTED TEXT FIXES F106-F110 (doc only), and the owner's U1 go re-attached ("spans u1 go: go", via
main 2026-12-20). Rev 4.1 applies exactly those five fixes, each tagged `r264 F1nn` where it lands: F106 the cap's
place, F107 born rows on reach_equal's command line only, F108 `fd_admit`'s walk facts, F109 G2's walker value per
writer, F110 MFSTAY's `accepted`. Nothing else changes.
BUILD GO: U1 ONLY (above). Nothing from U2-U7 is built. Rev 4 was written on lane/spansdes5, cut from the kit branch
lane/memfn-spans at e541f8452.
ARCHITECTURE NOTE OF RECORD: docs/design/spans_arch.md rev 3 (ACCEPTED after r238, r239). This design ADDS SITES
OUTSIDE its site map (S1-S17, KS1-KS8): each is listed under "Departures from the accepted note" as an ADDED site with
its register disposition (r263 F102; rev 3's "stays inside its site map" and "NOT LEFT" were false and are
withdrawn). Where r259 F13's ADOPTED general form departs from the note's slot layout, and where the note's KS6 rule
reads otherwise than Q-9 as re-ruled (r263 F89), that section names every note section it supersedes, for main.
RULINGS READ (verbatim where short; full text in docs/dev/decisions.md): D144 (item 4); D169 and its addendum; D176;
D186 (+ add. 2, + add. 3 below); D90; D195 (+ add. 1); D197; D207; D210; D211 (DIS-1 B, DIS-2 C, DIS-3 pcrec's cap, DIS-4 (c), DIS-5
(i) B / (ii) B, DIS-6 A for now, register row 52 literal; DIS-3 QUOTED IN FULL under "The ask, pcrec's side") and its
addendum 1; D212 (add. 1, add. 3, + add. 4 below); R-53, R-54 (+
Amendment 1), R-55 (memfn/docs/requests.md); finder ROW D1 (finder.c; D169's "one-byte sites keep LIBC (D1)": NOT
decisions.md D1, which is the two-engine design, r260 F55 (b)); r259's Manager's ruling and its ERRATUM; r260's
Manager's ruling (binding); r262's Manager's ruling (binding: F64, F62, F77, F76, F78 and the U1 sentence, quoted
where rev 3 relies on them); r263's Manager's ruling (binding: F84's fix shape, Q-9 RE-RULED shape (iii), F96's
`named`, F103's U7 reading, F102, F105; quoted where rev 4 relies on them); the OWNER's rulings of 2026-12-20: D186
add. 3 ("spans-rate-source: agree B"; Q-1 CLOSED) and D212 add. 4 ("spans-hold-exception: approved through u5"; NOT a
build go; not covering U6c's bound statement, pcrec hunks of U7 (it has none) or Q-2/Q-4), RECORDED in
docs/dev/decisions.md on main: origin/main 8dacf2778 holds both, D212 add. 4 as commit c206fff4e (main, 2026-12-20,
this lane's rulings file; r263's FREEZE NOTE found neither in the fetched repository then; neither is in the kit tip
e541f8452's decisions.md, which predates them); Q-9 (the kit
manager, AS RE-RULED by r263: shape (iii), no fields.def phase change; its rev 3 wording "gain MF_PH_DEFINE" is
WITHDRAWN); Q-13 (the kit manager: the `named` bit, a U4 layout step; its DEFINITION as ruled by r263 F96); main's
deny-rule settlement, kit commit d3e03226d (memfn/CLAUDE.md's deny rule follows D195's caller-effect rule; U6b takes
the two-tree OFF arm, r262 F77); main's Q-12 confirmation (r263 mid-round: "Q-12 CONFIRMED. U5's DFA-path include
writer (the target-headers mark and the art_end assertion) is U5's pcrec hunk, inside D212 add. 4"; rev 4 moves that
writer to U3, Q-15); the kit manager's Q-8 ruling (the per-scope keys `fd-scope-vmspan`/`-stay`/`-prime` on
KS2's scope rows) and MECHANICAL ruling (the d27_frame.c case 14 walker edit); main's rulings of 2026-12-20, named
here by main's own ids (r262 F82: rev 2 called them R1-R3, which collided with the lane rulings file's R1): Q-M1
("census-first STANDS ... as long as the census reports before any wiring builds"), Q-M2 ("Q-2 and Q-4 (the pcrec
halves) are HELD under D212 add. 1. Only [PRIME-SPAN] is excepted"; "If a kit unit cannot land without one of them, say
so ... and main takes that exception to the owner"), R3 (the IDENT_MEMFN check is main's plan row). Owner, quoted where
they bind: R-53 ("the R53 item has a
suggested approach of looking at the negative class but consider it a suggestion"); `prime-span-in-unit` ("The spirit
of the hold is to avoid structural optimizations that need predicate examples. This is not that. Proceed with what is
needed to complete."); `kit-design-under-hold` ("The kit work is not held by optimization hold as its stuff is not
structural in that way"); `exit-set-form` ("confirm. Sending only the exit bytes presumes an implementation");
`flip-flag-budget`: the owner's words are "agree with lean. In particular we should do the flag cleanup next session"
(D212); the LEAN he agreed with is D212's Decision sentence, "No public flag bit at design time; a mechanism still
slower after the discussion waits for [FLAG-DEMOTE] first" (the manager's wording, not the owner's; r260 F55 (a), kit
manager's correction R1 of lane spansdes3's rulings file). It binds the same way.
EVIDENCE: rev 4's docs/dev/lanes/spansdes5_evidence/ (the r263 premise re-run: F84 and F89 reproduced; the TEXT
PROTOTYPE of rev 4 built from r263's blind text prototypes (u1_text.patch, u3u4_text.patch in r263's review dir) with
every mechanism rev 4 changes: U1's house-shape STAY contract, U3's shape (iii) admission and its one include writer,
U4's answering-link `named`; the identity, mover, answer, standalone, deny and narrowing sweeps; every number in rev 4
names the build it ran on, r263 F90); rev 3's docs/dev/lanes/spansdes4_evidence/ (the r262 premise re-run, rev 3's U3 TEXT PROTOTYPE re-run:
movers, standalone compiles, the per-scope deny at both bases, the F62 admission repro; the F64 narrowing sweep with its
hazard and reach controls); r262's TEXT PROTOTYPE (its review dir: u3_text.patch, NOTES.md, built blind from rev 2's
text) on which rev 3's U3 prototype is based; rev 2's docs/dev/lanes/spansdes3_evidence/ (the lane prototype: r262 F61,
F70 found its artifacts deviate from the text, so rev 3 rests no number on it; the forms against the D27 oracle,
re-run by r262 identical); rev 1's docs/dev/lanes/
spansdes2_evidence/ (the forms prototype, the splices, the U1 order and stay counts, the verdict reducer); rev 0's
docs/dev/lanes/spansdes_evidence/ (the stay census, the prior's masses, the priming probe); the precheck spike
(docs/dev/lanes/spanspike_report.md; `A` = Mac, `B` = Linux); flipcen's C-E1; r260's U1 prototype and its identity
sweep (review dir, SWEEP.md). Mac numbers are directional (D144 add. 1); verdicts are Linux's.

## REVISION 4 (what changed from rev 3, in one place; the lane report docs/dev/lanes/spansdes5_report.md maps every finding F84-F105)

Answers review r263 as RULED in its "Manager's ruling" (FIX-NOW F84, F89-F100, F102, F104; DOC F85-F87, F101, F103,
F105). Every number below names the build it ran on (F90): `R4P` = rev 4's TEXT PROTOTYPE (r263's two blind text
prototypes, u1_text.patch and u3u4_text.patch, applied to a `git archive` of the kit tip e541f8452, then rev 4's
changes; Mac, gcc-16; spansdes5_evidence/), `BASE` = the same archive unpatched.
- U1 (F84, U1-BLOCKING; r260 F40 re-opened). THE STAY ROWS' GATE CONTRACT is the house `FD_CT` line, `FD_CT(ct_s192,
  "S192", use_none, KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` (P4's and P9's), serving the DEFINE-phase fields every STAY
  site states; rev 3's list of USE-phase hooks is withdrawn (the admission walks at MF_PH_DEFINE: gate.c skips every
  field whose phase it is not, so a USE hook is never classified there). Each field's PHASE is checked against
  fields.def (the table under "Slot STAY"). R4P: the whole-corpus identity sweep, BASE vs R4P-U1, every stream, 0
  movers at the byte AND the utf8 base; U1's own plant (a DEFINE field a STAY site states served narrower: `body` by
  no class) RED: 1,728 c-default movers; rev 3's literal text reproduces r263's 1,728 (the premise).
- U3 (F89, Q-9 RE-RULED, shape (iii)). NO fields.def phase change. K-vmspan's admission reads the site's DEFINE
  statement (`def`) for `count`, `result_decl` and `on_miss` directly (as for `note`, `moved`); a stating site walks
  today's arm. "Gain MF_PH_DEFINE" is withdrawn in KS2, U3 KIT, the `MF_SITE_ABI` 34 wording, Q-5 and Q-9; the
  accepted note's KS6 rule ("a `serves[]` entry in every contract asked on such a site") is a stated DEPARTURE. F90:
  R4P re-ran U3 on shape (iii): 116 movers (20 c-default, 96 c-vm), answer-identical and compiling STANDALONE;
  `--memfn=no-fd-scope-vmspan` = BASE at both bases. F91: the G2 witness drops `moved` (refused by the walk itself) and
  runs pcrec's two-call mode. F92: plant text corrected ((9), (10) do not move corpus bytes); the standalone net names
  `-Werror=implicit-function-declaration`. F93: the default-engine short cell is `(?m)^(.*)$`. F94: U3 takes the ONE
  include writer for both engines, the target-headers mark with the art-end assertion re-stated; U3's rev 3 prologue
  line is withdrawn; Q-12 recorded RULED. F95: the reducer's input is a committed `cells.tsv`.
- U4 (F96, ruled). `named` is set only when the block that ANSWERED byte-rate for the compile's encoding belongs to a
  caller-named bundle other than the shipped default prior (`--analysis=default` is not caller-named); a chain that
  merely HOLDS such a bundle does not set it. Its plant ("`named` from the chain") and net (a utf8-only bundle and
  `--analysis=default` on qs at `--engine=vm` must equal the blind compile). F97: the uniform-mass plant dropped. F98:
  the narrowing sweep re-run on shape (iii) with BOTH controls, each compared with its last known count before the 0
  is read. F99: `find_pair_arm`'s contract stated; `[ab]` at `--engine=vm` is a named witness. F100:
  `KIT_COST_SPARSE_MAX` 20,000 ppm with its basis. F101: doc nits. F104: `FF_PAIR_SHOT` reconciled with r259 F12 and
  F19.
- RULINGS AND REGISTER. F102: the added sites listed under Departures, "NOT LEFT" withdrawn. F103: U7 kit-exempt
  (CONFIRMED by main: D210 applies); U6c's bound statement HELD by main's word. F105: the header's rulings list.
  F85-F87: U1's doc fixes (the `MF_SITE_ABI` reader grep, `-fno-scan-edge`'s floor, MFSTAY's `row`, the cap's
  place).

## REVISION 3 (what changed from rev 2, in one place; the lane report docs/dev/lanes/spansdes4_report.md maps every finding F61-F83; KEPT AS THE RECORD: rev 4's block above supersedes it where they differ, e.g. the F62 phase change, the U3 prologue line and its prototype numbers)

Answers review r262 as RULED in its "Manager's ruling" (every FIX-NOW F61-F65, F67, F69-F74, F76, F78-F81, F83; DOC
F68, F75, F82 and F31's nits; F66 noted SUSPECTED with its check). U3's TEXT is re-prototyped (spansdes4_evidence/):
116 movers answer-identical AND compiling standalone, the per-scope deny equal to BASE at both bases; the F64
narrowing is re-swept with a hazard and a reach control.
- U1 / RULINGS. F76: the cap goes back to D211 DIS-3's home (ONE named constant labelled UNMEASURED, a cited
  LIMIT_ALLOWLIST entry; no `limits.def` row, no limits.md hunk), DIS-3 quoted in full. U1 is NOT cleared (STATUS):
  the owner's go re-attaches only when re-check r263 confirms F40-F46 and F76 (main).
  F40-F42, F44-F46 (r260's U1 fixes, not re-checked by r262) verified present by this lane, a line each in the report.
- U3. F61: the arm records its ART facts and pcrec's prologue line is U3's named include writer (VM path; U5 names the
  DFA path's); every prototype answer check compiles each artifact standalone. F62: K-vmspan admits only a site
  stating no counter and none of `result_decl`/`on_miss`/`note`/`moved` (the ruling), read at the admission from the
  site's DEFINE statement (Q-9, RULED).
  F69: every U3 plant has a net that can fail (MEMFN_CLASS DIFFER, a two-sided G2 pin, two new G2 refusal cases;
  the equivalent mutant dropped). F70: `n` at stride 1 only; `MF_INC_STDLIB_H` booked; the evidence rests on the TEXT
  prototype, not the lane's. F72: the short-regime cells named with their engines (`(?m)^.*$` default, `[^\n]*\n` vm).
- U4. F64 (RULED): PAIR is narrowed by the RENDERABLE SET: PAIR-r gets its own pick `FF_PAIR_SHOT`, the key of every
  new pair renderer row; `SF_WINDOW_STOP` (the retired asker fact) is withdrawn and the PAIR row is unchanged. F63:
  `SF_STOP_SPARSE` in `mass_facts` on BOTH branches (the composer's rate `kit_byte_rate`), with a PAIR-r reach witness
  and control. F65: PAIR's nofact `SF_REVERSE` dropped. F66: the arm-identity text corrected, its check booked. F67:
  the word MASK has one writer, the lever is `--harness=mfind`, three hashes. F68: support rows in the table's shape,
  the ADVANCE reading stated once. F71: qs is U4's one cell; slp, at NO CELL REACHED. F74: the uniform-mass plant's
  witness is byte-mode. F83: denies `fd-pair-r`, `fd-v1-r`; PAIR stays deny-less.
- U2 / U5 / U6. F75: `S-seed` inserted before `S-step`. F61: U5's DFA-path include writer (the target-headers mark).
  F77 (RULED; settled by main, kit commit d3e03226d): U6b's OFF arm is the two-tree arm A (H9, U6b). F78: D1 widens
  into PRIME at U6c BY SHAPE
  (reverse priming's forward sync), the key enumeration and K-prime's columns fixed. F31's nits in U6b's plants.
- MEASUREMENT AND REGISTER. F73: one run count (five runs, two metric rows each, cells keyed (cell, metric)), the
  import is `cell_outcome` behind a `__main__` guard, `--answers` read, drill rows listed. F79: register row 49 NOT
  CARRIED. F80: SP-1 and SP-3 carried PROPOSED, open, not met. F81: U-b, U-d, U-e and Q-2/Q-4 restated. F82: Q-8
  marked RULED; main's rulings named Q-M1/Q-M2/R3.
- OWNER RULINGS DURING THE LANE (2026-12-20, via main). D212 add. 4 ("spans-hold-exception: approved through u5"):
  the pcrec hunks of U3-U5 are OUT of the hold (Q-6 settled; not a build go); U6c's pcrec bound statement, U7 and
  Q-2/Q-4 stay held. D186 add. 3 ("spans-rate-source: agree B"; Q-1 CLOSED): only a caller-named `--analysis` bundle
  states a regime for PAIR-r, V1-r and `SF_STOP_SPARSE`; U4 adds the NAMED-REGIME FACT the kit needs to tell a named
  bundle from the default prior (Q-13).

## REVISION 2 (what changed from rev 1, in one place; the lane report maps every finding F28-F60; KEPT AS THE RECORD: rev 3's block above supersedes it where they differ, e.g. `SF_WINDOW_STOP` and the lane prototype's numbers)

- ANSWER LEVEL FIRST. F28: the bound's absent class is the FINDER ROW's `uses` (forward `s`, `n`; reverse `s`,
  `floor`, overriding `floor`'s EXEMPT reading on ADVANCE), so an unstated bound WALKS, never refuses; `end_back` is
  OBLIG, so U3's meaning step is SCOPED to an ADVANCE site stating `n`. F29: the existing PAIR row is narrowed by a
  NEW stop fact `SF_WINDOW_STOP` (not the retired asker bit 15), and every forward-only form row carries the nofact
  `SF_REVERSE`. F30: the new arms live in their own slot of the arm table, which the walk never asks; only the
  routed ask reaches them. F31: U6b's plants re-aimed (ASAN-only (a), (c) on `(?<=[0-9]{2}|[a-z]x)!`, (d) "+1
  forward, -1 reverse").
- F32: D1 reads `site_kind` on FIND sites only (its `uses` conditioned off ADVANCE) and the bound on ADVANCE; no new
  consumer kind. The walker is ADVANCE's consumer kind; an ADVANCE site stating `site_kind` is REFUSED from U1.
- F47 (RULED): each scope-widening change has ITS OWN deny key on its KS2 scope row (`fd-scope-vmspan` U3,
  `fd-scope-stay` U5, `fd-scope-prime` U6c); its OFF arm is today's bytes (MEASURED on the U3 prototype: 0 movers
  over the corpus); `fd-d1` keeps its meaning. Each unit classes its own new row at landing (D195; F53).
- A U3 PROTOTYPE built from this text (throwaway, outside the repo; diff and outputs in spansdes3_evidence/): the
  VMSPAN row fires and the form renders (116 corpus movers, all answer-identical); the walk never reaches the new arm;
  the per-scope deny is byte-identical to BASE; a reverse site is never decided PAIR; the plants fail.
- The rest: KS2 answers a SLOT SET (F35); V1 gets its support row (F33) and is named as a NEW one-shot text in V1's
  slot with ONE writer generalised from `mfind_mask` (F34); the hooks the forms read or bypass are stated (F36); the
  `adv-bound` lever is booked, tests entry AND exit, and each plant sits at the unit whose form reads it (F37); U3's
  plants are bound by named nets (F38); the bookkeeping is recounted (F39); U1's text fixes (F40-F46); U4's cells per
  engine and site (F48); the job spec as an additions table (F49); the reducer's input checks (F50); U2/U4 plants
  (F51); Q-6 restated under Q-M2 (F52); [KIT-DENY-CLASS] (F53); [FLAG-DEMOTE] landed (F54); quotations (F55); the C12
  row's file (F56); UNLOCKS and EDGE (F57); register gaps (F58); evidence text (F59); the past-bound result (F60).

## Goals

Priority order for conflicts: G1 > G2 > G3 > G4. Each measurable on the box named in "Measurement plan".

- G1 NO REGIME SLOWER THAN TODAY (who: every pcrec user; the default artifact). Measured: flipcand's frozen VERDICT
  RULE (flipcand_design.md, "THE VERDICT RULE, ONE TABLE"), no regime LOSE at any unit; U1 and U6b by byte or answer
  identity; arm A of every timed unit is that unit's OWN per-scope deny key (U3 `fd-scope-vmspan`, U5
  `fd-scope-stay`) or its new row's deny (U2 `stay-seed`, U4 `fd-pair-r`/`fd-v1-r`), whose OFF arm restores TODAY's
  bytes (checked by `emit_sweep` of the tip under the key against the unit's base BEFORE any clock: rev 4's U3 text
  prototype R4P-U3, shape (iii), spansdes5_evidence/u3/: 0 movers on every artifact stream at the byte AND the utf8 base, the dumps stream's one mover the key's own `--list-axes` row; rev 3's LITERAL text's deny arm was NOT
  today's bytes, 2,006 + 2,950 movers at both bases, r263 F89). U6b's
  arm A is its base tree (two trees: the stated exception, r262 F77, H9).
- G2 CLOSE THE VM-SPAN HALF OF LOSSREAD C4 IN SCALAR (who: the bench's C4 cells; D210). Measured: U3's arm B vs arm A
  (`--memfn=no-fd-scope-vmspan`) on lar (`t-hyb-logline-16k`) and pwd (`t-evil-match-60k`), both reached at the
  DEFAULT engine (rev 2's lane prototype: lar 1 VM span site, pwd 5; spansdes3_evidence/f32/cells_u3.out; a REACH
  count, which r262's text prototype's mover set reproduces in kind: 20 default-engine movers, the same set): regime
  PASS. The
  vectorscan ratio of `logparse-atomic-removed` (x18.7 today) is REPORTED, not targeted: the cell's other walk is the
  hybrid label state (F4, Q-2, HELD under D212 add. 1, Q-M2). An instruction-count inference puts the span's share at
  about a third of the cell (lossread's cachegrind split); that split is from lossread's binary, whose 583,353 ins/pass
  exceeds the spike's own artifact (393,601 ins/pass on the same cell), so the share is an order of magnitude, not a
  target, and assumes cycles track instructions on a dependent loop (r260 F59, MEASURE-9). Closing C4 to x3 needs
  Q-2's site: pcrec's row, not this design's goal.
- G3 ONE HOME PER QUESTION (who: the kit and main's maintainers; the note's Goal 1). Measured by grep at each landing:
  the 192 rule appears once (row `S192`); the complement of a stated set is taken in one function (kit_pos.c
  `kit_pos_exit`, called by `find_facts` and by each ADVANCE renderer, never re-spelled); every ADVANCE site states its
  walker kind in one field; one row set answers "which text finds the first byte of X"; the SWAR word MASK has one
  writer (vrun.c's `mfind_mask`, generalised at U4; r262 F67: the mask only, each form keeps its own ctzll/clzll
  consumer). ONE `fd_form` VALUE IS ADDED, at U4: `FF_PAIR_SHOT`, PAIR-r's own pick, which is the renderer key that
  narrows PAIR by the renderable set itself (r262 F64, ruled; below). V1's value is reused for a NEW one-shot text
  (named as new, F34), not for V1's multi-call mask stream.
- G4 C1's TWO CELLS: CLOSE WHAT SCALAR CAN UNDER A STATED REGIME, REPORT THE REST (who: the bench; R-53's D210
  amendment). Measured: `high-byte-run` and `quoted-delim-match` ratios vs their competitors under U4's regime rows; a
  cell scalar cannot close, that only an `--analysis` compile closes, or that NO admitted site reaches (F48: hb's span
  is counted, qd has no kit site; "no cell reached" is its own outcome), is reported as such, never handed to SIMD.

NON-GOALS: a SIMD default (D210); k >= 2 (H4); the image form (D212 add. 2); [OPT-3-RUNEND] (a)'s general self-loop
admission; a frame change on the STAY seam (DIS-4 (c)); a per-machine plan call (DIS-2); a one-member inline SWAR
finder (D197: FF_MFIND is an instrument, never a pick); a re-open of walk-vs-V1 §6 (nothing measured here argues for
one); pcrec's hybrid label-state site (Q-2) and the VM table member (Q-4), HELD (Q-M2).

## Premise test and today numbers

REV 4's PREMISE TEST (the brief's; both REPRODUCE, so r263's findings stand; spansdes5_evidence/premise/). BASE and
the prototypes are `git archive` copies of the kit tip e541f8452 (src/, memfn/, tests/, scripts/ identical to r263's
build dc70d4dd1), built with gcc-16 on the Mac; `emit_sweep --bases byte --streams c-default,c-vm`, 8,091 argv rows:
- r263 F84: U1 built from rev 3's TEXT (r263's u1_text.patch with `-DPROTO_TEXT_SERVES_STAY_LITERAL`: the STAY rows
  serve FD_SERVES_COMMON plus the seven USE hooks): 1,728 c-default movers, 0 c-vm, 0 asymmetric, exactly r263's
  `u1lit_byte`; it equals its own plant ("FD_SERVES_STAY replaced by FD_SERVES_COMMON").
- r263 F89: U3 built from rev 3's TEXT (r263's u3u4_text.patch, default build: fields.def's `count`, `result_decl`,
  `on_miss` gain MF_PH_DEFINE): 2,026 c-default + 3,015 c-vm movers, 0 asymmetric, exactly r263's `u3_default` (the
  text's own figure was 20 + 96).

REV 3's PREMISE TEST (the brief's; both reproduce, so r262's findings stand; spansdes4_evidence/premise/):
- r262 F76: decisions.md D211 DIS-3 reads "The 4 becomes ONE named constant, labelled UNMEASURED, with a cited allowlist
  entry (not a caller-listed `limits.def` row, whose reason [OPT-EDGE] SP-1 may delete)"; rev 2's cap paragraph and
  its DIS-3 table row made it "a `limits.def` ROW" with a limits.md hunk. CONTRADICTION REPRODUCED (f76_premise.out).
- r262 F61: `[^\n]*` at `--engine=vm`, compiled by rev 2's lane prototype (spansdes3's u3_proto.diff) and then
  `gcc-16 -O1 -c` STANDALONE (no driver): rc 1, "implicit declaration of function 'memchr'"; the artifact calls memchr
  twice, includes no `<string.h>` and stamps `RX_MEMFN_LIBC "none"`. BASE: rc 0 (no memchr); r262's text prototype
  (with OC-13's line): rc 0, one `#include <string.h>`, stamp "memchr" (f61_premise.out).

REV 2's PREMISE TEST (r260's findings; kept as the record):
- r260 F32 (spansdes3_evidence/premise/f32_premise.out): on BASE, D1's contract uses `site_kind` always
  (memfn/src/finder.c:194-195, :214), `fd_find` reads `kind_cl(s->site_kind)` (:695) whose UNSTATED is -1 (:420),
  gate_check declines a used unstated field (R1, memfn/src/gate.c:829), and `pcrec_memfn_advance_site`
  (src/gen/memfn_sites.c:1069-1101) states no kind: 0 lines name it. Run: the U3 prototype with D1 put back on rev 1's
  `use_kind` (plant `PROTO_PLANT_D1_USE_KIND`) renders `[^\n]*x --engine=vm`'s span as the walk (0 memchr in the span
  loop); with this text's `uses` it renders memchr (1).
- r260 F47 (premise/f47_premise.out): BASE `build/pcrec -p rx -o a/t.c --pattern 'x[^\n]*y'` vs the same with
  `--memfn=no-fd-d1`: DIFFER (29 diff lines: today's memchr start search becomes a `rx_can_begin_match[256]` walk;
  `RX_MEMFN_LIBC` "memchr" -> "none").

TODAY NUMBERS (BASE = lane/spansdes3 at 2d38d92f7, a `git archive` copy built `make -j8 CC=gcc-16 build/pcrec`; `B` =
that copy; spansdes2's numbers below are rev 1's, re-cited with their commands):
- P1 `grep -n 'define MF_SITE_ABI' $B/memfn/include/memfn.h`: 31 (rev 1; readers by grep at each step's landing).
- P2 `dfa_edge_stays` is `static` in src/gen/emit_dfa.c; scanedge.c spells the stay test inline at four sites
  (`grep -n 'nx == s\|t == p\|t == s' src/opt/scanedge.c`: 459, 505, 586, 604), :604 a stay test on its FIRST
  iteration only (r260 F45).
- P3 the kit's bound hooks exist and are FIND's: fields.def `s`, `n` (HOOK), `floor` (HOOK, EXEMPT: "NULL means no
  limit below the subject start ... rows that do not serve a STATED floor decline (R2)"), `end_back` (OBLIG, "0 is hi
  = n, set by every builder"). `PcrecAdvance` (src/gen/memfn_sites.h) states `subject` (hook `s`), no `n`, no `floor`,
  no `end_back`.
- P4 `fd_scope` (memfn/src/finder.c) is a first-match CHAIN admitting FIND/STMT forward one-term sites to slot FIND
  and ALL_PRESENT spans to PRES; every ADVANCE site is outside it. `select_arm` (compose.c) walks `arms[]` when
  `fd_find` returns `FD_NO_ROW`; the walk ends at `generic` (the last row) for every ADVANCE site today.
- P5 THE FINDER TABLE has 12 rows at BASE (D-hors D1 D1c D1w PAIR R7w P0 P2 PD P3 P4 P9; r260 F39, a scratch program
  over `mf_finder_rows`); 14 after U1, 15 after U2, 17 after U4 (MF_FINDER_MAX 32).
- N1-N8: rev 1's, unchanged (the stay census: 165 `stay<K>` tables over 81 patterns, |EXIT| 1: 44, |EXIT| 2: 69; N2
  the cap witness `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f` 6 / 5 / 5; N3 the prior's masses; N4 the priming witness
  x2.72, the kit's part 14.1 % of the loss; N5 E's population; N6 the ask cost; N7 the 191/192 pair; N8 U5's |EXIT|
  1 witness `a(?:$|.)*`). Their commands are rev 1's (spansdes2_evidence/).
- N9 U3's POPULATION, ON REV 4's TEXT PROTOTYPE (r263 F90: rev 3's figure was a build WITHOUT rev 3's own fields.def
  phase change; rev 4 has no phase change, shape (iii), so the build and the text now agree). R4P-U3 (r263's
  u3u4_text.patch with its fields.def hunk REMOVED and U3's include writer moved to the target-headers mark, F94;
  `emit_sweep --ref-bin BASE --bin R4P-U3 --bases byte --streams c-default,c-vm`): 20 movers at the default engine, 96
  at `--engine=vm`, of 8,091 argv rows, 0 asymmetric (spansdes5_evidence/u3/). Every one answer-identical to BASE
  (116 of 116, rev 2's drv.c over {a,x,\n,y,0x80} to length 6, every start) AND every artifact of both compilers
  compiles STANDALONE (`gcc-16 -O1 -c`, no driver: BASE 116/116, R4P-U3 116/116; and with
  `-Werror=implicit-function-declaration`, F92: the same). The set equals r263's `u3oc_default` (its repaired build).

## The rulings re-read: where each changes the architecture note

| note's text | ruling | what changes here |
|---|---|---|
| DIS-1 A, A', B | D211 DIS-1 B; add. 1 | pcrec states the STAY set ONCE; EXIT and its members are kit_pos.c's (`kit_pos_exit`, KS8), taken at the first reader (U3). |
| DIS-2 A-D | DIS-2 C | One PURE `mf_ask` per asked state; the verdict is `mf_class.exists` (1 skip, 0 step), answered by a NEW ask branch. No order key. |
| DIS-3 (i)-(iii) | D211 DIS-3, main's later and specific ruling over D90 (r262 F76, ruled; r260 F43's premise was false: ERRATUM on r260) | pcrec keeps eligibility, order (count desc, index asc) and the cap. `PCREC_STAY_SKIP_CAP` (4) is DIS-3's home: ONE named constant, labelled UNMEASURED, with a cited allowlist entry (tests/registry/limits_check.sh's LIMIT allowlist), NOT a `limits.def` row and NO limits.md hunk (nothing caller-visible: no `--list-limits` row). Trigger (DIS-3's): "a census showing a machine with more than 4 kit-accepted states", counted in the trace build. |
| DIS-4 | (c) | No frame change; hooks kept. |
| DIS-5 (i)/(ii) | B/B | `mf_site.walker`, its own field, at U1. The bound per builder at its first reader, in `PcrecFind`'s spelling (below). |
| DIS-6 | A for now | Trigger: the first form not reading `stay<K>` on a STAY site: U5. |
| register row 52 "else" | literal: RM-5 first; RIDE-ALONG | CARRIED by U1's pcrec hunk (the text below names the four sites and the signature change, r260 F45). |
| H9 "no kit deny bit either" | D212 add. 3; D144 item 4; D195; r260 F47, F53; r262 F77 (ruled) | UNCHANGED: no flags-word bit. Each byte-moving OPTIMIZATION owes its OFF-arm options row (D144 item 4, options.def's header); a SCOPE WIDENING of an existing row owes its own per-scope key (r260 F47). The ONE stated exception is U6b, a delegation REFACTOR, whose OFF arm is the two-tree arm A (r262 F77; H9). Each unit CLASSES its own new row under D195 at landing (D212 add. 3's LC-1b precedent: `pres-ctx`; [KIT-DENY-CLASS]'s trigger fired there, before this round; only the legacy 15 rows wait on it). The ground per row is in H9. |
| D169 addendum ("a set-FIND site uses the WALK; V1 or a wider mask form is chosen only where a measured or caller-stated regime says the stops are sparse or irregular") | binds every multi-member and mask form | PAIR-r (two members) and V1-r (a mask) on any site are regime-gated rows: [MEMFN-REGIME]'s first instance. |
| finder row D1 (D169's base: "one-byte sites keep LIBC (D1)") | binds one-member forms | A one-member FORWARD stop is D1's libc `memchr`, by shape, on ADVANCE sites too (r259 F12 ruling). |
| D197 (FF_MFIND "a measuring instrument only. It is never a pick") | binds every inline one-member finder | No inline one-member SWAR form is admitted anywhere; a reverse one-member stop takes the walk. |
| D186 add. 2 ("I'd say if no analysis is provided, use the default." "The default is by encoding as well.") | the rate a row reads | governs every choice row EXCEPT the regime rows, which D186 add. 3 narrows (next row). |
| D186 add. 3 (owner 2026-12-20, "spans-rate-source: agree B"; Q-1 CLOSED; decisions.md on main, origin/main 8dacf2778) | the rate a REGIME row reads | Only a caller-named `--analysis` bundle states a regime for the regime rows (PAIR-r, V1-r, `SF_STOP_SPARSE`). A blind or NONE compile sets no `SF_STOP_SPARSE` and keeps the walk; the known loss cells stay reported. The kit cannot tell a named bundle from the default prior today (mf_akind carries no source, D186 add. 2 / span_pick unit 1g), so U4 adds the seam fact that says so (U4, THE NAMED-REGIME FACT; Q-13), set only where a caller-named bundle other than the default prior ANSWERS byte-rate for the compile's encoding (r263 F96, the kit's reading of add. 3, ruled; AGREED by main 2026-12-20: "`--analysis=default` is not caller-named"). |
| D212 add. 4 (owner 2026-12-20, "spans-hold-exception: approved through u5"; decisions.md on main, commit c206fff4e, in origin/main 8dacf2778) | the pcrec hunks under the hold | The pcrec hunks of every spans step up to and including U5 are OUT of the D212 add. 1 hold (settles r260 F52). NOT a build go: each step builds on a re-checked design and its own go, with its deny/OFF arm and a code round. NOT covered: U6c's pcrec bound statement (HELD, main 2026-12-20, r263 mid-round: "U6c's bound statement stays HELD"), U7's pcrec hunks IF ANY (U7 has none: kit-exempt, CONFIRMED by main, r263 F103), the pcrec rows Q-2/Q-4. Main placed INSIDE it (r263 mid-round): U5's include writer (Q-12) and Q-13's `named` bit as a U4 layout step. |
| D212 add. 1 item 3 (holds "[CLASS-RUN-SKIP]'s own units past RM-5, new opt rounds"); kit exempt; main's Q-M2 | scope of the hold | U1: a byte-identical refactor (no optimization). U2: E's (flip units a census justifies proceed). U6: `prime-span-in-unit` (the one exception, Q-M2). The KIT halves of U3-U5: kit-exempt. U7: KIT-EXEMPT whole, CONFIRMED by main (2026-12-20): "with no pcrec hunk, add. 4's 'not covered' binds pcrec hunks only, and U7 sits under -fmemfn-simd, so D210 applies" (r263 F103). The PCREC hunks of U3, U4 and U5: OUT of the hold by D212 add. 4 (next rows; r260 F52 settled), not a build go. U6c's pcrec bound statement: HELD (main 2026-12-20, r263 mid-round). Q-2, Q-4: PCREC rows, HELD (Q-M2). |
| `prime-span-in-unit` | owner: "Proceed with what is needed to complete."; main's Q-M1 | U6, with [PRIME-SPAN]'s census FIRST: the census REPORTS before any wiring builds (U6's gate). |
| R-53 "scalar AND SIMD-layer forms" | D210 | SIMD optional (U7), against pcrec's own scalar only. |
| r259 F13 (ADOPTED); r260 F47 (amends its deny sentence) | binding | Slot STAY = admission only; slot FIND = the one form row set, scope widened per walker; one deny per form PER SCOPE-WIDENING CHANGE. See "Departures". |

## The design

### The statement (facts down)

THE WALKER KIND (DIS-5; a kit SEAM event at U1: `mf_site` layout, the next `MF_SITE_ABI`). A field appended LAST to
`mf_site`: `uint8_t walker`, enum `mf_walker`, with the kit's one name table (`walker_name[]`, designated, beside the
enum); pcrec's trace prints through the kit's accessor. The walker IS the ADVANCE site's consumer kind (the role
`site_kind` plays on FIND sites): one field per question, so an ADVANCE site states `site_kind` UNSTATED (refused
otherwise, below) and the finder's `site_kind` readers never see an ADVANCE site (F32). Values, each landing with its
first reader:

| value | stated by | first reader | lands |
|---|---|---|---|
| `MF_WK_UNSTATED` (0) | every non-ADVANCE site | the refusals | U1 |
| `MF_WK_DFA_STAY` | `stay_advance` for every DFA machine reaching `pick_skip_states`: forward, reverse, anchored, retry, LANDMARK (`dfa_dir_landmark` -> `dir_rev_skip`: a reverse DFA STAY site), lmverify | slot STAY's scope | U1 |
| `MF_WK_DFA_EDGE` | `edge_advance` | the refusals (EDGE is in no form scope in this design) | U1 |
| `MF_WK_VM_SPAN` | `vm_span_advance` (VMSPAN and VMSTRIDE; `pred.nterm` separates them) | slot FIND's scope row `K-vmspan` (U3) | U1 |
| `MF_WK_DFA_SEED` | `stay_advance` for a state in the primed/seeded start-index column (main's accessor at E's wiring) | row `S-seed` | U2 (`MF_SITE_ABI` value step) |
| `MF_WK_PRIME` | the PRIMESYNC builder (both of R-51's sync loops) | slot FIND's scope row `K-prime` (U6c) | U6b (`MF_SITE_ABI` value step) |

REFUSALS (r260 F41, F44). Two homes, because `site_check` (compose.c) does NOT run for window sites (`ask_sel`
returns from its `wplan` branch before it, compose.c:1150-1157; `mf_define` skips it for a plan, :1331; memfn.h:873):
- in `site_check`, AFTER its vocabulary, handoff and `empty` checks (so every existing G2 ADVANCE refusal keeps the
  reason and the named field it pins today; the walker check never fires first on a site an older check refuses): an
  ADVANCE site with `walker` UNSTATED; a non-ADVANCE site with it stated; a value out of range; an ADVANCE site
  stating `site_kind` (F32: the walker is its kind); `DFA_STAY`, `DFA_SEED` or `PRIME` with `pred.nterm != 1`, with
  `span_hi` finite, or with `count_by_caller` 1 (the SITE fact: a kit-declared counter, hook `count` stated with
  `count_by_caller` 0, is legal on every ADVANCE site and is not refused; three facts, three refusal witnesses; it is
  also not ADMITTED to a form: K-vmspan admits only a site stating no counter, so such a site walks, r262 F62, KS2);
- in window_check.c `wf_old_fields` (the window family's own refusal of fields it does not read): a window site
  stating `walker`.
No refusal for `VM_SPAN` against its stride: the kit's stride IS `pred.nterm` (gate.c `cl_stride`), so rev 1's
"`nterm != stride`" was a tautology (r260 F41 (b)); VMSTRIDE is separated from VMSPAN by `pred.nterm`, a fact the
scope rows read. Each refusal has its G2 case; the walker check's position is pinned by G2's existing NCASEs
("ADVANCE-without-more/peek/step" still name their field).

THE SET (DIS-1 B). Unchanged: one SET term per stride position (`pcrec_memfn_term_set`). The complement is taken in
ONE function, `kit_pos_exit(const uint8_t stay[32], uint8_t exit[32])` in kit_pos.c, at its FIRST READER (U3). Its
callers (r260 F39): `find_facts` (the finder's facts: `set_facts` reads `kit_pos_count` only) and EVERY ADVANCE
renderer, which reads the site's term (the STAY set) and calls `kit_pos_exit` itself; no renderer reuses a FIND helper
that reads `term[0].set` as X (pffind.c `set_size`, ofsskip.c, precheck.c read X straight off the term: on an ADVANCE
site that is STAY). The plant "`kit_pos_exit` returning STAY" therefore binds the finder AND the renderers (prototype:
the VMSPAN movers vanish, f32_witness.out). An EMPTY EXIT (3 census tables) reaches the bound. The sign-range reader
for U4 is NOT a new `kit_pos_sign` special case: U4 adds `kit_pos_cube(set, &mask, &value)` (a position as `{ b :
(b & mask) == value }`, the shape `kit_run_set` and RUN terms' `mask[j]`/`run[j]` already carry), answering the sign
ranges as (0x80, 0x80) / (0x80, 0x00), a one-member set as (0xff, b) and a one-bit two-member cube; this is the kit's
call (r260 F39's PLAN half; memory `pcrec-general-mechanisms-not-special-cases`), and `kit_pos_shape` stays for its
readers.

THE BOUND, IN `PcrecFind`'S SPELLING (r259 F3, F11, F14; r260 F28, F36, F37, F60). No new fact: the ADVANCE builder
states the kit's EXISTING FIND hooks and field, at its first form's event (U3 VMSPAN, U5 STAY, U6c PRIMESYNC):
- forward: `s` (the subject), `n` (the read limit) and `end_back` (the D11 holdback, 0 or 1), with pcrec's stated
  invariant, at stride W, `more(c)` iff `c + (W - 1) + end_back < n` (W = 1: `c + end_back < n`). VMSPAN:
  `vm_span_advance` is the ONE builder of VMSPAN and VMSTRIDE (emit_vm.c, `stride == 1 ? DELEG_VMSPAN :
  DELEG_VMSTRIDE`), so it states `n` AT STRIDE 1 ONLY (`n = stride == 1 ? bound : NULL`; r262 F70 OC-1), `n` = the
  span's `bound` (`lim_` under the folded clamp, else `subject_length`; its `more` is `cur + W <= bound`),
  `end_back` 0. DFA forward (U5): `n` = `subject_length`, `end_back` 1 on a view site (`c + 1 < n`), 0 else. PRIMESYNC
  reverse priming's forward scan (U6c): `n` = `high`, `end_back` 0.
- reverse: `s` and `floor`, with `more(c)` iff `c > floor` (the byte read is `s[c - 1]`). DFA reverse: `floor` =
  `search_from` or the RESOLVE machine's `<m>_floor`; forward priming's reverse sync (U6c): `floor` = `low`.
- ENTRY AND THE PAST-BOUND RESULT (r260 F60, RULED). `c` MAY lie past the bound at entry (the forward view site is
  entered with `c = n = end + 1`). Every ADVANCE form's text OPENS with the bound's exit (`if (c + end_back < n)`
  forward, `if (c > floor)` reverse) and forms `n - end_back` only inside it, so nothing wraps; pcrec never spells a
  folded `n - 1`. AN ADVANCE SKIP ENTERED PAST THE BOUND RETURNS THE LOOP'S CURSOR UNCHANGED (c = n + 1 -> n + 1; c = n
  with end_back 1 -> n; reverse c <= floor -> c), and reads nothing: that is the plain loop `while (more && member)
  step;`, whose test fails first. A FIND site keeps integration.md §14's existing FIND contract unchanged (a MISS
  returns `n`; its `empty` and `end_back` rows as today): this design adds no FIND-site form. The D27 oracle
  (memfn/tests/g2/forms_oracle) encodes the ADVANCE reading; the forms here pass it (below).
- ABSENT CLASS: WHERE THE DECLINE SITS (F28). A decline in a ROUTED ARM's contract is a REFUSAL (compose.c select_arm:
  a routed pick its arm does not serve returns NULL; K96), so the bound's `uses` sit on the FINDER ROWS that pick an
  ADVANCE form: forward rows USE `s` and `n` on ADVANCE (R1: unstated -> DECLINED -> `FD_NO_ROW` -> the walk); a
  reverse row USES `s` and `floor` on ADVANCE. `floor`'s HOOK reading today is EXEMPT ("NULL means no limit below the
  subject start", generic reads NULL as "0"), the reverse of what a reverse form needs: a reverse form built to it on a
  site with no stated floor would read down to `s[0]` where `more` stops at `search_from`/`low`. So the reverse rows'
  `uses` entry is keyed `CM(ADVANCE)` and fields.def's `floor` doc gains "on ADVANCE a reverse form row USES it (R1):
  unstated declines" at the first reverse row (U6c). EDGE, VMSTRIDE, and every builder before its event, state no
  `n`/`floor`, so they fall to the walk by rule (prototype: "F28 vmspan n UNSTATED" renders the walk,
  f30_f29/unit.out).
- `end_back` IS OBLIG (never unstated; every ADVANCE site states 0 today, zero-initialised). So U3's MEANING step is
  SCOPED: "on an ADVANCE site that STATES `n` (or, reverse, `floor`), `more` and the bound hooks state one range; on
  any other ADVANCE site `more` IS the range (RULED Q-G2-5) and `end_back` is not read". Each builder states `n` and
  its true `end_back` TOGETHER at its own event, so no site states a false `end_back` under the meaning (a forward DFA
  view site states `n` and `end_back` 1 together at U5, never `end_back` 0 with `n`).
- NO `serves[]` HUNK (F28): `generic` already serves MF_ANY for `s`, `n`, `lo`, `floor`, `end_back` (generic.c:818,
  :830-833), and `serves[]` is one class mask per field, not per handoff; the arms above `generic` never apply to an
  ADVANCE site. The deny arm restores today's text with no contract change (generic's ADVANCE text reads none of the
  four; the prototype's per-scope deny sweep shows it).
- THE SIBLING HOOKS (F36). `cursor`: every form WRITES `c`, so every ADVANCE form arm USES `cursor` (memfn.h accepts
  a NULL `cursor` at W = 1 for the walk only). `peek`/`step`/`more`: Q-G2-14 makes them REQUIRED on ADVANCE and today
  only generic's `uses` enforces it; a form arm reads `s[c]`, never `peek`, so it USES all three anyway (R1 at the
  USE phase): an ADVANCE site missing one is REFUSED naming it, as generic refuses it, and G2's named refusals
  "ADVANCE-without-more/peek/step" keep their field (prototype: "F36 vmspan, no peek" REFUSED naming `peek`; the plant
  with no `uses` renders memchr). `lo`: pcrec states no `lo` on an ADVANCE site and no ADVANCE form reads it (the
  forms' entry guard is their own, not `lo`'s "`lo > n` means EMPTY" contract); G2's `fill_hooks` states `s`, `n`,
  `lo`, `floor` on every site, ADVANCE included, with non-IDENT styles and W2 mutation 6 (`h->n = "n + 1"`): under
  the U3 meaning those `n` texts become STATEMENTS of the bound, so G2's ADVANCE family states `n` consistent with its
  `more` (`cur < n` / `cur + 1 < n` by end_back) and keeps mutation 6 as the bound plant's G2 witness; `lo` stays an
  unread wildcard there.
- THE CROSS-HOOK RELATIONS are not refusable (the kit cannot compare two C texts): `more` <-> the bound, and `peek`
  <-> `s[c]` (forward) / `s[c - 1]` (reverse), true at every builder today (emit_dfa.c directions, emit_vm.c's
  `subject[cur + 0]`). Their check is a test-only LEVER, `adv-bound` (`mf_lever`, the `kit_levers[]` name table;
  never a shipped compile; F37): under it the kit writes, around every form that reads the bound, an ENTRY test
  `if (!(more) != !(<bound test>) || ((more) && (peek) != s[c])) abort();` and an EXIT test (after the form: `more`
  is false iff the form stopped at the bound, else the byte at the stop is in X), with `<stdlib.h>` in the arm's
  `includes` AND the art's include facts under the lever. The kit has NO include bit for `<stdlib.h>` today (memfn.h's
  `MF_INC_*` name `<string.h>` and the three level headers), so U3's KIT list BOOKS `MF_INC_STDLIB_H` and its
  includes_c.def row (r262 F70 OC-4): a public-interface addition, set on an art only under the test lever. ITS PCREC
  HALF is booked: a `--harness=adv-bound` bit in src/core/internal.h's harness
  table and its wiring in memfn_sites.c beside the other levers (`pcrec_harness_lever_on(..., LEVER_ADV_BOUND) &&
  mf_lever(...)`), part of U3's pcrec hunk. Plants, each at the unit whose form reads it: U3 `n` = `lim_ + 1` (witness
  `[^\n]*x --engine=vm`, which binds `lim_`; `(?>[^\n]*)x --features all` binds `subject_length`); U5 `end_back` 0 on
  a view site (witness N8's `a(?:$|.)*`, |EXIT| 1); U6c `floor` off by one (`(?<!x{300})c+`, only where V1-r fires); "a
  forward `n` on a reverse site" is dropped (no form reads `n` on a reverse site: nothing could abort).
- SEAM CLASS: stating `s`/`n`/`floor`/`end_back` on an ADVANCE site changes the MEANING of ADVANCE's range as scoped
  above: an `MF_SITE_ABI` MEANING step at U3 (no layout change). U5 and U6c state the same meaning: no further step.
  No hook is added, so register row 48 is NOT met; [CAND-SPAN]'s future span fact co-designs with these names (they
  ARE `PcrecFind`'s: `len` -> `n`, `holdback` -> `end_back`, `floor` -> `floor`).

"DESCRIPTIVE ONLY" RETIRES PER BUILDER at the same events: from U3 the VMSPAN term set is a fact the kit's form tests
(EXIT bytes), not pcrec's `vm_cls_test` member; the hooks stay for the walk (DIS-4 (c)).

### KS2, THE SCOPE TABLE: a slot SET per site (r260 F35, F47)

KS2 (`fd_scope`) becomes a declared TABLE (CHAIN->TABLE, the note's KS2 class), `fd_scope_rows[]`: one row per
admission of a site shape into a slot, columns (id, slot, predicate over stated facts, opt). `fd_scope(s)` returns the
SET of slots of EVERY row that holds and is not denied (not first match: a forward DFA_STAY site is in slot STAY for the
admission at the ask AND, from U5, in slot FIND for the form at the define). Which asker reads which bit: the ask
branch (`fd_admit`, U1) reads `FD_STAY`; `fd_find` reads `FD_FIND`; `fd_pres` reads `FD_PRES`. A row's `opt` is that
SCOPE WIDENING's OFF arm (`--memfn=no-<opt>`, `kit_opt_denied` on the site's `opts`), ruled by r260 F47 (D144 item 4
governs: every byte-moving change carries its own OFF arm restoring today's bytes):

| scope row | slot | admits | lands | opt (OFF arm) |
|---|---|---|---|---|
| `K-find` | FIND | FIND/STMT, forward, one term (today's) | exists | none |
| `K-pres` | PRES | ALL_PRESENT stating presence spans (today's) | exists | none |
| `K-stay` | STAY | SKIP/ADVANCE, `walker` in {DFA_STAY, DFA_SEED}, `pred.nterm` 1, `span_hi` unbounded, `count_by_caller` 0, either direction | U1 | none (U1 is today's bytes) |
| `K-vmspan` | FIND | SKIP/ADVANCE, `walker` VM_SPAN, forward, `pred.nterm` 1, `span_hi` unbounded, `count_by_caller` 0, the site STATES NO counter and none of `result_decl`, `on_miss`, `note`, `moved` (r262 F62) | U3 | `fd-scope-vmspan` |
| `K-stayfwd` | FIND | SKIP/ADVANCE, `walker` DFA_STAY, forward, not landmark (H7), `pred.nterm` 1, unbounded, `count_by_caller` 0, no counter and none of the four hooks (as K-vmspan) | U5 | `fd-scope-stay` |
| `K-prime` | FIND | SKIP/ADVANCE, `walker` PRIME, either direction, `pred.nterm` 1, `span_hi` unbounded, `count_by_caller` 0, no counter and none of the four hooks (as its siblings; r262 F78) | U6c | `fd-scope-prime` |

THE ADMISSION OF A SITE THAT STATES A COUNTER (r262 F62; the kit manager's ruling: "K-vmspan ADMITS ONLY A SITE THAT
STATES NO counter and none of OC-12's caller-visible hooks (result_decl, on_miss, note, moved). That is a SITE fact,
tested by the admission, never by the hook. No pcrec site states `count` with count_by_caller 0 today, so serving
`count` from the form is a later request with its own trigger (D77). G2 gets the refusal witness."). Why: `count` is a
USE-phase hook, so a form row's DEFINE contract never sees it; a routed arm that then declines a stated `count` is a
REFUSAL (compose.c `select_arm`), and an arm that served it would leave the caller's counter at 0 (a wrong count;
r262 FIXIND-2). So the question "does this site state a counter (or a hook the forms do not keep)" is answered at the
ADMISSION, where a NO means the site is not in slot FIND and walks exactly as today (`generic`, which keeps the count).
WHERE THE ADMISSION READS IT, SHAPE (iii) (Q-9 AS RE-RULED by r263, the kit manager: "There is NO fields.def phase
change. K-vmspan's admission reads the site's DEFINE statement (`def`) for `count`, `result_decl` and `on_miss`
directly, and a stating site walks today's arm. This is Q-9's ruled SUBSTANCE ('a DEFINE-time statement read by the
admission IS the site fact') without the global reach of a per-field phase."): `fd_scope` takes the site and the
DEFINE statement (`fd_scope(s, def)`, called from `fd_find`, which already holds `def`), and K-vmspan's predicate reads
whether `def` names `count`, `result_decl`, `on_miss`, `note` or `moved` (a non-NULL hook in the `mf_hooks` the define
was handed). The predicate reads the HOOK SET pcrec passes, not the gate: the gate's phase column (fields.def
`MF_FIELD(name, phase, ...)`, read once by `gate_check`, gate.c, `if (!(fields[f].phase & phase)) continue;`) is
per FIELD with no site or handoff input, so rev 3's "gain MF_PH_DEFINE ... on ADVANCE" could not be scoped and, built
literally, made every finder row's FD_SERVES_COMMON decline wherever one of the three was stated (r263 F89: 2,026 +
3,015 movers; reproduced, Premise test). fields.def gains NO phase bit and no doc line: `count`, `result_decl` and
`on_miss` stay USE-phase; `note` and `moved` stay DEFINE|USE. pcrec's ADVANCE builder passes one `mf_hooks` at define
and use alike (`pcrec_memfn_advance_site`), so the define's statement IS the site's. A caller that states a counter at
USE but not at DEFINE (no pcrec builder does) is admitted, then REFUSED LOUDLY at `mf_use` by `adv_libc_arm`'s 0 serve
of the hook (never a wrong count; spansdes5_evidence/u3/f62_matrix.out, the two-call rows under the plant). Rejected
(the ruling): shape (i), the phase kept and FD_SERVES_COMMON serving the three MF_ANY (a global meaning step of every
statement), and shape (ii), a per-(field, handoff) phase (a new gate mechanism for one admission). The accepted note's
KS6 rule reads as shape (i): a stated DEPARTURE ("Departures from the accepted note"). The routed arm keeps its
contract (those hooks served 0, a belt the admission makes unreachable on a one-call site).
THE SEAM CLASS: no fields.def or layout change; what an ADVANCE site's statement MEANS is unchanged for every row but
K-vmspan's admission, which is U3's own scope row: U3's `MF_SITE_ABI` 34 is the BOUND's meaning step alone (Q-5).
THE STEP's READERS, BY GREP (r263 F85; `git grep -nE "MF_SITE_ABI[^A-Za-z_]{0,6}3[0-4]" e541f8452 -- memfn src tests
scripts`): 67 lines (57 outside memfn/docs/journal.md and responses.md, r263's count). Classified: TWO are live
readers of the CURRENT number (31), edited at each step: memfn/include/memfn.h's `#define MF_SITE_ABI 31` with its
history comment, and memfn/NOTES.md's file line ("It carries ... `MF_SITE_ABI` 31"); every other line is HISTORY, a
cite of the step at which a field or rule came ("`ctx_exact` (MF_SITE_ABI 31, R-55)", the journal's "30->31"), which
stays true when the number moves and is not edited; docs/summary/search_kit.md's "LC-1a LANDED (MF_SITE_ABI 31, ...)"
is history too. The symbolic readers (`.abi = MF_SITE_ABI` in pcrec's builders, the fixtures, G2, the mech rows; and
`define_sel`'s refusal, compose.c) move with the number unedited. Each step that moves it (U1 32, U2 33, U3 34, U6b
35) re-runs the grep at its landing and edits the live readers it finds (D94: readers found by grep in the change).
PROTOTYPE (R4P-U3, spansdes5_evidence/u3/f62_matrix.out; r263 FIXIND's unit driver, unchanged, linked to each build):
a VM_SPAN site stating `count = "k_"`, `result_decl`, `on_miss` or `note` renders `generic` (`unsigned long k_ = 0;
... k_++;` for the counter, today's text), in the one-call (`mf_emit`) AND the two-call (`mf_define` + `mf_use`) mode;
the same site with none renders `adv_libc`; with the admission's hook test planted out
(`PROTO_PLANT_F62_HOOKS_IGNORED`) all four REFUSE (one-call: at the define through D1's routed pick; two-call: at
`mf_use`, `adv_libc` serves the hook 0). A site stating `moved` is REFUSED at BASE, unplanted and planted alike (the
walk itself serves `moved` 0: generic's contract), so it is NOT a walk witness (r263 F91).
THE G2 WITNESS (an ADMISSION-REFUSAL witness, RULED, Q-9: "the counted site walks and its count is right"; r263 F91):
G2's ADVANCE family gains a VM_SPAN case per hook (a kit-declared `count`, `result_decl`, `on_miss`, `note`) over a
one-byte EXIT with `n` stated, expecting the WALK's answer and form id (`generic`), never a refusal, run in pcrec's
TWO-CALL mode (`mf_define` then `mf_use`, the shape pcrec's builders use) as well as `mf_emit`; `moved` is NOT a case
(refused by the walk at BASE: its expected `generic` is unreachable). pcrec states `count` only with
`count_by_caller` 1 (memfn_sites.c), which K-vmspan already excludes, so no corpus site reaches the hook test and G2 is
plant (14)'s ONLY net. Its plant: the admission's hook test dropped (each case then REFUSES: loud on all four,
R4P-U3).

The existing whole-row deny `fd-d1` keeps its meaning (D1 everywhere it decides: its OFF arm D1w at FIND sites, the
walk on ADVANCE sites, since no other row decides there). WHAT EACH PER-SCOPE KEY TURNS OFF (r262 F78, F82: Q-8 is
RULED, keys on the scope rows; F47 ruled only "one key per widening"): `fd-scope-vmspan` turns off D1 on VM spans at
U3, and from U4 also PAIR-r and V1-r there (they are admitted by the same scope row); `fd-scope-stay` the same set on
forward DFA STAY sites (U5); `fd-scope-prime` D1 on reverse priming's FORWARD sync (one-byte EXIT, by shape, on the
default compile) and PAIR-r/V1-r on both syncs (U6c). MEASURED on R4P-U3 (shape (iii); spansdes5_evidence/u3/): every
compile with `--memfn=no-fd-scope-vmspan` against BASE, the whole corpus (8,091 argv rows x c-default, c-vm,
emit-ir-vm, facts, emit-ir-auto x4, stderr; 489 composition files), at the BYTE base and at the UTF8 base:
0 movers and 0 asymmetric on every artifact stream at BOTH bases (c-default, c-vm, emit-ir-vm, facts, the four emit-ir-auto arms, stderr, composition); the one dumps mover at each base is the key's own `--list-axes` row. (Rev 3's "0 movers" was a build without rev 3's own phase change; the literal rev 3 text's deny
arm moves 2,006 + 2,950 at both bases, r263 F90.)

### Slot STAY: the ADMISSION only (r259 F13)

Slot STAY's rows have NO pick: their column is the ADMISSION (`FA_SKIP` or `FA_STEP`), a new `fd_row` column beside
`pick` (FIND) and `link` (PRES). Rows, first match, APPENDED after the PRES rows (so `pres_row` indices do not move at
U1), in the table's order; U2 INSERTS `S-seed` BETWEEN `S192` and `S-step` (`S-step` is the default and stays LAST:
appended after it, `S-seed` would be unreachable and its plants vacuous; r262 F75):

| row | lands | condition (stated facts) | admission | basis | deny |
|---|---|---|---|---|---|
| `S192` | U1 | `walker == DFA_STAY` and `kit_pos_count(STAY)` >= 192 (the uniform rate's mass: presence.c, "MASS is cardinality") | SKIP | `FB_UNMEASURED_DEFAULT`: "M2.1's alphabet-size threshold, set on one case (h, `.*=.*`, 2026-08-09); D13's live-fraction variant regressed the reverse machine 27 %" | none (it is today; D195) |
| `S-seed` | U2 | `walker == DFA_SEED` and `kit_pos_count(STAY)` >= 32 | SKIP | `FB_UNMEASURED_DEFAULT`: flipcand's E population, "the primed machines with a non-`s0` seed state staying on 32-191 bytes" (flipcand C-T5), until E's verdict | `stay-seed` |
| `S-step` | U1 | (default) | STEP | `FB_DERIVED` ("not admitted: step") | n/a |

THE STAY ROWS' GATE CONTRACT (r260 F40; r263 F84, ruled: "FD_SERVES_STAY in the house FD_CT shape, serving the four
DEFINE fields every STAY admission states"). Each STAY row's contract is the HOUSE line P4 and P9 already use:
`FD_CT(ct_s192, "S192", use_none, KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` and `FD_CT(ct_sstep, "S-step", use_none, KD_ALL,
NEED_ALL, MF_ANY, LY_ALL)` (finder.c's `FD_CT`: `FD_SERVES_COMMON` plus `table_ref` and `core` MF_ANY through
`FD_SERVES_REST`, and the four constrained columns `site_kind`, `need`, `body`, `layer`). `FD_SERVES_STAY` is NOT a
separate macro: the name, where the text uses it, means that line. It uses NOTHING and serves every class of every
DEFINE-phase field a STAY site states, because an admission reads only the set, the walker and the direction, and
renders nothing. WHY THESE FIELDS AND NOT THE ADVANCE HOOKS: the admission walks at MF_PH_DEFINE (`fd_admit` ->
`fd_decide` -> `gate_check` at the define phase; gate.c skips every field whose phase bit is not the walk's, `if
(!(fields[f].phase & phase)) continue;`), so a USE-phase hook is never classified there and serving it changes
nothing; what a STAY site states at define that FD_SERVES_COMMON omits is exactly what the FD_CT columns add. Rev 3's
list (`more`, `peek`, `step`, `cursor`, `count`, `count_start`, `indent`, `member`, `walker`) named the wrong phase:
built literally it equals the plant "FD_SERVES_COMMON alone" (r263 F84, reproduced: 1,728 c-default movers). Each
field, its PHASE checked against fields.def at e541f8452:

| field | fields.def phase | stated by a STAY site | served by the STAY rows |
|---|---|---|---|
| `table_ref` | DEFINE (OBLIG) | yes | MF_ANY (`FD_SERVES_REST`) |
| `body` | DEFINE (HOOK) | yes | MF_ANY (the `body` column) |
| `layer` | DEFINE (VALUE) | yes | `LY_ALL` |
| `need` | DEFINE (VALUE) | yes | `NEED_ALL` |
| `site_kind` | DEFINE (HOOK) | no (UNSTATED; a stated kind is REFUSED on ADVANCE from U1) | `KD_ALL` |
| `core` | DEFINE (VALUE) | not needed (r263 OC-1: dropping it moves nothing) | MF_ANY (`FD_SERVES_REST`) |
| `member` | DEFINE \| USE | yes | MF_ANY (already in FD_SERVES_COMMON) |
| `more`, `peek`, `step`, `cursor`, `count`, `count_start`, `indent` | USE only | yes | not classified at the ask (the walk's phase is DEFINE); NOT listed |
| `walker` | no fields.def row (a site field the gate does not classify) | yes | not classifiable; NOT listed |

The four stated DEFINE fields are each NECESSARY (r263's U1 builder, OC-1: dropping any one alone from a widened list
moves 11 of 30 smoke compiles; R4P-U1: the same). SHAPE (iii) adds no DEFINE phase to any field (Q-9 as re-ruled), so
this contract needs no ADVANCE-hook entry at U3 either (r263 F84's cross-unit note applied only to a kept phase change,
shape (i), which is rejected). MEASURED (R4P-U1, spansdes5_evidence/u1/): the whole corpus, BASE vs R4P-U1, every
stream, at the byte and the utf8 base: 0 movers and 0 asymmetric on EVERY stream (c-default, c-vm, emit-ir-vm, facts, the four emit-ir-auto arms, stderr, composition, dumps; emit_sweep rc 0) at the byte base AND at the utf8 base; U1's own plant (below) RED.

`S-seed`'s first form is NOT "every offered seed state": at stay >= 1 the design's own N5 predicts 7 machines with 8
accepted states, which fires D211 DIS-3's trigger, R-54 Amendment 1's and the note's SP-1. At >= 32 N5 predicts none
above 4; U2's census counts it. (The phrase "conditions on none of them beyond stated" is landctx_design.md's R-55
text, not this design's.)

THE ASK BRANCH (kit, U1). ONE slot entry, `fd_admit` (r260 F58 (a): one name at the ask and in the trace; rev 1 also
wrote `fd_stay`): a `kit_walk` over `fd_table`'s slot STAY, the T-FIND one-walk shape (`fd_decide`), NOT a `fd_pres`-
style chain. ITS WALK FACTS (r264 F108: `site_kind`, `layer` and `need` are the ASKER's `fd_facts`, gate.c
`cl_site_kind`/`cl_layer`/`cl_need` read `in->fd`, not site fields; CL_OTHER is class 0, so a zeroed `fd_facts` is
U1's own plant, R2 on both rows): `fd_admit` states them exactly as `fd_find` does (finder.c `fd_find`'s non-stop
branch): kind `kind_cl(s->site_kind)` (UNSTATED on every ADVANCE site, a stated kind being refused), layer
`CL_L_OFF`, need from the site's `pred.need` (`MF_OPTIONAL` -> `CL_N_OPTIONAL`, else `CL_N_REQUIRED`; an UNSTATED
need never arrives, `site_check`'s predicate check refuses it first; pcrec states `MF_REQUIRED` on every ADVANCE
site, so the value is REQUIRED on every pcrec site), with `.fd = &q.ff` in the gate input. `ask_sel` (compose.c) gains, beside the PRESENCE ASK and before `select_arm`: a site with `FD_STAY` in
its scope set is decided by `fd_admit` (quiet). STEP: the class `{ v, exists 0, every proof all ones }`, rc 0 (the
presence ask's shape). SKIP: fall through to `select_arm`, so the class is the one the define will produce (`exists
1`). `mf_define`/`mf_emit` of a site whose admission is STEP is REFUSED ("a step verdict is answered by `mf_ask` only;
pcrec emits no site for it"), with `kit_class_same`'s self-check agreeing. In an MF_TRACE build, `mf_ask` emits a
slot-STAY ASK record (`fd_admit(..., FD_ADMIT_ASK, ...)`), so `S192` and `S-step` carry ` phase=ask` and an
`asked=N` count (rows_check.py's "THE ASK" rule).

THE DEFINE PATH OF AN ADMITTED SITE IS TODAY'S (r259 F4, F5; held by r260's U1 prototype and its sweep). At U1 no scope
row puts an ADVANCE site in slot FIND, so `fd_find` returns `FD_NO_ROW`, `rid` stays NULL, and `kit_walk` over
`arms[]` reaches `generic` exactly as today. No renderer row and no arm is added at U1, so `ren_search[]`'s order,
`wf_arm_pick`, the arm-reach counter, `mf_reach_table`, `MFROUTED`'s row field and reach_equal's arms table do not
move. What DOES move is the fd table's ASK records (two BORN rows, `S192` and `S-step`, asked on essentially every DFA
compile with an eligible state). reach_equal's `--map` is a MOVE (from/to) and cannot declare a born row (r260 F42),
so U1 adds a `--born TABLE:ROW,...` option to tests/memfn/reach_equal.py mirroring `--gone` (the derived new-row set
must equal the declaration, both ways). BORN ROWS ARE DECLARED ON reach_equal's COMMAND LINE ONLY, as `--gone` rows are
(r264 F107, correcting r263 F87 (b): tests/memfn/row_map.tsv holds MOVES only, no `--gone` lines, and its parser,
row_map.py, refuses a `-`/`-` from-row twice); row_map.tsv, row_map.py, rows_check.py section M and run_rows.sh's
`ROW_MAP_PIN` are UNCHANGED at U1. A born key is left out of the per-pattern comparison (it has no BASE records) and,
where `--map` is also given, a born key that the map names is red (a row is born or moved, never both). U1's gate runs it with `--born
fd:S192,fd:S-step` (U2 adds `fd:S-seed`; U3 `arms:adv_libc` and the fd D1 ADVANCE decisions).

### The ask, pcrec's side (main's U1 hunk)

- `pick_skip_states(const DfaForm *f, int exclude, int out[PCREC_STAY_SKIP_CAP])`: it already runs inside
  `dfa_form_derive` after `f->cx`, `f->d`, `f->dir`, `f->views` and `f->scan_more` are set, so it builds the site with
  the define's own hooks. `more`'s text moves INTO `stay_advance` (forward: `scan_position < subject_length`, or `+ 1 <`
  under a view; reverse: `f->scan_more`), so the ask and the define read ONE derivation; `dir_fwd_skip` passes nothing.
- ORDER: the eligible states (the three soundness declines unchanged: `state_acc_varies`, `scan_span != 0`, the
  prefilter-owned `s0`) with a non-empty stay set, sorted by (stay count desc, index asc), pcrec's own count. pcrec
  asks IN THAT ORDER and stops when `PCREC_STAY_SKIP_CAP` are accepted; the chosen list is the accepted states in ask
  order. BYTE IDENTITY: argued, simulated (spansdes2_evidence/u1/order_sim.py, 8,687,926 constructed machines, 0
  failures) and MEASURED (r260's U1 prototype, corpus sweep at both bases: 0 movers).
- THE BOUND (the owner's standing item): asks per machine <= E (eligible, non-empty), stopping at CAP accepted; with
  S192 on the product witness, 5 asks to accept 5 (N6). WORST CASE: a machine with E states and none admitted asks E
  (<= `PCREC_MAX_DFA_STATES_TABLE`, 32,000). MEASURED by r260 (SOUNDU1-6, Mac, compile only; artifacts byte-identical):
  LINEAR, +14.3-15.0 k instructions per ask, constant across E = 209 / 996 / 5,893 (proto/base 1.165 at E = 5,893);
  extrapolated to E = 32,000 in one machine, ~458 M extra instructions (~0.03-0.1 s) per such machine. MEMORY (F46):
  the eligible array, 8 bytes per state per machine (256 KB at 32,000), from the compile arena; per ask ~214-234 bytes
  measured (the member string, 16-byte rounding, and a per-ask `mf_rows`), not rev 1's "~30 bytes" (~7x low); U1
  REUSES ONE `mf_rows` per machine as it reuses one site, which removes most of the per-ask figure. Machines per
  compile multiply it (forward, reverse, anchored, retry, landmark, lmverify: up to 6 per pattern).
- THE TRACE BUILD (`PCREC_CAND_TRACE`) asks EVERY eligible state (no artifact byte depends on it), so its counts are
  exact: `MFSTAY` per state `machine direction state stay_count verdict|decline=<accept-varies|scan-edge|prefilter-s0|
  empty> chosen=<0|1> order=<n>`; per machine `cap=4 accepted=<n>`, where `accepted` counts EVERY state the kit
  accepted (answered SKIP) in the trace build, chosen or not, so it may exceed the cap (r264 F110: the N2 witness's
  `accepted 6` on a machine whose chosen list is 4); the chosen count is the `chosen=1` lines. NO `row=` field (r263 F87 (a)): `mf_ask` returns a
  class, not the deciding row, so pcrec has no source for it at the seam; the deciding row is the kit's MF_TRACE FD ASK
  record (`slot=STAY ... row=ID admit=SKIP|STEP phase=ask`), and `tests/memfn/mfstay_count.py` JOINS the two by
  (machine, state) where a count needs the row. Deriving it in pcrec from `exists` would restate S192's rule there.
- rc -1 FROM `mf_ask` is an INTERNAL ERROR (`pcrec_ctx_fail`), never read as step.
- `bestcnt = 191` goes; `PCREC_STAY_SKIP_CAP` replaces the three bare 4s (`out[4]`, `pass < 4`, `DfaForm.skip[4]`).
  THE CAP's HOME IS D211 DIS-3's (r262 F76, RULED: "D211 DIS-3 is main's later, specific ruling and stands. Rev 3
  restores its home"; r260 F43's premise was false, ERRATUM on r260). DIS-3, quoted in full (decisions.md D211):
  "**DIS-3 (the 4-state cap): pcrec's, as its own dispatch cost.** Each chosen state is a compare arm in pcrec's
  emitted loop (`emit_scan_loop`, `dir_fwd_skip`): the cap prices pcrec's frame, not the search method.
  `pick_skip_states` survives as eligibility + order + cap (today's greedy by stay count, lowest index on a tie, kept
  byte-identical) over the states the kit answered "skip"; its 192 threshold leaves. The 4 becomes ONE named constant,
  labelled UNMEASURED, with a cited allowlist entry (not a caller-listed `limits.def` row, whose reason [OPT-EDGE] SP-1
  may delete). TRIGGER to revisit (reading D, or a measured cost): a census showing a machine with more than 4
  kit-accepted states." SO: ONE `#define PCREC_STAY_SKIP_CAP 4` in src/gen/emit_dfa.c, immediately ahead of the
  DEFINITION `struct DfaForm {` (r264 F106, correcting r263 F87 (c), whose line order was inverted: at the tip
  `pick_skip_states` PRECEDES the struct definition, emit_dfa.c `pick_skip_states` ~:5538 vs `struct DfaForm {`
  ~:6370). `pick_skip_states` MOVES below the struct definition (beside `stay_advance`, which it calls): its new
  signature `pick_skip_states(const DfaForm *f, ...)` reads `f->cx`, `f->d`, `f->dir`, `f->views`, `f->scan_more`,
  so it needs the complete type. All three readers of the cap (`DfaForm.skip[]`, `out[]`, the stop) then follow the
  define in that one file; `DfaForm` is file-local there. The anchors of S01, S78 (in `pick_skip_states`) and S614
  (`more`'s move out of `dir_fwd_skip`) move with it and are re-anchored at U1. Its comment labels it UNMEASURED ("M2.1's
  four, kept byte-identical; the cap prices pcrec's dispatch frame, D211 DIS-3; revisit on a census showing a machine
  with more than 4 kit-accepted states"); its CITED ALLOWLIST ENTRY is a line `PCREC_STAY_SKIP_CAP` in
  tests/registry/limits_check.sh's `LIMIT_ALLOWLIST`, argued in that file's comment block (whose rule is "every name
  here is argued in the comment block above"), citing D211 DIS-3. NO `limits.def` row, NO limits.md hunk, nothing
  listed by `--list-limits` (the cap is not caller-visible), so U1 has no spec hunk for it (D80 is not engaged).

### The FORM question: ONE row set in slot FIND (r259 F12, F13; r260 F29, F30, F32-F34, F38)

"Which text finds the first byte of X, direction stated", X = the stated set S on a FIND site, X = EXIT on an ADVANCE
site. It is slot FIND's existing first-match walk (`fd_find`, T-FIND), with:
- KS2's scope rows above admitting ADVANCE sites into slot FIND PER WALKER, each at its builder's event.
- `find_facts` reading X: for an ADVANCE site, `set_facts` over `kit_pos_exit(term[0].set)` at offset 0; a site fact
  `SF_REVERSE` (`s->reverse`), set for both askers.
- D1 WIDENED (F32, choice (b) of r260 FIXIND-1, not a new consumer kind): D1's `uses` become `use_kind_form`:
  `{ MF_ANY, MF_ANY & ~CM(ADVANCE), MF_PH_DEFINE, FM(site_kind) }` (the consumer kind on FIND sites, as today) and
  `{ CM(STMT), CM(ADVANCE), MF_PH_DEFINE, FM(s) | FM(n) }` (the forward bound on ADVANCE, F28). `site_kind` is never
  stated on an ADVANCE site (U1's refusal), so D1's `site_kind` serves (KD_STOP) and nofact `SF_SEEK_ROLE` cannot
  bite there. Why not a new kind per walker: the walker field already IS the ADVANCE consumer kind (DIS-5); a second
  spelling of it in `mf_site_kind` would be a second home and an `MF_SITE_ABI` value step plus `kind_cl`, `kind_name`,
  `KD_*` masks and pcrec's `routed_kind_name`/`kn[]` tables, for no reader. D1 gains the nofact `SF_REVERSE` (no ISO
  libc reverse search). PROTOTYPE: the VMSPAN witness renders memchr (f32_witness.out).
- THE ROWS THAT MUST NOT DECIDE AN ADVANCE SITE (F38). D1c, D1w, PAIR and R7w keep `use_kind`: on an ADVANCE site
  (kind refused stated) they DECLINE by R1 on `site_kind`, today's mechanism (R7w also by R2 on `table_ref`: ADVANCE
  terms state none). No `op == FIND` key and no new fact is added for them: a key that duplicates an R1 already in
  force can be planted out with no effect (r260 F38: "R7w's `op == FIND` dropped" moved nothing), so it certifies
  nothing. The binding mechanism is D1's `use_kind_form` against the others' `use_kind`, and U1's refusal of a stated
  kind on ADVANCE; both have plants (U1, U3). (The prototype also carried an `SF_ADVANCE` nofact on D1w/PAIR/R7w;
  this text drops it as redundant.)
- PAIR's NARROWING, BY THE RENDERABLE SET (F29; r262 F64, RULED: "Rev 3 does NOT re-instate it. It narrows PAIR by
  the RENDERABLE SET ITSELF, giving PAIR-r its own renderer key: plan_frame's general form, so no asker fact comes
  back"). The existing PAIR row is E-find-only today SOLELY because no E-stmt search renderer row names `FF_PAIR`
  (`wf_renders`, T-FIND's gate in `fd_holds`, slot FIND only; plan_frame.md §2.4). Rev 2 keyed U4's E-stmt pair
  renderers by `FF_PAIR`, which would make PAIR renderable on E-stmt and let it hold BY SHAPE on every two-member
  composer FIND site (F12's ruled-out shape-only form); it then narrowed PAIR by a stop fact `SF_WINDOW_STOP`, which
  r262 F64 showed IS the retired asker fact (bit 15's first name, its setter `st != NULL`, its row: finder_history.md
  2026-10-23, 2026-11-05, 2026-11-07, "never reused"). REV 3 WITHDRAWS `SF_WINDOW_STOP` entirely. THE MECHANISM: PAIR-r
  picks a NEW `fd_form` value, `FF_PAIR_SHOT` ("the two-byte stop, one shot": PAIR's leapfrog over [c, N) with fresh
  frontiers, no state kept between calls), and EVERY renderer row U4 adds for the pair forms is keyed by
  `REN_PICK(FF_PAIR_SHOT)`: `RB_ADV_PAIR` (E-stmt, handoff ADVANCE) and `RB_ST_PAIR` (E-stmt FIND, `find_pair_arm`). No
  row is keyed by `FF_PAIR` on E-stmt and no row by `FF_PAIR_SHOT` on E-find. So the renderable set itself separates
  them: on E-find, PAIR holds as today and PAIR-r is not renderable; on E-stmt, PAIR is not renderable (as today) and
  only PAIR-r, gated by its regime fact, can decide. THE PAIR ROW IS UNCHANGED AT U4: no fact, no nofact, no deny is
  added to it (it stays deny-less by design, finder.c's PAIR comment: E-find's `window-search` governs it; F83). What
  the new value costs, by grep of `FF__COUNT` (r263 F101: three readers hold a table to it): `ff_name[]` (finder.c,
  "PAIR_SHOT", `_Static_assert` == FF__COUNT), `wf_wsearch[]` (window_ask.c: `[FF_PAIR_SHOT] = MF_WSEARCH_PAIR`,
  `_Static_assert` == FF__COUNT; the window reply's public vocabulary gains no word and names the method PAIR either
  way) and the renderer key space's assert (`FF__COUNT <= 31`, window_ren.c; 12 <= 31). `wf_support[]` is NOT one of
  them (no assert holds it to FF__COUNT: a pick with no support row is unrenderable, which is the renderable set's own
  rule); its PAIR_SHOT row is U4's (below). window_ren.c's key comment "REN_PICK, bits 1..FF_MFIND" goes stale with
  the new value and is re-worded at U4 to "bits 1..FF__COUNT - 1". `fd_form` is kit-internal (kit.h): no
  `MF_SITE_ABI` or `MF_CLASS_V` event. G3's "no value added" is withdrawn for this one value (G3). finder_history.md
  logs, at U4, "PAIR-r ADDED (pick FF_PAIR_SHOT, a new fd_form value: PAIR-r's own renderer key, so the renderable set
  narrows PAIR; no asker fact returns)" (the table's own rule, "An edit to a row is logged"). WHY A
  SECOND PICK FOR ONE TWO-MEMBER FIND IS NOT A SECOND HOME (r263 F104). r259 F12 ruled "each form is mapped onto the
  existing member it extends (FF_PAIR ...)"; r262 F64's ruling ("giving PAIR-r its own renderer key") is LATER and
  SPECIFIC and AMENDS F12 for PAIR-r alone: PAIR-r's TEXT is PAIR's (ofsskip.c's `ofs_pair_text`, the one writer),
  and only its PICK is new. The rule this introduces, its GENERAL FORM: A PICK IS WHAT T-FIND's RENDERABLE-SET GATE
  READS (plan_frame.md 3.0a: "a frame renders a pick iff a renderer row exists"), so two rows of ONE method that must
  hold on DIFFERENT FRAMES need two picks; a pick is a renderer KEY, not a method. F19's prevented "second home for a
  two-member one-position find beside PAIR" is a second TEXT or a second deciding row on the SAME frame; PAIR-r renders
  PAIR's text and decides only where PAIR is not renderable (E-stmt), so it is neither. Its SIBLING is V1's planned
  "second renderer row of the same pick on another frame" (U-e): that is the OTHER way to put one method on two frames
  (one pick, two rows), safe only while every `FF_V1` row is regime-gated (otherwise a V1 row keyed on a second frame
  would make V1 renderable by shape there, F12's ruled-out form); U-e's trigger carries that check.
  PROTOTYPE (R4P-U4, spansdes5_evidence/u4/: R4P-U3 plus U4's pieces under `PROTO_U4`; r263's U4 build otherwise,
  its `find_pair_arm` a stand-in that declines every site, so any decision reaching it is LOUD or a frame change): the
  NARROWING SWEEP (R4P-U3 vs R4P-U4, the whole byte corpus, every stream): 0 movers and 0 asymmetric on every artifact stream (c-default, c-vm, emit-ir-vm, facts, the four emit-ir-auto arms, stderr, composition); the one dumps mover is the new `fd-pair-r` row of `--list-axes` (PAIR keeps every decision it makes today and gains none on E-stmt). Its CONTROLS, each
  count compared with its LAST KNOWN value BEFORE the narrowing's 0 is read (r263 lesson 2): the REACH control (PAIR
  never holds; R4P-U4 vs the same with `PROTO_PLANT_PAIR_NEVER`) moves 143 c-default + 143 facts rows (last known: 143,
  r262 and r263's `u4oc_pairnever`): EQUAL, so the 0 is not blind; the HAZARD control (the pair rows keyed `FF_PAIR`,
  rev 2's un-narrowed shape) moves 325 c-default (+44 asymmetric), 971 c-vm (+0), 249 facts (+44) (last known: r263's `u4oc_hazard` on its
  repaired build, 299 (+70) / 594 (+377) / 222 (+71)): the ROWS TOUCHED (movers + asymmetric) are EQUAL, 369 / 971 /
  293; only the split moved, because U3's one include writer (F94) turns the hazard's include-assertion REFUSALS ("the
  prologue did not include", r263's asymmetric class) into compiles, so they count as movers. The control is live and
  reaches the same rows. Rev 3's hazard figures (241 / 594 / 174) were the lane's build without rev 3's phase change, and
  r263's literal-text controls were BLIND (reach 0, hazard c-vm 0: F98); on shape (iii) both are live. The sweep
  proves the NARROWING only; PAIR-r's own reach is U4's gate (F63).
- `SF_REVERSE` ON FORWARD-ONLY ROWS (r262 F65). D1 and PAIR-r carry nofact `SF_REVERSE` (no ISO libc reverse search;
  PAIR-r's leapfrog is forward only). PAIR does NOT: `fd_find`'s only `st`-non-NULL caller (window_ren.c) is reached
  only after `wf_check(s, 1)`, which refuses `s->reverse` (window_check.c), so on every site PAIR can decide
  `SF_REVERSE` is 0 and the nofact would certify nothing (rev 2's own F38 rule). Rev 2's F29 prototype line ("a
  reverse ADVANCE site with a two-byte stop and a STATED kind, asked under E-find's frame ... BASE decides PAIR") used
  a call no caller makes (a stated kind is refused on ADVANCE from U1, and `st` non-NULL is E-find's): WITHDRAWN. The
  real reverse hazard is a reverse PRIME composer site (U6c), carried by D1's and PAIR-r's nofact `SF_REVERSE`; its net
  is U6c's plant ("`SF_REVERSE` dropped from D1 and PAIR-r").
- ARM IDENTITY at `find_pair_arm` (F29; r262 F66, SUSPECTED, noted with its check). `find_pair_arm` is a FIND arm in
  the ROUTED-ONLY slot (next bullet), so a window site's legacy composer walk (`kit_legacy_arm`, window_ask.c) reaches
  it only through a FIND row's decision, which on a window site's translated FIND can be PAIR-r's only (PAIR is not
  renderable on E-stmt). Rev 2's "the reply names PAIR either way" was WRONG as worded: the reply's `method`/`search`
  map `FF_PAIR_SHOT` to `MF_WSEARCH_PAIR`, but the reply names the DECIDING row (PAIR-r, window_ask.c), and without
  `--analysis` the same site's reply is R7w/WALK: under `--analysis` the reply MOVES (an intended choice move, not an
  identity). A SECOND HAZARD (r263 F99: REACHABLE): `kit_legacy_serves` (compose.c; Table E's legacy row) is `select_arm(...) !=
  NULL`; a PAIR-r decision whose `find_pair_arm` declines the translated site's hooks makes it 0 (a routed decline is a
  refusal) and Table E answers ANOTHER FRAME (E-find's B-pair leapfrog). r263 showed it with a stand-in arm that
  declines every site: `.*[xy]` (default engine) and `[ab]` (`--engine=vm`) under `--analysis=onehot-e` move from the
  start walk to the window family's B-pair leapfrog (R4P-U4 the same: `[ab]` vm renders the `rx_mf1_*` B-pair text).
  `find_pair_arm`'s CONTRACT, STATED (rev 3 never stated it; r263's builder had to stand it in): it SERVES every field
  E-stmt's legacy translation (window_legacy.c `translate`) states on a span-0, one-SET-term, two-member site, at
  least every class the E-stmt LIBC arm `pf_memchr_arm` serves on the one-member translated site (the same frame:
  `form`, `op`, `handoff`, `empty`, `end_back` 0|1, `use`, `on_miss_leaves`, `span_lo`/`span_hi`, `policy`, `denies`,
  `opts`, `decl_point`, `body`, `site_kind`, the term's `table_ref` offer, `plan_hint`, and the composer hooks `s`,
  `n`, `lo`, `floor`, `miss`, `result`, `result_decl`, `on_miss`), and USES no field `pf_memchr_arm` does not use; its
  only difference from `pf_memchr_arm`'s contract is the term's cardinality (two members, not one). So wherever
  PAIR-r decides a translated site LIBC would have served, the arm serves it, `kit_legacy_serves` stays 1 and Table E's
  row does not move. Its NET: a G2/unit case PER HOOK (each translated field above stated, a two-member span-0 FIND
  site under a named regime: expected `find_pair` rendered, never a refusal), and F66's check below. The F99
  INTERNAL-ERROR WITNESS, `[ab]` at `--engine=vm` under `--analysis=onehot-e` (rev 3's U4 build: rc 1, "the memfn kit's
  text calls <string.h> functions the prologue did not include"), is ADDRESSED by U3's one include writer (the mark
  sees an art fact set after the prologue): R4P-U4 compiles it rc 0 and the artifact compiles standalone; the FRAME
  half (the stand-in's decline) is the contract's, checked by (a) below with the real arm. The framed/held reply
  EQUALITY (r259 F5's hazard) holds by code. Its CHECK, in U4's gate: (a) Table E's row UNCHANGED with and without
  `--analysis` over the corpus's two-member legacy span-0 window sites (window_ask.c's held reply, reach_equal's
  window table), PLUS rc 0 and a standalone compile (`-Werror=implicit-function-declaration`) of every such artifact
  at BOTH engines under `--analysis`, `[ab]` at `--engine=vm` and `.*[xy]` at the default engine its named witnesses;
  (b) the reply comparison under `--analysis` lists each moved reply as PAIR-r's decision, never a frame change.
  SUSPECTED for the real arm until U4 builds it; CONFIRMED reachable with the stand-in (r263 `u4oc_named`: 135
  asymmetric rows of these two classes at corpus scale).
- RENDERER ROWS (KS4) for each pick on ADVANCE, keyed `(E_STMT, pick)` with predicate `handoff == MF_H_ADVANCE`,
  placed FIRST in `ren_search[]`; the existing `RB_ST_*` rows' predicates conjoin `handoff != MF_H_ADVANCE` (the
  `RB_ST_BACK` row gains that predicate; it had none). Each names a NEW arm object (`adv_libc_arm` U3; `adv_pair_arm`,
  `adv_v1_arm`, `find_pair_arm` U4; the two pair rows keyed by `FF_PAIR_SHOT`, F64). EVERY arm whose text calls a
  libc function records the ART facts as every libc renderer does today (pffind.c, precheck.c, window_find.c:
  `art->includes |= MF_INC_STRING_H` and `mf_art_note_libc(art, "memchr")`), beside its row-level `includes`/`libc`
  bound (kit.h: "the art's mf_includes stays the exact end-of-art record"); a row bound alone writes no include and
  stamps `RX_MEMFN_LIBC "none"` over a memchr call (r262 F61: rev 2's lane prototype did exactly that).
- THE NEW ARMS ARE ROUTED-ONLY, IN THEIR OWN SLOT OF THE ARM TABLE (F30). `arm_table` gains a `slot` column
  (`arm_slot(i)`: 0 for today's twelve arms, 1 for the routed-only arms). `select_arm`'s walk asks slot 0 (`kit_walk`
  skips a row of another slot), so a site `generic` DECLINES (its contract USES `step`/`more`/`peek` on ADVANCE, and
  `count`/`s`+`cursor` conditionally) is REFUSED as today and never walks into a form no finder row decided;
  `select_arm`'s ROUTED ask (`kit_ask` by index) reaches slot 1 exactly where a finder row decided and its renderer
  row names the arm. Rejected alternatives: an `applies` that re-asks the finder (a second decision path beside
  `fd_find`, and `applies` cannot see the art); arms that USE every hook generic uses (fragile: generic's uses move
  with generic). PROTOTYPE (f30_f29/unit.out): an out-of-scope ADVANCE site without `peek` is REFUSED naming `peek`,
  as at BASE; with rev 1's layout (arms walked after generic, no uses) it renders memchr with no D1 decision.
- ROUTED ADVANCE sites MOVE the reach instruments: the arm-reach harness counter at the use, `MFROUTED`'s row,
  reach_equal's fd and arms tables (`--born`), rows.tsv witnesses. Each unit that routes names them in its gate (U3,
  U4, U5, U6c).
- SLOT FIND ON SKIP HAS NO TOTAL LAST ROW BY DESIGN (F39): an ADVANCE site no form row admits gets `FD_NO_ROW` and
  walks to `generic`, today's text and route. finder_check.py's totality rule ("the last row of a slot reads no key")
  stays per SLOT (the listing has no op column; adding one is a listing layout move, `MF_SITE_ABI` 19's precedent, NOT
  taken): slot FIND's last row R7w stays key-free and total over FIND sites, and the SKIP side's totality is the arm
  walk's `generic`, stated in finder_check.py's header beside the rule.

THE ROWS (slot FIND, first match; existing rows keep their order; new rows sit before `R7w`):

| row | lands | facts / uses | pick | X's form | basis | deny |
|---|---|---|---|---|---|---|
| `D1` (EXISTS) | its scope widens at U3 (`K-vmspan`), U5 (`K-stayfwd`) and U6c (`K-prime`: BY SHAPE on reverse priming's FORWARD sync where its EXIT is one byte, on the DEFAULT compile, no regime; r262 F78, reach SUSPECTED until U6a's census counts it) | one member, span 0, nofacts `SF_SEEK_ROLE`, `SF_REVERSE`; uses `use_kind_form` | `FF_LIBC` | libc `memchr`, forward | finder row D1 (D169: "one-byte sites keep LIBC (D1)"), `FB_UNMEASURED_DEFAULT` | `fd-d1` (EXISTS, unchanged meaning) + the per-scope keys |
| `PAIR` (EXISTS) | UNCHANGED (narrowed by the renderable set: no E-stmt row names `FF_PAIR`, F64) | as today: `SF_SPAN0`, `SF_TWO_MEMBER` | `FF_PAIR` | E-find's B-pair (unchanged) | window_site.md §2.2 | none, deliberately (E-find's `window-search`; r262 F83) |
| `PAIR-r` | U4 (a caller-named regime only, D186 add. 3) | two members, span 0, `SF_STOP_SPARSE`; nofact `SF_REVERSE`; uses `use_kind_form` | `FF_PAIR_SHOT` (NEW, F64) | PAIR's leapfrog, one shot (E-stmt rows only) | [MEMFN-REGIME]; `FB_UNMEASURED_DEFAULT` until U4's verdict | `fd-pair-r` |
| `V1-r` | U4 (a caller-named regime only, D186 add. 3); scope gains PRIME at U6c | X a one-bit cube (`kit_pos_cube`: the sign ranges) or the complement of one byte, `SF_STOP_SPARSE`; uses `use_kind_form` forward, `use_floor_form` reverse | `FF_V1` | V1's slot, a NEW one-shot word test (below), both directions | [MEMFN-REGIME]; `FB_UNMEASURED_DEFAULT` | `fd-v1-r` |

THE DENY NAMES (r262 F83). The finder-deny family names a row by its id (`fd-d1` -> D1). The new rows' denies are
`fd-pair-r` and `fd-v1-r`; `fd-pair` would name the EXISTING row PAIR, which stays deny-less by design (a
`--memfn=no-fd-pair` would not deny window PAIR), and `fd-v1` would name no row.

THE REGIME FACT (F34, F58 (c); r262 F63). `SF_STOP_SPARSE`: the set X's byte-rate mass under the HANDED rates is at
or below the regime threshold, `kit_mass(rate, X, 1, KIT_MASS_CAP) <= KIT_COST_SPARSE_MAX`, AND the rates are NAMED
(below). THE THRESHOLD (r263 F100): a `plan_cost.def` row `MF_COST(SPARSE_MAX, 20000, "ppm of X's mass
(MF_PPM_FULL)", ...)`, basis `FB_UNMEASURED_DEFAULT`: "below the floor of the spike's Mac crossover band (mass by
median run, 21,700-43,300 ppm; by mean run, 31,250-41,700 ppm: Q-1's record, r260 F59), so a named regime fires PAIR-r
only where its rates say the stops are sparser than every measured Mac crossover; re-pinned by U4's Linux verdict,
whose box puts the crossover at 1-2 bytes on non-periodic runs". It is PROVISIONAL (D149 labelled data; a re-pin moves
PROGRAM bytes only, (B) re-pin). ONE function, `mass_facts(q, rate, X)` (`hors_facts` renamed and widened), the one
reader of the handed rates in the finder (register row 31's WHERE), computes it in BOTH branches of `fd_find`:
- the window branch (`st` non-NULL): `rate` = the stop's `st->rate`, X = the stop set; `SF_HORS_DENSE` is computed
  there as today (its own window facts), and only there;
- the composer branch (`st` NULL: every ADVANCE site and every composer FIND site, the only branch PAIR-r and V1-r can
  decide in): `rate` = `kit_byte_rate(art)` (presence.c; the window's own source of the handed rates, window_decide.c),
  X = EXIT (`kit_pos_exit(term[0].set)`) on an ADVANCE site, the term's set on a FIND site.
Rev 2 computed it beside `SF_HORS_DENSE` only, i.e. only where `st` is non-NULL (finder.c's `if (st)` branch), which
is exactly where PAIR-r cannot decide and V1-r's scopes never reach: both rows were DEAD under either rate source and a
dead row passes an identity gate as "0 movers" (r262 F63). U4's gate therefore adds a PAIR-r REACH WITNESS
(`"[^"\n]*"` at `--engine=vm` under `-I tests/findings/adversarial --analysis=onehot-e`, a caller-named bundle serving
byte-rate for bytes whose X mass is far below the threshold: PAIR-r decides, R4P-U4 renders PAIR's leapfrog in the
span; MF_TRACE's row count > 0) and a reach control shaped like r262's `PAIR_NEVER` (a plant "PAIR-r never holds"
whose sweep under `--analysis` must MOVE), so U4's identity numbers cannot be a dead row's. Its rate is what D186 add.
3 rules (Q-1 CLOSED, (B)): only a caller-named `--analysis` bundle counts; a blind compile (the shipped default prior)
and a NONE compile (no rate) set no `SF_STOP_SPARSE`.
THE NAMED-REGIME FACT (Q-13, the bit's home; its DEFINITION as RULED by r263 F96: "`--analysis=default` is NOT
caller-named. `named` is set only when a bundle the CALLER named, other than the default prior, ANSWERS the byte-rate
question for the compile's encoding. A chain that merely holds such a bundle does not set it, nor does a bundle
answering for another encoding. Every other case keeps the walk. This is the kit's reading of D186 add. 3; it keeps
today's behaviour where unsure, and main is told and can object."). Main AGREED (2026-12-20): "`--analysis=default` is not caller-named". The kit cannot tell a named bundle from the prior
today (`kit_byte_rate` returns the default prior's table on a blind compile; mf_akind states no source by design, D186
add. 2 / span_pick unit 1g), so U4 adds ONE seam fact, pcrec-stated: the byte-rate kind's `named` bit, set in
src/core/findings.c's byte-rate derivation (`find_derive_byte_rate_status`) AFTER the selection rule answers: `named`
= 1 iff the ANSWERING BLOCK (`fb`, `pcrec_find_chain_answer`'s result for the compile's encoding) is NOT one of the
shipped `default` bundle's blocks, compared BY IDENTITY (the store's slice for `default`, `pcrec_find_store_link`);
copied onto the analysis object's byte-rate kind by `pcrec_memfn_analysis_build` (memfn_sites.c) and read by
`mass_facts` ONLY (no other row reads it, so D186 add. 2 keeps governing every other choice row). Consequences, each
MEASURED on qs at `--engine=vm` (R4P-U4, spansdes5_evidence/u4/f96_probe.out): a blind compile, `--analysis=default`
(the default prior BY NAME: the chain's first link is the store's `default`, whose block answers), and `-I DIR
--analysis=utf8only` (a caller bundle serving byte-rate only `when utf8`, so on a byte compile the default prior
answers) all leave `named` 0 and are BYTE-IDENTICAL to the blind compile, their findings stamp reading the default's
digest; `--analysis=onehot-e` (a caller bundle that answers) sets it and PAIR-r decides. Rev 3's definition ("the
chain HOLDS a caller-named bundle", and an unreachable empty-chain clause: rxt_find.c always appends the terminal)
decided PAIR-r on the default prior's rates in the last two cases, under a findings stamp naming the default prior's
digest (two programs, one stamp; r263 F96). A `-I` file that happens to be named `default.rxt`, named by
`--analysis=default`, is the caller's data, not the shipped prior, and its answering block sets `named` (the identity
is the store's slice, not the name; Q-17 asks main whether that reading stands). It is a layout step of the analysis
object (`MF_ANALYSIS_LIST_V` or the kind's `version`, the build names which by grep) and a pcrec hunk inside D212
add. 4 (main, r263 mid-round: Q-13's bit as a U4 layout step falls under add. 4). ITS PLANT: "`named` from the chain,
not the answering link" (rev 3's definition); ITS NET: qs at `--engine=vm` under `--analysis=default` AND under `-I
<dir> --analysis=utf8only` (a committed utf8-only bundle, U4's fixture beside tests/findings/adversarial) must each
equal the blind compile, byte for byte: R4P-U4 equal on both; the plant MOVES both (PAIR-r decides). A KIT UNIT CASE
independent of the threshold's value: an analysis object whose byte-rate kind has `named` 0 and X mass 0 (below any
positive threshold) must walk; the plant "`named` ignored" (`rate_named` returning 1) makes it decide PAIR-r. The
corpus net of "`named` ignored" (blind compiles under the narrowing sweep moving) EXISTS only while the threshold
exceeds a blind default-prior X mass of the corpus (qs's 13,292 ppm < 20,000: r263 `u4oc_named`, 42 + 91 movers): it
is named as threshold-dependent, and the unit case is the net that survives a re-pin (r263 F100).
DROPPED (r263 F97): rev 3's plant "a threshold read from the uniform mass (a NONE compile fires)" is an EQUIVALENT
MUTANT under the named gate: `mass_facts` reads `named` before the mass, and `named` is 0 whenever no caller bundle
answers (a NONE compile, or a blind compile, which since D186 add. 3 hands the default prior), so no mutant of the
mass's source can set `SF_STOP_SPARSE` on a compile that names nothing. No row reads `cand_ppm_*`, so register rows
31/32's "corrected first if a k = 1 form comes to read `cand_ppm_*`" is NOT met.

THE SUPPORT ROWS (F33; r262 F68). `wf_renders` needs a search row AND Table S's ST-one (window_ren.c `table_s`), and
the support table has no V1 row ("the unbuilt picks (V1, W64, A3, NONE) have no row"). `wf_support[]` is FRAME-FREE
(pick -> stream bits; Table S intersects them with the frame's streams), so U4 adds two rows in its shape:
`{ "V1", FF_V1, WF_ST_RESTART, basis }` and `{ "PAIR_SHOT", FF_PAIR_SHOT, WF_ST_RESTART, basis }` ("S-caller on
E-stmt, ST-one" is their CONSEQUENCE, not a column), each pinned in tests/memfn/stream_support.tsv (rows_check.py §S).
THE ADVANCE READING IS STATED ONCE, not per row: "on an ADVANCE site the caller's loop continues from the returned
cursor (the site's `use` POSITION); S-caller's 'restarts at c + 1' is the FIND reading". It is true of EVERY pick
rendered on an ADVANCE site through S-caller (LIBC at U3, PAIR_SHOT and V1 at U4), so it goes in ONE place: the
S-caller stream row's basis (Table S's E-stmt stream), written at U3 with the first ADVANCE pick; the V1 and PAIR_SHOT
rows' bases are DERIVED ("one shot: the S-caller reading above"). window_ren.c's comment "the unbuilt picks (V1, W64,
A3, NONE) have no row" moves with it (V1 is built at U4).

### The forms: exact text and exact per-byte tests (r259 F1-F3; r260 F34, F59)

`c` the cursor hook's value (an lvalue), forward bound `(n, end_back)`, reverse `floor`, `N` = `n - end_back` formed
INSIDE the guard. The word load is vrun.c's idiom: `memcpy` then `if (__BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__) w =
__builtin_bswap64(w);`, a folded constant (D155), so the lowest address is the lowest byte on every target and no
target fact or table refusal exists.

| form (pick) | X | direction | text | the exact per-byte test |
|---|---|---|---|---|
| LIBC (`FF_LIBC`) | one byte e | forward | `if (c + end_back < n) { const void *q_ = memchr(s + c, e, n - end_back - c); c = q_ ? (size_t)((const unsigned char *)q_ - s) : n - end_back; }` | libc's own (the first byte equal to e) |
| PAIR_SHOT (`FF_PAIR_SHOT`, PAIR-r's pick, F64) | two bytes a, b | forward | `if (c + end_back < n)`: ofsskip.c's `ofs_pair_text` with `at` = c, `n` = N, fresh frontiers `ha = hb = c`, widths PAIR_LOOKAHEAD, the miss = N; `c` = the nearer hit | libc's own per stream; "a hit that is still the lower frontier is the answer" |
| V1 sign (`FF_V1`) | [0x80, 0xff] (mask 0x80, value 0x80) or [0x00, 0x7f] (mask 0x80, value 0) | forward | `if (c + end_back < n) { N = n - end_back; while (N - c >= 8) { w = load(s + c); m = w & 0x8080..` (value 0x80) or `~w & 0x8080..` (value 0); `if (m) { c += __builtin_ctzll(m) >> 3; goto done; } c += 8; } while (c < N && !inX(s[c])) c++; done: ; }` | bit 7 of each byte: no carry or borrow crosses a byte, exact at EVERY byte |
| V1 sign | as above | reverse | `if (c > floor) { while (c - floor >= 8) { w = load(s + c - 8); m = ...; if (m) { c = c - 8 + ((63 - __builtin_clzll(m)) >> 3) + 1; goto done; } c -= 8; } while (c > floor && !inX(s[c - 1])) c--; done: ; }` | as above; the `+ 1`: the reverse loop leaves `c` ONE ABOVE the exit byte |
| V1 not-in-one (`FF_V1`) | the complement of one byte x (STAY = {x}) | both | as V1 sign with `m = w ^ (x * 0x0101010101010101)` (a byte of m is non-zero iff it is not x); forward `ctzll`, reverse `(63 - clzll(m)) >> 3` and `+ 1` | pure XOR, exact at every byte |

The builtins are the 64-bit `ll` forms (`__builtin_clz` on a 64-bit word truncates); whole words run only while `N - c
>= 8` (forward) / `c - floor >= 8` (reverse, the word at `[c - 8, c)`), the tail by the byte loop; `m` is never 0 when
`ctzll`/`clzll` reads it. Every form OPENS with the bound's exit, reads only [c, N) forward or [floor, c) reverse, and
leaves `c` where the plain loop `while (more && member) step;` leaves it, including the past-bound entry (c unchanged).

V1 IS A NEW ONE-SHOT TEXT IN V1's SLOT (F34). V1's record (walk_vs_v1_record.md) is "8 bytes at a time with a SWAR
test of the set's 1-2 cover terms, the mask kept between calls, `ctz` per stop, called through
`<stem>__next_candidate`", and it is UNBUILT (finder.c: "`pf_terms_mask`) is NOT built"). The forms above share its
question ("which 8-byte word test finds X's first byte") and its word test, but not its call shape: they are ONE SHOT
(no mask kept between calls) and the not-in-one X is 255 members (8 exact cubes), outside V1's 1-2 cover terms. So
this design REUSES the `FF_V1` value for a new one-shot text and says so: the pick names the question (an 8-byte word
test of a cube- or complement-shaped X), and the renderer row (`RB_ADV_V1`, U4) names which text; a future resumable
V1 (the mask kept between calls) is a SECOND renderer row of the same pick on another frame, D190's resumable piece,
where `mfind_text`'s mask stream already lives (D197). G3's "no `fd_form` value is added" holds as a VALUE count and is
not claimed as reuse of V1's text. THE WRITER (r262 F67 corrects rev 2's and r260 F34's description). vrun.c's
`mfind_mask` writes the per-word MASK only: the exact ZERO test after an XOR for the SWAR word, and a SIMD branch for
the `mfind-w16`/`mfind-w32` levels; it has NO ctz and NO direction part (the `ctz` and the multi-hit `while (m)` loop
are `mfind_text`'s, the CONSUMER). U4 GENERALISES the SWAR word mask into ONE writer `word_mask_text(kind, s_text,
base_text, ...)`, mask kind in {zero-after-xor (today's), nonzero-after-xor (not-in-one), and-mask with value (the
cube: sign today)}, the subject's spelling a parameter (the `s` hook's text; `subject` at today's call), and
`mfind_mask`'s SWAR branch calls it with today's arguments; its SIMD branch is untouched. Each FORM keeps its own
consumer: `mfind_text` its `ctz` and `while (m)` loop; the one-shot forms their `ctzll` (forward) / `(63 - clzll(m))
>> 3` with the `+ 1` (reverse) pick. "No second spelling" is SCOPED to the SWAR word mask: after U4 exactly one writer
spells the 8-byte mask; the consumers are per form by design (a multi-hit stream vs a one-shot first hit). THE GATE:
byte identity of the instrument's text under the harness lever that renders FF_MFIND, spelled `pcrec-harness
--harness=mfind` (src/core/harness_levers.def's `mfind` row; there is NO `--memfn-lever=mfind`, an unknown option:
r262 F67), by emit_sweep with that binary and lever at both bases, and ALL THREE kit-grid form hashes unchanged
(formhash.c's `mfind-swar`, `mfind-w16`, `mfind-w32`).

THE VERIFY-SIDE SIBLING (F34, one line). window_span.c's `wf_spanrows[]` and window_vform.c's block writers answer
"does EVERY byte of [a, b) lie in S" (an all-reduction); a skip over a one-class run answers "where is the FIRST byte
not in STAY" (a first-reduction): the same per-byte test with a different reduction, so the shared piece is the WORD
TEST writer above, not the form; window_vform.c's writer is unchanged at U4 and is the writer's second caller only if
its kit owner chooses (register: a sibling, not carried).

THE PROTOTYPES. (1) Rev 1's forms prototype (spansdes2_evidence/forms/forms.c, 3,199,251,564 calls, 0 failures; r260
FORMS re-prototyped every form from the text, ~1.5 G calls, 0 failures). Its coverage claim is corrected (r260 F59,
FORMS-3): forms.c runs not-in-{ff} FORWARD only and not-in-{80} REVERSE only, PAIR in one member order, the sign
alphabet {80, 81, 00, ff}; FORMS's own pool covered not-in-{x,00,ff,80,01,7f} both directions, PAIR both orders, the
sign alphabet with 0x7f/0x01: 0 failures. (2) THIS revision's text against the D27 oracle (spansdes3_evidence/forms/
forms_vs_oracle.out): `run_selftest.sh` SELFTEST OK (2,571,673 stream cases, 0 bad); formsdrv.c implements LIBC
forward and V1 sign / not-in-one both directions FROM THE TABLE ABOVE and runs every default-tier record whose X they
admit (3,748,687 cases; 907,394 LIBC, 209,716 sign, 451,531 not-in-one), every read through the record's exact window:
0 failures, 0 out-of-window reads; the four negative controls FAIL (reverse store without `+ 1`: 35,850; 32-bit clz:
19,410; LIBC without the entry guard: 142,038; `end_back` ignored: 194,392). (3) The splices (rev 1, spansdes2_
evidence/splice/): PAIR at the forward VIEW sites of `a.*b\b`, V1 not-in-{x} reverse at the forward priming walk's
sync scan of `(?<!x{300})c+`: identical answers, no probe abort; r260 FORMS spliced every builder class.

RECORDED, NOT ADMITTED: reverse X of 1-3 bytes by the exact ZERO test `~(((v & 0x7f..) + 0x7f..) | v) & 0x80..` per
member OR'd, highest by clzll (a reverse inline few-member finder: D197's domain); not-in-STAY for |STAY| 2-3 by the
exact NON-ZERO test per member AND'ed (no witness: D77). The classic `(v - 0x01..) & ~v & 0x80..` ("haszero") is exact
at the LOWEST flagged byte only, and its complement is inexact at both: no form uses it.

### The decision for the forms, against the closed record

- ONE MEMBER, FORWARD: D1's libc form by shape (finder row D1, D169's base text, r259's ruling). D1w ("the VM hat's
  seek ... the table walk") does not govern a VM SPAN: its fact is the SEEK ROLE (`SF_SEEK_ROLE`, a VM_ATTEMPT site's
  span 0), and an ADVANCE site states no consumer kind (its walker is its kind); a span's distances are the subject's
  runs, and the short-run regime (a 20-byte-line synthetic, 512-byte chunks) is in U3's verdict regimes, where a loss
  goes to the owner (V2) with `fd-scope-vmspan` restoring today.
- ONE MEMBER, REVERSE: the walk (no ISO libc reverse search; an inline finder is D197's).
- TWO MEMBERS, A CUBE, THE COMPLEMENT OF ONE: a regime-gated row only (D169 addendum, [MEMFN-REGIME]). Shape does not
  separate the outcome: qd ({",'}) and qs ({",\n}) have one shape and opposite verdicts.
- CANDIDATE ARMS, the spike's record PER BOX (r259 F19; r260 F59): THE NEGATIVE CLASS (the owner's suggestion) is
  adopted as the FACT that keys every row (X = EXIT is the complement view), not as a loop body: arm N (`!=` chains)
  js x1.87, slp x3.41 (A), qd x1.20 (A) / x1.24 (B); on qs, the MID regime, N x0.971 (A) / x0.980 (B). PLAIN memchr
  composite (M): js x1.98 (A) / x1.49 (B), qs x1.38 (A) / x1.08 (B), qd x0.542 (B). TABLE SWAR (WT): at x1.36 (A) but
  x0.964 (B); dw x1.26 (B), slp x1.51 (B); qs x1.041 (A) / x0.978 (B). THE RUN-LENGTH PEEL on qs: R16 x0.975 (A) /
  x0.977 (B), R32 x0.990 / x0.979, where the rejected SWAR-then-composite (WM) LOSES (x1.045 / x1.049). So the
  MID-regime candidates that do not lose are N, R16 and R32 on both boxes, and WT on Linux only (r260 MEASURE-10); all
  are multi-member shape forms (D169 binds), kept as U4's MID-regime candidates, not built. THE RESUMABLE memchr:
  scalar form refuted (flipspike x1.14-1.47); its kit sibling is `mfind_text`'s MASK stream (D197). glibc's
  composition (R-53: "say what a portable composition of them reaches before a new kernel"): PAIR's two ISO `memchr`
  streams ARE that composition; no `memchr2`/`memchr3`.

### The R-55 seam: where the k = 1 find reuses it, and where it does not

- REUSED: the k = 1 find IS R-55's per-offset statement with one REQUIRED term at offset 0 (PF, MLINE, LMHIT:
  `find_site`, unchanged); the class-run skip states its STAY set in the same `mf_term`; every form reads the term
  through kit_pos.c. R-53's k >= 2 is the conjunction at offsets 0..k-1, the check after a k = 1 hit in
  `kit_ctx_chain`'s reader shape (H4).
- NOT REUSED: `ctx_exact` and the widened pspans entry (PRESENCE facts): a FIND or ADVANCE site stating `ctx_exact`
  is refused today by `pres_span0_clear` and `pres_pred_clear` through `kit_presence_check`, which `site_check` runs
  (for every non-window site); kept. OPTIONAL context terms on FIND/ADVANCE: no reader (D77). The reverse direction:
  ADVANCE's `reverse` (H2, H7). `kit_pres_ctx`/`kit_ctx_chain`: presence-only.

## The general form and its UNLOCKS (r260 F57)

The general form (r259 F13, ADOPTED): ONE row set in slot FIND answers "which text finds the first byte of X,
direction stated" for every asker; KS2's scope table says which site shapes ask it, one row per shape, each with its
own OFF arm; slot STAY answers only the admission. What this makes free, each with its trigger:
- U-a THE FORM ROWS ARE ONE SET for VMSPAN (U3), forward STAY (U5) and PRIME (U6c): a new walker is one scope row and
  its builder's bound statement, no new form row. Trigger: each builder's event (FU-1).
- U-b THE S16 VALID SITE and [OPT-NEG]'s EDGE instance (r262 F81: rev 2's "each is one scope row" was not
  triggerable). EDGE needs a COUNTED form first (the EDGE paragraph below), so it is one scope row PLUS that form;
  S16's sign-range EXIT has only the regime-gated V1-r, so on a blind compile (D186 add. 3) the scope row alone would
  change nothing, and without a regime fact it must not replace today's ASCII SWAR. Trigger: a counted form's design
  (EDGE); for S16, its own event AND a stated regime (a caller-named bundle, D186 add. 3).
- U-c [FIND-BOUNDARY-SIDE] (a FIND over a complement) fits unchanged: its X is a stated set; `find_facts` already reads
  a FIND site's set. Trigger: its own design.
- U-d THE NOTE's U-1 (the hybrid prefilter's STAY skip): the label state's site (Q-2, pcrec's, HELD) gets U1's
  admission and U5's forms by stating a walker. Trigger: the row's first [OPT-NEG] form and the OWNER's exception to
  the hold, which main carries to the owner (Q-M2, D212 add. 1; r262 F81: not "main's exception").
- U-e THE NOTE's U-2 (the resumable find): a second renderer row of `FF_V1`/`FF_MFIND` on a resumable frame (D190),
  beside the one-shot text. Trigger: D197's timing run reporting a WIN, plus the owner's go (r262 F81: a report alone,
  either way, unlocks nothing; FF_MFIND stays an instrument until then).
- U-f THE NOTE's U-3 (PRIMESYNC delegated): U6b. Trigger: [PRIME-SPAN]'s schedule (Q-M1: after U6a's census reports).
- U-g k >= 2 (H4): the conjunction after a k = 1 hit; KS2 widened to `nterm > 1`. Trigger: U4's verdict.

EDGE AND VMSTRIDE ARE NOT IN THIS DESIGN (r260 F57 (b); rev 1's "never" withdrawn). EDGE is bounded and counted
(`span_hi` / `count`, the scan edge's run cap) and VMSTRIDE is strided (W > 1); the forms here take an unbounded
stride-1 range. The accepted note says [OPT-NEG]'s EDGE instance FITS FU-1; it gets its scope row when a COUNTED-SPAN
form exists (trigger: a counted form's design, or [OPT-3-RUNEND] (a) for the unbounded one-state chain). Listed under
Departures (not left).

## Departures from the accepted note (F13, for main)

The note left the skip-or-step home OPEN under DIS-2 and wrote READING C's form as a STEP PICK in KS1. r259 F13
(ADOPTED) and this design depart as follows; each superseded text is named:
- SUPERSEDED: "The general form and its siblings", the sentence "UNDER DIS-2 READING C the skip-or-step choice is a
  per-site search-piece decision (pick `FF_NONE` = step) in KS1, rendered through KS4's frames once a STEP pick has
  `wf_support[]`/`ren_stream[]` rows". HERE: the admission is a slot-STAY row with an ADMISSION column, no pick;
  `FF_NONE` is not used; step is `exists 0` from the ask branch; no frame renders a step.
- SUPERSEDED: KS7 and H2's render-path alternatives ("a second ADVANCE renderer beside `stmt_advance`" or `core()`'s
  `find_loop`). HERE: the ADVANCE forms render through KS4's `ren_search[]` rows (one per pick, keyed handoff ADVANCE)
  and their own routed-only arms; `generic_body`'s ADVANCE dispatch is untouched.
- SUPERSEDED: rev 0's per-walker slots (FD_STAY with form rows, FD_SPAN): one FIND row set serves every walker.
- DEFERRED, with reason and trigger: the note's [OPT-NEG] EDGE instance (FU-1's EDGE event): not in this design (above).
- AMENDED BY RULING: r259's "one deny per form, not per (form, slot)" is r260 F47's "one deny per form PER
  SCOPE-WIDENING CHANGE": the per-scope keys live on KS2's scope rows.
- KEPT / MET: the site map rows S1-S17, KS1-KS8 (each touched row is the note's), the remodel order (RM-5 then RM-1),
  FU-1's per-builder events, DIS-6's booking to the STAY builder's event, PREVENTED's entries. The note's clause "'A
  second kit selection table beside `fd_rows[]`' is PREVENTED only UNDER DIS-2 READING C" is MET, not superseded
  (r260 F58 (d)): the admission rows ARE rows of `fd_rows[]` (one table, one more slot); `fd_scope_rows[]` is KS2's
  scope table (a declared form of today's chain), not a selection table.
- KEPT (r262 F64): plan_frame.md 3.0a's general form, "a frame renders a pick iff a renderer row exists" (the
  renderable set), and its retirement of the asker fact (finder_history.md 2026-11-07: bit 15 "never reused"). Rev 2
  had departed from it without naming the departure (`SF_WINDOW_STOP`); rev 3 narrows PAIR by the renderable set
  through PAIR-r's own pick, so NO Departure is argued and no finder_history.md re-instatement row is written (only
  U4's ordinary "PAIR-r ADDED" row). The new `fd_form` value is not a note-level departure: the note's KS1 row lists
  today's picks and assigns no closed pick set.
- STATED (r262 F77, ruled; main's deny rule of 2026-12-20, kit commit d3e03226d): U6b, a byte-moving delegation
  refactor, answer- and speed-neutral by construction, carries no options row; its OFF arm is the two-tree arm A (H9).
- DEPARTURE (r263 F89; Q-9 RE-RULED, shape (iii)): the note's KS6 disposition, "a `serves[]` entry in every contract
  asked on such a site" (spans_arch.md rev 3, KS6), reads as shape (i) (the phase kept, every contract serving the
  three hooks). HERE: no fields.def phase change and no `serves[]` entry; K-vmspan's admission (U3), and K-stayfwd's
  (U5) and K-prime's (U6c), which copy it, read the DEFINE statement `def` directly. REASON (the kit manager's ruling):
  a per-FIELD phase cannot be scoped to one admission (gate_check reads it with no site or handoff input), so shape
  (i) is a global MEANING step of every statement, and shape (ii) a new gate mechanism for one admission; shape (iii)
  is Q-9's ruled substance without either. Measured: the literal phase change moved 2,026 + 3,015 rows; shape (iii)
  moves the 116 the design intends (Premise test, N9).
- ADDED SITES OUTSIDE THE NOTE's MAP (r263 F102; none is in S1-S17/KS1-KS8 or the note's register; rev 3's "NOT
  LEFT ... STOP rule checked" was FALSE and is WITHDRAWN). Each with its register disposition:
  - THE ONE INCLUDE WRITER (U3; rev 3 placed a line in `pcrec_emit_prologue` at U3 and the mark at U5): the
    target-headers mark's RECORD (src/gen/memfn_targets.c `pcrec_memfn_target_headers`) and the RE-STATED assertion
    in `pcrec_memfn_art_end` (src/gen/memfn_sites.c). PLACED inside D212 add. 4 by main (Q-12 CONFIRMED, r263
    mid-round: "U5's DFA-path include writer (the target-headers mark and the art_end assertion) is U5's pcrec hunk,
    inside D212 add. 4"); its move to U3 asked (Q-15). Register: no row of the note names a header writer: NOT CARRIED
    (a new site, no row); `pcrec_emit_prologue` is NOT touched (rev 3's fifth `need_string_h` customer withdrawn).
  - `MF_INC_STDLIB_H` and its memfn/src/includes_c.def row (U3; a public `mf_includes` bit, set on an art only under
    the `adv-bound` test lever; its version step per memfn.h's own rule): a kit public-interface addition outside the
    note's map. Register: row 48 (hooks) is NOT met (a header fact is not a hook); NOT CARRIED, recorded here.
  - THE NAMED BIT's SETTER in src/core/findings.c (`find_derive_byte_rate_status`, U4) and its COPY in
    `pcrec_memfn_analysis_build` (src/gen/memfn_sites.c; rev 3 did not name it, r263's builder found it), and the
    analysis object's LAYOUT (`mf_akind` gains `named`; `MF_ANALYSIS_LIST_V` or the kind's `version`). PLACED inside
    D212 add. 4 by main (r263 mid-round: Q-13's `named` bit as a U4 layout step falls under add. 4). Register: rows
    31/32 NOT met (no reader of `cand_ppm_*`); the analysis object's layout is not a register row of the note: NOT
    CARRIED, recorded here.
  - The G2/unit fixtures each unit adds (memfn/tests/g2/, tests/memfn/) and tests/memfn/reach_equal.py's `--born` are
    test sites, not product sites: listed for completeness, no register row.
  The STOP rule is checked against this list: a site a build touches that is not in it (or in S1-S17/KS1-KS8) is a
  finding.

## Design answers H1-H10

- H1 (the reply). Per-state `mf_ask` (ask branch); verdict `exists`; facts down: eligible states only (declines named
  in the trace), the STAY set once, the walker; no order key; no budget. "Equal statements give equal picks": the
  admission reads the set, the walker and the direction only (R-54 Amendment 1). The scoping fact: `mf_site.walker`.
- H2 (range values; render path; reverse; walker's home). Widen ADVANCE by the EXISTING FIND hooks (`s`, `n`,
  `end_back`, `floor`; "The bound"); the render path: KS4 renderer rows and routed-only arms (Departures); a reverse
  one-set search stays an ADVANCE site with `reverse`; the walker: its own field, the kit's one name table. Unstated
  values: the walker is REFUSED on ADVANCE; the bound DECLINES at the finder row (the walk).
- H3 (the cap's home; SP-1). The cap stays pcrec's, D211 DIS-3's ONE named constant (F76). SP-1 is NOT "the cap's
  home" (r262 F80): it is the note's proposed row, one stop predicate for every state with an in-loop action (S3's
  CHAIN->TABLE), and its text is owner-independent (what it deletes: "the 4 as a dispatch cost (whoever owns it,
  DIS-3)"); carried PROPOSED, OPEN, NOT MET at these units. Its trigger is the note's: an admission proposal stating
  more than 4 skip states on one machine (E's seed states: U2's census counts it), the 4 raised, or a measured cost of
  the chain on a real cell. U2's first form at >= 32 is predicted not to fire it.
- H4 (k >= 2). Not designed; shape recorded (U-g). Trigger: U4's verdict.
- H5 (SP-2). Re-keyed at U4 only as far as U4's rows make text false: `"byte-class"` stays the caller-facing identity
  of "more than one member", a NOTED DEVIATION row proposed in the register (below); match_api.md's value text
  re-worded in U4's spec hunk (D80); the two PF method comments (`pf_comment_memchr`, `pf_comment_bcls`) read the kit's
  form from the class: that is SCAFFOLDING (an abi event under D207/D76, its own hunk at U4, separate from the fact
  statements; OUT of the hold by D212 add. 4).
- H6 (kind and evidence). U1: refactor, byte identity. U6b: refactor, answer identity + (B) re-pin. U2-U5, U6c: CHOICE
  (D186), flipcand's VERDICT RULE verbatim (reducer below), scalar the bar, cards in the change (D176). Unknown-subject
  default: the walk (D169 addendum) except D1's one member.
- H7 (the reverse machine). No form on a reverse DFA STAY site (reverse, landmark): D13 and `pick_skip_states`'s
  comment. PRIMESYNC's reverse sync is a PRIME walker (bounded by the priming window), V1 only under a regime (U6c). No
  `memrchr`.
- H8 (C1's limit). Scalar closes C1's cells only under a stated regime AND on a site a scope row admits: hb's span is
  COUNTED (`it_ < 4ULL` at `--engine=vm`, an EDGE site at the default engine) and qd has no kit site (r260 F48), so
  neither is reached by U4 at any engine; both are REPORTED losses (R-53's D210 amendment), "no cell reached".
- H9 (flags, stamps, abi). UNCHANGED: no flags-word bit. OFF-arm options rows (D144 item 4), each CLASSED by its own
  unit at landing (D195; F53): `stay-seed` (U2: caller-facing, seed states below 192 can be slower, [OPT-3-RUNEND]'s
  2-6 byte runs priced a loss), `fd-scope-vmspan` (U3: caller-facing, memchr's call cost on short runs, the
  20-byte-line regime timed by U3's short cells), `fd-pair-r` and `fd-v1-r` (U4: caller-facing, the spike's qs and js
  LOSSES), `fd-scope-stay` (U5:
  as U3's), `fd-scope-prime` (U6c: CALLER-FACING where D1 fires by shape on reverse priming's forward sync, F78;
  internal only if U6a's census finds that unreached). None for `S192` or U1 (each is today's bytes). U6b (r262 F77,
  replacing rev 2's "each is today", which was FALSE for U6b: its PROGRAM bytes move on every primed artifact): U6b is
  a delegation REFACTOR proven by answer identity and a (B) re-pin, not an optimization (D144 item 4 governs
  optimizations); its OFF arm is the TWO-TREE arm A (U6b's base tree), as for R-51's delegations, which carried no
  options row. SETTLED BY MAIN (2026-12-20; kit commit d3e03226d on lane/memfn-spans): memfn/CLAUDE.md's deny rule now
  follows D195's caller-effect rule, "a byte-moving change that CAN BE SLOWER adds its own no-NAME row; an answer- and
  speed-neutral change by construction gets a test-only OFF arm". U6b takes the two-tree OFF arm; if its timing leg
  ever shows a slower cell, it gets a key then.
  READERS each new row owes in its unit's gate (r259 CHECKS-4, F53): tests/axes/memfn_arm.py `MEMFN_CLASS` (LOUD:
  red until classed), emit_sweep.py `IDENT_MEMFN` (silent; main's R3 plan row ties it to options.def), registry.md §6's
  memfn floor (axes_registry_check.sh; silent), tests/ci/cloud_axes_shards.tsv, tests/memfn/rows.tsv / pins/arms.tsv /
  finder_check.py's `PENDING_DENIES`, and tuning.md + cli.md (the caller-facing text, D80). No decision stamp
  (register row 7a NOT met). DIS-6 at U5: a dropped function-local `static const stay<K>` is PROGRAM bytes (D207's
  selection clause, (B) re-pin); U5's spec hunk says so in match_api.md §6¶18 (D80).
- H10 (the trace). `MFSTAY` (above), per state and per machine, counted by a SCRIPT (U1 writes
  `tests/memfn/mfstay_count.py`; K35), checked against an independent count from the emitted tables
  (`spansdes2_evidence/u1/stays.py`'s method): N2 6 / 5 / 5.

## Units, in order

Each: kind, gate, plants (ids S-TBD from main; each with its NET), deny, register rows met, Linux legs.

- U0 RM-5 (main; LANDED). Premise P2.
- U1 RM-1, THE M2.1 DELEGATION (kit + pcrec, one landing; REFACTOR, BYTE-IDENTICAL, a mover is a STOP). NOT CLEARED
  (STATUS): r263 confirmed F41, F42, F44-F46 and F76 and found F40 NOT fixed (F84: rev 3's STAY contract was its own
  plant); rev 4 fixes it (THE STAY ROWS' GATE CONTRACT, the house FD_CT line). The owner's go re-attaches only when a
  re-check confirms F40-F46 + F76 (main); the kit proposes a SHORT, U1-only re-check of rev 4's F84 paragraph, built
  from the text, 0 movers at both bases and the plant red (R4P-U1 already shows both: spansdes5_evidence/u1/). Gated
  by the identity sweep re-run on the build.
  KIT: the `walker` field, its enum, name table and refusals (two homes, `site_check` after the vocabulary/handoff/
  `empty` checks; `wf_old_fields`) (`MF_SITE_ABI` 32, layout); KS2 as `fd_scope_rows[]` answering a slot SET, with
  `K-stay`; the ADMISSION column; rows `S192`, `S-step` APPENDED after PRES with the house `FD_CT(..., use_none,
  KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` contract (F84); a
  slot-name table `fd_slot_name[]` beside the slot enum (one home), read by `mf_finder_rows`' label and the admission
  printed for STAY rows; the ask branch `fd_admit`; the STEP-define refusal; the MF_TRACE ASK record; reach_equal.py
  `--born` (command line only, as `--gone`; no row_map.tsv or rows_check.py section-M change, r264 F107).
  PCREC: every ADVANCE builder states `walker`; `more` moves into `stay_advance`; `pick_skip_states(const DfaForm *,
  ...)` asks in order; `PCREC_STAY_SKIP_CAP` as ONE named constant in emit_dfa.c labelled UNMEASURED, with its cited
  LIMIT_ALLOWLIST entry in tests/registry/limits_check.sh (D211 DIS-3; NO limits.def row, NO spec hunk; F76); `MFSTAY`;
  rc -1
  fails the compile; ONE `mf_rows` per machine; RIDE-ALONG (register row 52): `dfa_edge_stays` becomes an inline
  `pcrec_dstate_stays(const DState *d, int self, int cls)` beside `pcrec_scan_has` in src/core/internal.h (that point
  precedes `Dfa`'s definition, so the inline takes the state, not `const Dfa *`: a signature change at its three
  callers), and scanedge.c's three stay spellings (459 `t == p`, 505 `t == s`, 586 `nx == s`, deleting the then-unused
  `nx`) route through it; :604 (`t == s` with `t = tr[cur][cls]`, a stay test on the first iteration only, an
  edge-back-into-the-head test after) is LEFT as written, with a comment saying why (byte-identical; r260 F45);
  `pick_skip_states`'s scanedge.c comment cites (if any exist at the tip: r260 found none named "chooses") re-pointed.
  WRITERS THAT MUST STATE `walker` (r260 F44, by grep of `MF_H_ADVANCE`): `pcrec_memfn_advance_site` (`*own = *a`)
  and the builders' compound literals (`stay_advance`, `edge_advance`, `vm_span_advance`); tests/memfn/arm_fixtures.c
  `adv_site`, its R4h `tgt[]` rows (STAY fixtures DFA_STAY, their 255-byte sets pass S192; EDGE and VMSPAN fixtures
  their own values) and `stride_site` (it inherits `adv_site` and overrides to VM_SPAN); tests/memfn/d27_frame/
  d27_frame.c case 14 (a D27 author's file: the one-line `walker` edit, ruled MECHANICAL by the kit manager, recorded
  in the build unit); memfn/tests/g2/g2_gen.c's ADVANCE family `fill_site` (DFA_STAY cases only over sets >= 192, plus
  NEW expected-refusal cases below 192) AND its four other ADVANCE writer groups: the refusal table's ADVANCE CASEs
  (around `ADVANCE-empty-AT_N`), the named NCASEs `ADVANCE-without-more/peek/step` and `ADVANCE-empty-MISS`,
  `mm_refuse`'s `fold_kind ASCII on SKIP/STMT/ADVANCE`, and the strided reference family `st_ref_base` (W = 1 sites
  included); G2's ADVANCE floors re-pinned. THE VALUE EACH G2 WRITER STATES (r264 F109; r260's prototype rule, carried):
  in `fill_site`, a site of the STRIDE family or with `pred.nterm != 1` states `VM_SPAN` (the VM's builder states
  VMSPAN and VMSTRIDE alike; a DFA_STAY stride site is refused by the nterm/`span_hi` rules above); otherwise a site
  slot STAY ADMITS (one SET term, `span_hi` unbounded, `count_by_caller` 0, `kit_pos_count` >= 192: S192) states
  `DFA_STAY`; every other one-term site states `DFA_EDGE` (in no scope at U1, so it renders exactly as today). The
  strided reference family `st_ref_base` states `VM_SPAN` at every W, W = 1 included (it is the STRIDE family's
  reference). The named NCASEs `ADVANCE-without-more/peek/step`, `ADVANCE-empty-MISS`, the refusal table's existing
  ADVANCE CASEs and `mm_refuse`'s ADVANCE case state `DFA_EDGE`, so the STEP-define refusal can never fire before
  the field they name. The new refusal cases state the value their refusal needs (UNSTATED, out of range, `DFA_STAY`
  with nterm 2 / finite `span_hi` / `count_by_caller` 1, `DFA_EDGE` with a stated `site_kind`, `DFA_STAY` below
  192 for the STEP-define refusal). The walker check's position keeps every named NCASE naming its field.
  `MF_FINDER_MAX` 32 vs 14 rows after U1 (P5).
  GATE: emit_sweep, both bases (byte, utf8), identical (r260's U1 prototype: 0 movers; re-run on the build); the
  `-fno-scan-edge` arm (it MOVES bytes on the default engine: `.*=.*`, `\W+x`): `--emit-pins` writes nothing in
  `--extra` mode (emit_sweep.py: variant mode only; r263 F86), and an `--extra` arm is held to a hand-pinned
  DIFFER_PINS cell, red when unpinned; so the floor is MEASURED by `emit_sweep --extra=-fno-scan-edge
  --no-differ-floor` (BASE vs the build, both under the flag: the U1 delta must be 0), its c-default count is
  HAND-PINNED as a DIFFER_PINS cell (manifest `.*=.*`), and c-vm goes in ASSERT_ZERO; run_arm_pins
  adv-stay-*, adv-edge-*, adv-vmspan* unchanged; run_codegen_tests.sh (the M2.10 "skip-ineligible" assertion);
  start_readers_check.py; finder_check.py with `STAY_ROWS` literals (totality per slot, as today); rows_check.py with
  S192/S-step witnesses and their ` phase=ask` counts; reach_equal.py `--born fd:S192,fd:S-step`; site_manifest row STAY
  and run_deleg_sites.sh (C10); limits_check.sh (its scan reaches the new constant through its LIMIT_ALLOWLIST entry,
  arm 3a; the 3c vacuity check
  sees the entry used); the `--list-limits` dump UNCHANGED (no new row: not a dumps mover);
  the anchored sabotage rows re-run: S01, S78 (`pick_skip_states`), S4130, S4252 (`dfa_form_derive`), S4063, S227
  (`emit_scan_loop`), S614 (`dir_fwd_skip`), S72 (`dir_rev_skip`), S615 (re-anchored if `.walker` lands on its
  initializer line); `m6read_check_sab_anchors.py`; the N2 witness (12 tables; `MFSTAY` `accepted` 6 / 5 / 5); G2:
  slot STAY's admission against a reference (`count >= 192` on DFA_STAY) over generated sets at 191/192/193, and every
  refusal (the stated-`site_kind`-on-ADVANCE refusal included).
  PLANTS (each with its net): `S192` at 193 (the 5 tables at 192 move: emit_sweep); `S192` at 191 (`a[\x41-\xff]*\n`,
  N7, ADDED to the corpus as a .rxt row at U1, its population pins re-run per BOILERPLATE: emit_sweep); the walker
  term dropped from `K-stay` (EDGE/VMSPAN fixtures enter slot STAY, decide S-step and REFUSE: run_arm_pins check 1);
  pcrec reading `exists` inverted (every table moves: emit_sweep); pcrec reading rc -1 as step (a kit plant returning
  -1: tables vanish); the sort key's tie flipped (N2's stay1..4 move: emit_sweep); the stop one early (CAP - 1: N2's
  stay4 vanishes); the `prefilter_owns_start` decline removed (its corpus witness is `.*=.*` at the DEFAULT engine, whose
  `s0` the prefilter owns: the plant moves it, emit_sweep, with no trace build needed; r263 F87 (d); `MFSTAY`'s
  `decline=prefilter-s0` count is the population check; r263 READYU1 ran the plant: a SILENT move emit_sweep catches); the ride-along inline returning `!=` (emit_sweep); the
  refusal of a stated `site_kind` on ADVANCE dropped (G2's refusal case). `FD_SERVES_STAY` replaced by
  `FD_SERVES_COMMON` is REPLACED (r263 F84: rev 3's contract WAS that plant) by: A DEFINE FIELD A STAY SITE STATES
  SERVED NARROWER, the STAY rows' `body` column 0 (no class) in place of MF_ANY (every STAY site then DECLINES both rows,
  `fd_admit` answers no row and every eligible state is admitted through `generic`: emit_sweep, loud). R4P-U1:
  1,728 c-default movers, 0 c-vm (spansdes5_evidence/u1/); `need` served `CM(N_OPTIONAL)` only is the same class
  (11 of 30 smoke compiles move).
  REGISTER: row 47's layout clause is MET at U1's `MF_SITE_ABI` 32: NOT CARRIED, trigger kept (LC-1a's disposition);
  [FLAG-DEMOTE] LANDED 2026-12-16 (5a55e750e), so nothing is "serialised" with it; the row's live channel is
  [ARV-10-ONE-DENY] (r260 F54). Row 52 CARRIED; row 33 NOT met (no arm added); row 37 (below); A-PLAN FIRES, NOT
  CARRIED; A-KIND/SP-4 NOT carried (DIS-5). No timing leg.
- U2 E's ADMISSION (kit side of [FLIP-LOSSES] unit 6; CHOICE). `MF_WK_DFA_SEED` (`MF_SITE_ABI` 33, value) stated by
  main's accessor; `K-stay` already admits DFA_SEED; row `S-seed` (>= 32) INSERTED before `S-step` (F75); deny
  `stay-seed`, classed at
  landing (H9). VERDICT: flipcand's E verdict (arm A main at its unit 6; arm B + E), one verdict. GATE: emit_sweep
  both bases BEFORE main's accessor (U2's kit half must be byte-identical then: no site states DFA_SEED); verdict
  PASS; `MFSTAY` counted over the flip population and the bench set: machines with `accepted > 4` (N5 predicts none at
  >= 32; one found is DIS-3's trigger, reported to main); reach_equal `--born fd:S-seed`; H9's readers for `stay-seed`.
  PLANTS (r260 F51): `S-seed`'s walker test dropped (S-seed then admits every DFA_STAY site with count 32..191: new
  stay tables on `\w`-shaped and class sets; net emit_sweep, both bases, at U2's kit half); the threshold at 31 and at
  33 (net: a NEW G2 `DFA_SEED` family at counts 31/32/33, U2's G2 hunk; no corpus witness exists before main's
  accessor). (Rev 1's "S192's walker test dropped" is dropped: value-equal with S-seed, no net.)
- U3 THE VM SPAN EXIT FORM (FU-1's VMSPAN event; [OPT-NEG]'s VM instance; lossread C4's F3; CHOICE). PROTOTYPED FROM
  THE TEXT: r262's and r263's blinded builders built U3 from rev 2's and rev 3's text alone (r263's review dir,
  u3u4_text.patch, U3U4_PROTO_NOTES.md); rev 4's text prototype R4P-U3 is r263's build with rev 4's U3 changes (no
  fields.def hunk, shape (iii); the one include writer, F94), spansdes5_evidence/u3/.
  PCREC (CANNOT LAND WITHOUT IT; OUT of the hold by D212 add. 4, "approved through u5"; not a build go):
  `vm_span_advance` states, AT STRIDE 1 ONLY (OC-1), `n` = its `bound` and `end_back` 0 (with `s` = "subject", stated
  today) through `PcrecAdvance` (new members `n`, `end_back`; `walker` from U1), and `pcrec_memfn_advance_site` copies
  them (hook `n`, site `end_back`); the `--harness=adv-bound` bit and its lever wiring (memfn_sites.c, beside the other
  levers); THE INCLUDE's WRITER (r262 F61; r263 F94), ONE for both engines: the finishing pass's TARGET-HEADERS MARK
  (memfn_targets.c `pcrec_memfn_target_headers`, rendered by memfn_stamps.c `target_headers_render` after the last
  emit and BEFORE `pcrec_memfn_art_end`; it already writes every `mf_includes` fact of the art and of each compound
  part not already ahead of it, at file scope ahead of the region open), with `pcrec_memfn_art_end`'s assertion
  RE-STATED as "the prologue OR the mark wrote it": the mark RECORDS the header facts it guarantees ahead of the
  region (`cx->job->string_h` set where its `inc` holds `MF_INC_STRING_H`), and the assertion reads that record
  (a compound PART carries no mark and is exempt: its facts reach its shell's mark through `PcrecPartFacts`). So
  U3 adds NO fifth `need_string_h` customer to `pcrec_emit_prologue`: rev 3's VM-only prologue line is WITHDRAWN (a
  special case of the general writer, valid on one engine, which would leave one fact with two writers after U5; F94).
  This is the writer main CONFIRMED as U5's (Q-12, RULED: "U5's DFA-path include writer (the target-headers mark and
  the art_end assertion) is U5's pcrec hunk, inside D212 add. 4"); rev 4 lands it at U3, the first unit whose kit text
  needs it, inside the same exception ("approved through u5"); main is asked to confirm the move (Q-15). WHY THE MARK
  SERVES THE VM PATH: the mark is written by `pcrec_emit_prologue` on both engines and rendered after the last emit,
  so it sees every art fact whichever engine wrote its body first; rev 3's prologue line could not see a fact set
  after the prologue (r263 F99's `[ab]` at `--engine=vm` under `--analysis`: rc 1, "the memfn kit's text calls
  <string.h> functions the prologue did not include", on r263's U4 build; R4P-U4 with the mark: rc 0 and the
  artifact compiles standalone). WHERE THE LINE LANDS: in the mark's place (after the prologue's own `#include`
  lines, ahead of the region), not in the prologue's include block: byte position only, on the U3 movers alone (BASE
  artifacts' kit facts are already ahead of the mark: R4P-U3's sweep moves only the 116).
  KIT: scope row `K-vmspan` with key `fd-scope-vmspan` (options.def row, caller-facing per H9), its admission reading
  the site's DEFINE statement (no counter, none of `result_decl`/`on_miss`/`note`/`moved`: `fd_scope(s, def)` reads
  the hooks `def` names; SHAPE (iii), Q-9 as re-ruled: NO fields.def phase change; F62, KS2); `kit_pos_exit` and the
  ADVANCE branch of `find_facts`; `SF_REVERSE`; D1's `use_kind_form` and nofact `SF_REVERSE`; renderer row
  `RB_ADV_LIBC` first in `ren_search[]` (`RB_ST_*` conjoined off ADVANCE); the S-caller stream row's ADVANCE basis
  (F68); `adv_libc_arm` (uses `s`, `n` at define and use, `cursor`, `more`, `peek`, `step` at use; serves
  STMT/SKIP/ADVANCE, forward, `end_back` 0|1, `count_by_caller` 0, `span_hi` unbounded, stride 1; `count`,
  `result_decl`, `on_miss`, `note`, `moved` served 0, a belt the admission makes unreachable on a one-call site and
  LOUD at `mf_use` on a site that states one at use only; row bound `<string.h>`, `libc` 1, AND the ART facts
  `art->includes |= MF_INC_STRING_H`, `mf_art_note_libc(art, "memchr")`, F61); the arm table's `slot` column (slot 1,
  routed only); the `adv-bound` lever and `MF_INC_STDLIB_H` with its includes_c.def row (OC-4); `MF_SITE_ABI` 34
  (MEANING, scoped: THE BOUND only; shape (iii) adds no phase, so "the four hooks read at define where stated" is
  WITHDRAWN from the step). The arm FOLDS the stated `end_back` constant into its text (end_back 0: `(c) < (n)`,
  `(n) - (c)`, miss `(n)`; 1: `(c) + 1 < (n)`, `(n) - 1 - (c)`, miss `(n) - 1`), every hook pasted parenthesized
  (r262 OC-2; the forms table's symbolic text is its meaning). Counted spans and VMSTRIDE stay on the walk. No new form
  row; `fd-d1`'s meaning unchanged (its cli.md/tuning.md text gains "and, on an admitted ADVANCE site, the span's
  walk": D80).
  PROTOTYPE RESULTS (R4P-U3, shape (iii), spansdes5_evidence/u3/; every artifact compiled STANDALONE, r262 lesson 1):
  `[^\n]*x --engine=vm`: the span loop renders `if ((rx_span_cursor) < (lim_)) { const void *q_ =
  memchr((subject) + (rx_span_cursor), 10, (lim_) - (rx_span_cursor)); ... }`; the corpus moves 20 rows at the default
  engine and 96 at `--engine=vm` (N9; the set of r263's repaired build `u3oc_default`), 116 of 116 answer-identical to
  BASE and 116 of 116 compiling standalone (`gcc-16 -O1 -c`, no driver, and again with
  `-Werror=implicit-function-declaration`; BASE 116/116 both ways); `--memfn=no-fd-scope-vmspan` vs BASE over the
  whole corpus, every stream: 0 movers and 0 asymmetric on every artifact stream at BOTH bases (c-default, c-vm, emit-ir-vm, facts, the four emit-ir-auto arms, stderr, composition); the one dumps mover at each base is the key's own `--list-axes` row; a VM span stating a counter, `result_decl`, `on_miss` or `note`
  walks, one-call and two-call (F62, f62_matrix.out). Rev 3's "PROTOTYPE RESULTS" and N9 were a build WITHOUT rev 3's
  own phase change (r263 F90); its literal text moved 2,026 + 3,015 (reproduced, Premise test).
  GATE: verdict per H6 on lar and pwd (DEFAULT engine, the sites above) and on the SHORT-LINE regime (r262 F72; r263
  F93): `(?m)^(.*)$` at the DEFAULT engine with `--features all` (REACHED: R4P-U3 renders its two span loops as memchr,
  the deny arm = BASE; rev 3's `(?m)^.*$` compiles to the DFA engine under `--features all`, identical on every build,
  and is refused without it, "inline option 'm' requires module 'assertions'": NOT a cell, withdrawn) and `[^\n]*\n`
  at `--engine=vm` (a `--engine=vm` cell, named as such: not G1's default artifact), each over the 20-byte-line
  synthetic and over 512-byte chunks (generators committed with U3's job); a loss on either goes to the owner (V2)
  with `fd-scope-vmspan` restoring today; arm A = `--memfn=no-fd-scope-vmspan`; emit_sweep of the tip under the key vs
  the base, BOTH bases (0 movers; the dumps stream's declared new row); answer identity over the corpus at
  `--engine=vm` and the default engine (the .rxt harness), and every mover artifact compiled STANDALONE with
  `-Werror=implicit-function-declaration` (`gcc -c`, no driver, both engines: F61's net; r263 F92: gcc 13, CI's
  compiler, makes an implicit declaration a WARNING, so without the flag plant (13) passes a CI standalone compile);
  the `adv-bound` lever run (`pcrec-harness --harness=adv-bound` over the answer corpus at `--engine=vm`); G2's
  ADVANCE LIBC family against the D27 forms oracle (memfn/tests/g2/forms_oracle: c = n + 1, end_back 0/1, borrow
  alphabets; register row 50 is MET if G2 links the oracle as its reference: the kit's call); G2's NEW cases below;
  the reach instruments: the arm-reach counter, `MFROUTED`'s row, reach_equal `--born arms:adv_libc` and the fd D1
  ADVANCE decisions, rows.tsv's `RB_ADV_LIBC` and D1 ADVANCE witnesses; H9's readers for `fd-scope-vmspan`, among
  them tests/axes/memfn_arm.py `MEMFN_CLASS`'s `fd-scope-vmspan` row CLASSED as a DIFFER row with a floor and the
  witnesses `[^\n]*x` (c-vm) and `(?>[^\n]*)x --features all` (c-default).
  PLANTS, EACH WITH A NET THAT CAN FAIL (r262 F69, lesson 4: a plant whose net judges ANSWERS is run once against that
  net's population before it is booked; r263 F92 ran all of rev 3's on their witnesses):
  (1) D1 put back on `use_kind`; (2) `K-vmspan` dropped; (3) `kit_pos_exit` returning STAY. Each returns BASE bytes,
  so "the tip under the key vs the base, 0 movers" stays GREEN under it (F69 (d)): their NET is `MEMFN_CLASS`'s
  `fd-scope-vmspan` DIFFER row (memfn_arm.py: the default arm must DIFFER from the deny arm on its witnesses
  `[^\n]*x` c-vm and `(?>[^\n]*)x --features all` c-default, and on at least its floor of rows), which goes RED
  under each (r262 and r263 ran them: the movers vanish); the row is U3's to build, so this net exists from U3's
  landing, not before.
  (4) `K-vmspan`'s walker term dropped: no corpus net (no DFA STAY or EDGE site states `n` before U5) and G2 judges
  answers, which the route move keeps (F69 (a)). Its NET is a TWO-SIDED G2 PIN in the shape G2 already uses for
  ofsskip's scope (g2_gen.c's "EXACTLY 0 while the scope stands", pinned by run_g2.sh): "G2 sites `adv_libc` renders
  whose `walker` is not VM_SPAN: EXACTLY 0 at U3" (U5 widens it to forward DFA_STAY). G2 ONLY.
  (5) the routed-only slot dropped AND the arm's uses dropped; (6) the arm's `peek` use dropped. G2's existing
  "ADVANCE-without-peek" NCASE has STAY {'a'} (a 255-byte EXIT) and never reaches a one-byte form (F69 (b)): their NET
  is TWO NEW G2 refusal cases, the complement of one byte with `n` stated and no `peek`, at walker DFA_EDGE (REFUSED
  naming `peek` unplanted; (5) renders `adv_libc`) and at walker VM_SPAN (REFUSED naming `peek` through D1's routed
  pick; (6) renders `adv_libc`): r262 ran both, loud. G2 ONLY.
  (7) the per-scope key not consulted: the deny sweep moves (the tip under the key vs the base). On shape (iii) that
  sweep is GREEN unplanted (R4P-U3; r263's "pre-red" was the literal phase change, F89), so the net can fail.
  (8) the entry guard dropped: it MOVES corpus bytes (the guard is text) but no corpus answer can tell (every compiled
  VM span enters at c <= lim_ = n). (9) the miss written `n` instead of `n - end_back`; (10) `end_back` ignored: these
  DO NOT move corpus bytes (r263 F92: every VM span states end_back 0 and the arm folds it, so `n - end_back` and `n`
  are one text). NET for (8)-(10): G2's c = n + 1 / end_back 1 family and the D27 oracle. G2 ONLY for (9), (10).
  (11) "`n - end_back - c` computed before the guard": DROPPED, an EQUIVALENT MUTANT (r262 F69 (c)).
  (12) `n` = `lim_ + 1` (pcrec): the `adv-bound` lever's ENTRY/EXIT test on `[^\n]*x --engine=vm` (aborts, rc 134;
  r262 and r263 ran it).
  (13) the art facts dropped from `adv_libc_arm` (F61): the mark then writes no `<string.h>` and the stamp reads
  "none", so the STANDALONE compile of the movers FAILS under `-Werror=implicit-function-declaration` (R4P-U3:
  `[^\n]*` at `--engine=vm`, gcc-16, rc 1; the flag is what makes it fail on gcc 13 too, F92). (13b) RE-STATED for the
  one writer: the mark's record dropped (the mark writes the line but does not record it): pcrec's art-end assertion
  fails the compile of `[^\n]*` at `--engine=vm` ("... neither the prologue nor the target-headers mark included";
  R4P-U3, loud).
  (14) `K-vmspan`'s hook test dropped (F62): G2's new counted-VM-span cases REFUSE, one-call AND two-call, for
  `count`, `result_decl`, `on_miss`, `note` (R4P-U3, f62_matrix.out; `moved` is refused unplanted too and is not a
  case, F91). G2 ONLY: no corpus site states one of them with count_by_caller 0.
  `SF_REVERSE` dropped from D1: UNBOUND until a reverse site enters slot FIND, filed at U6c.
  Sabotage rows touching the site: S680 (`vm_span_advance`'s `.span =` line, re-anchored), S706/S707/S710 (the lazy
  cap), S684 (VMSTRIDE's pinned render must not move). REGISTER: row 47 (a meaning step: not a layout event; NOT
  met); row 13 ([VMREC]) NOT CARRIED (U3's hunk states facts on the VMSPAN site, FU-1's widening, not [VMREC]'s
  representation); A-SKIP's [OPT-NEG] trigger FIRES: "the area's next step is NOT carryable yet: its prerequisites
  P-b and [VMREC] step (b) are unmet"; H-ABI/H-COUNTS FIRE (program bytes, (B) re-pin); the ADDED sites (the mark's
  record and the re-stated assertion; Departures, F102).
- U4 THE REGIME ROWS ([MEMFN-REGIME]'s first instance; a caller-named regime only, D186 add. 3; CHOICE). `PAIR-r` and
  `V1-r` before `R7w`;
  the NEW `fd_form` value `FF_PAIR_SHOT` (PAIR-r's pick and renderer key: `ff_name`, `wf_wsearch` -> PAIR,
  `wf_support`; F64) in the same change as the pair renderers, so PAIR is narrowed by the renderable set and the PAIR
  row is UNCHANGED; the `SF_STOP_SPARSE` fact in `mass_facts(q, rate, X)`, BOTH branches of `fd_find` (F63);
  `kit_pos_cube`; renderer rows `RB_ADV_PAIR`, `RB_ADV_V1`, `RB_ST_PAIR` (the E-stmt pair for FIND sites; the two pair
  rows keyed `FF_PAIR_SHOT`) and their routed-only arms `adv_pair_arm`, `adv_v1_arm`, `find_pair_arm` (each recording
  its art facts, F61); the V1 and PAIR_SHOT support rows + their stream_support.tsv pins (F68); the SWAR word-mask
  writer generalised from vrun.c's `mfind_mask` (byte identity under `pcrec-harness --harness=mfind`, all three
  `mfind-*` hashes; F67); denies `fd-pair-r`, `fd-v1-r` (classed at landing; F83). The two rows sit before `R7w`,
  BEFORE the PRES and STAY rows, so `mf_class.pres_row`/`pres_led` indices SHIFT: an `MF_CLASS_V` step by precedent
  (memfn.h's steps 6, 7, 8, 10: "R3a, R3b and R4 left the listing ahead of the PRES rows, so pres_row/pres_led's
  indices moved"), booked in Q-5, and the listing's STAY-row indices shift too. `pres_row` readers re-pinned in the
  change (grep of `pres_row|pres_led`, r260 F39): src/gen/memfn_sites.c, memfn/tests/g2/g2_pres_gen.c, g2_pres.h,
  g2_pctx_gen.c (R-55 LC-1b's family), tests/mech/sabotages/S1122_pres-p0-pred-false.sh, memfn/src/finder.c's own
  readers; the `mf_finder_rows` readers (d27_frame.c, arm_fixtures.c, g2_win_gen.c) re-pinned for the listing. H5's
  spec hunk and, SEPARATELY, its PF comment hunk (scaffolding: an abi event under D207/D76, its readers by grep).
  finder_history.md logs PAIR-r, V1-r and the new value (F64).
  CELLS (r260 F48; r262 F71), per cell the engine, the site and its X: at U4 the admitted ADVANCE scope is `K-vmspan`
  only, so U4 reaches a cell only through an uncounted stride-1 VM span whose X PAIR-r (|X| 2) or V1-r (a one-bit
  cube, or the complement of one byte) admits. qs at `--engine=vm` (`"[^"\n]*"`'s span, X = EXIT {",\n}: PAIR-r) is
  REACHED and is U4's ONE timed cell. slp at `--engine=vm`: NO CELL REACHED (its spans' STAY is `\s`, X = EXIT is 250
  bytes: neither row holds). at at `--engine=vm`: NO CELL REACHED (X = {9-13, 32}, 6 bytes, not a cube). The composer
  FIND sites with a two-member stop (`find_pair_arm`): no bench cell is named for them, reported as such. At the
  DEFAULT engine qs, slp and at are forward DFA STAY sites (U5's), hb is an EDGE site and counted at `--engine=vm`, qd
  and js have no kit site. So U4's verdict is the `--engine=vm` compile of qs (named as such: G1's default artifact is
  NOT what it times), the SHORT regime has NO U4 cell, and every cell reached by nothing (slp, at, hb, qd) is reported
  "NO CELL REACHED", an outcome of its own, distinct from the reducer's V4 STOP; U4's default-artifact effect waits for
  U5's admission (its trigger) or an EDGE counted form. js stays the walk (three members).
  GATE: verdict per H6 on qs, with `--analysis` (the only arm in which the rows fire, D186 add. 3) and without it (must
  equal BASE: the blind walk); the NARROWING sweep (the tip against the tip with
  the U4 rows removed, the whole corpus, every stream: 0 movers on every row PAIR decides today) with its HAZARD
  control (the pair rows keyed `FF_PAIR`: must MOVE) and its REACH control (PAIR never holds: must move the rows PAIR
  decides), EACH CONTROL's COUNT COMPARED WITH ITS LAST KNOWN VALUE BEFORE THE NARROWING's 0 IS READ (r263 F98, lesson
  2; a control below its last known count is a RED, not a pass): reach 143 c-default + 143 facts (r262, r263, R4P-U4),
  hazard rows TOUCHED 369 c-default / 971 c-vm / 293 facts (R4P-U4, movers + asymmetric; r263's split 299 / 594
  before the one include writer); the sweeps run on shape (iii), the adopted shape; PAIR-r's REACH witness and its `PAIR_NEVER`-shaped control (F63, "THE REGIME FACT"); the window
  reply comparison and Table E's row unchanged with and without `--analysis`, and rc 0 + a standalone compile of every
  such artifact at both engines (F66's check, F99; witnesses `[ab]` `--engine=vm`, `.*[xy]` default); the NAMED
  fact's net (qs at `--engine=vm` under `--analysis=default` and under a utf8-only bundle: each = the blind compile;
  F96) and its threshold-free kit unit case (F100); `find_pair_arm`'s per-hook G2/unit cases (F99); G2's two-member, cube and
  not-in-one families against the D27 oracle; H9's readers; reach `--born` for the new arms and rows.
  PLANTS (r260 F51, MEASURE-12; r262 F74): the regime condition dropped (rows fire by shape: emit_sweep moves at
  `--engine=vm` on `"[^"\n]*"`, the base-compilable witness); the sign polarity inverted (G2's cube family; no
  uncounted stride-1 sign span exists in the corpus, G2 only); V1's ctzll/clzll swapped by direction (no reverse site
  is admitted before U6c: G2 only); PAIR's lower-frontier rule `<=`/`<` swapped (G2's two-member family); a pair
  renderer row keyed `FF_PAIR` instead of `FF_PAIR_SHOT` (composer two-member FIND sites decide PAIR by shape under no
  regime: the narrowing sweep MOVES, the default compile; the hazard control, R4P-U4: 369 / 971 / 293 rows touched);
  "`named` from the chain, not the answering link" (rev 3's definition; NET: qs `--engine=vm` under
  `--analysis=default` and under the utf8-only bundle must equal the blind compile; R4P-U4: both MOVE under the plant,
  F96); "`named` ignored" (NET: the threshold-free kit unit case; the corpus net exists only while the threshold
  exceeds qs's blind X mass, F100); PAIR-r never holds (the PAIR-r reach control). DROPPED (r263 F97): "a threshold
  read from the uniform mass", an equivalent mutant under the named gate (THE REGIME FACT). REGISTER: rows 31/32 NOT met (no row reads `cand_ppm_*`; the regime fact reads the handed rates through
  `kit_mass`, row 31's WHERE); H-SITES NOT met (no new site); H5's noted-deviation row PROPOSED (register);
  [MEMFN-PAIRSTOP] (below).
- U5 THE STAY EXIT FORM (FU-1's STAY event; DIS-6's trigger; DEFERRED). PCREC (OUT of the hold by D212 add. 4, as
  U3's): forward
  `stay_advance` states `s`, `n` = `subject_length` and `end_back` per the view TOGETHER (the scoped meaning). THE
  INCLUDE's WRITER ON THE DFA PATH needs NO hunk of U5's own (r263 F94): U3 lands the ONE writer for both engines, the
  target-headers mark with the re-stated art-end assertion (U3 PCREC; Q-12 RULED, its landing moved to U3, Q-15); U5's
  DFA STAY form's art fact is written by it as U3's VMSPAN fact is (the mark renders after the last emit, so the DFA
  prologue preceding every body and every stay ask does not matter). KIT:
  scope row `K-stayfwd` with key `fd-scope-stay`; D1 then picks LIBC on |EXIT| 1 (and U4's rows on |EXIT| 2/cube where
  a regime is stated). The site is in slot STAY (the admission, at the ask) AND slot FIND (the form, at the define):
  `fd_scope`'s slot SET. DIS-6 reading C: `mf_class.reads_member` (an `MF_CLASS_V` step), and `emit_machine_tables`
  emits `stay<K>` only where it is 1. TRIGGER (D77): a measured cell where a forward STAY site with |EXIT| 1 carries
  the cost. Population: 7 forward + 19 anchored |EXIT| 1 tables (N1); witness `a(?:$|.)*` (N8, a VIEW site entered at
  c = n); no bench cell is named yet. The `adv-bound` plant `end_back` 0 on a view site binds here (N8). READERS of a
  dropped table (the note's DIS-6 list): run_codegen_tests.sh's stay-table assertions, run_thread_tests.sh TS-2,
  run_bench.sh THROUGHPUT (e), site_manifest STAY, the mech `mlinediff` arm, the adv-stay-* pins.
- U6 THE PRIMING WALK ([PRIME-SPAN]; `prime-span-in-unit`; R-51's two loops). THREE STEPS, in order (Q-M1):
  - U6a THE CENSUS (pcrec's, main's lane; FIRST; its report is U6's GATE: no wiring builds before it REPORTS). (1)
    THE GENERAL CASE: which walks step a run of one byte class, and which this design covers: the forward and
    reverse/landing DFA scans (STAY sites: U1 admission; forward forms U5; reverse and landmark: none, H7); the VM's
    loops (VMSPAN: U3; VMSTRIDE, counted spans: the walk); the priming sync scans (U6b/U6c); the priming ROW WALK and
    the capped trailing-run counter (a table chain, not a search: pcrec's Q-3; a REVERSE CAPPED ADVANCE is not in the
    kit's vocabulary, its trigger the census showing one). (2) THE CENSUS over the .rxt corpus (`--list-source`, `-p rx
    --features all`, default engine) and the bench roster's patterns: artifacts holding a priming walk (the two sync
    spellings, per artifact), and the run lengths real subjects reach in the sync scan and the row walk (an
    instrumented artifact; Linux, on the bench capability subjects, a job), with the N4 subject's generator committed.
    Instruments committed; populations counted by script (K35).
  - U6b THE DELEGATION (a BYTE-MOVING REFACTOR: answer identity + (B) re-pin; NO options row: its OFF arm is the
    TWO-TREE arm A, U6b's base tree, under memfn/CLAUDE.md's deny rule as settled by main 2026-12-20, kit commit
    d3e03226d: "an answer- and speed-neutral change by construction gets a test-only OFF arm"; if its timing leg ever
    shows a slower cell, it gets a key then; r262 F77, H9). The PRIMESYNC builder delegates both sync
    loops through `pcrec_memfn_advance_site` (walker PRIME, `MF_SITE_ABI` step; NO bound hooks yet: no form reads them
    before U6c, and the scoped meaning keeps `more` the range); no scope row admits PRIME until U6c, so the kit renders
    `generic`'s `while ((more) && (member)) {\n step;\n}` in place of today's one-line loop: PROGRAM bytes move on every
    primed artifact. The manifest row PRIMESYNC `pending` -> `delegated` (site_manifest_check.py rule 2;
    C17_ROW_FLOOR stays 16); roadmap H-SITES' declared extension shape governs it (one `DELEG_SITE` row, one manifest
    row, one c4_allowlist row); the C12 ceiling row for src/gen/emit_dfa.c `walk-stmt` (count 2) in
    tests/memfn/c12_ceilings.tsv is DELETED, or its count lowered to 1 if only one loop delegates (R-51's REPLACE, R-51
    amendment 1; r260 F56). search_vocab.tsv's `table-walk walk-stmt` line is the VOCABULARY regex C12 and C17 read and
    is NOT touched. GATE: answer identity over the lookaround corpus and product_walk.rxt; emit_sweep's (B) re-pin; a
    TIMING leg against TODAY (arm A = U6b's base tree, arm B = U6b; one binary per arm; the V1 emit diff naming only the
    sync loops). PLANTS (r260 F31; each witnessed on product_walk.rxt's four `prime=sync` patterns, exhaustive pools,
    answer hash vs base): (a) the bound dropped on the delegated FORWARD priming's reverse sync (reads below `low`):
    answer-equivalent on every witness (reading below `low` is in-bounds and row-irrelevant), so its NET is
    AddressSanitizer with EXACT-SIZE heap subjects (`make asan`'s generated-code axis over product_walk.rxt with
    unpadded subjects; the forward case only, at low == 0), named as the plant's only net: EXACT under ASan only (r262
    MEASURE: 5 fail under ASan, 0 without, product_walk.rxt through the real harness); (b) STAY/EXIT swapped (caught
    on all four patterns; r262 MEASURE: 23 failing cases); (c) the direction reversed: routed to
    `(?<=[0-9]{2}|[a-z]x)!`, "the one two-class pattern that catches it" holding for r260's plant SHAPE only (r262
    MEASURE's own direction-reversed plant fails on three patterns); (d) PINNED by polarity: `low + 1` forward and
    `high - 1` reverse (the caught polarity per direction: "+1 forward, -1 reverse"), where "off by one" means the
    BOUND'S DEFINITION moves (`low`/`high` as the delegated loop's bound), not a loop-test-only edit, which this net
    does not catch (r262 F31 nits). The anchored rows S4031, S4466, S4091, S4092, S4463, S4464/S4465: re-run,
    re-anchored where U6b moves their text. (`floor` = `low` off by one is NOT a U6b plant: nothing reads `floor` at
    U6b; it moves to U6c.)
  - U6c THE CHOICE: PCREC (HELD, by MAIN's ruling, r263 mid-round: "U6c's bound statement stays HELD"; D212 add. 4
    does not cover it; main takes it to the owner) states the bound (forward priming's reverse sync: `s`, `floor` = `low`; reverse priming's
    forward sync: `s`, `n` = `high`, `end_back` 0); scope row `K-prime` (key `fd-scope-prime`) admits walker PRIME to
    slot FIND both directions; the reverse rows USE `floor` on ADVANCE (fields.def's `floor` doc amended, F28).
    TWO forms then fire, not one (r262 F78; rev 2's "U6c via V1-r only" was FALSE): (i) D1 BY SHAPE, on the DEFAULT
    compile: reverse priming's FORWARD sync states `s`, `n` = `high` (D1's ADVANCE uses) and no `SF_REVERSE` (it is a
    forward scan, emit_dfa.c), so where its sync set's EXIT is one byte D1 decides LIBC (`memchr` over [c, high)) with
    no regime; its reach is SUSPECTED until U6a's census counts the reverse-primed artifacts whose forward sync has a
    one-byte EXIT (the census's own row, added here); (ii) `V1-r`'s not-in-one form on forward priming's REVERSE sync
    where STAY is one byte AND a regime is stated (no PRIME-specific row). So `fd-scope-prime` turns off D1, PAIR-r and
    V1-r on PRIME sites, and its class is CALLER-FACING when (i) reaches (a byte-moving default), INTERNAL only if U6a's
    census finds (i) unreached (H9). By default (D186 add. 3) (ii) does not fire, and N4 says the kit's part is 14 %
    of the loss: the rest is pcrec's row walk (Q-3). U6c stays NOT READY (r262). PLANTS here: `SF_REVERSE` dropped from
    D1 and PAIR-r (a reverse PRIME
    site with a one- or two-byte EXIT decides D1 or PAIR-r: a forward form on a reverse site, G2's reverse PRIME family;
    the real reverse hazard r262 F65 named, which replaces rev 2's unreachable PAIR witness); `floor` off by one (the
    `adv-bound` lever on `(?<!x{300})c+` under `--analysis`). CONDITIONAL on U4.
- U7 SIMD-LAYER FORMS (optional, last; D210; KIT-EXEMPT, CONFIRMED by main 2026-12-20: "with no pcrec hunk, add. 4's
  'not covered' binds pcrec hunks only, and U7 sits under -fmemfn-simd, so D210 applies"; r263 F103). vany.c's `mf_kernel_find_any` as the SIMD form of PAIR under
  `-fmemfn-simd`; reported against pcrec's scalar artifact only; it ROUTES vany.c, so register row 51 is MET and closes
  with it, and [MEMFN-PAIRSIMD] closes with its scalar-beating measurement. Register row 44 is MET here (the first
  SIMD-layer form that changes a spelling table).
- NOT SCHEDULED: [OPT-3-RUNEND] (a); the pcrec rows Q-2 and Q-4 (HELD, Q-M2); EDGE's scope row (a counted form).

FOLD / SUPERSEDE (R-53 asks; closing rows is main's): [MEMFN-PAIRSTOP]: its charter ("ANY TWO-BYTE SET AT ANY WINDOW
POSITION", priced in the stop choice) is MET by PAIR at window sites (finder.c "any two bytes"); its open half is
D176's PRICING (the Q1/Q3 cards, [MEASURE-SET]), independent of U4. [MEMFN-PAIRSIMD]: SUPERSEDED INTO U7.

## Register rows (the note's dispositions, carried per unit; r260 F58)

| row | the note's disposition | met at | here |
|---|---|---|---|
| 52 | RIDES with RM-5; ride-along at RM-1 | U1 | CARRIED (byte-identical; four sites, :604 left with its reason) |
| 47 (second clause: next `MF_SITE_ABI` layout event) | NOT CARRIED unless the kit rides it | U1 (layout, 32) | NOT CARRIED, trigger kept (LC-1a's disposition); [FLAG-DEMOTE] landed 2026-12-16; channel [ARV-10-ONE-DENY]. U2/U6b's VALUE steps and U3's MEANING step are not layout events: not met |
| 48 | NOT CARRIED unless a hook is added | none | NOT met: no hook added |
| 37 (`fd_pres` implement-then-replace, ARV-18) | NOT CARRIED (R-54/R-53 touch slot FIND, not PRES) | U1 (a third slot entry) | NOT CARRIED, re-grounded: U1's slot entry `fd_admit` is a `kit_walk` over `fd_table` (T-FIND's shape, `fd_decide`), NOT a copy of `fd_pres`'s chain, so it adds no second member to the row's implement-then-replace set; `fd_pres` itself is untouched |
| 33 | NOT CARRIED (no arm added) | U3, U4 (routed-only arms) | met at U3: the arms sit in the arm table's routed-only slot; `select_arm`'s E_STMT hard-code is unchanged (the frame stays E-stmt), so the retiring trigger is NOT carried; the kit's call |
| 13 ([VMREC]) | NOT CARRIED: FU-1's VMSPAN widening states facts on the site | U3 | NOT CARRIED (U3 states `n`/`end_back` on the VMSPAN site; [VMREC]'s representation untouched) |
| 44 | MEETS the row at the first SIMD-layer form that changes a spelling table | U7 | MET at U7 |
| 7a | CONDITIONAL on a decision stamp | none | NOT met |
| 8 | NOT MET (no public bit) | none | NOT met |
| 21 | CONDITIONAL on U-2 | none | NOT met (U-e's trigger) |
| 31/32 | corrected first if a k = 1 form reads `cand_ppm_*` | U4 | NOT met: `SF_STOP_SPARSE` reads the handed rates through `kit_mass` (row 31's WHERE, `mass_facts`), never `cand_ppm_*` |
| 49 | NOT CARRIED (a new entry id) | none | NOT CARRIED, NOT MET (r262 F79; rev 2's "MET" contradicted the register): the row's event is "a measured library-size or link cost" (architecture.md's register), and a new `entries[]` id or an ADVANCE shape in formhash.c (U3/U4's cards, r260 F49) measures no size or link cost. The cards are carried under their own card ver (Measurement plan), not as this row's event |
| 50 | met by a new G2 reference or re-link | U3 (the D27 forms oracle) | MET where G2 links memfn/tests/g2/forms_oracle as its reference: the kit's call |
| 51 | met by routing vany.c | U7 | MET and closed at U7 |
| SP-1 (the note's proposed row: one stop predicate for every state with an in-loop action) | open | none | PROPOSED, OPEN, NOT MET at these units (r262 F80: rev 2 mislabelled it "the cap's home" and withdrew it with no Departure); trigger the note's (H3); the cap's home is DIS-3's, independent of it |
| SP-2 (the note's proposed row: "byte-class" re-keyed) | H5's | U4 | H5 takes SP-2's alternative: a NOTED DEVIATION row is PROPOSED here, WHERE: match_api.md's `byte-class` value and pcrec's PF stamp; retiring trigger: the next caller-facing stamp revision ([FLAG-DEMOTE]'s successor row or a D195 class change) |
| SP-3 (the note's proposed row: one find describer for set terms, S10/S11: a k-term form goes through ONE existing describer, never a fourth) | open | none | PROPOSED, OPEN, NOT MET at these units (r262 F80: rev 2 called it "k >= 2" and withdrew it with no Departure); its event is R-53 k >= 2's (or [CAND-SPAN]'s) first product form (U-g) |
| roadmap A-SKIP | per trigger; next step not carryable | U3 ([OPT-NEG] fires), U5 | FIRES; NOT CARRIED (P-b, [VMREC] (b) unmet) |
| roadmap A-PLAN | FIRES; C NOT CARRIED | U1 | NOT CARRIED |
| roadmap A-KIND, SP-4 | not carried under DIS-5 | none | NOT carried |
| roadmap A-REV | NOT CARRIED; R28' must not rise | U1, U5, U6b | NOT CARRIED; no new walk spelling outside the kind's entry |
| roadmap A-DFATOP | fires at [OPT-3-RUNEND] (a) | none | NOT met |
| roadmap H-SITES | with S15's row when [PRIME-SPAN] is taken | U6b | MET: the declared extension shape |
| roadmap H-ABI, H-COUNTS | FIRE at each byte-moving landing | U2-U6 | FIRE ((B) re-pins under D207); U4's PF comment hunk is an abi event (scaffolding) |

## Measurement plan

THE RULE: flipcand_design.md's VERDICT RULE table, verbatim (THE STATISTIC: five runs, MED = x[2], IQR = x[3] - x[1];
CELL OUTCOME 1-4 with the A/A pair and the single re-run; REGIME VERDICT; V1-V4). Its reducer is prototyped and
drilled: spansdes2_evidence/linux/verdict_reduce.py (r260 MEASURE: rule logic faithful on 20 constructed outcomes).
THE REDUCER CONTRACT (r262 F73: rev 2's said three different run counts for instructions:u, named a nonexistent import
and accepted an ignored `--answers`). ONE run count: every (cell, arm) gets FIVE `perf stat -e cycles:u,instructions:u`
runs, and each run yields TWO rows, one per metric (`metric` = `cycles` and `instructions`), so the reducer keys a cell
by (cell, metric): five values per (cell, metric, arm). The verdict reads the `cycles` rows (the VERDICT RULE); the
`instructions` rows are the population's second metric (MED of five, every ratio above 1.000 listed, flipcand). The
reducer's own header ("`instructions` (a population cell: one run)") is CHANGED to that by the first timed lane, and
its run-count check becomes "5 per (cell, metric, arm)". The A/A re-run is decided by the reducer's EXISTING
function `cell_outcome(r1, r2)` (spansdes2_evidence/linux/verdict_reduce.py; it returns `RERUN` where rule 1 owes a
round 2), IMPORTED by the job; the module today calls `main()` at import, so the first timed lane adds an
`if __name__ == "__main__":` guard (there is no `rule1`). `--answers` is MANDATORY and READ: a RED answer log is part
of the verdict line. ITS INPUT CHECKS (r260 F50), each with a DRILL ROW the first timed lane runs on constructed
runs.tsv files: (d1) a (cell, metric, arm) with 4 or 6 runs: REJECTED, named; (d2) an empty runs.tsv: REJECTED (no "V4
STOP" from a job that wrote nothing); (d3) a round 2 missing any of A, A2, B: a named error, no traceback; (d4) an
answers log with one RED line: the verdict line carries RED; (d5) a cell the unit names that has NO emit-diff line: the
outcome line NO CELL REACHED, never V4 and never "V3 PASS" (r262 MEASURE drilled rev 2's reducer printing V3 PASS
there); (d6) round 1 is printed whenever round 2 is used. THE CELL MAP (r263 F95: runs.tsv keys by cell, the emit diff
by pattern-id, and a NO CELL REACHED cell appears in neither, so d5 had no input): the job's INPUT is a committed
`cells.tsv`, one row per (cell, subject) with columns `cell`, `pattern`, `engine`, `subjects`, `regime`, `unit`
(U3's short cells are one pattern on two subjects: two rows, one cell id each); the reducer reads it FIRST, joins
runs.tsv by `cell` and the emit diff by `pattern`; a listed cell with no emit-diff line is NO CELL REACHED and is
EXCLUDED from the regime aggregation; the unit line prints "n of m cells reached". The A-vs-BASE check under
`--analysis` compares against BASE compiled with the SAME bundle (the findings stamp is part of the artifact, r263 F95). The checks are the first timed lane's to build; the
CONTRACT is this text's.

THE JOB (each timed unit's build lane writes the job file; main queues; `NNN` is main's number). It is a REWRITE, not
spanspike's `150-kit-spanspike-timing` with changes (r260 F49); what it adds over the spike's job.py:

| item | the spike's job | this job |
|---|---|---|
| arms | `xform.py` over committed `src/*.c` | each cell's PATTERN compiled per arm by the unit's binary: `build/pcrec -p rx --features all [--engine=E] [--memfn=no-KEY] -o $OUT/<cell>.<arm>.c --pattern P`, the engine E PER CELL from its row (U3: default; U4: `--engine=vm`) |
| runs | 3 reps x 50 ms, one `perf stat` per (cell, arm) | five `perf stat -e cycles:u,instructions:u` runs per (cell, arm), `taskset -c 7`, ROUND-ROBIN across arms per run index (A, A2, B, A, A2, B, ...; the spike's drift rule); each run writes one row per metric (F73) |
| value | wide TSV `cells_<machine>.tsv` | `runs.tsv` (round, cell, regime, metric, arm, run, value[, layer]), value PER PASS, `passes` calibrated ONCE per cell on arm A and FIXED across arms |
| A/A re-run | none | NOT decided in the job: the job writes round 1, the REDUCER (imported: `verdict_reduce.cell_outcome(r1, None)` returning `RERUN`, behind the module's new `__main__` guard; F73) names the cells owed a round 2, the job runs them; one implementation of rule 1 |
| cell map | none | `cells.tsv` (cell, pattern, engine, subjects, regime, unit), committed with the job; the reducer's first input (F95) |
| emit diff | none | `emit_diff.tsv`: `<pattern-id>\t<named|outside>`, produced by a per-SITE diff keyed by the kit's site ids from an `MF_TRACE` build of each arm (a cell is `named` iff every differing site is one the unit's scope row admits); arm A IS today's bytes by the per-scope key, so no cell is mislabelled by an unrelated deny (r260 MEASURE-3) |
| answers | none | the answer log: match count and span hash per subject, every arm against arm A |
| subjects | gen_subjects.c's four files, `subjects.sha256` | + the 20-byte-line synthetic and 512-byte chunks (a chunk mode added to drv.c: one `rx_search` per chunk) for U3, flipcand's five regime generators for U2/U3, the N4 subject (U6a), the bench's lookflip subjects (U6b): each GENERATOR committed with the first unit that times it, its sha pinned |
| trees | one tree | `SPANS_TREE` (the tip) and, for U6b, `SPANS_BASE_TREE` (its base), each built in its own worktree |

Declarations kept: `TIMING; idle-ok; cap 3600; est 900; patience none`; under `scripts/boxlock run`, in a timing
window. The verdict line: `python3 -I <reducer> $OUT/runs.tsv --cells $OUT/cells.tsv --emit-diff $OUT/emit_diff.tsv --answers
$OUT/answers.log`.

REGIMES (H6): LONG (lar, pwd), SHORT (js, slp, at, dw), MID (qs), flipcand's five (rare, dense, LIT, RANDOM-LIKE,
512-byte chunks), the bench cells; per unit: U2 flipcand's E population; U3 lar on `t-hyb-logline-16k`, pwd on
`t-evil-match-60k` (both default engine), `(?m)^(.*)$` (default engine, `--features all`; r263 F93) and `[^\n]*\n`
(`--engine=vm`) on 512-byte
chunks and a 20-byte-line synthetic (r262 F72); U4 qs at `--engine=vm`,
with and without `--analysis`; slp, at, hb and qd reported NO CELL REACHED (r262 F71: slp's X is 250 bytes, at's is 6
bytes and not a cube; the short regime has no U4 cell); U6b the N4 subject and the bench's
lookflip subjects.

VECTORSCAN (G2's report): the inference rule spanspike's "Scaled" paragraph used (pcrec ns x ratio / vectorscan ns,
from a named pcrec-bench capability run's cell), stated with its source run and the binary caveat (G2); no new bench
run is owed by this design.

THE CARDS (D176; r260 F49, MEASURE-8). Each NEW routed method adds its card to memfn/data/cards/kit-grid.tsv under a
NEW card ver (ver 3 is closed). formhash.c gains an ADVANCE SHAPE (the run-from-c frame: `c` the cursor, `n`, the STAY
term) and NEW `entries[]` ids, each with its `kit:form.<id>` dep: `adv-libc` (U3; {\n}), `adv-pair` ({",\n}, {",'}),
`adv-v1-sign`, `adv-v1-notin` (U4; both directions). The quantity and estimator are the `span_*` family's (cards.py
`aa-cell`, 5 launches, the median of per-launch slopes over run lengths), the subject a run of STAY bytes of length L
ending in one EXIT byte, L over 1..4096 geometric; the runner is cards.py with a `--shape advance` argument, a Linux
leg of each timed unit (its exact command list written by the unit's lane). No spike kernel.

LINUX LEGS (exact commands; `<u>` = u2 | u3 | u4 | u6b; `<tip>` the unit's tip):

      cd /home/pcrec/projects/pcrec
      git fetch origin lane/spans-<u> && git worktree add worktrees/spans-<u> <tip>
      scripts/boxlock run -- make -C worktrees/spans-<u> -j16 build/pcrec
      scripts/boxqueue add --name NNN-kit-spans-<u>-timing
      worktrees/spans-<u>/docs/dev/lanes/spans_<u>_evidence/linux/NNN-kit-spans-<u>-timing
      # its header sets SPANS_TREE (and, U6b, SPANS_BASE_TREE); the verdict:
      python3 -I worktrees/spans-<u>/docs/dev/lanes/spansdes2_evidence/linux/verdict_reduce.py \
          worktrees/spans-<u>/build/spans-<u>/out/runs.tsv \
          --cells worktrees/spans-<u>/build/spans-<u>/out/cells.tsv --emit-diff
          worktrees/spans-<u>/build/spans-<u>/out/emit_diff.tsv \
          --answers worktrees/spans-<u>/build/spans-<u>/out/answers.log

U1: none (byte identity). U2: flipcand's unit-6 E job (main's), whose output feeds the same reducer (its runs.tsv
format confirmed against the reducer's input checks when main writes it).

## Questions for main and the owner

- Q-1 (OWNER; CLOSED 2026-12-20: "spans-rate-source: agree B", D186 add. 3; rev 3 adopts (B) as ruled: only a
  caller-named `--analysis` bundle states a regime for PAIR-r, V1-r and `SF_STOP_SPARSE`; a blind or NONE compile
  keeps the walk; the known loss cells stay reported; D186 add. 2's default still governs every other choice row. The
  question as asked is kept as the record:) WHICH RATE MAY A REGIME ROW READ? THE QUESTION: for a stop set of two
  bytes, or a
  byte range, the kit has search forms that win when the stops are rare and lose when they are common. Two rulings
  pull different ways. The walk ruling: your words were "use the walk when the subject is not known" (D169 addendum);
  the record's Ruling sentence states it as "V1 or a wider mask form is chosen only where a measured or caller-stated
  regime says the stops are sparse or irregular". The rate-source ruling (D186 add. 2, your words): "I'd say if no
  analysis is provided, use the default", and "The default is by encoding as well"; and on UTF-8 ([UTF8-RATE],
  `utf8-weighting`), structure reaches the kit "only through the frequency table". RUN EXAMPLE (holding the form fixed:
  the plain two-`memchr` composite, the spike's arm M, Linux): `(["'])(?:(?!\1)[^\\]|\\.)*\1` (quoted-delim) stops at
  `"` or `'`: the shipped table says 1 byte in 219; the form runs x0.542 of today. `"[^"\n]*"` (qs) stops at `"` or
  newline: the table says 1 in 75, the real runs (inside quotes) are about 9 bytes; the form runs x1.079 (slower).
  (PAIR's own leapfrog is unmeasured; U4 measures it.) OPTIONS: (A) the shipped default prior counts as the regime on a
  blind compile (D186 add. 2 as written); qs-shaped sites can lose and go to you first (`flip-recovery-bar`); under
  `-e utf8` today NONE answers and no row fires, which [UTF8-RATE]'s table changes when it ships. (B) only a
  caller-named `--analysis` bundle counts; this NARROWS D186 add. 2 for these rows; by default the walk stays and C1's
  two cells stay reported losses (D210). LEANING: (B), because qs shows an authored table misleading on structure; but
  (A) is your later ruling as written, so the kit asks rather than narrows. The threshold: the spike's crossover is a
  Mac-only band from two sources (the kernel bench `xover.c`, whose L is the MEAN of geometric runs: 24-32 bytes, mass
  1/L = 31,250-41,700 ppm; and the in-situ median run 16-32, mass by median = mean x ln 2: 21,700-43,300 ppm; r260
  F59); on Linux the crossover is 1-2 on non-periodic runs. It is UNMEASURED for the verdict box, so U4's Linux verdict
  sets it, never these numbers.
- Q-2 (MAIN; PCREC ROW, HELD under D212 add. 1, Q-M2) THE HYBRID's `[^\n]` LABEL STATE (U-d; lossread C4's F4):
  `rx_s53` in logparse's hybrid prefilter steps `[^\n]` with no stay site. A pcrec row: give the label representation
  a STAY site. TRIGGER: U3's verdict and the owner's exception to the hold, carried by main (Q-M2; r262 F81). No kit
  unit needs it to land; G2's vectorscan target
  does.
- Q-3 (MAIN) THE PRIMING ROW-WALK JUMP (U6's pcrec half; excepted with [PRIME-SPAN] by `prime-span-in-unit`): N4
  measured it at x0.516 alone (76.7 % of the loss). LEANING: main designs it AFTER U6a's census (Q-M1), as its own axis
  (its own arm: not inside U6b's or U6c's deny).
- Q-4 (MAIN; PCREC ROW, HELD, Q-M2) THE VM CLASS TEST AS A TABLE (spanspike's Tb): the clean witnesses are cells with no
  F4: dw t-1m:bench x0.875 (B), pwd x0.972 (B); lar's x0.491 (B) includes a NEW skip at F4; on B slp Tb x1.036, eq
  x1.013. A pcrec T4 member row (D139 item 2). TRIGGER: the owner's exception to the hold, carried by main (Q-M2; r262
  F81).
- Q-5 (MAIN, FYI) THE SEAM STEPS: `MF_SITE_ABI` U1 32 (layout: `walker`), U2 33 (value DFA_SEED), U3 34 (meaning:
  ADVANCE's bound, scoped to a site stating `n`/`floor`; NOTHING else: rev 3's "and, F62, `count`/`result_decl`/
  `on_miss` read at define where stated on ADVANCE" is WITHDRAWN with the phase change, r263 F89, Q-9 re-ruled), U6b
  35 (value PRIME); each step re-runs the reader grep at its landing (KS2, r263 F85: two live readers); U3 also adds the public `mf_includes` bit `MF_INC_STDLIB_H` (r262 F70 OC-4;
  set only under the `adv-bound` test lever; its version step per memfn.h's own rule, named by the build);
  `MF_CLASS_V`: U4 (the `pres_row`/
  `pres_led` index shift, by precedent), U5 (`reads_member`). R-55 Asked (5)'s second half ("where does it sit against
  [FLAG-DEMOTE]"): [FLAG-DEMOTE] LANDED 2026-12-16 (5a55e750e); U1's layout step meets register row 47's layout clause:
  NOT CARRIED, trigger kept (LC-1a's disposition); the row's live channel is [ARV-10-ONE-DENY] (r260 F54).
- Q-6 (SETTLED 2026-12-20 by the owner: "spans-hold-exception: approved through u5", D212 add. 4, by message via main
  (its record: Q-14): the
  pcrec hunks of U3, U4 and U5 are OUT of the hold; NOT a build go; NOT covered: U6c's pcrec bound statement (rev 2
  read it as "inside [PRIME-SPAN]'s exception already": D212 add. 4 names it NOT covered, so it stays HELD until main
  takes it to the owner), U7, Q-2/Q-4. The question as carried is kept as the record:) THE PCREC HUNKS UNDER THE HOLD
  (r260 F52, ruled). U3 CANNOT LAND without its
  pcrec hunk (`vm_span_advance` states `n` and `end_back` through `PcrecAdvance`; the `--harness=adv-bound` bit and
  its lever wiring), and U5 cannot land without its own (`stay_advance` states `n`/`end_back`; the `stay<K>` table
  loop made conditional on `reads_member`, which moves program bytes); U6c needs PRIMESYNC's bound statement (inside
  [PRIME-SPAN]'s exception already). They are pcrec code; D212 add. 1 holds "[CLASS-RUN-SKIP]'s own units past RM-5"
  and the kit exemption covers "the kit work". So main takes the exception to the owner (Q-M2); this design does not
  schedule them. AN ARGUMENT main may carry: stating `s`/`n`/`end_back` is a STATEMENT of what pcrec's loop already
  reads, not a pattern-structural optimization (the owner's own test in `prime-span-in-unit`: "The spirit of the hold
  is to avoid structural optimizations that need predicate examples"); the optimization (the form) is the kit's.
  SEPARATELY, U4's PF comment hunk (H5: `pf_comment_memchr`, `pf_comment_bcls` read the kit's form) is SCAFFOLDING, an
  abi event under D207/D76, not a fact statement: named on its own for the same exception.
- Q-13 (KIT MANAGER; RULED: the bit, a U4 layout step; main: inside D212 add. 4) THE NAMED-REGIME FACT's HOME (D186
  add. 3's mechanism, U4): a `named` bit on the byte-rate analysis kind, stated by pcrec, read by `mass_facts` only.
  ITS DEFINITION, RULED by r263 F96 (rev 3's "set iff findings.c's chain held a caller-named bundle" is WITHDRAWN): set
  only when the block that ANSWERS byte-rate for the compile's encoding belongs to a bundle the caller named, other than
  the default prior; `--analysis=default` is not caller-named (THE NAMED-REGIME FACT, above). The rejected alternative
  stays rejected: pcrec handing NO byte-rate kind to the regime rows on a blind compile would also blind every other
  choice row that D186 add. 2 says reads the default.
- Q-7 (MAIN) THE IDENT_MEMFN CHECK: main's plan row (R3) tying emit_sweep.py's IDENT_MEMFN hand list to options.def;
  the new rows here (`stay-seed`, `fd-scope-vmspan`, `fd-pair-r`, `fd-v1-r`, `fd-scope-stay`, `fd-scope-prime`) are added
  to the hand list by each unit until it lands.
- Q-8 (KIT MANAGER; RULED, r262 F82) THE PER-SCOPE KEYS' HOME AND NAMES. RULED by the kit manager: each key on its KS2
  SCOPE ROW (`fd-scope-vmspan`, `fd-scope-stay`, `fd-scope-prime`), not a second key on D1 (`fd-d1-adv`). What r260 F47
  ruled is only "one key per widening" (D144 item 4); the keys' HOME and NAMES are Q-8's ruling, not F47's (rev 2 cited
  F47 for Q-8's choice twice: corrected). The per-key enumeration of what each turns off is in KS2 (r262 F78: from U4
  `fd-scope-vmspan` turns off PAIR-r and V1-r on VM spans too; `fd-scope-prime` turns off D1 by shape at U6c).
- Q-9 (KIT MANAGER; RULED 2026-12-20, RE-RULED by r263's Manager's ruling) THE F62 SITE FACT. No site field states
  it at the tree (the only counter site fact, `count_by_caller`, K-vmspan already requires 0; `count`, `result_decl`,
  `on_miss` are USE-phase hooks, `note`/`moved` DEFINE|USE). THE RULING's SUBSTANCE, kept: "A DEFINE-time statement
  read by the admission IS the site fact"; "G2's witness is an ADMISSION-REFUSAL witness: the counted site walks and
  its count is right"; "No new OBLIG site field and no count_by_caller value step." ITS MECHANISM, RE-RULED (r263
  F89, SHAPE (iii)): "There is NO fields.def phase change. K-vmspan's admission reads the site's DEFINE statement
  (`def`) for `count`, `result_decl` and `on_miss` directly, and a stating site walks today's arm. ... Shape (ii) is a
  special-case gate mechanism and is rejected. Shape (i) is a global meaning step and is rejected. ... Q-9's words
  'gain MF_PH_DEFINE' are WITHDRAWN." The rev 3 text that ruled "On ADVANCE, `count`, `result_decl` and `on_miss` gain
  MF_PH_DEFINE" is therefore NOT this design's: built literally it moved 5,041 rows (r263; reproduced, Premise test).
  PROTOTYPED on shape (iii) (R4P-U3, spansdes5_evidence/u3/f62_matrix.out). It no longer folds into U3's
  `MF_SITE_ABI` 34 (Q-5): the admission is U3's own scope row, no field's meaning moves. The accepted note's KS6 rule
  is a stated Departure.
- Q-10 (MAIN; SETTLED 2026-12-20, kit commit d3e03226d) memfn/CLAUDE.md's deny rule: now D195's caller-effect rule
  ("a byte-moving change that CAN BE SLOWER adds its own no-NAME row; an answer- and speed-neutral change by
  construction gets a test-only OFF arm"). U6b takes the two-tree OFF arm; a slower cell in its timing leg would give
  it a key then (H9). Nothing open.

- Q-11: not used by this design (rev 3 skipped from Q-10 to Q-12; no question was retired under that number; r263
  F94).
- Q-12 (MAIN; RULED 2026-12-20, r263 mid-round) THE INCLUDE WRITER ON THE DFA PATH. Main's words: "Q-12 CONFIRMED.
  U5's DFA-path include writer (the target-headers mark and the art_end assertion) is U5's pcrec hunk, inside D212
  add. 4." Rev 4 makes that writer the ONE writer for both engines and lands it at U3 (r263 F94; U3 PCREC); Q-15 asks
  main to confirm the move.
- Q-14 (MAIN; ANSWERED 2026-12-20) THE RECORD OF THE OWNER's TWO RULINGS: "the records now exist. origin/main
  8dacf2778 holds D212 add. 4 (c206fff4e) and D186 add. 3; cite them by number and commit" (the header cites them).
- Q-15 (MAIN) THE INCLUDE WRITER LANDS AT U3. Q-12 placed the mark + re-stated assertion in U5's pcrec hunk; rev 4
  lands it at U3 (the first unit whose kit text calls `memchr` from an ADVANCE form) as the ONE writer for both
  engines, withdrawing rev 3's VM-only prologue line (r263 F94). It is the same code under the same exception (D212
  add. 4, "approved through u5", covers U3 as it covers U5). Measured: R4P-U3's corpus movers are the same 116, all
  answer-identical and standalone-compilable; BASE artifacts do not move. LEANING: confirm.
- Q-16 (MAIN; CONFIRMED 2026-12-20) U7 AND THE HOLD (r263 F103): "U7 is CONFIRMED kit-exempt: with no pcrec hunk,
  add. 4's 'not covered' binds pcrec hunks only, and U7 sits under -fmemfn-simd, so D210 applies."
- Q-17 (MAIN, FYI; F96's reading AGREED by main 2026-12-20, "`--analysis=default` is not caller-named"; edge (c) is
  the kit's own and main may object) THE NAMED FACT's EDGES.
  (a) `--analysis=default` names the shipped prior and is NOT caller-named (ruled); (b) a caller bundle that serves
  byte-rate only for ANOTHER encoding, or that falls through to the terminal, answers from the prior: not named
  (ruled); (c) a `-I` file named `default.rxt`, resolved by `--analysis=default` before the store (the S2 stop
  precedes S3), is the CALLER's data, not the shipped prior: its answering block sets `named` (identity is the store's
  slice, not the name). (c) is the kit's reading, keeping D186 add. 3's test "a caller-named bundle" literal; main may
  rule it otherwise (then the test also compares the bundle NAME, one line).

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT. Every timed number names its box (Mac directional, Linux verdict), compiler (gcc-16
   Mac, gcc 15.2 Linux), libc (macOS vs glibc AVX2 `memchr`: the spike's memchr crossover moves from 32 (A) to 1-2 (B)
   on non-periodic runs), regime (periodic vs geometric runs, hit vs miss, whole subject vs 512-byte chunks), engine
   (PER CELL, named with the cell: U3 lar, pwd and `(?m)^(.*)$` default, `[^\n]*\n` `--engine=vm`; U4 qs `--engine=vm`;
   r262 F72), and the statistic (five runs, MED, IQR, A/A). A Mac-only crossover never
   sets a threshold. The prior's masses and the stay counts are compile-time facts, not timings. A regime that flips a
   verdict goes to the owner (V2) before any narrowing.
2. Independent control: RELEVANT. U1: today's emitted bytes (emit_sweep at both bases and the measured
   `-fno-scan-edge` floor), the arm pins, the N2 counts from the emitted transition tables, the order equivalence
   simulated against today's own algorithm. U3+: the per-scope key's OFF arm against BASE (emit_sweep: a different
   binary, today's tree); the forms against the D27 oracle (written by a blinded author from the contract text, sharing
   no code with the forms; formsdrv.c's four negative controls fail); answer identity of every mover against BASE's
   binary, AND every mover artifact compiled STANDALONE (`gcc -c`, no driver: a driver that includes headers ahead of
   the artifact hid r262 F61); the F64 narrowing sweep's 0 against its HAZARD control (must move) and its REACH
   control (PAIR never holds: must move), each control's count compared with its LAST KNOWN value before the 0
   is read (r263 F98: a control moving fewer rows than last time is a red), so the 0 is neither blind nor a dead row's (F63's PAIR-r reach witness the
   same for the new rows). The cross-hook bound: the `adv-bound` lever, entry and exit. Populations counted by scripts
   (stay_census.py,
   mfstay_count.py, the U6a census, emit_sweep's mover lists; K35). Each plant names its NET; the plants no corpus
   witness can fail are labelled "G2 only" or "ASAN only", and the unbound ones (`prefilter_owns_start`, `SF_REVERSE`)
   get witnesses before they are filed.
3. What moves when data is regenerated: RELEVANT. `S192`'s 192, `S-seed`'s 32, `KIT_COST_SPARSE_MAX` and
   `PCREC_STAY_SKIP_CAP` are labelled data (the rows' `basis`, D149; the cap a named constant labelled UNMEASURED with
   its cited allowlist entry, D211 DIS-3, listed nowhere caller-visible); a
   re-measured threshold moves PROGRAM bytes only ((B) re-pin, D207). `MF_SITE_ABI` and `MF_CLASS_V` steps are kit seam
   events, not artifact abi events; U4's PF comment hunk IS an artifact abi event (scaffolding, D76/D94: readers by
   grep). A regenerated `default` prior moves NO U4 pick (D186 add. 3: the default is not a regime for the regime
   rows); [UTF8-RATE]'s table is the first such
   event. Cards are append-only by version.

## What is deleted

- U1: `bestcnt = 191`; the three bare 4s; the second derivation of `more` (it moves into `stay_advance`); scanedge.c's
  three inline stay spellings at 459/505/586 and the unused `nx` (register row 52; :604 stays with its comment).
- U3: VMSPAN's "descriptive only" clause. U5: STAY's, and the unconditional `stay<K>` loop. U6b: the two hand sync
  loops, PRIMESYNC's `pending` row, the C12 ceiling row for emit_dfa.c `walk-stmt` in tests/memfn/c12_ceilings.tsv
  (or its count lowered to 1).
- U3/U4 (rev 4, r263): NOT ADDED: the fields.def phase change for `count`, `result_decl`, `on_miss` (Q-9 re-ruled,
  shape (iii)); U3's fifth `need_string_h` customer in `pcrec_emit_prologue` (F94: the mark is the one writer); the
  uniform-mass plant (F97); rev 3's `FD_SERVES_STAY` list of USE hooks (F84).
- U4: `mfind_mask`'s private SWAR word-mask spelling (generalised into the one mask writer; its SIMD branch and
  every form's consumer stay, F67). NOT ADDED (rev 2 proposed them; r262 withdrew them): `SF_WINDOW_STOP` (the retired
  asker fact, F64), PAIR's nofact `SF_REVERSE` (F65), the `limits.def` row and limits.md hunk for the cap (F76).
- PREVENTED by the shape (the note's entries, carried): a second finder for the class-run skip (the form is slot FIND's
  row set); a pcrec `memchr2`/`memchr3` row or stamp; a second complement home (kit_pos.c's `kit_pos_exit` only); a
  second home for a two-member one-position find beside PAIR (F19); a second resumable-find form beside `mfind_text`
  (F20); a second one-member inline finder beside FF_MFIND (D197); a per-consumer skip site for E, [OPT-NEG],
  [OPT-3-RUNEND] or [PRIME-SPAN]; a `!=`-chain form; a second writer of the 8-byte word test; a second consumer-kind
  field for ADVANCE sites (the walker is it); an asker fact for the frame (the renderable set answers it, plan_frame
  3.0a; F64); a walkable arm for a routed-only form; a deny per (form, slot) pair (the
  per-scope keys live on the scope rows, one per widening, r260 F47).
