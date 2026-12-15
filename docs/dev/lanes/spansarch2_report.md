# Lane spansarch2 report: spans_arch.md rev 2 (r238 FIX-NOW applied)

## Summary

A FRESH architect (opus) revised docs/design/spans_arch.md to rev 2. It applies review r238's FIX-NOW items F1-F22 and
F24-F29, as the kit manager ruled them in docs/dev/reviews/2026-12-15-r238-memfn-spans.md "Manager's ruling". It also
takes the NOTED items F23 and F30 at this architect's call. TREE stays T = bea851562, and the header says so: the code
has not been asked to move. `git diff --stat bea851562 351b80968 -- src memfn/src memfn/include cli lib tests` prints
nothing. The note's one line is added to docs/design/CLAUDE.md (owed from rev 1). Note commit: aa09d449e on
lane/spansarch2.

PREMISE TEST, re-run at T before any edit. Both of r238 F1's code claims HOLD:
- memfn/include/memfn.h:1547: `mf_art_end` "fails if a defined handle was never used (§14.0 item 1)".
- src/gen/memfn_sites.c 978-991: `pcrec_memfn_emit` calls `mf_emit(..., NULL, r)` only under `#ifdef
  PCREC_CAND_TRACE` (985). The `#else` branch (989) passes NULL, so the call returns no reply in a product build.

REVISION RULE (skill §6): every record a finding cites was re-run or re-read at T before it went into the note. That
covers decisions.md D13, D81, D82, D148, D149, D157, D169 addendum, D176, D186, D187, D190, D197, D198(c) and D207;
requests.md R-53 and R-54; the plan rows; flipcand_arch.md rev 3 (Scope, S16, S29, A-PLAN, RM-5, the M2.1
delegation, Seams, What is deleted, H12); the roadmap areas; register rows 1, 10, 13, 21, 22, 31, 32 and 52; and the
code lines in src/ and memfn/src. The sabotage anchors come from re-running `scripts/anchor_map.py` at T over 20
functions, which gave 12 rows. No finding contradicted the code at T, and no two findings contradicted each other.
Two of r238's own sub-claims were already marked wrong by its verifier, and I followed the verifier on both:
- REGISTER-2's "R02 is not mentioned" was refuted.
- FIRSTUNIT-6's "limits.md §3 hunk" was wrong: a knee carries no limits.md prose (limits.md §8b¶1).

The kit census is new (r238 lesson 1). C17's regex over all 41 memfn/src .c/.h files at T finds 89 declared tables.
A broader PCRE pass adds 4 more (vocab[], fd_run_modes[], include_c_table[], wr_members[]), so there are at least 93,
counted as a floor. On top of those: the 8 `kit_table` declarations and the 8 X-macro .def files. All are classed in
the appendix.

## Findings applied

