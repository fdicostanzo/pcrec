# Lane spansarch3 report: spans_arch.md rev 3 (r239 FIX-NOW applied)

## Summary

A FRESH architect (opus) revised docs/design/spans_arch.md to rev 3. It applies every FIX-NOW item of review r239
(docs/dev/reviews/2026-12-15-r239-memfn-spans2.md), as the kit manager ruled them in that file's "Manager's ruling"
and in this lane's rulings file (R3): G14 and G20b as ruled, G36 NOTED. TREE stays T = bea851562. The lane branch
lane/spansarch3 was cut from lane/memfn-spans at 6793cd779, and `git diff --stat bea851562 6793cd779 -- src memfn/src
memfn/include cli lib tests` prints nothing. The note commit is fb1afc6eb (WIP commits bd9006b15 and 1e013fb22 come
before it). docs/design/CLAUDE.md needs no change: the note's line still describes it.

PREMISE TEST (the brief's; re-run first, recorded in the note as C28). At T, NO `mf_site` field separates the STAY
site from an UNBOUNDED EDGE site. The evidence:
- memfn_sites.def 67-74 gives STAY, EDGE, VMSPAN and VMSTRIDE identical argument lists.
- `pcrec_memfn_site` (memfn_sites.c 492-505) writes only one row-dependent field, `policy`, and it is equal for all
  four (`DELEG_LOOP`).
- `pcrec_memfn_advance_site` (1058-1092) writes no `site_kind`. The only `site_kind =` writes in src are emit_dfa.c
  7869 and 9915 and known.c 672.
- `mf_site` has no row or site-id field. `pcrec_memfn_emit` passes its `id` only to `deleg_check` and, in trace
  builds, to `routed_record`.
- `stay_advance` and `edge_advance` with `span < 0` state the same facts. They differ only in the set's bytes and the
  hook text.
- VMSPAN at stride 1 differs only by `.s = "subject"`. VMSTRIDE (`nterm > 1`) and a counted edge (`count_by_caller`,
  `span_hi`) are distinguishable.

So G5 holds in the narrowed form r239's verifier (V1) gave it, and RM-1 now carries the scoping fact under every
DIS-2 reading. No premise failed.

REVISION RULE (skill §6). I re-ran or re-read at T every record a G-item cites before writing it into the note:
- code: memfn_sites.c/.def/.h, emit_dfa.c, emit_vm.c, finder.c, ofsskip.c, compose.c, generic.c, window_ren.c,
  window_frame.c, window_span.c, window_vform.c, window_ask.c, pffind.c, kit_pos.c, kit.h, gate.c, fields.def,
  options.def, memfn.h;
- tests: limits_check.sh, start_readers.tsv, run_codegen_tests.sh, run_thread_tests.sh, run_bench.sh, emit_sweep.py,
  arm_fixtures.c, d27_frame.c, g2_gen.c, S227, S764, S780, S1079, S1633, S1636;
- records: decisions D21, D23, D161, D162, D176, D187, D190, D207; requests.md R-53 and R-54; the plan rows
  [MEMFN-PAIRSTOP] and [PRIME-SPAN] and the PRIME-SPAN body; match_api.md §6¶18; register rows 7a, 8, 32-44, 47, 49-52;
  roadmap A-PLAN, A-DFATOP, A-VERDICT, A-ISL, A-REC and H-ABI; flipcand_arch.md rev 3 (Goals 1, S16, the M2.1
  delegation, General form, Planned rows, Seams STAY, H12); flipcand_design.md rev 0 at d2821e351; commits 63aae94f0
  and 921f1eac6; r238's verify.md.

Two re-runs differ from the finding's text, and the note follows the record:
- the `PF_SCAN_BYTE` count is 16 (G23c confirmed);
- S1633's header carries the "NO ANSWER MOVES" premise, but S1636's does not: G19b named both as having it, and the
  note attributes it to S1633 only.

No finding contradicted the code at T, and no two findings contradicted each other.

Not this lane's (named, not fixed):
- `python3 -I scripts/summary_lint.py --drift` reports docs/summary/search_kit.md drifted on memfn/docs/requests.md.
  This lane did not touch requests.md.
- The notes for main that r239 lists (flipcand_design rev 0's (A) and DIS-5 rows; the stale [FLIP-LOSSES]
  owner-questions line; limits_check.sh's header against its body; the roadmap H-ABI wording against D207). Each is
  also written in the note where it bears.

## Findings applied

Every item was re-verified at T first (Summary). "DONE" means the note's text changed as stated.

DIS list:
- G1: DONE. The per-site `reads_table` reply is now DIS-6, OPEN, with three readings:
  - A: always emit `stay<K>`; the row admits only forms that read it.
  - B: a per-site reply.
  - C: the choice reply carries it.

  Every "whatever DIS-2 rules" / "under every reading" sentence now reads "DIS-6": the header FORM line, Goals 3,
  the [OPT-NEG] line, the Seams STAY row, and DIS-2's last bullet (removed). Under readings B and C the reply is booked
  to FU-1's STAY-builder event, with its gate (D207 vs §6¶18, handed to H9) and its readers
  (run_codegen_tests.sh 103/108/254-273/504-512/2020-2028, TS-2, THROUGHPUT (e), site_manifest STAY, `mlinediff`, the
  adv-stay pins). RM-1's UNBOUND line is fixed: the table loop reads the CHOICE.
- G2: DONE. DIS-2 now gives flipcand's position as "no new call; carrier REQ-OPEN", consistent with B and C. Reading A
  is "the one-call door ONLY, a reading no note holds". The note for main on fd's (A) row is in DIS-2.
- G3: DONE. Reading B's reply is per-STATE results (no list field; a SEAM event if one is added). The "kit's row
  reproduces" claim now holds only for D, and for B with a list field. Reading A has its own line in RM-1's reply,
  gate and separability lines, and in the gen-internal seam row.
- G9: DONE. DIS-4 is re-posed:
  - the round-trip COLUMN is stated AGREED, and main may record it closed;
  - what remains is "must FU-1 or A-PLAN's step change the frame?", with readings that differ: (a) no (fd's
    "either way ... stay"); (b) FU-1 under H2's second branch; (c) A-PLAN's step. Each has its cost.
- G10: DONE. DIS-5 is split into (i) WHICH UNIT (A/B/C) and (ii) WHICH CARRIER (fd's question: STAY facts vs own
  fields), each with its costs. The verifier quote is cited to r238 verify.md (its FIRSTUNIT-4 note). The note says
  both notes call their item DIS-5, so a ruling must name which question it settles.
- G11: DONE. DIS-3 (iii) now has a cost: a measured per-arm cost that does not exist yet (fd's words), and D149
  binds it.
- G12: DONE. The false "names every flipcand sentence" claim is removed. fc Goals 1 (DIS-3), General form in full and
  Planned rows (DIS-1, DIS-5), and H12 (DIS-2, DIS-6) are added. fd's row is quoted in every item.
- G13: DONE. R-54's AND (reading A) and R-53's OR (new reading A') are separated, each with its cost, in DIS-1, in
  "CROSSED BY A RULING", and in `exit-set-form`'s RECORDS.
- G14: DONE as ruled (R3). The word "PROPOSAL" is gone from DIS-1 and the requirements line, and `exit-set-form` is
  marked "ASKED ONLY AFTER MAIN RULES DIS-1, OR BY MAIN ALONGSIDE THAT RULING". Its lean is kept. Its last line now
  reads "Main rules DIS-1 first".

Places the body presumed one reading:
- G4: DONE.
  - Goals 1, the General form and What is deleted now qualify KS1 as the choice's home "under DIS-2 reading C"; under
    B and D the home is OPEN.
  - KS1 now records `fn_rows[]` FN_BODY: SHARED, not satisfied, and the only `FF_NONE` picker.
  - KS4 records `wf_support[]`/`ren_stream[]` (HOME CONDITIONAL; NONE unrenderable, `fd_holds` declines it) and
    `WF_NO_SEARCH` = `FF_UNSTATED` as a second spelling of "no search".
  - KS3 is CONDITIONAL with KS4 (the hard-coded `E_STMT`, `wf_stmt_row`).
  - The census rows changed to match.
- G6: DONE.
  - (a) The 192's exit from pcrec is per DIS-2 reading (stays under A) in RM-1, What is deleted, and KS5.
  - (b) The order key is no longer "ADDED by RM-1". It is listed under DIS-2's "facts down", with this note's reading
    and fd's (C) ("pcrec needs a stated order/tie key"); fc lists none.
  - (c) Eligible-only vs declines-as-facts is listed under DIS-2's facts down: fc is two-voiced (Seams vs S16), and fd
    says "never offered". S1, the Seams row, H1, H10 and the RM-5 seam row are qualified.

RM-1 and FU-1:
- G5: DONE. RM-1 carries "THE SCOPING FACT, UNDER EVERY READING" (from the premise test). Its carrier per reading:
  A pcrec's pre-pick; D the STAY-only call; B and C a stated field.
  - Its gate event: a SEAM event under B and C unless an existing field is shown to carry it; no `MF_SK_*` names a
    stay state.
  - The EDGE/VMSPAN pins now bind RM-1.
  - DIS-5 C's D77 sentence is qualified.
  - KS2, H1, the EDGE seam row and standing question 2 carry the fact too.
  - No lean on which field.
- G7: DONE. RM-1's "THE 4 IN THE GATE" quotes limits_check.sh part 3a (D107). Under every reading that keeps a
  pcrec-side 4, a labelled 4 is a limits.def row (a registry mover), a cited allowlist entry, or an explicitly
  deferred labelling. DIS-3 and Goals TRADED are aligned. The header-vs-body note for main is included.
- G8: DONE. Register row 52's "else" clause is disposed explicitly. Read literally, it fires at RM-1 under B/C/D, and
  RM-5 rides first. R2 does not say "RM-5 only", so the narrower reading is main's. The RM-A, Goals 4 and RM-1 EVENT
  lines now say this; rev 2's "RM-1 does NOT wait" is removed.
- G15b: DONE. RM-1 has an EVENT line: main's DIS-2/DIS-3 ruling, the kit's R-54 response, and (literal row 52)
  after RM-5.
- G16b: DONE. Added start_readers.tsv's `dfa_form_derive EMIT s0,s1g` row (the skip's `d->s0` is the only direct `s0`
  code read), and S1079 if KS1/KS2 move. Both declines are named UNBOUND (S764/S780 anchor `entry_head`). S227 is
  corrected: it does NOT bind the `scan_span` decline.
- G17b: DONE. RM-1's gate names the `-fno-scan-edge` deny arm (run_codegen_tests.sh 102). `DIFFER_PINS` has no floor
  for it, and the floor is the design's.
- G18b: DONE. There are THREE scanedge.c cites (72, 182, 227). Under DIS-3 (i), every other citer is listed (emit_dfa.c
  14573/14592/15149, src/gen/NOTES.md:10, run_codegen 96-106, run_bench 146/167/705, run_mline_diff.sh:116, S01, S78,
  S227 headers), and S17 is updated.
- G19b: DONE. FU-1's generic writers add arm_fixtures.c `adv_site`/`tgt[]`, d27_frame.c case 14 and g2_gen.c
  2344-2421. S1633's "NO ANSWER MOVES" premise is named as dying with "descriptive only" (re-aim at EDGE's event).
- G20b: DONE as ruled (R3). FU-1 has PER-BUILDER events (STAY, EDGE, VMSPAN/VMSTRIDE, each at its first reading
  form; no event argued from another's). The "priming walk" value is booked to U-3 / [PRIME-SPAN]'s event in FU-1,
  S15 (b), DIS-5 and `prime-span-in-unit`'s leaning.

Kit-side map and census:
- G21: DONE. The Scope "ONE loop" claim is qualified (`generic_body` sends ADVANCE to `stmt_advance` before `core()`;
  `member_test` uses pcrec's hook). New row KS7 (CHAIN->TABLE, conditional on H2), with H2 and the General form tied
  to it.
- G22: DONE. New row KS8: the stated-count readers (`set_facts`/`find_facts`, `set_size`/`pf_shape_at`/`memchr_shape`,
  the ofsskip/precheck readers). kit_pos.c has no complement primitive (0 hits); it is named as the complement's home,
  and DIS-1 B cites it.
- G23: DONE. S13 counts at least eight spellings (a FLOOR): it adds fields.def's per-kind `MF_CLASS` rows and the
  `site_kind` mask, `KD_ALL`/`KD_STOP`, and the two `in_enum(..., MF_SK_REPORT)` checks keyed on the last member. The
  vocabulary is updated.
- G24: DONE. Kit rows are relabelled K1-K6 -> KS1-KS6 (the header explains the collision with memfn.h's "K1"
  reference functions). Also cited: requirements.md §1.3's F menu (F5 `skip_in_set`, F6) and k1_ref.c's
  `mf_ref_skip_in_set` (G2's oracle).
- G25: DONE. wfS (`wf_spanrows[]`) and window_vform.c are classed SIBLING (census and General form), and What is
  deleted argues "PREVENTED" with them in view.
- G26: DONE. KS6 adds `gate_contract.serves[]` (kit.h 123-125; gate.c 830 refuses), and FU-1 requires a `serves[]`
  entry per contract.
- G27: DONE. options.def is classed HOME CONDITIONAL (its "adds its row HERE" rule), tied to H9.
- G28: DONE. `wf_wsearch[]` is classed COPY + READER; FF_NONE/FF_MFIND map to `MF_WSEARCH_NONE`. Its bearing is cited
  in DIS-2 C's cost.

Register:
- G29: DONE. Rows 49 (formhash.c), 50 (k1_ref.c) and 51 (vany.c, "its routing") are disposed; the census rows point
  to them.
- G30: DONE. A-PLAN is disposed per DIS-2 reading (A/B/C NOT CARRIED; D JOINS its next step).
- G31: DONE. H-SITES and SP-3 now agree: [MEMFN-PAIRSTOP] fires H-SITES at its own event, not SP-3's.
- G32: DONE.
  - `flip-flag-budget` (63aae94f0) settles H9 at design time and row 47's deny arm.
  - Added rows 8 ([IFACE-PUSH], 5 bits free), 7a (a decision stamp rides first) and roadmap A-VERDICT.
  - "Open questions" no longer calls flip-flag-budget or flip-verify-home open.
  - The REQUIREMENTS line names both commits and fd at d2821e351.
- G33: DONE. Rows 33, 34-35, 36, 37, 38, 39-41, 42 and 44 each have their own "not met because" line or the kit's
  event.
- G34: DONE. SP-3 is re-proposed over the THREE existing describers (PcrecFind, COVER, OFS) under "Notice siblings".
  It narrows to two if H4 finds OFS differs.
- G35: DONE. New SP-4 (CONDITIONAL): one name table for the site kinds, riding A-KIND's event. A-KIND re-keys the
  enum, not the name tables.
- G36: NOTED (R3). The noted-deviation paragraph records row 32's WHERE drift (window_margin.c) and row 43 done; the
  register WHERE update is main's.
- G37: DONE. A-ISL and A-REC are disposed. A-DFATOP's trigger list is quoted verbatim (no "[CLASS-RUN-SKIP]'s own
  instance").

Quotes, D-rows, spec and smaller text:
- G15: DONE. D187 addendum 1's sentence is attributed to the filer, approved by the owner ("ok, that sounds good"), in
  "CROSSED", DIS-1 and `exit-set-form`. D176 separates the owner's words from the filer's elaboration.
- G16: DONE. Fixed against their records:
  - D190 "current mask";
  - R-54 (3) with its parentheses;
  - R-53's [CAND-SPAN] and "Fold or supersede ... (say which)" clauses;
  - [MEMFN-PAIRSTOP], quoted from its title and status line;
  - [PRIME-SPAN], quoting the row body's "min(trailing run of the class, W) (manager's reading, hand-worked)".
- G17: DONE. D162 (relied on for H2/H7/S15, with owner words and the filer's gloss separated), D21, D23 and D161 are
  disposed, and the C19 note is updated.
- G19: DONE. Standing question 3 now cites D207's "stamp macro names and their value sets". A `--list-limits` row is a
  registry mover, not an abi event.
- G20: DONE. match_api.md §6¶18 ("a moved table") is cited beside D207's selection clause in the DIS-6 booking and in
  H9; which clause governs is handed to the design.
- G21c: DONE. The H-ABI row notes that its declared shape predates D207. The roadmap text is main's (PLAN).
- G22c: DONE. DIS-2 D and register row 12 say D either redefines the STAY site per machine (an H-SITES change) or
  cites A-PLAN by analogy only. That is D's sub-question for main.
- G23c: DONE. C24 prints 16 lines. emit_dfa.c 9387 (`!= PF_SCAN_SET` in `pcrec_emit_vm_start_seek`) is added to S12's
  readers.

## DIS list

All six are OPEN. The note resolves none, and each quotes fc (flipcand_arch rev 3 at T) and fd (flipcand_design rev 0
at d2821e351).
- DIS-1, the STAY fact's form. Readings:
  - A: R-54's AND, two shapes.
  - A': R-53's OR, one shape at pcrec's choice.
  - B: the set once; EXIT and the short list are the kit's derivations, with the complement's home in KS8.

  `exit-set-form` is asked only after main rules it.
- DIS-2, the reply call, plus the facts down that go with it. Readings:
  - A: the one-call door only (no note holds it).
  - B: define/defined, per-state results.
  - C: per-state `mf_ask`.
  - D: a per-machine plan call.

  Under facts down: the order key (this note vs fd's (C)) and eligible-only vs declines-as-facts (fc two-voiced).
  The scoping fact is noted there as RM-1's under every reading, not as a difference between the notes.
- DIS-3, the cap, and how much of `pick_skip_states` goes. Readings:
  - (i) the kit holds it; `pick_skip_states` is deleted whole.
  - (ii) a pcrec budget knee.
  - (iii) a stated per-arm cost, which needs a measurement.

  Each reading has its cost.
- DIS-4, re-posed. The round-trip column is AGREED and main may close it. What remains is "must FU-1 or A-PLAN's step
  change the frame?". Readings: (a) no; (b) FU-1 under H2's second branch; (c) A-PLAN's step.
- DIS-5, re-posed as two questions:
  - (i) WHICH UNIT: A E's; B FU-1 per builder; C RM-1.
  - (ii) WHICH CARRIER (fd's): STAY facts or own fields.
- DIS-6 (new), the per-site `reads_table` reply. Readings:
  - A: always emit `stay<K>`; the row admits only table-reading forms.
  - B: a per-site reply, booked to FU-1's STAY event.
  - C: the choice reply carries it.

## Self-check

- The premise test ran first and is recorded in the note (C28) and here.
- Commands re-run at T, last, against the note's numbers. All match:

  | command | prints |
  |---|---|
  | C1 | 9 |
  | C3 | 9 |
  | C3b | 3 |
  | C4 | 12 |
  | C5 | 6 lines / 3 builders |
  | C6 | 6 |
  | C10 | 0 |
  | C14 | 1 |
  | C22 | 0 |
  | C24 | 16 |
  | C27 | 5 |
  | sabotage floor | 14 |
  | C28 `site_kind =` | 3 |
  | C29 "complement" in kit_pos.c | 0 |
  | C29 `in_enum(..., MF_SK_REPORT)` | 2 |
  | C30 `prefilter_owns_start` in sabotages | 0 |
  | C30 `fno-scan-edge` in emit_sweep.py | 0 |

- The body was grepped for sentences that presume a DIS reading ("whatever", "every reading", "either home", "one
  loop", "PREVENTED", "eligible", "order key", "first row"). Each hit is now qualified by reading, or is a D149 rule
  that binds under every reading.
- No line cites plan.md or a spec file by line (grep). Spec cites use § form.
- No algorithm, field layout or schedule appears outside "What the design step must decide". RM-1's scoping-field
  candidates are named as the design's, with no lean.
- New CHAIN->TABLE/SHARED kit classes (KS1 `fn_rows[]`, KS2, KS4, KS7, KS8) are listed under the proposed rows as the
  kit's census items, triggered by the kit's R-54 design (rows 33-42's convention). SP-3 and SP-4 carry the pcrec
  sides.
- ID use: SP-3 (re-proposed), SP-4 and DIS-6 are new. The kit rows are relabelled KS1-KS8: these are note-local
  site-map labels renamed under G24, not tracker ids. If the manager reads them as a new ID family outside the brief's
  list, that is the one judgement call in this revision.
- Not run: no compile and no make (none asked). `summary_lint --drift`: 1 drift (search_kit.md), not caused by this
  lane.

## STATE AT HANDOFF

STATE: done. Branch lane/spansarch3. Note commit fb1afc6eb, and the report commit follows it. T = bea851562. The note
is docs/design/spans_arch.md rev 3 (DRAFT; next comes the manager's diff-check per the r239 ruling).
OWED: none
Rulings file: docs/dev/lanes/spansarch3_rulings.md, re-read by name before each commit and before this report. The
last entry applied is R3.
For main (relayed via the kit manager):
- rule DIS-1..6;
- say which DIS-5 question a ruling settles;
- read register row 52's "else" clause for RM-1;
- the notes r239 lists for main (fd (A)/DIS-5 rows, the [FLIP-LOSSES] owner-questions line, limits_check.sh's
  header, the H-ABI wording, row 32's WHERE).
