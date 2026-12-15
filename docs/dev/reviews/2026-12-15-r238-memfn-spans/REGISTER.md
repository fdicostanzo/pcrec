# REGISTER findings: r238 memfn-spans

## Findings

### REGISTER-1 CONFIRMED (design; effort S; blast: note's Register section + P-3's event) H-SITES is never cited, and its triggers ARE P-3's event
Roadmap H-SITES (roadmap.md:549-566), WHERE `src/gen/memfn_sites.def`, `find_site`, `find_table_tag[]`,
`tests/memfn/site_manifest.tsv` + `c4_allowlist.tsv`; its line (roadmap.md:564): "Ride-along triggers. [LANDWALK]
(`LMHIT`); [CAND-SPAN] (if its span is a new site term); [KIT-VERIFY]; [MEMFN-ENTRYSINK]; [MEMFN-PAIRSTOP]; new
[OPT-SIMD] sites." Its "declared extension shape" (a new site appends one DELEG_SITE row, one find-table enum value,
one manifest row, one allowlist row) is what S14/S15/S11 propose (a PRIMESYNC DELEG row, SKIP/ASSIGN `handoffs` bit,
COVER row at P-3, STAY widening). `grep -c H-SITES spans_arch.md` = 0 (the note read only A-SKIP, A-PLAN, A-KIND bodies,
its lines 34 and 241). [CAND-SPAN] and [MEMFN-PAIRSTOP] are named in P-3's own event/scope and in the note's R-53 k>=2
section, so H-SITES fires on the very feature the note foresees; flipcand rev 3 disposes it ("CONDITIONAL on either;
RIDES with that event"). Needed: a disposition row (joins R-53 k>=2 / [CAND-SPAN]; STAY/VMSPAN widening is a site-row
change under the extension shape) and P-3's event should cite it.

### REGISTER-2 CONFIRMED (doc/design; effort S) A-SKIP disposed against 3 of its 9 triggers, a different reason from the sibling's, and its next-step rule omitted
Roadmap A-SKIP line (roadmap.md:215): "[CAND-SPAN]; [OPT-3-RUNEND]; [OPT-5-PERIODK]; [OPT-NEG]; [FIND-BOUNDARY-SIDE];
[VM-CLSMASK]; [EDGE-STAMP]; [MEMFN-SKIPSWITCH] (Boonies); new [OPT-SIMD] skip forms." The note's row (line 249) names
three ("[OPT-3-RUNEND], [OPT-NEG], [CAND-SPAN]") and says NOT CARRIED "(it adds no form and wires no consumer)". But
its own General-form section says [FIND-BOUNDARY-SIDE] "FITS S10", [OPT-SIMD]/[VM-CLSMASK]/[MEMFN-SKIPSWITCH] "FIT FU-1"
and [OPT-5-PERIODK]/[EDGE-STAMP] are "EDGE's own rows; untouched (S7)": six more triggers the note itself ties to
touched sites, none in the register table. FU-1 widens all four ADVANCE builders (S5, S7, S8) with the run's range and
walker kind, and A-SKIP's next step (roadmap.md:210-211) reads "P-d's SKIP part ..., field names co-designed with
[CAND-SPAN]'s span fact": the note never cites that rule though FU-1's "range as values" is a span fact on the SKIP
record. Ratchet R02 (roadmap.md:705, "two shape analyses for one SKIP fact", area A-SKIP) is not mentioned either.
The sibling (flipcand rev 3, A-SKIP bullet) disposes the same row with a DIFFERENT reason (next step's prerequisites
P-b/[VMREC] (b) unmet) and states the field-names rule as binding R-54's design. Needed: dispose each trigger (or say
none fires and why), cite the field-name co-design rule against FU-1, align the reason with flipcand's.