- F1: DONE. DIS-2 is rewritten with readings A to D, each with its code evidence:
  - A: the one-call door returns no reply.
  - B: `mf_art_end` refuses a defined handle that is never used; one `mf_site` per call; no ordered-list field in
    `mf_result`.
  - C: the PURE `mf_ask` (5 callers, C27); `mf_class.exists`; `mf_wdecide` NONE.
  - D: a per-machine plan call (A-PLAN's next step; D186 Relations "PLANNING face").
  The body no longer decides it:
  - Register row 12 A-PLAN now reads "FIRES; what it carries is DIS-2". It lists the four sites that already use
    define/defined and the callers still on the one-call door.
  - RM-1 states the call as OPEN under each reading.
  - The Goal 4, S13 and register lines on A-KIND/A-PLAN now agree: A-KIND is CONDITIONAL, A-PLAN's trigger is met.
- F2: DONE. DIS-3 now quotes every flipcand sentence on the cap: Scope, What is deleted, H12, S16 and the Seams
  "not the at-most-4". It also:
  - lists the deletion difference (the whole function vs its choice half);
  - gives readings (i) flipcand, (ii) rev 1's limits knee, with its costs (limits.def:397's dead hot-path reason, D157
    Why), and (iii) the cost stated as a fact;
  - binds D149 and D198(c) in every reading, and states the coupling to DIS-2 (under C the order and the cap stay
    pcrec's).
  RM-1's gate now says, per reading, whether the 4 stays unlisted (byte-identical) or becomes a `--list-limits`
  mover plus a limits_check.sh manifest entry. It states that a selection knee carries no limits.md prose (§8b¶1).
  H1's leaning is removed.
- F3: DONE. In DIS-1 and Requirements:
  - D187's owner words are now separated from the filer's Meaning line.
  - R-53's "table or a short byte list" clause is quoted and disposed together with R-54's.
  - "states the STAY set ONCE" now reads "PROPOSES".
  - It adds that `pcrec_memfn_wpos_cube` already sends a cube at T.
- F4: DONE.
  - DIS-4 is new (the frame's round trip, readings A to C). DIS-5 is new (where the walker kind and the bound are
    booked, readings A to C).
  - The Seams round-trip column now reads FACTS yes / FRAME no. It names what still crosses: `adv_member` (a function
    pointer), the opaque `.u`, the C-text hooks, the stay-table name as text, and the `table_name` callback on FIND.
- F5: DONE.
  - Facts down now include the order key (the state index; the lowest wins a tie) and, under DIS-3 (ii) or (iii), the
    budget or the cost.
  - H10 names the trace record's fields: machine and direction; per state its index, stay set or count and decline;
    the budget or cost; the reply in emitted order; the kit row id.
  - It records that no trace record or emitted text names the skip states today: MFROUTED prints site, kind and row
    only, and the legend footnotes scan edges only.
- F6: DONE.
  - The STAY row's facts-up cell adds the per-site `reads_table` reply. That reply moves STAY to a define-then-use
    pattern whatever DIS-2 rules.
  - The FORM header no longer says "ONE seam fact UP".
  - A removed table is a (B) re-pin under D207, not an abi bump.
- F7: DONE. Rulings census:
  - D81 names `pick_skip_states`, so C19's "no other D-row" claim was false; D81 is disposed and goes to H9/H10.
  - The D169 addendum (the WALK when the subject is unknown) is disposed as binding, in H6.
  - The D82 quote is re-attributed to the [OPT-NEG] plan row.
  - The D13 quote is re-attributed to the emit_dfa.c comment. D13's own M2.10 assertion is added to RM-1's checks.
  - Added: D176, D148, D190, D197, D149 and D198(c).
  - D157 is re-described as RQ-2's ruling.
  - "basic units" is marked as D186's paraphrase.
- F8: DONE. `prime-span-in-unit` is now a QUESTION, not a CONFIRM. "FOR THIS UNIT" is attributed to main's gloss,
  which is about [SPAN-ISEL]. The question quotes [PRIME-SPAN]'s 2026-12-13 open line.
- F9: DONE. RM-A is now a POINTER: flipcand RM-5 is the governing text, and its owner is MAIN (R2, verbatim). The
  note keeps no scope, gate or check text of its own for it. RM-1 does not wait for it, and register row 52's line
  says why: the term and the table already read `stay_set`; the one remaining read is the count RM-1 touches.
- F10: DONE. FU-2 is folded into RM-1, which is now a NEW-SEAM unit. The feature adds FU-1 plus kit rows.
- F11: DONE. RM-1's checks are now listed by location:
  - S01, S78; S4130, S4252 (`dfa_form_derive`); S4063, S227 (`emit_scan_loop`). S227 binds the scan_span decline.
  - S614 and S72.
  - The arms.tsv adv-stay-* pins and the r4h_target files.
  - run_codegen_tests.sh's skip-state assertions, including M2.10.
  - The functions with no anchor (define, defined, stay_advance, emit_machine_tables, advance_site) are named; the
    design names a plant there.
- F12: DONE. The general gate sentence and every unit's gate follow D207: interface or scaffolding bytes are an abi
  event; program-only bytes are a (B) re-pin. SP-2's comment edit IS a bump, with no kit abi event to join. The note
  records that memfn/CLAUDE.md's wording predates D207.
- F13: DONE.
  - RM-2 is now proposed register row SP-2, with its event (R-53 k = 1's first several-byte form, which may not occur
    in this feature).
  - Its readers are named: run_specimen_identity.sh:194 and c17_lex.py.
  - All labels now carry the `SP-` prefix (SP-1, SP-2, SP-3) so they do not collide with flipcand's P-n.
- F14: DONE.
  - FU-1's event is the first kit form that reads the new facts (D77), and FU-1 lands in that change.
  - A kit SEAM event (`MF_SITE_ABI`) applies under H2's first branch; the second branch is noted.
  - S72 is added to the checks.
  - The generic writers with no anchor are named, with "the design adds a binding check".
- F15: DONE.
  - New kit rows K1-K6: K1 `fd_rows[]` (ROW), K2 `fd_scope` (CHAIN->TABLE), K3 `select_arm` (AS-IS), K4 Table E /
    `ren_search[]` (ROW, conditional), K5 plan_cost.def / `basis` (home for the 192), K6 fields.def /
    `generic_uses[]` (home for FU-1's facts).
  - `FF_NONE` is noted as "step".
  - D190 is the general form. Skip-or-step is a T-FIND row, not a new table.
  - The kit census is in the appendix.
- F16: DONE. S12 is reclassed as a NARROWED COPY: `DfaPfKind`, the paired rows, `PF_SCAN_BYTE`'s readers (the
  cand_row_scan invariant is marked trace-only, per the verifier), and `pf_window_of`. It is folded into SP-2 together
  with the comment and spec rewrite, with the noted-deviation alternative handed to H5. [OPT-A] no longer "FITS
  unchanged".
- F17: DONE. The reverse members are now WIDEN, not FITS: `PcrecFind` has no direction, `fd_scope` refuses reverse,
  and the manifest declares PRIMESYNC and VALID as SKIP/ADVANCE. "Which describer owns a reverse one-set search" is
  added to H2.
- F18: DONE. S13 names the four name copies (`pick_kind_name` positional 6, `routed_kind_name` 7, finder.c's switch
  and its ternary `kind_name`), notes that gate.c `class_names` is generated rather than copied, and lists R06 and
  A-KIND's re-key as riding first.
- F19: DONE for the note. [MEMFN-PAIRSTOP] and [MEMFN-PAIRSIMD] are k = 1 over a two-member set, with homes PAIR,
  `fn-pair`, B-pair and vany.c (unrouted). They are removed from k >= 2 and SP-3. The stale plan STATE text is listed
  as PLAN, for main.
- F20: DONE. mfind (vrun.c, `fn-mfind`, `FF_MFIND`) is added to the family under D197. U-2's trigger is now D197's
  timing report. [FREESTANDING]'s existing sibling is the swar mfind.
- F21: DONE. [OPT-3-RUNEND] (a) is built for scan-shaped self-loops as scanedge.c's unbounded chain. This is stated
  in S2, S7, the family list and the planned rows. The stale plan STATE text is listed as PLAN, for main.
- F22: DONE. S15 (b) maps the row-walk loops (7191-7196) as the priming WALKER. The UTF-8 continuation skips are
  recorded as not in the family (runs of at most 3, S16).
- F23 (NOTED; TAKEN): S15 is split into (a) the sync scan, whose DELEG row stays conditional, and (b) the walker kind
  "priming walk", carried by FU-1 now. S16 notes the manifest's SKIP/ADVANCE type.
- F24: DONE. Roadmap H-SITES is disposed. Its triggers ([CAND-SPAN], [MEMFN-PAIRSTOP]) appear in SP-3's event, with
  the note that PAIRSTOP is k = 1. Its declared extension shape governs S14 and S15's row changes.
- F25: DONE. A-SKIP is disposed per trigger, all 9. The reason is aligned with flipcand's (P-b and [VMREC] (b) unmet).
  The "field names co-designed with [CAND-SPAN]" rule is bound to FU-1 and H2.
- F26: DONE. A-REV (R28' must not rise), A-DFATOP, A-SEAM with register row 1 (WHERE drift 10517 -> 11642), H-ABI,
  H-COUNTS and row 13 are disposed.
- F27: DONE. S11 now says that two k-term describers exist (COVER harness-only, OFS product: `window_reply_ask`,
  DELEG_OFS define). SP-3's event is restated as R-53 k >= 2's first product form, which must route through one of
  the three existing describers. Whether OFS's terms are R-53's k SET terms is H4.
- F28: DONE.
  - Row 21 is CONDITIONAL: U-2 would fire it.
  - Row 22 is NOT CARRIED, under flipcand's row-22 ruling.
  - Row 10 is NOT CARRIED: offsets 0..k-1 are not negative.
- F29: DONE. SP-1's event is worded as the admission PROPOSAL (more than 4 states proposed, the 4 raised under the
  DIS-3 reading that applies, or a measured chain cost).
- F30 (NOTED; TAKEN): one line on rows 31 and 32. They are the kit's, and are corrected first if a k = 1 form reads
  `cand_ppm_*`.
- PLAN items, not this lane's: the stale STATE/status text of [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD] and [OPT-3-RUNEND]
  belongs to main, who owns plan.md.

## DIS list

All five are OPEN in the note, each with every reading and its evidence. Nothing is resolved, and the body speaks of
each only "under reading X". The body sweep at the end used
`grep -n -E 'define-then-read|states the STAY set ONCE|FU-2|\bP-[0-9]\b|at most 4\)|leaning is|the cap is pcrec|ordered choice|ONE seam fact'`:
every remaining hit sits inside a DIS item or a history clause.

- DIS-1 (the form of the STAY fact):
  - A: R-54's and R-53's two shapes (flipcand's reading).
  - B: the set once, EXIT derived. This is the note's proposal, carried to the owner as the CONFIRM `exit-set-form`.
- DIS-2 (the reply call):
  - A: the one-call door; no reply is reachable at T.
  - B: define/defined; refused by `mf_art_end` on any decline; no list field.
  - C: a per-state `mf_ask` verdict; a ROW event; the order and cap stay pcrec's.
  - D: a per-machine plan call; a SEAM event; A-PLAN's shape.
  - Coupled to DIS-3.
- DIS-3 (who owns the 4, and whether `pick_skip_states` goes whole or only its choice half):
  - (i): flipcand's; the cap leaves pcrec.
  - (ii): rev 1's limits knee; a registry mover.
  - (iii): the per-arm cost stated as a fact; the kit decides the count.
  - D149 and D198(c) bind every reading.
  - Decided by DIS-2 under its reading C.
- DIS-4 (the frame's text round trip):
  - A: the hooks stay after FU-1 (flipcand's "FRAME: no").
  - B: FU-1 round-trips the bounds and the kind, but the callback and the opaque pointer stay.
  - C: the SKIP/ASSIGN frame keeps its text hooks.
- DIS-5 (where the walker kind and the bound are booked):
  - A: they are E's additions (flipcand's Seams "E ADDS").
  - B: the separate unit FU-1, whose event is the first kit form that reads them.
  - C: they ride RM-1.

Owner questions:
- `exit-set-form`: a CONFIRM, leaning to confirm D187.
- `prime-span-in-unit`: now a QUESTION, leaning to keep it as filed and to state the walker kind now.

## Self-check

- Every site-map row (S1-S17, K1-K6) has a command, a class and a goal or rule. Commands re-run at T in this lane:
  - re-run: C1, C1b, C2 (read), C3, C3b, C4, C5, C6, C9, C10, C14, C15, C16 and the sabotage floor (14);
  - run new: C21-C27, the anchor map (12 rows by location) and the kit census;
  - not re-run: C7, C11-C13 and C18-C20 were re-read at T rather than re-printed in full;
  - C8's compiles are rev 1's and were not re-run: rev 2 ran no compile. r238's critics re-compiled 5 witnesses and
    those held.
- Counts built from a name list are marked as floors: the sabotage rows by name (14), the kit census (at least 93).
- No algorithm, field layout, schedule or test design sits outside "What the design step must decide". The order
  key and the trace fields in H10 are named as inputs and record fields, not as a layout.
- Every CHAIN->TABLE, SHARED, ACCESSOR and WIDEN row appears either in the remodels or as a register row:
  - S3 as SP-1; S12 as SP-2; S11 as SP-3;
  - S1, S2, S5, S6, S8 and S10 in RM-1 or FU-1;
  - S13's copies ride A-KIND;
  - K2 is the kit's, under D146.
- Plan rows are cited by TAG and spec sections by § (limits.md §8b¶1, match_api.md §6.3.4¶3 and §6¶18).
  `make -s test-plan-lint` passed (2 checks, 0 failed). `make -s test-spec-history` passed (11 checks, 0 failed).
  docs/design/CLAUDE.md is 10,528 bytes (limit 12 KB); `scripts/check_claudemd_size.sh --staged` passed at commit.
- Scope: I wrote docs/design/spans_arch.md, the one docs/design/CLAUDE.md line and this report. I made no edits to
  src/, cli/, lib/, memfn/src/, tests, architecture.md, plan.md or decisions.md. Scratch files are in
  /var/tmp/pcrec-claude/scratch/spansarch2/ (the decisions and architecture copies at T, the census lists).
- The note is a living note that already existed at top-level docs/design/ (rev 1). D205's family-subdirectory rule
  is for NEW files, so it stays where it is.

## STATE AT HANDOFF

STATE: done. Branch lane/spansarch2. The note commit is aa09d449e; the report commit follows it. T = bea851562 is
unchanged. The last rulings-file entry applied is R2 (main, 2026-12-15, after r238). The file holds R1 and R2 only,
and I re-read it before each commit and before this report. OWED: none. For main: rule DIS-1..5; update the plan STATE
text for [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD] and [OPT-3-RUNEND]; relay `exit-set-form` and `prime-span-in-unit` to the
owner. The next step is a critic round on rev 2, run by a reviewer other than this architect.