### REGISTER-3 CONFIRMED (doc/design; effort S) A-REV, A-DFATOP, A-SEAM/row 1 touch the note's sites and are never read
The roadmap was not grepped by the site list. `grep -n` of roadmap.md for the note's names hits: `emit_scan_loop`
(95, 237, 239, 713: A-REV W1-W3 "share `emit_scan_loop` over a `DfaForm`"), `dfa_form_derive` (243: "the form is chosen
by `dfa_form_derive` at render time"), `dir_rev_skip` (242: one of "two printers" counted by ratchet R28' = walk
spellings outside the kind's one entry, area A-REV), `cand_rows` (116, 629-630: A-SEAM), `[OPT-3-RUNEND]` (A-DFATOP's
trigger line 173), `[FREESTANDING]` (A-REC trigger, 431), `vm_cursor_rep` (206, 317: A-SKIP/A-ISL; S9 is touched).
Dispositions of the same shape in flipcand rev 3 (A-SEAM, A-DFATOP, A-POSDOM, A-HYB, H-ABI, H-COUNTS, row 1) are absent
here. Concretely: (a) A-REV S1's ride-along line (roadmap.md:294 "S1: [REVBLOCK-VIEW] (likeliest first) ...") and its
summary row ("rides [REVBLOCK-VIEW] or any DFA-walk change", line 95) cover S3/S5 (`emit_scan_loop`, `dir_fwd_skip`,
`dir_rev_skip`, `DfaDir.emit_skip`), which FU-1 widens; R28' must not rise. (b) A-DFATOP's trigger [OPT-3-RUNEND] is
[CLASS-RUN-SKIP]'s own instance (the note's H6 and speed gate admit it); undisposed. (c) Register row 1 (`cand_rows[]`,
which RM-2/S12 edits) and A-SEAM ([CAND-SPAN] is its first trigger, line 132; P-3's event names [CAND-SPAN]) have no
disposition; flipcand disposes row 1 NOT CARRIED with the WHERE drift (cand_rows[] at 11642, row says 10517). (d) H-ABI
("Every byte-moving change", roadmap.md:583) and H-COUNTS (re-pin) fire at every landing the note calls an "abi event";
flipcand cites both, this note neither. (e) Register row 13 (riding [VMREC]; WHERE whole `src/gen/emit_vm.c`, `vm_stmt.c`)
is not cited though S8 (`vm_span_advance`, `vm_emit_span_scan`) is in emit_vm.c and A-SKIP's prerequisite is [VMREC] (b)
(the note mentions it only in an appendix table row for `vm_kind_rows[]`).

### REGISTER-4 CONFIRMED (design; effort S) RM-2 is a register-shaped remodel the note refuses to register; the P-numbering skips P-2
S12/RM-2 (note lines 164, 304-311): a remodel the note wants (PF comments and the spec's `"byte-class"` value stop
asserting the kit's method), with an event (R-53 k = 1's first kit form that renders a several-byte set otherwise), size
S, gate "joins that change's abi event", deletes (two method claims, one spec value's text). It is declared "Not a
register row: a unit". HOW TO USE (architecture.md:668-676) step 3: a touched site showing a tiers 2-3 rule's shape
("A decision is read from its record"; "One table per slot") with no row: "the architecture note ADDS a row". The register
is "one row per known remodel we want but have not built ahead of a need"; RM-2 waits for an event and is unbuilt, so it
is the row's own definition; a "unit" that lands only at an external event has no other home and will be lost. The note
proposes P-1 and P-3 only: there is no P-2 (`grep -n 'P-2' spans_arch.md` = 0), and the labels P-1/P-3 collide with
flipcand rev 3's P-1 (withdrawn), P-2 (`lm_next_declines[]`) and P-3 (not proposed), so "P-1" is ambiguous across two
accepted notes. Fix: propose RM-2 as a row (the missing P-2) with its event; prefix the labels by note.

### REGISTER-5 CONFIRMED (design; effort S) P-3's premise and event: the tree already has TWO k-term FIND describers beside PcrecFind
S11 (line 163) calls COVER "the tree's one k-term FIND describer ... harness-only"; P-3's event is "R-53 k >= 2's design
(or [CAND-SPAN]'s), whichever states k terms on a product site first", shape "One question, one primitive, from the
second caller". But OFS is a PRODUCT, k-term FIND site built directly: memfn_sites.def:61 `DELEG_SITE(OFS, MF_OP_FIND,
DELEG_H(MF_H_RETURN)...`; `window_reply_ask` (emit_dfa.c:8581-8600) sets `s->op = MF_OP_FIND` and calls
`pcrec_memfn_window_stated(cx, s, walts, n, ...)` with n window terms; `pcrec_memfn_define(f->cx, DELEG_OFS, ...)` at
8665. The note's own vocabulary line (129) and appendix (538-539, "OFS = SIBLING (k-term FIND)") list it, and C6 says OFS
"builds its site directly". So a second and third describer already exist (COVER, OFS), and the event "the first
product site that states k terms" either already fired (OFS) or the note must say why OFS's window statement (per-window-
position terms with offsets) is not "k SET terms" in R-53's sense. As written the event cannot be told apart from the
present state. Needed: classify OFS in S11/P-3 (same shape: the event is met and the row rides first with R-53 k>=2;
different shape: say why, so the event is the first k>=2 PcrecFind caller).

### REGISTER-6 SUSPECTED (doc; effort S) Contradiction in A-PLAN / A-KIND dispositions; "rides for this site" is not a status the register has
Goal 4 (line 70): "roadmap A-PLAN and A-KIND fire on R-54 and ride with the delegation unit". S13 (line 165): "roadmap
A-KIND fires (Register section)". Register table (line 248): A-KIND "JOINS the kit's answer ... if its own fact, A-KIND
is not fired by this feature". Three statements, two dispositions. Roadmap A-KIND's trigger (roadmap.md:343): "That
proof; any [MEMFN] request that touches site kinds ([MEMFN-REGIME], [MEMFN-POSCOST])": R-54 states the walker kind, so
the conditional reading is right and Goal 4 / S13 overstate. A-PLAN (line 247): "RIDES with RM-1 FOR THIS SITE ... The
split of every site ... is NOT carried". Row 12's event is "each area's 'next step', ridden by the lane touching the
area" and A-PLAN's next step is the split of the site call into a plan call and an emit call (roadmap.md:468-470); the
note carries a fragment, reason "only this site's choice needs it", and the mechanism it rides ON
(`pcrec_memfn_define`/`pcrec_memfn_defined`) already exists and is used at four sites today (PRE emit_dfa.c:1777, PF
7922/8108, OFS 8665, COVER 15999). So RM-1 USES the existing pair; it does not carry A-PLAN's next step. Needed: say
whether the existing pair IS the plan call (then A-PLAN's status is which callers remain on the one-call door: STAY x2
10559/10588, EDGE x2 14405/14415, N7 3830, `VP_KIT` vm_stmt.c:102) and state the row's status after this feature.
Flipcand has the same verdict (FIRES) with "new calls: none new"; the difference is already DIS-2.

### REGISTER-7 SUSPECTED (doc; effort S) Rows 21/22 lumped under the sibling's row-22 ruling; U-2 contradicts "none of S1-S17"
Line 257: "21, 22 ... none of S1-S17 ... NOT CARRIED (the sibling note's ruling: ...)". The sibling's ruling is for row 22
only; for row 21 flipcand rev 3 has CONDITIONAL, RIDES FIRST (RM-4) on seam branch A: a different row-21 disposition
(different sites), cited under the wrong ruling. And U-2 (note line 381) names "the resumable find (ideas 2026-12-15)
as a kit form of S10", S10's PF being the forward scan's re-entry consumer; a resume form on S10 is row 21's own event
("a SECOND re-entry form selectable on any of the three"). If U-2 is ever taken row 21 fires; the "none" is conditional
(U-2's trigger "the kit's SIMD stage"). Row 10 (`CandRow`; signed offsets), disposed by flipcand, is also silent here
(R-53's k-position find reads offsets 0..k-1, so NOT CARRIED would be the answer).

### REGISTER-8 SUSPECTED (design; effort S) P-1's event is worded as an act the note's own H1 leaning makes the kit row unable to perform alone
P-1's event: "the skip-or-step row admitting a FIFTH state on one machine (E's seed states; [OPT-3-RUNEND] (a)), or a
measured cost of the chain on a real cell". H1/DIS-3 (lines 418-422, 463-466) lean to the 4-state cap staying a pcrec-
stated budget the kit's row READS: the row cannot admit a fifth state; only pcrec raising that budget can, which is what
P-1 removes. S2/S3 (lines 154-155) meanwhile call `skip[4]` WIDEN "CONDITIONAL on the row admitting a fifth state". State
the event as the admission PROPOSAL (E's or [OPT-3-RUNEND] (a)'s design stating more than 4 states, or the budget raised),
not the kit row's act, or the manager cannot tell when it fires. The foreseeable shapes (E seed states, RUNEND (a)) do
exceed 4, and the second clause (a measured chain cost) is a proper D77 trigger, so the event CAN fire; the wording is
the defect.

### REGISTER-9 SUSPECTED (low; doc) Rows 31/32 are kit rows adjacent to the note's regime-fact ask
Noted-deviation rows 6c, 29, 30, 53 are not on touched sites (the note's "NONE", line 259, holds for them: WHERE is the
compile.c ladder, desc.c, emit_req_*/pf_emit_handoff, `acc_value_kinds[]`). Rows 31/32 (finder.c `hors_facts`, window.c
`m_margin_holds`: NONE's uniform mass read as a density) are kit files the note "does not class", yet its S10 seam row
(line 394) asks whether a PF row needs a stated density (`cand_ppm_*`), the inputs those two rows record as mis-read.
Cite them as the kit's, "correct first if the k = 1 forms read `cand_ppm_*`".

### Sub-part: row 52 and row 12 A-PLAN against flipcand rev 3
Row 52: both RIDES FIRST as ONE unit (RM-5 = RM-A), same event reading ("any other change to those readers"), same checks
(S01, S78, S72, S614): no difference. A-PLAN: both fire; this note adds "for this site, split not carried" and "define-
then-read" (flipcand "new calls: none new": already DIS-2, handled). A-KIND: same conditional substance, wording
inconsistent inside this note (REGISTER-6). A-SKIP: different reasons (REGISTER-2). Rows 21/22: same verdict on 22, row 21
differs (REGISTER-7). Rows and areas disposed in flipcand only: 1, 6a (here 6a is disposed), 10, 24, 30, A-SEAM, A-DFATOP,
A-POSDOM, A-HYB, H-SITES, H-ABI, H-COUNTS, H-FLAGS (REGISTER-1, -3).

## PROBED-AND-HELD

- Row 52 WHERE: the five named functions exist at T and the note's "no drift" matches flipcand's; RIDES FIRST with RM-5 held.
- Rows 2, 9, 33-42, 44, 47, 48, 6a/6c: reasons given and consistent with each row's own event (11 rows).
- P-1 WHERE lines exist at T: `kw` chain emit_dfa.c:15076-15081, `skip[4]` 6363, stop predicate `is_stop` 6544-6604.
- P-1 and P-3 carry all register columns (remodel, shape, where, event, size/gate, deletes, status); P-1's event CAN fire
  for E's seed states and [OPT-3-RUNEND] (a) (REGISTER-8 is wording).
- `pcrec_cover_site` exists (known.c:660; harness callers emit_dfa.c:15998, 16012, 17858): S11's "harness-only" holds for COVER.
- Roadmap areas whose WHERE does not touch the note's files, no disposition needed: A-ENTRY, A-VERDICT (only `fit.chosen`),
  A-FACTS, A-READS, A-ISL (its `vm_cursor_rep` listing is S9's AS-IS), H-LADDER, H-HEADER (9 areas read).

## End

CRITIC COMPLETE
