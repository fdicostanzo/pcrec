# [CLASS-RUN-SKIP] R-54 with R-53 at k = 1: the class-run skip and the one-set find: architecture note
STATUS: ACCEPTED 2026-12-15 by the kit manager after r238 + r239 and a manager diff-check of rev 3 (DIS-1..DIS-6 stay OPEN for main's ruling; the design step reads them as REQ-OPEN). Was: DRAFT rev 3 (lane spansarch3, 2026-12-15; a FRESH architect applying review r239,
docs/dev/reviews/2026-12-15-r239-memfn-spans2.md, as ruled in its "Manager's ruling": every FIX-NOW item; G14 and G20b
as the manager ruled them; G36 NOTED). Rev 2 (lane spansarch2, aa09d449e) was READY WITH LISTED FIXES (r239); rev 1
(lane spansarch, f7b928b8f) was NOT READY (r238). Marks: `[r239 Gn]` on text a rev-3 finding changed; `[r238 Fn]`
marks survive from rev 2. Every record a G-item cites was re-run or re-read at T by this lane before it was written
here (the architect skill's revision rule); where the re-run differs from the finding's text, the note says so.
PREMISE TEST (the brief's; re-run first, C28) [r239 G5]: at T NO `mf_site` field separates the STAY site from an
UNBOUNDED EDGE site. memfn_sites.def declares STAY, EDGE, VMSPAN and VMSTRIDE with identical rows (`MF_OP_SKIP,
DELEG_H(MF_H_ADVANCE), MF_TK_SET, DELEG_LOOP, MF_USE_POSITION, DELEG_ENTRY_NONE`); `pcrec_memfn_site` writes only
row-independent fields plus `policy`, equal for all four (`DELEG_LOOP`); `pcrec_memfn_advance_site` writes `body`,
`form`, `op`, `handoff`, `reverse`, `empty`, `use`, `span_hi`, `count_by_caller`, `pred.nterm` and the term sets, and no
`site_kind` (the only `site_kind =` writes in src are emit_dfa.c 7869 and 9915 and known.c 672); `stay_advance` and
`edge_advance` with `span < 0` state `stride 1`, `span = MF_SPAN_UNBOUNDED`, `count` NULL, `subject` NULL; `mf_site`
has no row or site-id field, and `pcrec_memfn_emit` passes its `DelegSite id` only to `deleg_check` (and, in the trace
build, `routed_record`). The two differ only in the set's bytes and the hook TEXT (`more`, `member`). VMSPAN at stride
1 differs from them only by the hook text `.s = "subject"`. VMSTRIDE (`pred.nterm > 1`) and a COUNTED edge
(`count_by_caller`, `span_hi`) ARE distinguishable by existing fields. The premise of G5 HOLDS as the review's
verifier (V1) narrowed it; RM-1 carries it below.
FORM: full   (trigger: at least 8 existing pcrec decision sites touched that are neither AS-IS nor "already satisfied":
S1, S2, S3, S5, S8, S12, S13 and, conditionally, S11, S14, S15; and at least 4 kit decision sites: KS1 (`fd_rows[]`),
KS2 (`fd_scope`), KS4 (Table E), KS7 (`generic_body`'s handoff dispatch) [r238 F15; r239 G21]. Mechanisms added: on
the existing STAY site, facts sent DOWN that today are not stated (the states pcrec offers and their stay sets; under
the readings that need them an order key and a SCOPING fact that keeps a skip-or-step row off EDGE/VMSPAN [r239 G5];
the range and the walker kind on every ADVANCE site) and, under DIS-2 readings B, C and D, a choice reply read UP,
whose carrier and count are OPEN (DIS-2): under B per-state results (one `mf_site` per define), under C one verdict
per state, under D a per-machine list from a new call; under reading A no reply reaches pcrec before it writes the
tables [r239 G3]. Whether a SECOND, per-site `reads_table` reply exists is DIS-6 (OPEN) [r239 G1]. No new table,
pass, record kind, AST kind or option family in pcrec)
Kit-row LABELS [r239 G24]: rev 2's kit rows K1-K6 are relabelled KS1-KS6 here ("kit site"), because the kit already
uses "K1" for its reference functions (memfn.h, "K1: the primitives' REFERENCE functions"); KS7 and KS8 are new in
rev 3. "K1" elsewhere in this note means flipspike's K1 cells only.
TREE: T = bea851562, KEPT from rev 1: the code has not been asked to move, and this lane's branch (lane/spansarch3,
cut from the kit branch lane/memfn-spans at 6793cd779) differs from T only in docs
(`git diff --stat bea851562 6793cd779 -- src memfn/src memfn/include cli lib tests` prints nothing). Every command
below runs from any checkout as `T=bea851562; git grep -n -E 'PATTERN' $T -- PATHS` (`GG`; `-P` where it says so) or
`git show $T:PATH` (`GS`); under zsh write `${T}:PATH`. "Built at T" (C8 only) = rev 1's `build/pcrec`, built at T on
the Mac with `make -j8 CC=gcc-16 build/pcrec` (GNU gcc 16); rev 2 and rev 3 ran NO compile: their new rows are code
reads at T.
REQUIREMENTS (each read at T): memfn/docs/requests.md R-53 (its D210 amendment and its 2026-12-15 owner Note) and
R-54; plan rows [CLASS-RUN-SKIP], [FLIP-LOSSES], [OPT-3-RUNEND], [OPT-NEG], [PRIME-SPAN], [SPAN-ISEL], [MEMFN-PAIRSTOP],
[MEMFN-PAIRSIMD], [OPT-A], [FREESTANDING], [CAND-SPAN]; docs/design/dfa_engine/flipcand_arch.md rev 3 (ACCEPTED by
the manager's diff-check after r237: plan row [FLIP-LOSSES] "arch note flipcand_arch.md rev 3 ACCEPTED (r235, r237)";
its own header line still reads DRAFT rev 3); docs/dev/lanes/lossread_report.md (C1, C2, C4), flipspike_report.md,
jitloss_report.md; docs/dev/opt3_dfa_scan_measurement.md §3, §4, §7; docs/design/eng_compose_arch.md (HAND-OFF column,
[PRIME-SPAN]'s placement); docs/design/memfn/integration.md §2.4, §14.3, §15.7, §15.9; memfn/NOTES.md "The boundary with
pcrec"; memfn/docs/ideas.md (2026-10-10 VM start-set skip and negated spans, 2026-12-09 [PRIME-SPAN], 2026-12-10
stride-sampled class runs, 2026-12-15 resumable memchr); docs/design/memfn/requirements.md §1.3 (the kit's F menu,
F1-F13, ranked) [r239 G24].
REQUIREMENTS PAST T (FREEZE DRIFT, read on origin/main at d2821e351 = T + 8 commits, no code: `git diff --stat
bea851562 d2821e351 -- src lib cli memfn/src memfn/include tests` prints nothing) [r239 freeze drift, G32]:
- docs/design/dfa_engine/flipcand_design.md rev 0 at d2821e351 (`git show d2821e351:docs/design/dfa_engine/
  flipcand_design.md`; merged by d2821e351 from db28f7546): STATUS "PROPOSED rev 0 ... Not yet reviewed. No build go".
  A requirement input for the DIS readings (its "THE OPEN SEAM QUESTIONS" table and its "WHAT IS FIXED on pcrec's
  side" list), NOT a ruling. Cited below as `fd`.
- [FLIP-LOSSES] `flip-flag-budget` RULED (commit 63aae94f0): owner 2026-12-15 "flip-flag-budget: agree with lean. In
  particular we should do the flag cleanup next session"; the plan row's ruling line: "no public bit at design time; a
  mechanism still slower after the discussion waits for [FLAG-DEMOTE] first". Settles H9's design-time answer (below).
- [FLIP-LOSSES] `flip-verify-home` RULED (commit 921f1eac6: "build (b) now as a filter"). Concerns flipcand's (b),
  which this note does not map; it settles or reopens no DIS item.
- [FLAG-DEMOTE] next line (63aae94f0): "NEXT SESSION's work; GO of 2026-11-12 stands; 5 bits free, bit 55 reserved by
  the kit" (bears on register rows 8 and 47, Register section).
OWNER RULINGS (verbatim, as the record quotes them): D210 (`simd-default`, 2026-12-14: "we pull out at the end when
our competition is ourselves": scalar first); owner 2026-12-15 on R-53: "the R53 item has a suggested approach of
looking at the negative class but consider it a suggestion." (a candidate arm, not binding); owner 2026-12-15
`negspan-design`: "let's start kit on spans. Write it up and I'll start kit to take it on. It will do the same scalar
work to start with anyway" (requests.md R-54's gloss, MAIN's words and not the owner's [r238 F8]: "This LIFTS the
2026-10-11 'spans unscheduled, no kit build time' ruling FOR THIS UNIT; the rest of [SPAN-ISEL] stays unscheduled");
owner 2026-12-15 `flip-recovery-bar`: D186's per-regime bar governs, "confirm but discuss the narrowing when or if it
occurs first". "Basic units" (compose, no second finder) is D186 Relations' PARAPHRASE of the owner's 2026-11-02
direction ("scenarios composed from basic units (memory pcrec-kit-basic-units)"); there is no verbatim owner record of
it at T [r238 F7].
LANE RULINGS APPLIED (spansarch3_rulings.md, R1-R3; R1 and R2 carried from spansarch2): R3 (manager, 2026-12-15,
ruling r239): every FIX-NOW item; G14: `exit-set-form` keeps its lean, loses the word "PROPOSAL", and is "asked only
AFTER main rules DIS-1, or by main alongside that ruling"; G20b: per-builder events for FU-1, the "priming walk"
walker-kind value booked to U-3 / [PRIME-SPAN]'s event; G36 NOTED; the DIS list stays OPEN and unresolved, with
DIS-6 and the order key added and DIS-4/DIS-5 re-posed. R1 (manager, 2026-12-15): flipcand_arch.md rev 3 maps pcrec's CONSUMER
side of the STAY seam (its seams section, RM-5, H12); this note CITES it and covers the KIT site, its forms and its
choice row (plus the M2.1 delegation remodel and the R-53 k-family shape); where the two notes disagree about a seam
fact, the difference is LISTED, never resolved here. R2 (main, 2026-12-15, after r238): "RM-5 is MAIN's: a pcrec-side
primitive under src/, built in a main lane. spans_arch cites flipcand RM-5 as the governing text, and RM-A is a pointer
to it." DIS-1..6 are ruled by the NEXT main session: each is listed OPEN with its readings, nothing resolved, and the
body below speaks of a disputed fact only "under reading X" [r238 F1-F4; r239 G1, G4, G6].
REGISTER READ: docs/dev/guide/architecture.md ride-along register @T (rows 1-54); docs/design/stream/roadmap.md @T
(A-SKIP, A-PLAN, A-KIND, A-REV, A-DFATOP, A-SEAM, H-SITES, H-ABI, H-COUNTS) [r238 F24, F26].
REQ-OPEN: R-54 and R-53 have NO kit response at T (`GS memfn/docs/responses.md | grep -c 'R-5[34]'` prints 0):
every site whose shape depends on the kit's reply form is marked `REQ-OPEN R-54` or `REQ-OPEN R-53`.

Scope. R-54 asks the kit for ONE site that answers "from walker position `at`, in a state (or loop) that stays on byte
set STAY, the first position whose byte is not in STAY, bounded", with a skip-or-step CHOICE ROW (D186), and asks that
the existing M2.1 stay skip (`pick_skip_states`, its 192-of-256 rule) be delegated to that row first. R-53 asks for
the find "first position whose byte is in S", k = 1 first. R-54 is R-53's k = 1 with S = EXIT, the complement of
STAY: composed, never a second finder. This note maps both onto today's tree: where pcrec describes these sites, what
it states and what it decides, where the KIT decides today (its finder table and the rows beside it, KS1-KS8) [r238
F15; r239 G4, G21, G22], what must change
shape before the kit's rows can act, and what the design must decide. It designs no kit form, no row condition and no
fact layout. (E) of [FLIP-LOSSES] is the accepted sibling note's; this note names it only as a consumer.

THE SHAPE AT T IN ONE PARAGRAPH (C4-C7, C15, C16, C21-C24). Both operations exist at the kit seam and in the kit's
vocabulary: `MF_OP_FIND` ("first cand in [lo,hi) satisfying the predicate") and `MF_OP_SKIP` ("first cand in [lo,hi)
whose byte is NOT in the one SET term"). The kit's generic renderer has ONE loop for both ops in `core()`
(`memfn/src/generic.c` `find_loop(..., s->op == MF_OP_SKIP, ...)`), but `generic_body` sends EVERY `MF_H_ADVANCE`
site to `stmt_advance` BEFORE `core()` (generic.c 711-714), and `stmt_advance` pastes pcrec's `more`/`peek`/`step`
hooks and tests members through pcrec's `member` hook when present: so `find_loop`'s SKIP path serves only the
RETURN and ASSIGN handoffs, which no DELEG row uses for a SKIP. "One loop for FIND and SKIP" holds for the class-run
site only under H2's second branch (SKIP/ASSIGN) (KS7) [r239 G21]. The kit's DECISION of "which form finds the next
byte of one set" is a declared first-match table, `fd_rows[]` (memfn/src/finder.c, walked by `kit_walk` through
`fd_find`, asked by `select_arm` before the `arms[]` walk), whose scope `fd_scope` admits only a forward FIND/STMT
site over one term: no ADVANCE site, no reverse site (C21) [r238 F15]. It is not the only kit table that picks a form
by member shape: ofsskip.c `fn_rows[]` (slot `FN_BODY`, `fn_table`, also walked by `kit_walk`) picks `FF_NONE` /
`FF_PAIR` / `FF_MFIND` / `FF_LIBC` for the OFS frame's body, and is the ONLY row family at T that picks `FF_NONE` (no
`fd_rows[]` row does) [r239 G4]. pcrec describes the two operations through two primitives:
`pcrec_emit_find` (`PcrecFind`: one SET term, the subject, the position, the length and the D11 holdback stated as
values, NO direction; six builders; DELEG rows PF, MLINE, LMHIT) and `pcrec_memfn_advance_site` (`PcrecAdvance`: the
set stated "descriptive only", the membership test, the bound, the peek and the step passed as OPAQUE pcrec text, plus
a `reverse` flag; three builders; DELEG rows STAY, EDGE, VMSPAN, VMSTRIDE). So the composition R-54 asks for has a
SKIP renderer kit-side today (for RETURN/ASSIGN) but not its decision (KS2 refuses an ADVANCE site), and the ADVANCE
site the class-run skip uses today renders through pcrec's hooks; on pcrec's side an ADVANCE site does not
state its range as values, and the STAY site's CHOICE (which states get a skip) is made by pcrec before any site is
described.

## Goals served

- Goal 1 (one home per question). "Which walker states take a class-run skip" leaves pcrec's `pick_skip_states` for
  the kit's skip-or-step row as R-54 (2)-(3) asks; HOW MUCH of today's rule leaves (the threshold only, or also the
  order and the cap) and in which call is OPEN (DIS-2, DIS-3) [r238 F1, F2]. "Find the first byte in a set" keeps its
  one pcrec describer at k = 1 (S10, already satisfied for FORWARD sites; reverse members WIDEN it, S10/S15, F17) and
  its kit decision table (KS1; `fn_rows[]` FN_BODY asks the same member-shape question for the OFS frame's body,
  KS1's row) [r238 F15; r239 G4]. k >= 2 already has two describers beside S10 (COVER and OFS, S11) [r238 F27]. The
  class-run skip is the same kit SEMANTIC question as the one-set find (SKIP over STAY = FIND over EXIT). Where its
  skip-or-step DECISION lives kit-side depends on DIS-2 [r239 G4]: under reading C (a per-state verdict; pcrec keeps
  the order and the cap) it is a per-site row of KS1 (or a slot of the same table, D190 "each piece is a table"),
  with `wf_support[]`/`ren_stream[]` rows so a STEP pick is renderable (KS4); under readings B and D, and under DIS-3
  readings (i)/(iii) where the kit holds the cap, the decision is a choice ACROSS states that KS1's per-site
  first-match walk does not express today (KS1), so its home is OPEN with those items.
- Goal 2 (data with its code; a shape states its inputs). `PcrecAdvance` covers "paste pcrec's test" only; R-54's
  consumers need the run's range stated as values (S5, S6, S8: WIDEN); `PcrecFind` states no direction (S10, WIDEN for
  reverse members). The pure-stay answer gets its one primitive in flipcand's RM-5 (register row 52, S4).
- Goal 3 (seams). The STAY module seam gains facts DOWN and, under DIS-2 readings B-D, a choice reply UP (count and
  carrier: DIS-2); whether a second, per-site `reads_table` reply exists is DIS-6 [r239 G1]. It is a MODULE seam
  (pcrec <-> kit, D146), where facts may travel both ways. Its FRAME (callbacks, an opaque pointer, C-text hooks)
  does not survive a text round trip today, and both notes now say so; whether FU-1 or A-PLAN's step must change it
  is DIS-4 as re-posed [r238 F4; r239 G9]. No layer back-flow is added.
- Goal 4 (ride-along). Register row 52 RIDES with flipcand's RM-5 at that unit's own event (owner: main, R2); how
  its "else any other change to those readers" clause reads for RM-1 is disposed in the Register section [r238 F9;
  r239 G8]. Roadmap A-PLAN's trigger ("any R-n that changes how a site is chosen") is MET by R-54; what it carries
  depends on DIS-2, per reading in the Register section [r239 G30]. A-KIND is CONDITIONAL on the kit's answer about
  the walker kind [r238 F1, REGISTER-6]. H-SITES, A-SKIP, A-REV, A-DFATOP, A-SEAM, A-VERDICT, A-ISL, A-REC, H-ABI,
  H-COUNTS are disposed in the Register section [r238 F24-F26; r239 G32, G37].
- TRADED: none against a goal. Against the GATE: the first unit (RM-1) is byte-identical in emitted C under every
  DIS-3 reading; under the readings that keep a pcrec-side 4 it either carries D149's labelling (a `limits.def` row,
  a declared `--list-limits` mover, or a cited limits_check.sh allowlist entry) or says the labelling is deferred
  (RM-1's gate) [r238 F2; r239 G7]; every later admission (E's seed states, [OPT-3-RUNEND] (a), [OPT-NEG]'s forms) is
  a D186 CHOICE change carrying per-regime evidence under `flip-recovery-bar`.

## Requirements read

- R-54 (requests.md @T): the semantic operation, the facts per site ("STAY/EXIT as a 256-entry table and as a short
  byte list when |EXIT| <= 3; the walker kind (forward DFA state, hosted-DFA seed state, VM class loop, priming walk;
  direction); the bound the skip must respect (D-rule "bound every skip at n-1, not n"); whether the run is unbounded
  or {n,m}. The boundary transition stays pcrec's."), asks (1) contract and forms, scalar first; (2) the CHOICE ROW
  skip-or-step with per-regime evidence; (3) "the delegation of the existing M2.1 site first (byte-identical or a
  declared mover list), so `pick_skip_states` and its 192 rule retire into the row" [r239 G16: rev 2 dropped the
  parentheses].
- R-53 (requests.md @T): "find the first position p in [at, end) such that, for each i in 0..k-1, subject[p + i] is in
  byte set S_i (each S_i given as a 256-entry membership table or a short byte list; ...)"; k = 1 first (C1 and the
  scan share of C2); scalar first after D210; "say what pcrec must hand over that it does not today (main's side is
  plan [CAND-SPAN], built by main when your design names the fact)"; "Fold or supersede [MEMFN-PAIRSTOP] /
  [MEMFN-PAIRSIMD] if this is their general form (say which)" [r239 G16: rev 2 cut both clauses without an ellipsis].
  The owner's 2026-12-15 note makes [OPT-NEG] /
  lossread §3's negative-class approach a CANDIDATE arm only [r238 F3: the "or a short byte list" clause, omitted in
  rev 1].
- CROSSED BY A RULING (not a stop: it changes a field's form, not what is built) [r238 F3; r239 G13]: R-54's "as a
  256-entry table AND as a short byte list when |EXIT| <= 3" states one position in TWO shapes at once; R-53's "a
  256-entry membership table OR a short byte list" states it in ONE shape, either one, at pcrec's choice (two allowed
  spellings, not two shapes beside each other). D187 (owner, END STATE, 2026-11-04), the OWNER's words: "If possible,
  in the end, I'd like all positions to come through the normal general set form and be converted (back) into cubes
  for optimization." The filer's MEANING line (not the owner's words): "A cube (t, mask) is DERIVED from the set where
  an optimization wants it, never carried beside it, so two shapes of one position cannot disagree." D187 addendum 1:
  its heading sentence "lossy cubes are a reader's method, never a second shape" is the FILER's, which the owner
  approved ("Addendum 1 (owner, 2026-11-06; "ok, that sounds good")"); the owner's own words there are "ok, that
  sounds good" [r239 G15]. D187 is an END STATE, not a build order, and the seam at T is not at it:
  `pcrec_memfn_wpos_cube` states a window position as a cube (memfn_sites.h, "every byte, or the cube {x : (x & mask)
  == byte}"). Whether the STAY set is stated once (today's term, `pcrec_memfn_term_set`) with EXIT and the short list
  as the kit's derivations, or in R-54's two shapes, or in one of R-53's two spellings, is DIS-1 (OPEN); the owner
  CONFIRM `exit-set-form` is asked only after main rules DIS-1 (R3).
- The accepted sibling note (flipcand_arch.md rev 3), relied on, not re-derived: S16 (the choice moves to the kit's
  row, R-54 (3)), S29 (the STAY site and its builder), RM-5 (row 52's primitive, the GOVERNING text for RM-A, R2), "THE
  M2.1 DELEGATION ... is [CLASS-RUN-SKIP]'s unit, NOT this note's", H12 (pcrec's consumer of R-54's reply), the A-PLAN
  and A-KIND readings. Where it and this note differ: DIS-1..6. flipcand_design.md rev 0 (`fd`, PROPOSED, past T) is
  read for the readings only [r239 freeze drift].
- Measured records relied on: lossread C1 (`while (!table[s[p]]) p++` at 6-7 instr/byte, 22 of 70 capability
  patterns), C2, C4 (the VM span loop's bitmap test, 12 instr/B; the hybrid walks the same line); opt3 §3 (a skip
  entered after the step skips only the 2nd..nth byte of a run), §4 (the SIMD crossover is about 32-byte runs),
  [OPT-3-RUNEND] (runs of 2-6 bytes pay a ~19 c mispredicted exit: a net loss on non-periodic text); flipspike (E's K1
  movers x10-x25; the resumable scalar memchr REFUTED, x1.14-1.47 slower); jitloss (13 cells inside glibc memchr on a
  frequent byte: [OPT-A]'s); D13 (the relative "stay/live" rule measured a 27% REGRESSION on the reverse machine and
  was reverted; D13's own text: "`tests/codegen/run_codegen_tests.sh` now asserts the state stays skip-INELIGIBLE, so
  the idea cannot be re-landed on plausibility alone"). "Do not re-attempt without measuring the REVERSE machine
  specifically" is emit_dfa.c's comment above `pick_skip_states` (5501-5503), not D13's text [r238 F7].
- RULINGS THIS NOTE CROSSES (C19, re-run at T for rev 2 with the wider pattern below), each disposed [r238 F7]:
  - D11 rule 1 (bound every skip at n-1): RELIED ON (the holdback fact).
  - D13: RELIED ON as the row's known hazard; its run_codegen M2.10 assertion ("narrow-alphabet dense pattern stays
    skip-ineligible") BINDS RM-1: the kit's first row (or, under DIS-2 reading A, pcrec's own pre-pick) must keep it true (RM-1's checks).
  - D77: RELIED ON (SP-1, SP-3, FU-1's event).
  - D81: CROSSED. Its text names `pick_skip_states`: "NEXT stamp candidate ([DD-13]): the M2.1 self-loop skip
    (`pick_skip_states`), a per-state activity count — family (b), naming decision owed." Once the kit chooses, any
    such stamp is an interface event (D207): handed to H9/H10. (Rev 1's "No other D-row names `pick_skip_states`" was
    false.)
  - D82 (the emitted artifact's gcc compile time is acceptable for a layered, selected form): NO CONSEQUENCE. Rev 1's
    quote "axis-I addition ... own stamp value, deny/force flags" is the [OPT-NEG] PLAN ROW's text ("under D82"), not
    D82's, and D146 does not supersede D82. [OPT-NEG]'s 2026-09-02 axis-I premise is superseded in practice by D146's
    delegation (the scan edge's loop is a kit ADVANCE site since R4h): [OPT-NEG]'s form is a kit form of R-54's site.
  - D91 (budget 2, in-loop): RELIED ON (STAY/EDGE/VMSPAN are `DELEG_LOOP`).
  - D139 item 2 (the scan edge's test comes from T4 `ROWS`): RELIED ON where pcrec still spells a member; NOT crossed
    by a kit form that searches the set (a search is not one-position membership).
  - D146, D147: RELIED ON.
  - D148 (START-SET: `cand_rows[]`, and the single deny `-fno-start-set` with NO force flag, Q3): RELIED ON for S12/SP-2
    (the rows SP-2 re-keys are D148's) and H9 (a deny-only precedent).
  - D149 ("Tuning constants are suspect: measured, derived, or left to the compiler; never adopted silently") and D198
    (c) (owner: "why any bound at all? why the artificial constraint?" ... "agree. avoid arbitrary tuning constants
    like that."): BIND the 192 and the 4 in EITHER home (DIS-3): each lands measured, derived or labelled.
  - D157 (memfn RQ-2 states RARITY AS A RANKED ARRAY): its Why sentence BEARS on DIS-3: "any rule about which or how
    many positions to use is a method, and choosing methods is the kit's job" (by analogy for a state count). Rev 1
    cited D157 for "pcrec's facts are main's"; that is R1's own wording, not D157's [r238 F7].
  - D169 (R17-b' B4's default under unknown landing predictability is V1) and its ADDENDUM, which REVERSES it: "use the
    walk when the subject is not known ... a set-FIND site uses the WALK; V1 or a wider mask form is chosen only where
    a measured or caller-stated regime says the stops are sparse or irregular". BINDING for R-53 k = 1's set forms and,
    by R-54's composition (SKIP over STAY = FIND over EXIT), for every |EXIT| > 1 class-run form: the standing default
    is the WALK (H6, H8). Rev 1 read D169 only as "no choosing by subject at compile time".
  - D176 (stop-ranking rulings; [MEMFN-PAIRSTOP]'s origin): its Standing rule BINDS every kit form R-54/R-53 adds.
    The owner's words: "going forwards, update measurement scripts when new methods appear."; the filer's elaboration
    beside them: "Any new find/scan/skip/verify method adds its measurement card in the same change" (H6) [r239 G15].
  - D21 (optimization waves): NO CONSEQUENCE for the shape; its list names "*memchr2/memchr3* for 2-3 escape bytes"
    among the algorithmic wave's items ([OPT-A]'s lead): the measured customers of the k = 1 two/three-byte forms
    (SP-2's event) [r239 G17].
  - D23 (ASCII case-insensitivity folds): RELIED ON where a negated class meets folding: "negated class must be folded
    on the POSITIVE set and then complemented". The STAY set pcrec states is the machine's post-fold set, so a kit
    derivation of EXIT by complement (DIS-1 reading B) is a complement of an already-folded set and does not
    re-fold [r239 G17].
  - D161 (memfn's remit; "search for the window" fed by SPANS): BEARS on DIS-3 like D157: "Which span, which
    positions, which form, and when a span is worth using are the kit's" (by analogy for a state count) [r239 G17].
  - D162 (the analysis object; its "Structure" ruling): RELIED ON for H2, H7 and S15: "the REVERSE DFA seeded at the
    landmark is the SCAFFOLDING, the one general mechanism; SCAN EDGES are the optimization inside it (a state that
    loops on a class runs as the kit's scan)" (the parenthesis is the filer's gloss of the owner's ruling; the owner's
    words there: "with this in place, we could widen the reverse dfa scope incrementally as needed. Plus, the scan
    edge optimizations benefit forward dfa."). A class run inside the reverse or landmark walk is a kit scan, so a
    reverse member (S15 (a), the reverse STAY site) is the same site family, not a pcrec-private loop [r239 G17].
  - D186: RELIED ON (unit vs choice; the delegation is no choice change). Its Relations line: "The choice table is the
    kit's PLANNING face (... A-PLAN)" BEARS on DIS-2.
  - D187: CROSSED by R-54's and R-53's wording (above); DIS-1.
  - D190 ((search, stream, check): "Each piece is a table"; "libc memchr supplies only one-shot"): RELIED ON as the
    ruled general form of KS1-KS6 and of U-2 [r238 F15, F20].
  - D195 (a deny flag only if slower on real input): HANDED to the design (H9).
  - D197 (the kit's fused inline one-member finder row is "an UNPICKED MEASURING INSTRUMENT ONLY"; "a fused WIN
    triggers building the ruled split shape, under its own owner go"): RELIED ON for U-2's trigger and the
    [FREESTANDING] sibling [r238 F20].
  - D200: this note's step. D207 (the abi number marks the INTERFACE): RELIED ON for every gate, as corrected in
    "Remodels" [r238 F12]. D210: RELIED ON.
  C19's pattern at T (rev 2): `GS docs/dev/decisions.md | grep -n -i -E 'pick_skip_states|stay skip|self-loop
  skip|skip eligib|memchr2|negated class|choice row|R-5[34]|CLASS-RUN|PRIME-SPAN|PAIRSTOP|one-member finder|set-FIND'`
  plus the headers of every D-row named above. `pick_skip_states` hits D13 (362) and D81 (5833) only. Rev 3 adds
  D162 (found by its "loops on a class" sentence, not by the pattern) and disposes D21, D23 and D161, which rev 2's
  widened pattern hit (`memchr2`, `negated class`, spans) and left undisposed [r239 G17].
- BUILT OR SUPERSEDED AT T (C20, by tag AND by name) [r238 F19, F21]: nothing of R-53, R-54 or [CLASS-RUN-SKIP] is
  built (their commits are ledger, plan and D210 text). PARTLY BUILT under other names: [MEMFN-PAIRSTOP]'s "any
  two-byte set at any position" (its plan row's status line; its title: "ANY TWO-BYTE SET AT ANY WINDOW POSITION")
  [r239 G16] is finder.c row `PAIR` (`SF_TWO_MEMBER`, "a window site's stop of two bytes, any two, at
  or past the candidate: two memchr streams") with body row `fn-pair` (ofsskip.c `fn_rows[]`); [MEMFN-PAIRSIMD]'s
  arbitrary-pair SIMD form is generalised by memfn/src/vany.c ("any of K arbitrary bytes, K 2..3 ... it generalizes
  plan row [MEMFN-PAIRSIMD]"; `mf_kernel_find_any`, no caller in src/ or memfn/src outside vany.c: UNROUTED);
  [OPT-3-RUNEND] (a) "the skip loop generalised ... to EVERY self-looping state" exists for SCAN-SHAPED self-loops as
  scanedge.c's unbounded one-state chain ("`[a-z]*` is the same shape with F == u_0 — an UNBOUNDED chain of one
  state"). Those three plan rows' STATE text (not-started) is stale: PLAN, main's (r238 ruling). [OPT-NEG]'s "axis I
  ... range and bitmap" premise (2026-09-02) is SUPERSEDED (above). ideas.md 2026-10-10's "the VM attempt loop's
  start-set skip ... is NOT a kit site" is SUPERSEDED: it is PF's `vm_hat_find_of` today (S10).

VOCABULARY (nouns and verbs the feature acts on, with the tree's identifiers; each grepped at T, C1-C24):
- the class-run skip: `MF_OP_SKIP`, `MF_H_ADVANCE`, DELEG rows `STAY`, `EDGE`, `VMSPAN`, `VMSTRIDE`; `PcrecAdvance`,
  `pcrec_memfn_advance_site`, `adv_member`; `stay_advance`, `dir_fwd_skip`, `dir_rev_skip` (the `DfaDir.emit_skip`
  method), `edge_advance`, `vm_span_advance`, `vm_emit_span_scan`; manifest rows `PRIMESYNC`, `VALID` (pending).
- the choice: `pick_skip_states`, `bestcnt = 191`, `DfaForm.nskip`, `DfaForm.skip[4]`, `dfa_form_derive`,
  `emit_scan_loop`'s `kw` chain; the exclusions `state_acc_varies`, `DState.scan_span`, `DfaDir.prefilter_owns_start`.
  Kit side [r238 F15]: `fd_rows[]`, `fd_table`, `fd_find`, `fd_scope`, `select_arm`, `kit_walk`, `fd_form` (`FF_NONE`
  = no search, i.e. STEP), the row `basis` column (`FB_MEASURED`/`DERIVED`/`UNMEASURED_DEFAULT`), `plan_cost.def`
  (`MF_COST`), `fields.def` (`MF_FIELD`, `absent` HOOK/VALUE/OBLIG). Rev 3 [r239 G4, G21, G22, G25-G28]: `fn_rows[]`
  (`FN_BODY`, `fn_table`), `wf_support[]`, `ren_stream[]`, `wf_renders`, `fd_holds`, `WF_NO_SEARCH` (= `FF_UNSTATED`,
  kit.h), `generic_body`/`stmt_advance`/`member_test`, `kit_pos_*` (kit_pos.c; "complement": 0 hits there),
  `set_facts`/`find_facts` (finder.c), `set_size`/`memchr_shape`/`pf_shape_at` (pffind.c), `gate_contract.serves[]`
  (kit.h), options.def (`MF_OPT`), `wf_wsearch[]` (window_ask.c, `mf_wsearch`), `wf_spanrows[]`/`wf_spantable` (wfS).
- the reply [r238 F1, F6]: `pcrec_memfn_define`, `pcrec_memfn_defined`, `pcrec_memfn_emit` (the one-call door),
  `mf_ask`, `mf_wdecide`, `mf_result` (`reads_table`, `cls`, `row`), `mf_class.exists`, `mf_art_end`.
- STAY / EXIT: `stay_set`, `emit_stay_table` (`<p>_<machine>_stay<K>`), `pcrec_memfn_term_set`. EXIT: ZERO hits as an
  identifier (`exit_set|EXIT_SET|exitset`: 0 in src, memfn/src, memfn/include): a new word, not a new shape (D187).
- the one-set find (R-53 k = 1): `MF_OP_FIND`, `MF_H_ASSIGN`; DELEG rows `PF`, `MLINE`, `LMHIT` (one term), `COVER`,
  `OFS` (k terms); `PcrecFind`, `pcrec_emit_find`, `find_site`, `find_define`, `find_use`; builders `pf_site_of`,
  `pf_find_of`, `vm_hat_find_of`, `cand_pf_site`, `mline_find_of`, `lm_find_of`; `pcrec_cover_site` (known.c),
  `window_reply_ask` (OFS); start-table rows `memchr`, `memchr-bounded`, `byte-class`, `byte-class-bounded`,
  `first-class`, `first-*-bounded` in `cand_rows[]`; `DFA_PF_ONE_BYTE`/`DFA_PF_BYTE_CLASS`, `PF_SCAN_BYTE`/`PF_SCAN_SET`;
  tables `<p>_can_begin_match`, `<p>_start_set`, `<p>_start_bytes`, `<p>_landmark_bytes` (`PcrecFindTable`). Kit side:
  `PAIR`, `fn-pair`, `ren_search[]` (`RB_PAIR`), `vany.c`, `fn-mfind`/`FF_MFIND`/`mfind_text` [r238 F19, F20].
- the walker kind: `mf_site_kind` (`MF_SK_*`), `site_kinds[]`, `site_kind_of`, `SiteKindSite` (`SKS_PRE`, `SKS_PF`,
  `SKS_HAT`); its name copies `pick_kind_name[]`, `routed_kind_name[]`, finder.c's `MF_SK -> CL_*` switch and
  `kind_name` [r238 F18], and the kit's further copies fields.def's per-kind `MF_CLASS` rows and the `site_kind`
  `MF_FIELD` class mask, finder.c `KD_ALL`/`KD_STOP`, and the range checks `in_enum(s->site_kind, MF_SK_REPORT)`
  (compose.c 853, window_check.c 109) [r239 G23]. "walker kind": ZERO hits (`walker_kind|walk_kind`). The hosted-DFA seed state: the sibling
  note's RM-1 (seed-image membership accessor).
- the bound and the run bound: `holdback` (PcrecFind), `mf_site.end_back`, `more` (ADVANCE hook), `span_hi` /
  `MF_SPAN_UNBOUNDED`, `count`, `count_by_caller`; direction: `PcrecAdvance.reverse`, `mf_site.reverse`; `PcrecFind` has
  none (C22).
- regime facts: `mf_site.cand_ppm_lo/hi` (pcrec writes only `MF_PPM_FULL`, C14), "run length": `run_len|runlen` hits
  24 in src, 60 in memfn, none a per-site statement; "skip-or-step" / "class run" as identifiers: ZERO hits
  (`skip_or_step`, `class_run|classrun|CLASS_RUN`).

## Site map

Per R1, rows S1, S2, S4 and S5 are pcrec's CONSUMER side, which flipcand_arch.md maps (S1 = its S16, S2 = its H12's
readers, S4 = its RM-5, S5 = its S29). They appear here ONLY as anchors for the kit-side rows and the M2.1 delegation;
flipcand's rows govern them, and where this note's text differs from flipcand's on a seam fact the difference is a DIS
item. The rows this note owns are S6-S17 and the kit rows KS1-KS8 [r238 F15; r239 G21, G22, G24].

| # | site (file, function or table) | command (at T) | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | emit_dfa.c `pick_skip_states` (5505) | C1, C2 | pcrec CHOOSES up to 4 states per machine that stay on >= 192 of 256 bytes (`bestcnt = 191`, `stay > bestcnt`), greedily by stay count, the LOWEST index winning a tie (strict `>`), output in pass order (= the emitted `if`/`else if` order); it first DECLINES states whose accept varies by class (`state_acc_varies`), states carrying a scan edge (`scan_span != 0`) and the prefilter-owned `s0` (`exclude`) | NEW-SEAM: the CHOICE (or the part of it R-54 (3) moves: DIS-2, DIS-3) leaves for the kit's row and, under DIS-2 readings B-D, a reply comes UP (`REQ-OPEN R-54`; its carrier: DIS-2) [r238 F1, F10]; the three declines are SOUNDNESS and stay pcrec's (both notes); whether they are applied before stating (only eligible states offered: fd "A declined state is never offered") or stated per state as facts (flipcand S16: "as stated facts, never as a pick") is OPEN, listed under DIS-2's facts down [r239 G6]. Whether the function survives as an eligibility half or is deleted whole is DIS-3 [r238 F2]. SECONDARY: SHARED (its per-class `tr[cl] == i` count is a pure-stay read, register row 52) | goal 1; Across the kit boundary; D146 |
| S2 | emit_dfa.c `dfa_form_derive` (14481): the call at 14568; `DfaForm.nskip, skip[4]` (6363); readers: the form-time check (b) "state %d carries both a stay skip and a scan edge" (14600-14604), the table loop in `emit_machine_tables` (14862-14863), the dispatch chain in `emit_scan_loop` (15078-15079) | C3 | ONE writer, three readers, all in emit_dfa.c; the shape holds at most 4 | WIDEN, CONDITIONAL on an admission proposal stating a fifth state on one machine (E's seed states, [OPT-3-RUNEND] (a)) or the cap raised (SP-1): `skip[4]` states it covers 4. Under RM-1 the readers read the chosen list from wherever the DIS-2 ruling puts it (fd's words), and the shape is unchanged while it is at most 4 [r239 G1]. Generic writers: `dfa_form_derive` alone writes `nskip`/`skip` by field (C3); three whole-`DfaForm` copies carry them along (C3b: 15190 `DfaForm f = *rev;`, 15879 `DfaForm rel = *rev;`, 16750 `DfaForm tf = *f;`), so a reply-backed list must stay a value (or be re-read) under copy. Overlap with S7 [r238 F21]: a scan-shaped self-loop state is EDGE's unbounded one-state chain (scanedge.c), and `scan_span != 0` declines it here (5555); which of the two a dense self-loop belongs to is scanedge.c's MACHINE choice, decided before S1 runs | A shape states the inputs it covers |
| S3 | emit_dfa.c `emit_scan_loop` (14983): `if`/`else if (<state> == K) { <STAY site> }` per chosen state on the loop's GENERIC path (15076-15081; `dir_fwd_skip` emits `if (<state> == K)`, 10545); its sibling the [OPT-EDGE] stop predicate (`is_stop`, 6544-6600: every scan-edge head in the machine's top rows, one unsigned compare); the PF block at `s0` | C3, C12 | each chosen state costs one compare per step at every state; scanedge.c names it: "the same kind of budget `pick_skip_states` spends four of" (C12); edges stopped paying it at [OPT-EDGE] STEP 1 | CHAIN->TABLE, CONDITIONAL (same trigger as S2): three in-loop actions (stay skips, scan edges, the s0 prefilter) are dispatched by two mechanisms; the general form is one stop predicate for every state with an in-loop action. Proposed register row SP-1, not a first unit (D77) | Notice siblings; Build under measurement |
| S4 | emit_dfa.c `stay_set` (5574), `emit_stay_table` (5584) | C1b | "the table below and the STAY site's term read this one derivation"; at T both callers of `stay_set` are `emit_stay_table` (5588) and `stay_advance` (10522); the one inline pure-stay read in RM-1's reach is `pick_skip_states`' count (5562) | SHARED: register row 52. Carried by flipcand's RM-5 (owner main, R2), which governs its scope, home, gate and checks; RM-A here is a POINTER to it [r238 F9] | One question, one primitive |
| S5 | emit_dfa.c `stay_advance` (10519), `dir_fwd_skip` (10542), `dir_rev_skip` (10573) | C5, C11 | the STAY site's builder: one SET term from `stay_set`; `member` = pcrec's `<p>_<m>_stay<K>[peek]` (10524); `more` = `scan_position < subject_length` or `scan_position + 1 < subject_length` (views, 10555-10556), or the reverse `scan_more`; `peek`/`step`/`cursor` from `DfaDir`; NO `subject`, NO length, NO holdback as a value; `site_kind` never set (C10) | WIDEN: the statement covers "paste pcrec's loop test" only; a kit form that searches for the first EXIT byte needs the run's range as values (cursor, subject, end, holdback) and the walker kind. `REQ-OPEN R-54` for which values the kit's forms read; which unit carries them: DIS-5 | A shape states the inputs it covers; Across the kit boundary |
| S6 | memfn_sites.c `pcrec_memfn_advance_site` (1058), `adv_member` (1050); memfn_sites.h `PcrecAdvance` | C5, C11, C16 | the ONE ADVANCE describer (3 builders: S5, S7, S8); the set is "descriptive only"; `adv_member` ignores the kit's byte expression ("T4 stays pcrec's"); it hands the kit a FUNCTION POINTER (`.member = adv_member`), an opaque `.u` (`PcrecMfU`: `Ctx *`, the site, pcrec's own `PcrecAdvance`) and C-expression hook TEXT (`.s/.more/.peek/.step/.cursor/.count`) [r238 F4] | SHARED, already satisfied (one describer); it is the WIDEN's home for S5/S7/S8. Generic writers the widening must guard: `*own = *a` (whole-struct copy), the three builders' compound literals (an unset field is zero/NULL: under "No silent defaults" a new fact must be refused when unstated, not read as NULL-means-something; kit-side the refusal's home is `fields.def`'s `absent` column, KS6) | A shape states the inputs it covers; No silent defaults |
| S7 | emit_dfa.c `edge_advance` (14317), `emit_scan_edge` (14340); the chooser src/opt/scanedge.c | C5, C12 | EDGE: SKIP/ADVANCE with `count`, `span`, a peeled first step; WHICH chains get an edge is scanedge.c's MACHINE TRANSFORMATION (interior states deleted), not a render choice. Its UNBOUNDED one-state chain IS [OPT-3-RUNEND] (a)'s run-end skip for scan-shaped self-loops (pin tests/memfn/pins/r4h_target/adv-edge-unbounded.c) [r238 F21] | AS-IS for the choice (it changes the machine; not a skip-or-step row's). A builder under S6's widening (it states the new facts or states them "none"). [OPT-NEG]'s DFA instance is a kit form of this site | goal 1 |
| S8 | emit_vm.c `vm_span_advance` (4946), `vm_emit_span_scan` (4986) | C5, C8 | VMSPAN (stride 1) / VMSTRIDE: `subject` stated; `more` = `<p>_span_cursor + W <= lim_` or `<= subject_length`; member = T4's `vm_cls_test` text; `it_` cap for {n,m}. C4's loop at T: `(.*)$`'s bitmap test (C8 w1, line 674) | WIDEN (as S5: the bound as a value; `lim_` vs `subject_length` stated, not only spelled). [OPT-NEG]'s VM instance and lossread C4's site | A shape states the inputs it covers |
| S9 | emit_vm.c `vm_cursor_rep` (5037), `vm_cursor_fits` (2102), `vm_det_seq` (1943) | C5b | the VM decides that a class run is a span LOOP (possessify, MRL, shape fit) | AS-IS: no skip-or-step choice exists here (the run is a loop either way; the kit's row chooses the loop's FORM). A-SKIP's second shape analysis (roadmap R02) is not touched | - |
| S10 | emit_dfa.c `pcrec_emit_find` (7901), `find_site` (7837), `find_define` (7915), `find_use` (7942); memfn_sites.h `PcrecFind` (296-349); its six builders `pf_site_of` (8068), `pf_find_of` (8093), `vm_hat_find_of` (9248), `cand_pf_site` (9537), `mline_find_of` (9551), `lm_find_of` (16464) | C6, C22 | R-53 k = 1's home for FORWARD sites: ONE describer for every one-term FIND (PF: the DFA scan, hat, hybrid prefilter, VM attempt seek; MLINE; LMHIT); the set is offered at every count ("the kit decides whether its form reads the table", PR-1); `site_kind` stated (`find_site` refuses 0); NO direction field (`PcrecAdvance` has `bool reverse`) | SHARED, already satisfied at k = 1 FORWARD. WIDEN for reverse members (a reverse one-set find: S15's sync scan, and the reverse STAY site once composed as FIND over EXIT): `PcrecFind` states no direction and KS2 refuses `reverse`, so either `PcrecFind` gains a stated direction or the reverse members stay S6's (the manifest's declared shape, S15); "which describer owns a reverse one-set search" is H2 [r238 F17]. At k >= 2: WIDEN (one term; `table`/`set`/`offset` are singular) at SP-3's event | One question, one primitive; A shape states the inputs it covers |
| S11 | known.c `pcrec_cover_site` (660), DELEG row COVER; emit_dfa.c `window_reply_ask` (8581), DELEG row OFS (`pcrec_memfn_define(f->cx, DELEG_OFS, ...)`, 8665) | C6b, C23 | TWO k-term FIND describers exist beside S10: COVER (FIND/ASSIGN over span 0's k SET terms plus context items, harness-only: "Routed only by the harness lever at Z2") and OFS (a PRODUCT site: `s->op = MF_OP_FIND`, its n window terms stated by `pcrec_memfn_window_stated`) [r238 F27] | SHARED, CONDITIONAL on R-53 k >= 2: a k-term R-53 form must go through ONE of the existing describers (`PcrecFind` widened, OFS's window statement, or COVER's), never a fourth. Whether OFS's per-window-position terms ARE R-53's "k SET terms at offsets 0..k-1" is H4's; until then SP-3's event is R-53 k >= 2's (or [CAND-SPAN]'s) first product form, not "the first product k-term site" (OFS already is one). Proposed register row SP-3 | One question, one primitive, from the second caller |
| S12 | emit_dfa.c `DfaPfKind` (`DFA_PF_ONE_BYTE`/`DFA_PF_BYTE_CLASS`, 4964-4970; set from `cand.one_member`, 5144); `cand_rows[]` NEXT rows in pairs `memchr`/`byte-class`, `memchr-bounded`/`byte-class-bounded`, `first-memchr-bounded`/`first-class-bounded` (11928-11982) and VM `first-class`, keyed through `pf_memchr*_applies`/`pf_bcls*_applies` (7544-7555) and a second two-value column `.u.pf.scan = PF_SCAN_BYTE \| PF_SCAN_SET` (5885); `pf_emit_memchr` / `pf_emit_bcls` both call `pf_emit_skip` and differ only in the comment (`pf_comment_memchr` 7605, `pf_comment_bcls` 7618); docs/spec/match_api.md §6.3.4¶3's value table | C13, C24 | pcrec splits the k = 1 find 1 / many by member count and all rows call the SAME FIND; pcrec's comments assert the METHOD ("one memchr() replaces the steps"; "skip over bytes ... can_begin_match says which can"); readers test the narrowed value outside the kit (`pf_window_of` 7777 `us->kind == DFA_PF_ONE_BYTE`; `PF_SCAN_BYTE` alone at 9615, 17118, 17910, 18414; `!= PF_SCAN_SET` at 9387, the VM start seek's guard [r239 G23c]; the `cand_row_scan` one-byte invariant at 9586-9596 is TRACE-build only); the spec's `"byte-class"` value reads "a 256-entry `<prefix>_can_begin_match` bitmap walk". The kit's own split is KS1's D1 (`SF_ONE_MEMBER` -> LIBC) vs R7w (WALK) plus PAIR (two members) | SHARED, NOT satisfied: a NARROWED COPY of the kit's form decision (architecture.md "One table per slot": "Narrowing the table counts as a copy: mapping it onto a smaller enum"). R-53 k = 1's first several-byte form (memchr2/3; PAIR at the E-stmt frame, which `ren_search[]` lacks today) splits the kit's answer 1 / 2-3 / many while pcrec's rows, stamp values and the comments stay 1 / many. Proposed register row SP-2 (re-key + comments + spec value), not a first unit [r238 F13, F16] | A decision is read from its record; One table per slot |
| S13 | emit_dfa.c `site_kinds[]` (1486), `site_kind_of` (1508), `SiteKindSite`; memfn.h `mf_site_kind` (7 values); its NAME COPIES: emit_dfa.c `pick_kind_name[]` (12635, positional, 6 names, no `REPORT`), memfn_sites.c `routed_kind_name[]` (791, designated, 7), kit finder.c an `MF_SK -> CL_*` switch (418-431) and `kind_name` as a ternary chain (436-440) | C10, C25 | consumer kinds are stated for PRE, PF and the hat only; no ADVANCE site states one (`pcrec_memfn_advance_site` never writes `site_kind`); the kinds are ENGINE-named (R06, the parallel mechanism roadmap A-KIND exists to re-key BY BEHAVIOUR) [r238 F18] | ROW (walker kinds as rows of `site_kinds[]`, `SiteKindSite` widened), CONDITIONAL on the kit's answer to "is the walker kind a consumer kind, or its own fact" (`REQ-OPEN R-54`). SECONDARY: SHARED, not satisfied: at least eight places spell the kind list (a FLOOR, by name; rev 2's "four copies" undercounted [r239 G23]): pcrec `pick_kind_name[]`, `routed_kind_name[]`; kit finder.c's `MF_SK -> CL_*` switch and `kind_name` chain, fields.def's per-kind `MF_CLASS` rows (DFA_SCAN .. DFA_ATTEMPT, REPORT) and the `site_kind` `MF_FIELD` class mask, finder.c's `KD_ALL`/`KD_STOP` masks, and two range checks keyed on the LAST member (`in_enum(s->site_kind, MF_SK_REPORT)`, compose.c 853 and window_check.c 109: a value appended after REPORT is refused there); gate.c's `class_names[]` is generated from fields.def and is not a copy. If the walker kind enters `MF_SK_*`, it rides A-KIND's re-key first (behaviour-keyed), and the name copies get one primitive at that change (proposed row SP-4, CONDITIONAL); if it is its own fact, it gets ONE name table. Roadmap A-KIND: CONDITIONAL (Register) | Decisions are declared tables; One table per slot |
| S14 | src/gen/memfn_sites.def rows STAY, VMSPAN (`DELEG_H(MF_H_ADVANCE)`); the kit's `vocab[]` (compose.c 1663-1680: `SKIP/RETURN`, `SKIP/ASSIGN`, `SKIP/ADVANCE`, all `MF_TK_SET`) | C4, C15 | the class-run sites take ADVANCE only; SKIP/ASSIGN (a kit-tested SET term, result a position, PcrecFind's frame) is in the vocabulary and no DELEG row uses it | ROW, CONDITIONAL on the design spelling the class-run site as SKIP/ASSIGN (one frame with S10) instead of a widened ADVANCE: the rows' `handoffs` column gains a bit; C10 (`tests/memfn/run_deleg_sites.sh`) checks it against `mf_vocab_has`. Roadmap H-SITES' declared extension shape governs the row change (Register) | Decisions are declared tables |
| S15 | emit_dfa.c `prime_walk_emit` (7151): (a) SYNC-PRIME's `while (position > low && !<sync>[subject[position - 1]]) position--;` and its forward twin (7180-7186); (b) the ROW WALK loops `for (; position < at; position++) row = ...` and the reverse `while (position > at)` (7191-7196) [r238 F22]; manifest row PRIMESYNC `pending`, "unscheduled", declared shape "SKIP/ADVANCE (one SET term, the priming table's synchronizing bytes, bounded by the priming window, backward forward-direction / forward reverse-direction)" | C8 (w6 line 88), C9, C26 | (a) an inline, undelegated one-set find (backward in the forward-direction walk), pcrec's scalar loop; (b) the table-chain walk [PRIME-SPAN] names ("priming, forward counter and reverse pass step the run as a table chain"): the priming WALKER, one of R-54's four named walker kinds. The "forward counter" and "reverse pass" of `(?<!x{300})c+` are product-DFA states (S1/S7's machine), not a separate emitter (grep 'counter walk' in emit_dfa.c: prose only) | (a) ROW, CONDITIONAL on [PRIME-SPAN]'s schedule (owner 2026-12-09, UNSCHEDULED; open owner question `prime-span-in-unit`): a DELEG_SITES row and the manifest's `delegated`, through S6's describer (the manifest's declared shape) or S10's widened for direction (H2). (b) [r238 F23, narrowed by R3 on r239 G20b]: the WALKER KIND value "priming walk" is in R-54's fact list, but no ADVANCE builder for the priming walk exists at T (PRIMESYNC `pending`), so the value would have no reader (D77): it is BOOKED to U-3 / [PRIME-SPAN]'s event, not to FU-1's first event; the walk itself is AS-IS until [PRIME-SPAN] is taken | Build the general form |
| S16 | src/enc/enc_utf8.c `u8_defs_valid_upto` (495): the ASCII SWAR skip; manifest row VALID `pending`, declared "SKIP/ADVANCE (one SET term {0x00..0x7F}; the kit chooses the form)" | C9 | a byte-domain SKIP over {0x00..0x7F} inside the encoding's validator | AS-IS: its own pending row and trigger ("completeness, filed behind the C17 end state"); the manifest already types it as S6's family, so it joins the family's shape when taken. NOT family members [r238 F22]: the UTF-8 continuation-byte skips (`(s[i] & 0xC0) == 0x80` loops, enc_utf8.c 66, 276, 347; C8 w6), runs of at most 3 bytes in valid UTF-8 | - |
| S17 | src/opt/scanedge.c header, preconditions (2) and the head exclusion ("This is `pick_skip_states`' own rule"; "a chain head is excluded from `pick_skip_states`") | C12 | opt's soundness argument cites the function S1 changes | SHARED, already satisfied: the rule's one home is `state_acc_varies` plus the `scan_span` decline, which stay pcrec's (both notes); RM-1 re-points the THREE comment cites (scanedge.c 72, 182, 227; text only) to wherever the declines live after DIS-3 [r239 G18b] | One question, one primitive |
| KS1 [r238 F15; r239 G4] | memfn/src/finder.c `fd_rows[]` (252; `fd_table`, 562): slot FIND rows `D-hors`, `D1` (`SF_SPAN0 \| SF_ONE_MEMBER` -> LIBC), `D1c`, `D1w`, `PAIR` (`SF_TWO_MEMBER`, two memchr streams, `FB_UNMEASURED_DEFAULT`), `R7w` (WALK); slot PRES rows; per-row deny, contract and `basis`. BESIDE IT: ofsskip.c `fn_rows[]` slot `FN_BODY` (481-488; `fn_table` 523, walked by `kit_walk`): `fn-every-pos` FF_NONE, `fn-pair` FF_PAIR, `fn-mfind` FF_MFIND, `fn-memchr` FF_LIBC | C21, C29 | `fd_rows[]` is the kit's declared first-match decision of "which form finds the next byte of one set" for a forward FIND/STMT site, walked by `kit_walk` through `fd_find`. No `fd_rows[]` row picks `FF_NONE`; `fn_rows[]` FN_BODY asks the SAME member-shape question for the OFS frame's function body and is the only row family that picks `FF_NONE` (STEP) at T. `fd_holds` declines any slot-FIND row whose pick the asker's frame does not render (`wf_renders == WF_RENDERS_NOT`, finder.c 549), and NONE has no `wf_support[]` row (KS4) | ROW, CONDITIONAL on DIS-2 [r239 G4]: under reading C (a per-state verdict; pcrec keeps the order and the cap) the skip-or-step decision is a per-site T-FIND decision over EXIT (`FF_NONE` = step; LIBC/WALK/PAIR = skip forms): rows of this table (or a slot of it), plus the `wf_support[]`/`ren_stream[]` rows that make a STEP pick renderable (KS4). Under readings B and D, and under DIS-3 readings (i)/(iii) where the kit holds the cap, today's rule is a choice ACROSS states (an ordered subset, capped) that this table's per-site walk does not express: its home is OPEN with DIS-2/DIS-3. `fn_rows[]` FN_BODY: SHARED, NOT satisfied (a second table answering the same member-shape question for a different frame); this note does not argue the two slots differ: whether a skip-or-step row joins `fd_rows[]`, `fn_rows[]`, or the one table both become is the kit's (D146), named here so the design meets both. `REQ-OPEN R-54` | Decisions are declared tables; One table per slot; One question, one primitive |
| KS2 | finder.c `fd_scope` (626-632) | C21 | an `if` pair: slot FIND iff `MF_OP_FIND && MF_FORM_STMT && !reverse && nterm == 1`; slot PRES iff ALL_PRESENT with spans; "Every other site (OFS, ADVANCE, VERIFY, MISMATCH) is outside this delivery" | CHAIN->TABLE (a scope chain that R-54 widens to SKIP/ADVANCE and to reverse, and R-53 k >= 2 to `nterm > 1`: three new members of one admission question; rule "Notice siblings"); the kit's remodel, kit ROW or SEAM event per its own rules. Widening it to SKIP/ADVANCE brings EDGE, VMSPAN and VMSTRIDE into the walk with STAY: the SCOPING fact (C28, RM-1) is what keeps a skip-or-step row off them [r239 G5] | Notice siblings; Decisions are declared tables |
| KS3 | compose.c `select_arm` (176): `fd_find(art, s, def, NULL, E_STMT, ...)` (200) then `wf_stmt_row(s, pick)` (203) before `kit_walk(&arm_table, ...)` over `arms[]` (214); a REPORT site returns first (196) | C21 | the composer asks KS1 for every non-REPORT site, with the frame hard-coded `E_STMT` and the renderer looked up as the E-stmt row | AS-IS while the class-run site renders at E-stmt; CONDITIONAL with KS4 [r239 G4]: once an in-loop frame row exists, the hard-coded `E_STMT` and `wf_stmt_row` are a frame choice this function makes outside Table E, so it joins KS4's change (register row 33 names `select_arm`'s retiring trigger) | Decisions are declared tables |
| KS4 | window_frame.c `wf_erows[]` (Table E, 94; `wf_etable` 106) and window_ren.c `ren_search[]` (137), keyed (frame, pick); window_ren.c `ren_stream[]` (174) and `wf_support[]` (225: "The unbuilt picks (V1, W64, A3, NONE) have no row: they feed no stream, so no frame renders them"); `WF_NO_SEARCH` (kit.h 789, `#define WF_NO_SEARCH FF_UNSTATED`), the "floor" `wf_support[]` row; window_ren.c (118-122): "A pick no row names (an unbuilt form: V1, W64, A3, NONE; on E-stmt PAIR and HORS) has no search text on that frame" | C21, C29 | frames, their search renderers and their stream support; no in-loop (ADVANCE) frame row; no E-stmt PAIR renderer; a NONE (STEP) pick has no support row, so it renders nothing and `fd_holds` declines it; "no search" is spelled twice (`FF_NONE` as a pick, `WF_NO_SEARCH` = `FF_UNSTATED` as the floor's search) | ROW, CONDITIONAL [r239 G4]: an in-loop frame for the class-run site, E-stmt PAIR for R-53 k = 1's two-member sets, and (under DIS-2 reading C) a STEP pick's `wf_support[]`/`ren_stream[]` rows are rows of these tables (D190's search and stream pieces), the kit's call. The two spellings of "no search" are the kit's to reconcile at that change (SHARED, not satisfied) | Decisions are declared tables; One question, one primitive |
| KS5 | memfn/src/plan_cost.def (`MF_COST`, e.g. `C_MEMCHR`, `C_BITMAP`, `HORS_MIN`); the row `basis` column (`FB_*`) | C21 | the kit's homes for stated cost constants and a row condition's provenance | ROW (a home that exists), CONDITIONAL on DIS-2/DIS-3 [r239 G6]: wherever the 192 threshold lands kit-side, it lands as a labelled row condition (`basis`) or a cost constant here, never a bare literal (D149); under DIS-2 reading A it stays in pcrec's pre-pick | Tuning constants are suspect |
| KS6 [r239 G26] | memfn/src/fields.def (`MF_FIELD(name, phase, absent, ...)`, `absent` = HOOK / VALUE / OBLIG); gate.c `fields[FLD_N]` (773), generated `class_names[CL_N]` (839); generic.c `generic_uses[]` (773: ADVANCE's hook uses); kit.h `gate_contract.serves[]` (123-125: "`serves[f]` is the class set of field f the row's text is right for; a field it does not list serves nothing"), enforced by the gate (gate.c 830: `class_set_of(f, in, k) & ~c->serves[f]` refuses) | C21, C29 | the kit's one declaration of each site field and what an absent value means; the ADVANCE arm's declared hook uses; each row contract's served classes | ROW: each fact FU-1 adds is a row here with its `absent` class ("No silent defaults": the refusal of an unstated fact) and a `uses` entry, AND a `serves[]` entry in every contract asked on such a site, else the gate declines the generic arm for a STATED value no contract serves; the kit's, at FU-1's per-builder events | No silent defaults; Decisions are declared tables |
| KS7 [r239 G21] | generic.c `generic_body` (711-714: `if (s->handoff == MF_H_ADVANCE) { ... return stmt_advance(&rc, body); }`, before the form switch); `stmt_advance` (578) and `member_test` (133-142: pcrec's `member` hook when present, else `kit_set_test`); `core()` (278) and `find_loop` (240, called at 287 with `s->op == MF_OP_SKIP`) | C29 | every ADVANCE site renders through `stmt_advance` with pcrec's hooks; `find_loop`'s SKIP path serves RETURN/ASSIGN only, which no DELEG row uses for a SKIP | CHAIN->TABLE, CONDITIONAL on H2: a handoff dispatch (`if` on `MF_H_ADVANCE` before the form switch) that the class-run site's form choice must pass through. Under H2's first branch (widen ADVANCE) a kit search form for ADVANCE is a second renderer beside `stmt_advance`, chosen by this dispatch; under H2's second branch (SKIP/ASSIGN) the site reaches `core()`'s one `find_loop`. The kit's (D146) | Decisions are declared tables; One question, one primitive |
| KS8 [r239 G22] | the kit readers that threshold a STATED term's member count or shape: finder.c `set_facts` (586) / `find_facts` (607); pffind.c `set_size` (74), `pf_shape_at` (83: requires `MF_OP_FIND`, `MF_H_ASSIGN`, `!reverse`), `memchr_shape` (113); ofsskip.c and precheck.c's set readers; kit_pos.c, "THE POSITION QUESTIONS" (the kit's one home of a set's membership, count, first member, shape, class), which has NO complement primitive ("complement": 0 hits) | C29 | each reads the term set as STATED (one member -> LIBC, two -> PAIR, ...); for a SKIP over STAY the bytes that stop the skip are EXIT, the complement | SHARED, CONDITIONAL on DIS-1 and on the kit's form: "SKIP over STAY = FIND over EXIT" needs the complement taken in ONE place before these readers count members; its home is kit_pos.c (a complement question beside `kit_pos_count`), so DIS-1 reading B's "the kit's derivations" has a named home. The kit's (D146) | One question, one primitive |

Kit-side sites named and NOT classed beyond KS1-KS8 (D146: the kit's): compose.c `vocab[]` and `skip_check`, pffind.c
(`pf_memchr`, `pf_memchr_bounded`, `pf_walk`, `pf_walk_bounded`: PF's forms), the k = 1 family members built kit-side
(below, "The family today"), the kit's census rows behind register rows 33-42 (each disposed in the Register section,
r239 G33). The kit's own declared family of the same primitives is requirements.md §1.3's F menu (F5 `skip_in_set`,
naming `dir_fwd_skip`; F6 reverse forms `rfind_byte`, `rskip_in_set`, naming the reverse stay skip) and its reference
functions (memfn.h "KS1: the primitives' REFERENCE functions", k1_ref.c; `mf_ref_skip_in_set` is R-54's op as a plain
byte loop, G2's oracle) [r239 G24].

Commands (all at T; hit counts are what each printed; rev 2 re-ran C1, C3, C3b, C4, C5, C6, C9, C10, C14, C15, C16 and
the sabotage floor, and ran C21-C26 new):
- C1 `GG 'pick_skip_states' src` : 9 hits (THE PREMISE TEST: the definition at src/gen/emit_dfa.c:5505, the call at
  14568, comment cites 14573, 14592, 15149, scanedge.c 72, 182, 227, src/gen/NOTES.md 10). C2 `GS src/gen/emit_dfa.c |
  sed -n '5505,5568p'` prints `int best = -1, bestcnt = 191;`, `for (int pass = 0; pass < 4; pass++)`,
  `if (state_acc_varies(d, &d->st[i])) continue;`, `if (d->st[i].scan_span != 0) continue;` (5555),
  `if (d->st[i].tr[cl] == i) stay += cls_size[cl];` (5562), `if (stay > bestcnt) { bestcnt = stay; best = i; }` (5564),
  `out[nout++] = best;`. C1b `GS src/gen/emit_dfa.c | sed -n '5571,5596p'`; `GG 'stay_set\(' src/gen/emit_dfa.c` : the
  definition 5574 and two calls, 5588, 10522.
- C3 `GG 'nskip|skip\[4\]|->skip\[' src/gen/emit_dfa.c` : 6363, 14568, 14600, 14602, 14604, 14862, 14863, 15078, 15079.
  C3b `GG 'DfaForm [a-z_]+ *= *\*' src/gen/emit_dfa.c` : 3 hits (15190, 15879, 16750). The table loop's function:
  `GS src/gen/emit_dfa.c | sed -n '14802p'` (`static void emit_machine_tables`).
- C4 `GS src/gen/memfn_sites.def | grep -c '^DELEG_SITE('` : 12 rows (PRE, OFS, VMRUN, PF, STAY, EDGE, VMSPAN, VMSTRIDE,
  MLINE, N7, COVER, LMHIT); FIND rows 5 (OFS, PF, MLINE, COVER, LMHIT), SKIP rows 4 (STAY, EDGE, VMSPAN, VMSTRIDE).
- C5 `GG 'pcrec_memfn_advance_site\(' src` : 6 lines (the definition memfn_sites.c:1058, the declaration
  memfn_sites.h:386, callers emit_dfa.c 10558 and 10587 (STAY), 14399 (EDGE), emit_vm.c 4993 (VMSPAN/VMSTRIDE));
  builders `GG '^static PcrecAdvance [a-z_]+\(' src` : 3 (`stay_advance`, `edge_advance`, `vm_span_advance`). C5b
  `GG '^static (int|bool|void) (vm_cursor_rep|vm_cursor_fits|vm_det_seq)\(' src/gen/emit_vm.c` : 3.
- C6 `GG '^static PcrecFind [a-z_]+\(' src/gen/emit_dfa.c` : 6; `GG 'pcrec_memfn_site\(cx, DELEG_' src` : OFS (8585), PRE
  (9908), COVER (known.c 664), N7 (memfn_sites.c 1010) build their sites directly; every other FIND goes through
  `find_site`. C6b `GS src/gen/known.c | sed -n '655,670p'`.
- C7 `GS memfn/include/memfn.h | sed -n '338,371p'` : the FIND and SKIP contracts quoted above.
- C8 THE WITNESS COMPILES (rev 1, built at T): `build/pcrec -p rx [FLAGS] -o $S/wN.c --pattern 'P'`, then
  `grep -nE 'while \(' wN.c`: w1 `^(?:(?:kern|user|mail|daemon|auth|syslog|cron)\.(?:emerg|alert|crit|err|warning|notice|info|debug)): (.*)$`
  (no flags; `RX_ENGINE "vm"`): ONE bitmap span loop, line 674 `while ((rx_span_cursor + 1 <= subject_length) &&
  ((rx_class_bitmap3[...] >> ...) & 1))`; w2 `[\x80-\xff]{2,4}`: `RX_ENGINE "dfa"`, line 171 `while (scan_position <
  subject_length && !rx_can_begin_match[subject[scan_position]]) scan_position++;`; w3 `.*=.*`: stay skips on the
  reverse machine (226, `rx_reverse_stay0`) and the anchored machine (337, `rx_anchored_stay0`); the forward machine's
  self-loop is a scan edge (210, `rx_forward_scan1`: S7's unbounded chain, r238 SITEMAP-2's re-compile); w4
  `[01]*1[01]{8}`: no stay skip (D13's case), 2 memchr; w5 `(["'])(?:(?!\1)[^\\]|\\.)*\1` (`--features all`):
  `RX_VM_START_SCAN "first-class"`, lines 419/436; w6 `(?<!.)x` (`--features all -e utf8`): no stay skip, line 88 `while
  (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;` (S15 (a)), UTF-8 continuation loops (S16);
  w7 `^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,}$` (`--features all`): `RX_ENGINE "vm"`, 5 bitmap span loops
  bounded by `lim_`. r238's critics re-compiled w1-w4 and w6 at T with the Pattern header checked: held.
- C9 `GS tests/memfn/site_manifest.tsv | grep -v '^#' | cut -f7 | sort | uniq -c` : 14 delegated, 2 pending (VALID,
  PRIMESYNC); `GS tests/memfn/site_manifest.tsv | grep -E '^(PRIMESYNC|VALID)'` : both declared SKIP/ADVANCE.
- C10 `GG 'site_kind' src/gen/memfn_sites.c src/gen/emit_dfa.c` : `find_site` writes `s->site_kind = f->kind` (7869);
  `site_kinds[]` (1486) rows key on `SKS_HAT`, `SKS_PRE`, `SKS_ANY`; `GS src/gen/memfn_sites.c | sed -n '1058,1093p' |
  grep -c site_kind` : 0.
- C11 `GS src/gen/memfn_sites.h | sed -n '355,388p'` : `PcrecAdvance` and "`set` holds W byte sets ... descriptive
  only; `member` holds W texts".
- C12 `GS src/opt/scanedge.c | sed -n '20,41p;68,75p;180,184p;222,232p'` (scan-shaped; the unbounded one-state chain;
  the budget sentence; precondition (2); the head exclusion); `GS src/gen/emit_dfa.c | sed -n '6544,6600p'` (the stop
  predicate); `GS src/core/limits.def | sed -n '397p'` (`PCREC_MAX_SCAN_EDGES`).
- C13 `GS src/gen/emit_dfa.c | sed -n '4964,4970p;5144p;7544,7556p;7605,7628p;8155,8200p;11928,11982p'`;
  `GS docs/spec/match_api.md | grep -n '"byte-class"'`.
- C14 `GG 'cand_ppm_(lo|hi) *=' src` : pcrec writes only `s->cand_ppm_hi = MF_PPM_FULL` (memfn_sites.c 500).
- C15 `GS memfn/src/compose.c | sed -n '1663,1682p'` : 15 `vocab[]` rows, three of them SKIP (RETURN, ASSIGN, ADVANCE).
- C16 `GS src/gen/memfn_sites.c | sed -n '1046,1092p'` (`adv_member`: `(void)byte_expr;`; the `mf_hooks` literal:
  `.member = adv_member`, `.u = u`, the text hooks).
- C17 the appendix census (its own commands there).
- C18 `GS docs/dev/guide/architecture.md | sed -n '/^# The ride-along register/,$p' | grep -n -E
  'emit_dfa|emit_vm|memfn_sites|scanedge|stay|skip|span|PcrecAdvance|PcrecFind|site_kind|CLASS-RUN|OPT-NEG|RUNEND|PRIME|CAND-SPAN|memfn|cand_rows|CandRow|vm_stmt'`;
  roadmap: `GS docs/design/stream/roadmap.md | grep -n -E 'emit_scan_loop|dfa_form_derive|dir_rev_skip|cand_rows|OPT-3-RUNEND|FREESTANDING|vm_cursor_rep|CAND-SPAN|PAIRSTOP|Ride-along triggers'`
  [r238 F26].
- C19 decisions.md (pattern in "Rulings this note crosses").
- C20 `for t in CLASS-RUN-SKIP R-54 R-53 OPT-NEG OPT-3-RUNEND PRIME-SPAN CAND-SPAN MEMFN-PAIRSTOP; do git log --oneline
  --grep="$t" $T | head -4; done` : no `src/` or `memfn/src` commit for any. BY NAME (rev 2): `GS memfn/src/finder.c |
  sed -n '293,298p'` (PAIR); `GS memfn/src/ofsskip.c | sed -n '481,500p'` (`fn_rows[]`: `fn-every-pos` FF_NONE,
  `fn-pair` FF_PAIR, `fn-mfind` FF_MFIND, `fn-memchr`); `GS memfn/src/vany.c | sed -n '9,14p'`; `GG 'mf_kernel_find_any'
  src memfn/src` : no caller outside vany.c and its declaration.
- C21 (new, kit decision sites) `GS memfn/src/finder.c | sed -n '252,356p;562p;620,632p;683,695p'`; `GS
  memfn/src/compose.c | sed -n '176,214p'`; `GS memfn/src/window_frame.c | sed -n '94,106p'`; `GS memfn/src/window_ren.c |
  sed -n '118,140p'`; `GS memfn/src/kit.h | sed -n '725,729p'`; `GS memfn/src/plan_cost.def | grep -n 'MF_COST('`; `GS
  memfn/src/fields.def | sed -n '20,32p'`.
- C22 (new) `GS src/gen/memfn_sites.h | sed -n '296,349p' | grep -c -i -E 'reverse|direction'` : 0; `GS
  src/gen/memfn_sites.h | sed -n '369,378p' | grep -n reverse` : 1.
- C23 (new) `GS src/gen/emit_dfa.c | sed -n '8581,8594p;8665p'` (OFS: `MF_OP_FIND`, `pcrec_memfn_window_stated`,
  `pcrec_memfn_define(f->cx, DELEG_OFS, ...)`).
- C24 (new) `GS src/gen/emit_dfa.c | grep -n 'PF_SCAN_BYTE'` : 16 lines (rev 2 printed 17; re-run at T for rev 3: 16) [r239 G23c]; those testing `PF_SCAN_BYTE` ALONE outside the
  row literals and the enum: 9592 (trace, inside `#ifdef PCREC_CAND_TRACE` 9586-9596), 9615, 17118, 17910, 18414; `GS
  src/gen/emit_dfa.c | sed -n '7777p'`; the other side of the split, `GS src/gen/emit_dfa.c | sed -n '9385,9388p'`:
  `pcrec_emit_vm_start_seek` fails unless `pf->u.pf.scan == PF_SCAN_SET` (9387) [r239 G23c].
- C25 (new) `GS src/gen/emit_dfa.c | sed -n '12635,12637p'`; `GS src/gen/memfn_sites.c | sed -n '791,795p'`; `GS
  memfn/src/finder.c | sed -n '416,441p'`; `GS memfn/include/memfn.h | grep -n 'MF_SK_UNSTATED,'`.
- C26 (new) `GS src/gen/emit_dfa.c | sed -n '7151,7203p' | grep -n -E 'for \(|while \('` : 4 loops (sync 7180, 7185;
  row walk 7191, 7195); `GS src/enc/enc_utf8.c | sed -n '66p;276p;347p'`.
- C27 (new, the reply) `GG 'mf_ask\(' src cli lib` : 5 callers (known.c 462; emit_dfa.c 8033, 9514, 9928, 12780); `GG -E
  'pcrec_memfn_define(d)?\(' src` : define/defined used at PRE (1777/1782), PF (7922/7923, 8119), OFS (8665), COVER
  (15999/16000); `GG 'pcrec_memfn_emit\(' src` : the one-call door at N7 (3830), `pcrec_emit_find` (7911), STAY (10559,
  10588), EDGE (14405, 14415), vm_stmt.c `VP_KIT` (102); `GS src/gen/memfn_sites.c | sed -n '978,991p'` (no reply outside
  `PCREC_CAND_TRACE`); `GS memfn/include/memfn.h | sed -n '1405,1434p;1547,1548p;1620,1640p'` (`mf_result`; `mf_art_end`
  "fails if a defined handle was never used"; `mf_ask` "PURE").
- C28 (rev 3, THE PREMISE TEST, run first) [r239 G5]: `GS src/gen/memfn_sites.def | sed -n '67,74p'` (STAY, EDGE,
  VMSPAN, VMSTRIDE: identical argument lists); `GS src/gen/memfn_sites.c | sed -n '492,506p;1058,1092p;978,991p'`
  (`pcrec_memfn_site`: `policy` from the row's budget, the only row-dependent write; `pcrec_memfn_advance_site`: no
  `site_kind`; `pcrec_memfn_emit`: `id` to `deleg_check` and the trace's `routed_record` only); `GG 'site_kind = ' src`
  : 3 (emit_dfa.c 7869, 9915; known.c 672); `GS src/gen/emit_dfa.c | sed -n '10519,10531p;14317,14330p'` (`stay_advance`;
  `edge_advance`: `.count = span < 0 ? NULL : "scan_run_length"`, `.span = span < 0 ? MF_SPAN_UNBOUNDED : span`);
  `GS src/gen/emit_vm.c | sed -n '4946,4962p;4991p'` (`vm_span_advance`: `.subject = "subject"`; `id = stride == 1 ?
  DELEG_VMSPAN : DELEG_VMSTRIDE`); `GS memfn/include/memfn.h | sed -n '820,988p'` (`mf_site`'s fields: no row or site
  id). Result in the header.
- C29 (rev 3, kit reads) [r239 G4, G21-G28]: `GS memfn/src/ofsskip.c | sed -n '478,500p;523p'` (`fn_rows[]`);
  `GS memfn/src/window_ren.c | sed -n '118,122p;174p;216,241p'` (`ren_stream[]`, `wf_support[]`, the "unbuilt picks"
  sentence); `GG 'fd_holds|WF_NO_SEARCH' memfn/src` (finder.c 540/549/562; kit.h 789; window_frame.c 209; window_ren.c
  239); `GS memfn/src/compose.c | sed -n '176,216p'` (196, 200, 203); `GS memfn/src/generic.c | sed -n '133,142p;240p;
  278,290p;578,580p;710,715p'`; `GG '(set_facts|find_facts|set_size|memchr_shape|pf_shape_at)' memfn/src`;
  `GG -c -i 'complement' memfn/src/kit_pos.c` : 0; `GS memfn/src/kit.h | sed -n '118,127p'` (`serves[f]`);
  `GS memfn/src/gate.c | sed -n '830p'`; `GS memfn/src/options.def | sed -n '5,22p'` (THE KIT'S OPTION REGISTRY; "A kit
  change that moves an emitted byte adds its row HERE", 21); `GS memfn/src/window_ask.c | sed -n '24,41p'`
  (`wf_wsearch[]`, `[FF_MFIND] = MF_WSEARCH_NONE`, the `_Static_assert(... == FF__COUNT)`, the default
  `MF_WSEARCH_NONE`); `GS memfn/src/window_span.c | sed -n '14,40p'` (wfS: "The form of one ONE-CLASS STRETCH");
  `GS memfn/src/fields.def | sed -n '160,176p;283,288p'`; `GG 'KD_ALL|KD_STOP' memfn/src/finder.c`; `GG
  'in_enum\(s->site_kind, MF_SK_REPORT\)' memfn/src` : 2 (compose.c 853, window_check.c 109); `GS
  docs/design/memfn/requirements.md | sed -n '140,141p'` (F5, F6); `GS memfn/include/memfn.h | sed -n
  '2185,2214p'` (K1 reference functions, `mf_ref_skip_in_set`).
- C30 (rev 3, binding checks RM-1/FU-1 gained) [r239 G1, G5, G16b, G17b, G19b]: `GS tests/core/start_readers.tsv |
  sed -n '59p'` (`dfa_form_derive EMIT s0,s1g "skip states and seed targets ..."`); `GG -l 'prefilter_owns_start'
  tests/mech/sabotages` : 0; `GG -l 'scan_span != 0' tests/mech/sabotages` : S764, S780, both anchoring `entry_head`,
  not the `pick_skip_states` decline; `GG -l 'fd_find' tests/mech/sabotages` : S1079; `GS
  tests/codegen/run_codegen_tests.sh | grep -n 'fno-scan-edge'` (102: `gen skip '.*=.*' -fno-scan-edge`; 435, 1931);
  `GS scripts/emit_sweep.py | grep -c 'fno-scan-edge'` : 0 (no `DIFFER_PINS` floor for that arm); the `stay<K>`
  readers: `GS tests/codegen/run_codegen_tests.sh | sed -n '103p;108p;254,256p;504,506p;2020,2028p'`, `GS
  tests/thread/run_thread_tests.sh | sed -n '255,258p'` (TS-2 'skip'), `GS tests/bench/run_bench.sh | sed -n
  '920,927p'` (THROUGHPUT (e), `=[^\n]*!`), `GG -l 'mlinediff' tests/mech` (run_sabotage_matrix.sh's arm);
  `GG -n -E 'adv_site|tgt\[\]' tests/memfn/arm_fixtures.c`, `GG -n 'case 14' tests/memfn/d27_frame/d27_frame.c`, `GS
  memfn/tests/g2/g2_gen.c | sed -n '2344,2421p'`; S1633/S1636 (`scan_byte_set`; S1633's header: "NO ANSWER MOVES").
- Sabotage rows naming the touched functions (a FLOOR, by name): `GG -l 'pick_skip_states|dir_fwd_skip|dir_rev_skip|stay_advance|stay_set|emit_stay_table|vm_span_advance|vm_emit_span_scan|edge_advance|pcrec_memfn_advance_site|adv_member' tests/mech/sabotages`
  : 14 (S01, S72, S78, S227, S511, S512, S614, S615, S678, S680, S684, S706, S707, S710). BY LOCATION (rev 2) [r238 F11]:
  `python3 -I scripts/anchor_map.py --tree <checkout at T> src/gen/emit_dfa.c:FN ...` over `pick_skip_states`,
  `dfa_form_derive`, `emit_scan_loop`, `dir_fwd_skip`, `dir_rev_skip`, `stay_advance`, `stay_set`, `emit_stay_table`,
  `emit_machine_tables`, `pf_comment_memchr`, `pf_comment_bcls`, `pcrec_emit_find`, `emit_scan_edge`, `edge_advance`,
  memfn_sites.c `pcrec_memfn_define`, `pcrec_memfn_defined`, `pcrec_memfn_advance_site`, `adv_member`, emit_vm.c
  `vm_span_advance`, `vm_emit_span_scan` : 12 rows: S01 (5509) and S78 (5537) in `pick_skip_states`; S4130 (14512) and
  S4252 (14648) in `dfa_form_derive`; S4063 (15006) and S227 (15047) in `emit_scan_loop`; S614 (10556, `dir_fwd_skip`);
  S72 (10585, `dir_rev_skip`); S524 (7911, `pcrec_emit_find`); S615 (14325, `edge_advance`); S678 (1055, `adv_member`);
  S680 (4961, `vm_span_advance`). ZERO anchors in `stay_advance`, `stay_set`, `emit_stay_table`, `emit_machine_tables`,
  `pf_comment_memchr`, `pf_comment_bcls`, `emit_scan_edge`, `pcrec_memfn_define`, `pcrec_memfn_defined`,
  `pcrec_memfn_advance_site`, `vm_emit_span_scan`.
- Binding test readers of the STAY/EDGE/VMSPAN bytes [r238 F11]: `GS tests/memfn/pins/arms.tsv | grep -n adv-stay`
  (adv-stay-fwd/-rev/-view def/use hashes, 132-137; run by tests/memfn/run_arm_pins.sh) and the files under
  tests/memfn/pins/r4h_target/ (adv-stay-fwd, adv-stay-rev, adv-stay-view, adv-edge-counted-fwd, adv-edge-counted-rev,
  adv-edge-unbounded, adv-vmspan, adv-vmspan-it); `GS tests/codegen/run_codegen_tests.sh | grep -n -E
  'stay\[0-9|pick_skip_states|M2.10|skip-ineligible'` : the skip-state block (96-110: `rx_(forward|reverse)_stay[0-9]+\[256\]`
  and the forward skip-loop text, failure text naming `pick_skip_states`), the M2.10 ineligible assertion (213-226), the
  eol-view skip loop (254-273), the multi-machine checks (504-512), the reverse skip count (2020-2025).

## Register rows looked up

Search: C18 over the register and the roadmap at T. WHERE re-verified at T for every matched row.

| register row | why it matches (file, function or tag) | rides first / joins <event> / not carried: reason |
|---|---|---|
| 52 one "is this edge a pure stay" question (WHERE: emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered`; scanedge.c; known.c; EVENT: "CONDITIONAL: the [ENG-TDFA] design admitting an operation-bearing machine to a scan, skip or stay form; else any other change to those readers") | S1, S4. WHERE re-verified (rev 1, unchanged code): all five functions exist at T; no drift | RIDES with flipcand's RM-5 AT THAT UNIT'S EVENT; owner MAIN (R2: "a pcrec-side primitive under src/, built in a main lane"). THE "ELSE" CLAUSE FOR RM-1 [r239 G8]: `pick_skip_states` is a listed reader, and RM-1 changes it under every DIS-2 reading that moves any part of the choice (B, C, D; under A it is unchanged); read LITERALLY, the clause FIRES at RM-1, and row 52 then RIDES FIRST: RM-1 lands after flipcand's RM-5 (main's lane), not before it as rev 2 said. Rev 2's ground ("the only inline pure-stay read in RM-1's reach is the count at 5562, which RM-1 moves or keeps") does not exempt RM-1 from that clause. R2 does not say row 52 rides RM-5 only; whether the clause is read that narrowly is main's (row 52 and RM-5 are main's, R2), and this note does not decide it |
| 12, roadmap A-PLAN | trigger "any R-n that changes how a site is chosen": R-54 (3) moves the STAY choice | FIRES (the trigger is met). What it carries, PER DIS-2 READING [r239 G2, G30, G22c]: flipcand's position is "none new" in the new-calls column, i.e. no NEW call with the carrier `REQ-OPEN R-54` (flipcand S16), which is consistent with B and C. A (the one-call door only, a reading no note holds): NOT CARRIED (no plan call; the site stays on the door). B (the existing define/defined pair, already used at PRE, PF, OFS, COVER: C27): NOT CARRIED (B uses the pair; it does not itself split the site call). C (the existing PURE `mf_ask`): NOT CARRIED (an existing ask; no split). D (a per-machine plan call): JOINS A-PLAN's "next step" ("Split the site call into a plan call (facts and frame in, one plan out) and an emit call") for this site, as a kit SEAM event; but A-PLAN's end state is "ONE plan per site", and D's call covers EVERY STAY site of one machine (one STAY site per chosen state today), so D either REDEFINES the STAY site per machine (one site, its states as facts: an H-SITES change, its declared extension shape) or cites A-PLAN by analogy only; which, is D's own sub-question for main, not decided here. Under every reading, A-PLAN's state after this feature is named by the callers still on the one-call door (C27: N7, `pcrec_emit_find`'s one-call path, STAY x2, EDGE x2, `VP_KIT`); its principle-9 check is DIS-4 [r238 F1, REGISTER-6] |
| 12, roadmap A-KIND | trigger "any [MEMFN] request that touches site kinds ([MEMFN-REGIME], [MEMFN-POSCOST])": R-54 asks pcrec to state the walker kind (S13) | CONDITIONAL on the kit's answer (`REQ-OPEN R-54`): if the walker kind is a consumer kind (`MF_SK_*`), A-KIND FIRES and its re-key (behaviour-keyed kinds, a kit abi event, D146) rides FIRST, before engine-named walker kinds are added (R06); if it is its own fact, A-KIND is not fired by this feature [r238 F1, F18] |
| 12, roadmap A-SKIP | ride-along triggers (9): [CAND-SPAN]; [OPT-3-RUNEND]; [OPT-5-PERIODK]; [OPT-NEG]; [FIND-BOUNDARY-SIDE]; [VM-CLSMASK]; [EDGE-STAMP]; [MEMFN-SKIPSWITCH]; new [OPT-SIMD] skip forms | NOT CARRIED by RM-1 (no form added, no consumer wired). Per trigger [r238 F25]: [OPT-3-RUNEND], [OPT-NEG], [OPT-SIMD] skip forms, [VM-CLSMASK], [MEMFN-SKIPSWITCH]: each fires when wired as an admission or a kit form of the class-run site; [FIND-BOUNDARY-SIDE] fires on S10 (a FIND, not a SKIP: A-SKIP fires only if it is spelled as a skip); [OPT-5-PERIODK], [EDGE-STAMP]: EDGE's own rows, untouched here (S7); [CAND-SPAN]: k >= 2's (SP-3). At each firing, the area's next step is NOT carryable yet: its prerequisites P-b and [VMREC] step (b) are unmet at T (flipcand's reason, the same here). Its NEXT-STEP RULE BINDS FU-1: "P-d's SKIP part (P-a folded in), field names co-designed with [CAND-SPAN]'s span fact": FU-1's range values on the SKIP record are a span fact, so their names are co-designed with [CAND-SPAN]'s (H2). R02 (two shape analyses: scanedge.c, `vm_det_seq`) is untouched (S7, S9) |
| 12, roadmap H-SITES (WHERE memfn_sites.def, the find-table enum, `find_table_tag[]`, `find_site`, site_manifest.tsv, c4_allowlist.tsv) | its triggers [CAND-SPAN] (if its span is a new site term) and [MEMFN-PAIRSTOP]; S14 (a `handoffs` bit), S15 (a PRIMESYNC row), the STAY row's widening touch its WHERE; DIS-2 reading D's per-machine site (A-PLAN row) | CONDITIONAL. [CAND-SPAN] is SP-3's event; [MEMFN-PAIRSTOP] (k = 1 over a two-member set) fires H-SITES at ITS OWN event, not SP-3's (SP-3 says the same) [r239 G31]; also with S15's row when [PRIME-SPAN] is taken, and with a per-machine STAY site if DIS-2 D is ruled that way. Every site-row change here follows its "declared extension shape, interim" ("A new site appends one `DELEG_SITE` row, one find-table enum value and tag if it offers a table, one manifest row and one allowlist row"; nothing else) [r238 F24] |
| 12, roadmap A-REV (W1-W3 render a `DfaForm` through `emit_scan_loop`; R28' counts walk spellings outside the kind's one entry, "two printers (`dir_rev_bound_accept`, `dir_rev_skip`)") | S3, S5: RM-1 and FU-1 touch `emit_scan_loop`, `dir_fwd_skip`, `dir_rev_skip` | NOT CARRIED (its S1 rides [REVBLOCK-VIEW] or any DFA-walk change; RM-1 and FU-1 change no walk spelling). Constraint: R28' must not rise (no new walk spelling outside the kind's entry) [r238 F26] |
| 12, roadmap A-DFATOP | its ride-along triggers: [OPT-REVEND]; [REVBLOCK-VIEW]; [OPT-ENDTERM]; [OPT-3-RUNEND]; [ENG-ABS-CARET]; [OPT-ENDWIN-ENC]; [EDGE-STAMP] (rev 2 added "[CLASS-RUN-SKIP]'s own instance", which the trigger line does not name) [r239 G37] | NOT CARRIED by RM-1; FIRES when [OPT-3-RUNEND] (a) is wired as an admission (its own event) [r238 F26] |
| 12, roadmap A-SEAM; register row 1 (`cand_rows[]`, Act through the row) | SP-2 re-keys `cand_rows[]` NEXT rows (S12); A-SEAM's first trigger is [CAND-SPAN] (SP-3) | Row 1: NOT CARRIED (SP-2 adds no recover or finish act); WHERE DRIFT: the row says `cand_rows[]` at emit_dfa.c:10517, it is at 11642 at T (flipcand's finding too). A-SEAM: CONDITIONAL, rides SP-3's event if [CAND-SPAN] fires it [r238 F26] |
| 12, roadmap H-ABI ("Every byte-moving change") and H-COUNTS ("the next change that re-pins any of them") | every unit here that moves bytes | FIRE at each landing that moves bytes or re-pins (D207: program-only bytes re-pin (B) at the same abi; an abi step only when interface or scaffolding bytes move, e.g. SP-2's comments) [r238 F26]. H-ABI's own declared extension shape, "A byte-moving change bumps the constant and every grep-found reader, in the same commit", PREDATES D207 (2026-12-09) and reads wider than it; this note applies D207, and the roadmap's wording is main's to update [r239 G21c] |
| 13 VM body record-first ([VMREC]; WHERE emit_vm.c, vm_stmt.c) | S8 (`vm_span_advance`, `vm_emit_span_scan`) is in emit_vm.c; A-SKIP's prerequisite is [VMREC] (b) | NOT CARRIED: riding [VMREC] already; FU-1's VMSPAN widening states facts on the site, not a record kind [r238 F26] |
| 9 split the shared artifact emitter out of emit_dfa.c | every pcrec site here is in emit_dfa.c | NOT CARRIED: its own event (A-SEAM / H-HEADER only; "a standalone move is churn") |
| 2 engine identity asked one way | `site_kind_of` (S13) reads the finisher and the route | NOT CARRIED: a walker-kind row reads the machine and the direction, not `fit.chosen == ENGM_*`; no new engine test is added |
| 33 compose.c `select_arm` (implement-then-replace) | KS3 is this row's WHERE | NOT CARRIED by RM-1 or FU-1 (neither adds an arm). Its retiring trigger is the kit census's; the KS3/KS4 change (an in-loop frame making `select_arm`'s hard-coded `E_STMT` a frame choice) is the kit's event that meets it, the kit's call [r239 G33] |
| 34 ofsskip.c `fn_select`; 35 ofsskip.c `ofs_fn_serves` | KS1's `fn_rows[]` (same file) | NOT CARRIED: their retiring triggers are the kit census's; met only if the skip-or-step row joins `fn_rows[]` (KS1), the kit's call [r239 G33] |
| 36 vrun.c `vrun_kb` | the fused run scan over `fn-pair` (k = 1 two-member family) | NOT CARRIED: not met (no vrun change); the kit census's trigger [r239 G33] |
| 37 finder.c `fd_pres` | KS1's file; slot PRES | NOT CARRIED: R-54/R-53 k = 1 touch slot FIND, not PRES [r239 G33] |
| 38 window.c `ren_fused` (trigger: "the next row added to `ren_fused` or E-find's renderer tables, or `ofs_fn_serves`'s event") | KS4 (`ren_search[]`) | CONDITIONAL: an E-stmt PAIR row or an in-loop frame row is an E-stmt/in-loop row, not E-find's; it MEETS row 38 only if the kit adds an E-find renderer row for a k = 1 form; the kit's call at that event [r239 G33] |
| 39 window.c `translate`; 40-41 presence.c `kit_pres_picks` | none of KS1-KS8 | NOT CARRIED: not met (no grouping or presence pick changes) [r239 G33] |
| 42 generic.c `pred_test` (run chain) | KS7 is in the same file | NOT CARRIED: KS7 changes the handoff dispatch, not the run chain; the kit census's trigger [r239 G33] |
| 44 the per-level emission unit (EVENT: "R-48's architecture note, or the next change to a spelling table") | a SIMD-layer kit form for R-54/R-53 would add a level spelling | NOT CARRIED at scalar first (D210: no level spelling changes); MEETS the row at the first SIMD-layer form that changes a spelling table, the kit's event [r239 G33] |
| 47 one deny mechanism at the seam (EVENT: "[FLAG-DEMOTE] (rows 3, 15), or the next MF_SITE_ABI layout event, or a second MF_D_* bit") | a deny for the skip-or-step row (bit 55's precedent); an `MF_SITE_ABI` layout event (RM-1 under the readings that need one; FU-1 under H2's first branch) | `flip-flag-budget` (RULED past T, 63aae94f0) SETTLES the DESIGN-TIME answer: no public bit, so no kit deny bit (H9: a kit bit is a pcrec.h bit); the deny arm does not fire at design time [r239 G32]. The row's SECOND clause, "the next MF_SITE_ABI layout event", is met by whichever unit first moves the layout (RM-1 under the readings that take a SEAM event; FU-1 under H2's first branch): it is NOT CARRIED by that unit unless the kit rides it, the kit's call; serialise with [FLAG-DEMOTE] (NEXT SESSION's work, 63aae94f0) as the row says |
| 48 the renderer interface leaves the public structs | S5/S6's widening could add hook text to `mf_hooks` | NOT CARRIED unless the design adds a hook: H2's first branch states FACTS on `mf_site`; if the design adds a hook, row 48's WHERE family grows and the kit decides |
| 6a / 6c (emitter-to-driver flags; emitter facts read back) | the reply UP | NOT CARRIED: the reply crosses the pcrec <-> kit MODULE seam into gen, which consumes it in the same pass; no driver or opt reader |
| 21 one home for "where the search resumes after a failure" | not RM-1, FU-1 or the k = 1 find; U-2 (a resumable find on S10, the forward scan's re-entry consumer) WOULD be "a SECOND re-entry form selectable on any of the three", the row's own event | CONDITIONAL: NOT CARRIED unless U-2 is taken; then it RIDES FIRST. (flipcand's row-21 disposition, CONDITIONAL on its seam branch A, concerns different sites) [r238 F28] |
| 22 one declared rule for the asking CADENCE | none of S1-S17 | NOT CARRIED, under flipcand's row-22 ruling (the skip-or-step choice is the kit's row, R-54 (2), D157, not pcrec's cadence) [r238 F28] |
| 10 signed start offsets (`struct CandRow`; kit spans >= `-MF_MAX_BACK`) | R-53's k-position find reads offsets 0..k-1 | NOT CARRIED: no offset below 0 (flipcand disposes it CONDITIONAL for its own negative positions) [r238 F28] |
| 8 CLI non-axis option table (EVENT: "[IFACE-PUSH] (hard trigger: at most 4 free flag bits; 5 at bc98f6507, r227)") | H9's deny bit, were one added | NOT MET: `flip-flag-budget` rules no public bit at design time, and the bit count stays 5 ([FLAG-DEMOTE] next line, 63aae94f0); one more public bit would reach the hard trigger, so any later deny for this row is [FLAG-DEMOTE]'s, first [r239 G32] |
| 7a decisions listed from the Job (EVENT: "a new decision stamp or a change to the `decisions` section's `#define` parse") | D81's owed stamp candidate for the M2.1 skip (H9) | CONDITIONAL: NOT CARRIED unless the design adds a decision stamp for the skip states; then it RIDES FIRST, and the stamp is an interface event (D207) [r239 G32] |
| roadmap A-VERDICT (triggers [SEL-COST]; [STAMP-REVIEW]; [IFACE-PUSH]; [RXINFO-REMODEL]; [ENG-PGO]) | H9's stamp or flag, via [IFACE-PUSH] | NOT CARRIED: no trigger is met by RM-1 or FU-1; a deny bit (not added at design time, row 47) is the only path to [IFACE-PUSH] [r239 G32] |
| roadmap A-ISL (Today names `vm_cursor_rep`) | S9 (`vm_cursor_rep`, AS-IS) | NOT CARRIED: S9 is AS-IS and none of its triggers ([ENG-ISL-S2]; [DEC-RUNG]; [ENG-DIRECT]; [VM-LEN-HOIST]; [ENG-TDFA]; [CAPS-KNOWN]; [OPT-VMLIT]) is this feature [r239 G37] |
| roadmap A-REC (its trigger list includes [FREESTANDING], a requirement tag of this note) | [FREESTANDING]'s sibling `mfind_text` (General form) | NOT CARRIED: this note maps [FREESTANDING] only as a kit scalar form of S10's sites; it adds no VM record kind, so A-REC's next step ([VMREC] (b)) is not this feature's; A-REC fires at [FREESTANDING]'s own event [r239 G37] |

Noted-deviation rows (6c, 29-32, 49-51, 53) on touched sites: NONE on a pcrec site (row 53 names emit_dfa.c
`acc_value_kinds[]`, which no site here touches). Kit rows, each disposed [r239 G29, G24]: row 49 (formhash.c kept with
no product caller; correcting event "a measured library-size or link cost"): formhash.c is a READER in the kit census
(a new kit form adds an `entries[]` id); NOT CARRIED, its event is not met by a new entry. Row 50 (k1_ref.c kept with no
product caller; event "the next change to G2's oracle or its linking (proposed)"): `mf_ref_skip_in_set` is R-54's op
as G2's oracle; a kit form for R-54 that adds a G2 reference function or re-links G2 MEETS it, the kit's call at
that form's event. Row 51 (vany.c kept with no product caller; event "its routing"): vany.c is R-53 k = 1's 2..3-byte
SIMD member (UNROUTED); routing it is a SIMD-layer form (D210: secondary) and would MEET row 51, which then closes
with that change; not carried at scalar first. Rows 31 and 32 (kit: finder.c `hors_facts`, `m_margin_holds`: "NONE's
uniform mass read as a density") sit beside the S10 seam's `cand_ppm_*` question: they are the kit's, and are
corrected first if a k = 1 form comes to read `cand_ppm_*` [r238 F30, taken]. Row 32's WHERE says window.c
`m_margin_holds`; at T it is window_margin.c ([KIT-WINSPLIT], register row 43, is done at T): NOTED here, the WHERE
update is main's register edit [r239 G36, NOTED].

Rows this note PROPOSES (register columns; labels prefixed `SP-` by note, so they do not collide with flipcand rev 3's
P-1 (withdrawn), P-2 (`lm_next_declines[]`) and P-3 (not proposed)) [r238 F13]:
- SP-1 | one in-loop dispatch for every state with an in-loop action: the stay-skip arms join the [OPT-EDGE] stop
  predicate (one compare for all), so the number of skip states stops being a per-step cost | Notice siblings (three
  in-loop actions, two dispatch mechanisms); A shape states the inputs it covers (`DfaForm.skip[4]`) | emit_dfa.c
  `emit_scan_loop` (the `kw` chain, 15076-15081), the stop predicate (6544-6600), `DfaForm.nskip/skip[4]` (6363),
  `dfa_form_derive` (14568, 14600-14604) | an ADMISSION PROPOSAL stating more than 4 skip states on one machine (E's
  design for its seed states, or [OPT-3-RUNEND] (a)'s), or the 4 raised (under DIS-3 reading (ii) a pcrec budget row
  raised; under (i)/(iii) the kit's row asked to exceed it), or a measured cost of the chain on a real cell [r238 F29] |
  M; program bytes move on every artifact with a stay skip (a (B) re-pin at the same abi, D207; H-ABI, H-COUNTS fire;
  a timing check on the affected cells) | the per-arm compare chain; the 4 as a dispatch cost (whoever owns it, DIS-3) |
  open
- SP-2 [r238 F13, F16] | THE PF ROWS STATE THE SET, NOT THE METHOD: pcrec's `cand_rows[]` NEXT rows stop splitting the
  k = 1 find by member count (`DFA_PF_ONE_BYTE`/`DFA_PF_BYTE_CLASS`, `PF_SCAN_BYTE`/`PF_SCAN_SET`), its readers read the
  set fact or the kit's reply (rule "Act through the row"), `pf_comment_memchr`/`pf_comment_bcls` stop asserting the
  kit's form, and match_api.md §6.3.4¶3's `"byte-class"` value reads as its `"memchr"` value already does ("names
  pcrec's row, not the search's form"); OR, if the design argues the 1 / many split is the stamp's caller-facing
  identity, a noted-deviation row in its place (H5) | A decision is read from its record; One table per slot
  ("Narrowing the table counts as a copy") | emit_dfa.c `DfaPfKind` (4964-4970, 5144), `cand_rows[]` NEXT rows
  (11928-11982), `pf_memchr*_applies`/`pf_bcls*_applies` (7544-7555), `pf_window_of` (7777), the `PF_SCAN_BYTE`
  readers (C24), `pf_comment_memchr` (7605), `pf_comment_bcls` (7618); docs/spec/match_api.md §6.3.4¶3 | R-53 k = 1's
  first kit form that renders a several-byte set as something other than the table walk (memchr2/3, or PAIR at the
  E-stmt frame); under D210 and `negspan-design` ("the same scalar work to start with") it may not occur in this
  feature | S-M. GATE per D207: the comment rewrite is emitted SCAFFOLDING (match_api.md §6¶18: "a changed comment"),
  so it IS an abi bump with the D76/D94 ritual (readers of the current abi number by grep, the (B) re-pin), in the same
  change as its spec hunk (D80); the kit's form change itself is program-only and carries no abi event to join (the
  "a kit byte move is a pcrec abi event" wording in memfn/CLAUDE.md predates D207, which says the kit rewords it);
  stamp VALUE SETS, if the re-key moves them, are interface (D207). Readers of the text it rewrites:
  tests/recursion/run_specimen_identity.sh:194 (`grep -q '^        // Prefilter: nothing found yet'`, red if that first
  line changes), tests/memfn/c17_lex.py (keeps emitted comment literals; relies on the vocabulary regex not matching
  "one memchr() replaces the steps"); anchors: none in `pf_comment_*` (S524 sits in `pcrec_emit_find`, S68 in the kit's
  pffind.c) | the narrowed enum and its paired rows; two method claims; one spec value's method text | open
- SP-3 [r239 G34] | ONE FIND DESCRIBER FOR SET TERMS, over the THREE that exist at T: pcrec's one-term `PcrecFind`
  (S10), COVER's k-term statement (`pcrec_cover_site`, harness-only) and OFS's window statement (`window_reply_ask`,
  product), so an R-53 k >= 2 form joins one of them and the three become one (rev 2 forbade only a FOURTH while three
  existed with no row) | Notice siblings (architecture.md: "At about three dispersed members, propose the unified
  table"; the guide's rule, not register row 22's wording); One question, one primitive, from the second caller |
  emit_dfa.c `pcrec_emit_find`/`find_site`, memfn_sites.h `PcrecFind`; `window_reply_ask` (OFS); known.c
  `pcrec_cover_site` | R-53 k >= 2's first product form, or [CAND-SPAN]'s ([MEMFN-PAIRSTOP] is k = 1 over a
  two-member set: it fires roadmap H-SITES at its own event, not this row; F19, r239 G31) [r238 F24, F27] | M, no-mover
  with byte identity (k = 1 and today's OFS/COVER bytes unchanged) | two of the three describers' private statements
  (or, if H4 finds OFS's per-window-position terms are NOT R-53's "k SET terms at offsets 0..k-1", the row narrows to
  `PcrecFind` + COVER and says why OFS stays apart) | open
- SP-4 [r239 G35], CONDITIONAL | ONE NAME TABLE FOR THE SITE KINDS: the at-least-eight spellings of the `mf_site_kind`
  list (S13: two pcrec name tables, finder.c's switch and chain, fields.def's per-kind `MF_CLASS` rows and the
  `site_kind` class mask, `KD_ALL`/`KD_STOP`, the two `in_enum(..., MF_SK_REPORT)` range checks) read one declared
  list | One table per slot; Decisions are declared tables | emit_dfa.c `pick_kind_name[]`; memfn_sites.c
  `routed_kind_name[]`; finder.c 132-140, 416-441; fields.def 160-176, 283-288; compose.c 853; window_check.c 109 | the
  walker kind entering `MF_SK_*` (S13's first branch), i.e. A-KIND firing; A-KIND re-keys the ENUM, not these name
  tables, so its row does not cover them: this row rides with A-KIND's event (pcrec half main's, kit half the kit's) |
  S-M, no-mover (listing and trace text identical) | the copies | open, CONDITIONAL (not proposed if the walker kind is
  its own fact: then S13 gives it one name table from the start)
- Kit-side classes with no pcrec register row [r239 G4, G21, G22]: KS1's `fn_rows[]` (SHARED with `fd_rows[]`), KS2
  (CHAIN->TABLE), KS4's two spellings of "no search" (SHARED), KS7 (CHAIN->TABLE) and KS8 (SHARED, the complement's
  home) are the kit's (D146) and belong in the kit's census, the convention of register rows 33-42 ("canonical in the
  kit census"); this note proposes no pcrec row for them. Their trigger is the kit's R-54 design (`REQ-OPEN R-54`),
  which meets each at the form that needs it.
- No noted-deviation row is proposed unless H5 takes SP-2's alternative, or main takes DIS-4 reading (a) (then the
  principle-9 failure on the STAY site is a noted deviation of the kit seam, proposed by whichever note main asks).

## Remodels that land first

THE GATE for every unit (architecture.md tier 1; the owner's speed half): byte-identical emitted code is the proof,
shown by the instrument scripts/emit_sweep.py ([BSWEEP]) over the corpus at both bases (`-e` byte and `-e utf8`),
plus `make test-codegen` and the named checks. Where INTERFACE or SCAFFOLDING bytes move (entries, symbols, `rx_info`,
stamp names and value sets, declarations, comment blocks, layout), an abi event (D76/D94); where only PROGRAM bytes
move (selection, a form, a fix), a (B) re-pin at the same abi (D207); a timing check either way [r238 F12].

- RM-A is a POINTER, not a unit of this note [r238 F9]: register row 52's primitive is flipcand_arch.md rev 3's RM-5,
  which GOVERNS its scope, home, gate, checks and deletes; its OWNER is MAIN (R2: "a pcrec-side primitive under src/,
  built in a main lane"). This note adds no requirement to it. Whether RM-1 waits for it turns on how register row 52's "else" clause is read: literally, it fires at RM-1 and RM-5 rides first; that reading is main's (register row 52's line) [r239 G8].
- RM-1, THE M2.1 DELEGATION (S1, S2, S17; R-54 (3); [CLASS-RUN-SKIP]'s first unit, flipcand's "THE M2.1 DELEGATION";
  ONE unit: rev 1's FU-2, "the fact UP", is folded in, since its readers are exactly the three S2 readers RM-1
  re-sources [r238 F10]). A NEW-SEAM unit, not a pure remodel. Nothing below decides a DIS item; each line says what
  RM-1 is under each reading [r239 G3, G5, G6, G7, G8, G15b, G16b, G17b, G18b].
  - EVENT [r239 G15b]: RM-1's shape is fixed by main's DIS-2/DIS-3 ruling and by the kit's response to R-54
    (`REQ-OPEN R-54`); it is the first unit of this feature ("lands first" is an order among this feature's units,
    not an event). Under the LITERAL reading of register row 52's "else" clause it also lands AFTER flipcand's RM-5
    (Register, row 52) [r239 G8].
  - FACTS DOWN, PER READING [r239 G6]. Under every reading that delegates (DIS-2 B, C, D): the states pcrec offers,
    each with its STAY set (its form: DIS-1). Whether pcrec offers only ELIGIBLE states (its soundness declines applied
    before stating; fd: "A declined state is never offered") or states every state with its declines as facts
    (flipcand S16: "as stated facts, never as a pick"): OPEN, under DIS-2's facts down. The ORDER KEY (today's tie
    rule: the lowest state index wins): under DIS-2 C pcrec keeps the order itself, so this note's reading sends no key,
    while fd's (C) row says "pcrec needs a stated order/tie key (r238 F5)"; under B with a list field and under D the
    kit's row reproduces the order, so a key goes down; flipcand_arch's Seams lists none. That difference is OPEN under
    DIS-2's facts down; rev 2 booked the key to RM-1 unconditionally. Under DIS-3 (ii) a budget, under (iii) a per-arm
    cost, also go down. Under DIS-2 A nothing goes down that does not today.
  - THE SCOPING FACT, UNDER EVERY READING [r239 G5; the premise test, C28]. A skip-or-step row must decide the STAY
    site and only it, but at T no `mf_site` field separates STAY from an UNBOUNDED EDGE site, and VMSPAN at stride 1
    differs only by a hook text; `select_arm` runs `fd_find` for every non-REPORT site (KS3), so once KS2 admits
    SKIP/ADVANCE a row in KS1 also runs at every EDGE, VMSPAN and VMSTRIDE site. A row applying the 192 rule there
    would pick STEP for `adv-edge-unbounded`'s 26-byte set: a selection change on a site whose chain scanedge.c already
    reshaped (S7), which moves its bytes and may move its answer. So the fact "this is a DFA stay-state skip, not a
    scan edge or a VM span" must hold in every reading; its CARRIER differs: under DIS-2 A pcrec still pre-picks and no
    kit row decides, so the scope is pcrec's own choice and nothing crosses; under D the per-machine plan call is
    STAY-only, so the call itself scopes the decision (no shared row walk); under B and C it must be a STATED field on
    the site at RM-1's landing (r239's candidates: the walker kind, a new `mf_site_kind` value, or a "this skip is
    optional" fact; which one is the design's, H1/H2). No existing `MF_SK_*` value names a DFA stay state (S13), so
    under B and C the field is a kit SEAM event (`MF_SITE_ABI`) unless the design shows an existing field carries it.
    This fact has a reader at RM-1's landing (the row), so DIS-5 reading C's "RM-1 states facts no row reads at its
    landing (D77)" does not hold for it (DIS-5).
  - THE REPLY AND WHO REPRODUCES TODAY'S SELECTION, PER DIS-2 READING [r239 G3]: A: none reaches pcrec before the
    tables; pcrec's own pre-pick reproduces it (no delegation occurs). B: per-STATE results (one `mf_site` per
    define; `mf_result` has no list field; `pcrec_memfn_define` takes one site), so the kit's row cannot apply a choice
    ACROSS states; pcrec keeps the order and the cap and the row's per-state results reproduce the threshold, unless a
    list field is added (then a kit SEAM event, and the row reproduces order and cap); B also needs the kit's answer on
    releasing a declined define (`mf_art_end` "fails if a defined handle was never used"). C: one PURE `mf_ask` verdict
    per state; the verdicts plus pcrec's order and cap reproduce it. D: the plan call's ordered list reproduces it
    inside the kit. In every reading the emitted program does not move.
  - WHICH PARTS of today's rule move (the 192 threshold; the greedy order and the lowest-index tie; the cap of 4):
    DIS-3, coupled to DIS-2. Which further facts ride RM-1 (the range, the walker kind, the bound): DIS-5.
  - GATE, PER READING: emitted C byte-identical, or a DECLARED mover list (R-54's words). A: no seam event (nothing
    crosses). B: a kit SEAM event (`MF_SITE_ABI`) for the scoping field, and for a list field if added. C: a kit ROW
    event (D146) ONLY IF an existing field carries the scoping fact; none does at T, so otherwise a SEAM event. D: a
    kit SEAM event (a new call). `REQ-OPEN R-54`.
  - THE 4 IN THE GATE [r238 F2; r239 G7]: today the 4 is three BARE LITERALS (`out[4]`, `pass < 4`, `skip[4]`), not a
    named constant, so tests/registry/limits_check.sh's part 3a (D107: "THE SCAN IS NOT KEYED ON THE NAME AT ALL. It
    takes EVERY object-like `#define NAME <numeric literal>` and EVERY explicitly numeric-valued enum member under src/,
    cli/ and lib/, and requires each one to be a `limits.def` row, on the LIMIT allowlist, or on the NON-LIMIT
    allowlist") does not see it. Under every reading that keeps a pcrec-side 4 (DIS-2 A; DIS-2 B without a list field
    and C, which keep the cap pcrec's; DIS-3 (ii)), labelling it per D149 makes it a named constant, which part 3a then
    requires to be EITHER a `limits.def` row (DIS-3 (ii)'s knee: a REGISTRY mover, `--list-limits` bytes move,
    emit_sweep's `--list-*` stream sees it; a selection knee carries no limits.md §3 prose, limits.md §8b¶1: "A
    selection knee ... carries no anchor in this document (`tuning.md` §2.20)") OR a cited entry on one of the
    limits_check.sh allowlists (no `--list-limits` move). If RM-1 keeps the three bare literals, it states that D149's
    labelling is deferred, to which event and why. Which of the three is main's with DIS-3. Under DIS-3 (i)/(iii) with
    the cap kit-side (B with a list field, D), the 4 leaves pcrec for KS5. (Rev 2's "byte-identical with the 4 unlisted
    under C" contradicted its own D149 line.) NOTE for main: limits_check.sh's header (part 3, "whose NAME matches a
    policy-limit shape") contradicts its body (part 3a, not keyed on the name).
  - SIZE M.
  - CHECKS THAT BIND THE MOVED CODE (C17's anchor map, C30) [r238 F11; r239 G5, G16b, G17b]: S01 (5509) and S78 (5537)
    in `pick_skip_states` (S01 forces it to return 0: it re-aims at whatever replaces the choice; S78 removes a decline
    that stays pcrec's); S4130 (14512) and S4252 (14648) in `dfa_form_derive` (not skip-related, but in the function RM-1
    rewrites: re-run); S4063 (15006) and S227 (15047) in `emit_scan_loop` (S227's anchor is CODE, the seeded scan-edge
    entry; its header says "no stay skip fires at a head (`pick_skip_states` declines them)", but its plant does not
    touch the `scan_span` decline, so it does NOT bind that decline: rev 2 overstated it); S614 (`dir_fwd_skip`), S72
    (`dir_rev_skip`); S1079 (`fd_find`) if KS1/KS2 move in RM-1; tests/core/start_readers.tsv row `dfa_form_derive
    EMIT s0,s1g "skip states and seed targets ..."` (`python3 tests/core/start_readers_check.py` fails on a moved
    reader; the skip exclusion's `d->s0` at 14568 is the only direct `s0` code read in `dfa_form_derive`); the arm pins
    tests/memfn/pins/arms.tsv adv-stay-fwd/-rev/-view (run_arm_pins.sh) and r4h_target/adv-stay-*.c, which freeze
    exactly the STAY bytes RM-1 must reproduce; AND, because of the scoping fact, the EDGE and VMSPAN pins that prove
    the row stays off those sites: r4h_target adv-edge-unbounded, adv-edge-counted-fwd/-rev, adv-vmspan, adv-vmspan-it
    and their arms.tsv rows; tests/codegen/run_codegen_tests.sh's skip-state assertions, D13's M2.10 "stays
    skip-ineligible" assertion among them (the kit's first row must keep it true); site_manifest.tsv row STAY;
    `tests/memfn/run_deleg_sites.sh` (C10). THE DENY ARM: run_codegen_tests.sh's skip fixture is `gen skip '.*=.*'
    -fno-scan-edge` (102), which turns the forward machine's scan edge back into a stay skip; scripts/emit_sweep.py's
    `DIFFER_PINS` has no floor for `-fno-scan-edge` (0 lines), and its `--extra` refuses an arm without one: RM-1's
    gate names that arm (its floor is the design's) [r239 G17b]. UNBOUND (0 anchors): the `prefilter_owns_start`
    decline and the `scan_span != 0) continue` decline (S764/S780 anchor `scan_span != 0` in `entry_head`, not here)
    [r239 G16b]; `stay_advance`, `pcrec_memfn_advance_site`; `emit_machine_tables`'s table loop, which reads the CHOICE
    (the chosen list), not a `reads_table` reply (rev 2 named it as "the table loop that reads the reply"); and, under
    DIS-2 B only, `pcrec_memfn_define`/`pcrec_memfn_defined` [r239 G1]: the design names a plant on the choice reply's
    reader.
  - SEPARABLE: under DIS-2 A trivially (nothing moves); under D yes (the plan call is STAY-only); under B and C ONLY
    with the scoping fact stated at landing (else the row decides EDGE/VMSPAN sites: a smuggled selection change,
    D186). Speed-safe by byte identity (D186: no choice changes; a move of the row's home).
  - DELETES, PER READING [r239 G6, G18b]: the `bestcnt = 191` literal leaves pcrec under DIS-2 B, C and D (it becomes
    a labelled row condition, KS5, D149); under DIS-2 A it stays in pcrec's pre-pick, labelled per D149. Under DIS-3
    reading (i) (flipcand) `pick_skip_states` is deleted whole and the 4 leaves pcrec; under (ii) its choice half goes
    and an eligibility half and a budget row remain; under (iii) the choice half goes and the cap becomes a stated cost.
    The comment and test citers of a function that no longer chooses (or no longer exists, under (i)) are re-pointed:
    scanedge.c 72, 182, 227 (THREE, not two); under (i) also emit_dfa.c's comments at 14573, 14592, 15149,
    src/gen/NOTES.md:10, tests/codegen/run_codegen_tests.sh 96-106, tests/bench/run_bench.sh 146, 167, 705,
    tests/assertions/run_mline_diff.sh:116, and the sabotage headers S01, S78, S227 (C1 over src, tests, scripts).

THE FEATURE'S OWN UNITS (new seam facts, not remodels; listed so their generic writers are named):
- FU-1 (S5, S6, S7, S8, S13; WIDEN) [r238 F14; r239 G19b, G20b, G26]. Every ADVANCE builder states the run's RANGE as
  values the kit can compute on (the cursor, the subject, the end or the length with the D11 holdback, the direction)
  and the WALKER KIND; the term set becomes a fact the kit may test itself (the "descriptive only" clause retires).
  EVENTS, PER BUILDER (R3, ruling r239 G20b, narrowing r238 F23's "taken" text): `stay_advance` (STAY) at the first
  kit form that READS these facts on a STAY site (a form that searches for an EXIT byte: a D186 admission/form change);
  `edge_advance` (EDGE) at the first kit form on an EDGE site ([OPT-NEG]'s DFA instance); `vm_span_advance` (VMSPAN,
  VMSTRIDE) at the first kit form on a VM span site ([OPT-NEG]'s VM instance, lossread C4's `(.*)$`). Each builder
  lands its facts in that form's change, not as an answer-identical unit ahead of it (D77: facts with no reader), and
  no builder's event is argued from another's: a form generic across STAY/EDGE/VMSPAN fires all three at once only if
  the design shows it reads all three. The walker-kind VALUE "priming walk" is BOOKED to U-3 / [PRIME-SPAN]'s event:
  no ADVANCE builder for the priming walk exists at T (PRIMESYNC `pending`), so the value has no reader before then
  (S15 (b)). Whether some of these facts ride RM-1 instead (flipcand books the walker kind and the bound among the
  STAY facts E adds), and which carrier they use, is DIS-5. GATE: under H2's first branch (FACTS on `mf_site`),
  retiring "descriptive only" and adding values changes the layout and meaning of the kit's site struct, a kit SEAM
  event (`MF_SITE_ABI`, memfn.h:39; register row 47's second clause); under H2's second branch (SKIP/ASSIGN through
  `PcrecFind`'s frame, in the vocabulary today) no layout step is needed for the frame. Field names co-designed with
  [CAND-SPAN]'s span fact (roadmap A-SKIP's next-step rule). Kit-side homes: KS6 (each new field's `absent` class, its
  `uses` entry, and a `serves[]` entry in every contract asked on such sites, else the gate declines the generic arm
  for a stated value no contract serves), KS2 (scope), KS7 (the ADVANCE dispatch). GENERIC WRITERS TO GUARD: pcrec's
  `pcrec_memfn_advance_site` (`*own = *a`), the three builders' compound literals (an unstated fact must be refused,
  not read as NULL), `adv_member`; AND the test writers of ADVANCE sites, each of which must state every new fact once
  KS6 refuses unstated ones: tests/memfn/arm_fixtures.c `adv_site` (791) and its `tgt[]` fixture rows,
  tests/memfn/d27_frame/d27_frame.c (case 14: `s->handoff = MF_H_ADVANCE`), memfn/tests/g2/g2_gen.c (2344-2421, the
  ADVANCE cases) [r239 G19b]. CHECKS: S678 (`adv_member` ignores its term), S614 (`dir_fwd_skip`), S72
  (`dir_rev_skip`), S615 (`edge_advance`), S680 (`vm_span_advance`), S684 (the VMSTRIDE render frozen by
  `tests/memfn/pins/m6_target/`), S706/S707/S710 (VMSPAN's lazy cap), S511/S512 (the C17 manifest); the r4h_target
  adv-* pins; S1633 and S1636 bind `scan_byte_set` (EDGE's set): S1633's premise "NO ANSWER MOVES" (the set is
  descriptive, the edge resumes the walk) dies when "descriptive only" retires, so it re-aims at EDGE's event [r239
  G19b]; UNBOUND (0 anchors): `stay_advance`, `pcrec_memfn_advance_site` (the `*own = *a` writer),
  `vm_emit_span_scan`, `emit_scan_edge`: the design adds a binding check on the generic writers.
- DIS-6's REPLY, WHERE IT EXISTS [r239 G1]. Under the DIS-6 readings in which a per-site `reads_table` reply exists, it
  is booked to FU-1's STAY-builder event (the first kit form on a STAY site that does not read `stay<K>`), not to
  RM-1. What it moves there: the STAY site leaves the one-call door (`pcrec_memfn_emit`, which returns no reply outside
  `PCREC_CAND_TRACE`, memfn_sites.c 985-991) for a define-then-use call; the table loop in `emit_machine_tables`
  (14861-14863, unconditional today) becomes conditional on the reply. GATE: a removed `stay<K>` table is program
  bytes under D207's selection clause (a (B) re-pin at the same abi), but match_api.md §6¶18 lists "a moved table"
  among the bump causes; which clause governs a table the kit's form stops needing is handed to the design (H5, H10)
  [r239 G20]. READERS that assert the table's bytes and would see it go: tests/codegen/run_codegen_tests.sh 103, 108
  (`rx_(forward|reverse)_stay[0-9]+\[256\]` and the forward skip loop), 254-273 (M2.12 EOL path), 504-512
  (multi-machine), 2020-2028 (the reverse skip count and its non-vacuity read); tests/thread/run_thread_tests.sh TS-2
  'skip' (257); tests/bench/run_bench.sh THROUGHPUT (e) on `=[^\n]*!` (922-926); site_manifest.tsv row STAY; the mech
  arm `mlinediff` (run_sabotage_matrix.sh); the adv-stay-* arm pins. Under the DIS-6 reading "the kit's row admits only
  forms that read `stay<K>`", no reply exists and nothing here is booked.

Speed gate for the FEATURE (beyond RM-1): every later admission (a fifth state; a seed state below 192; a self-looping
state below 192; a memchr form on a one-byte EXIT) moves program bytes and is a D186 CHOICE change, timed per regime
(H6); its bytes re-pin (B) at the same abi unless it moves interface or scaffolding bytes (D207).

## The general form and its siblings

THE GENERAL FORM. ONE semantic operation: from a walker position (a DFA state's scan, a VM class loop, a priming
walk, a start search), the first position at or after it (before it, reversed) whose byte is in a set X, bounded by
the walker's stated range. The one-set find (R-53 k = 1) is X = S; the class-run skip (R-54) is X = EXIT, the
complement of the state's STAY set (stated as STAY with EXIT derived under DIS-1 reading B, with the complement taken
in one kit place, KS8; stated in both shapes under R-54's wording, reading A). The kit's own declared family of these
primitives is requirements.md §1.3's F menu (F1 find_byte .. F5 `skip_in_set`, F6 the reverse forms) with plain-loop
reference functions (`mf_ref_skip_in_set`, G2's oracle) [r239 G24]. The kit holds FIND and SKIP as one renderer
family (`MF_OP_FIND`, `MF_OP_SKIP`, one `find_loop` in `core()`, which an ADVANCE site does not reach: KS7) [r239
G21] and a decision table for the k = 1 forward find (KS1, with `fn_rows[]` FN_BODY asking the same member-shape
question for the OFS body), which does not yet admit SKIP, ADVANCE or reverse (KS2) [r238 F15; r239 G4]. D190 is the
ruled general form of that decision: a find is (search, stream, check), "each piece is a table". UNDER DIS-2 READING C
the skip-or-step choice is a per-site search-piece decision (pick `FF_NONE` = step) in KS1, rendered through KS4's
frames once a STEP pick has `wf_support[]`/`ren_stream[]` rows; under readings B and D it is a choice across states,
whose kit home is OPEN with DIS-2/DIS-3 (KS1) [r239 G4]. The kit's built run-form decision for ONE ONE-CLASS STRETCH,
window_span.c's `wf_spanrows[]` (wfS: inline, span-loop, head, vector), and window_vform.c's arbitrary-set block
writers are the VERIFY-side sibling of R-54's {n,m} run: a class-run form on the verify side of a window, the same
kit question "what form tests a stretch of one class" [r239 G25]. pcrec holds
the k = 1 forward find behind one describer (S10) and the skip behind another (S6), and today keeps the whole CHOICE
of which DFA states skip on its side. The feature's general form: pcrec STATES every walker position's set and range
(S5, S8, S10, S13) and the kit's rows choose and render (skip-or-step, D186; scalar first, D210; glibc memchr is the
scalar layer's one-shot search, R-54 (1), D190). How much of today's choice stays a pcrec statement (an order, a cap,
a cost) is DIS-2/DIS-3.

THE FAMILY TODAY (C4, C8, C9, C20): pcrec-described: FIND, one term: PF (the DFA scan, the hat, the hybrid prefilter,
the VM attempt seek), MLINE (a byte at -1), LMHIT; FIND, k terms: COVER (harness-only), OFS (window, product), PRE's run
(ALL_PRESENT); SKIP, one term: STAY, EDGE (bounded, counted; its unbounded one-state chain is [OPT-3-RUNEND] (a) for
scan-shaped self-loops), VMSPAN (capped for {n,m}); SKIP, W terms: VMSTRIDE; pending: VALID (SKIP over ASCII, the
encoding's), PRIMESYNC (a reverse one-set search, declared SKIP/ADVANCE, S15). Kit-built members [r238 F19, F20]: KS1's
rows D1/D1w (one member, LIBC), R7w (WALK), PAIR (k = 1 over a TWO-member set, window sites: two memchr streams) with
body row `fn-pair` and `ren_search[]`'s B-pair; vany.c (k = 1 over 2..3 arbitrary bytes, SIMD layer, UNROUTED);
vrun.c's INLINE ONE-MEMBER FINDER (`mfind_text`, rows `fn-mfind` and `mfind-w16/w32`, `FF_MFIND`: D190's search piece
with the MASK stream; a swar form that is portable and calls no libc; D197: "an UNPICKED MEASURING INSTRUMENT ONLY",
its card memfn/data/cards/kit-grid.tsv ver 6 UNMEASURED at T); pffind.c's `pf_memchr*`, `pf_walk*`; the generic loop.

IS k = 1 THE FIRST MEMBER OF THE k-FAMILY? Yes. R-53's k-position find is `MF_OP_FIND` over k REQUIRED SET terms at
offsets 0..k-1 ("for each i, subject[p + i] in S_i"); k = 1 is that op with `nterm = 1`, which is S10's statement
today. A SET of several bytes at ONE position is still k = 1: [MEMFN-PAIRSTOP] ("ANY TWO-BYTE SET AT ANY WINDOW
POSITION", its title: one position, `[Ss]`) and [MEMFN-PAIRSIMD] (its SIMD form) are k = 1 over a two-member set, whose homes exist
(PAIR, `fn-pair`, vany.c), WIDENED from window frames to the E-stmt frame when R-53 k = 1 takes two-member sets (KS4,
SP-2's event) [r238 F19]. What k >= 2 needs, not designed here: (i) the per-offset sets as pattern FACTS from one
producer ([CAND-SPAN]'s "per-offset byte set at a fixed offset from the found byte"; at T json-constant's `REQ_RUN` and
union-select's `SELECT@4` hold them, lossread suggestion 1), (ii) one describer for k terms among the three that exist
(SP-3, S11), (iii) the verify-after contract unchanged ("The site verifies after the find as today"), (iv) KS2's scope
widened to `nterm > 1`. The genuinely multi-position cells (json-constant's `{t,f,n}{r,a,u}`, a literal like `foo`) are
k >= 2. NOT a member: VMSTRIDE (it SKIPs while all W positions hold; the k-find stops at the first p where all k hold:
different ops).

PLANNED ROWS THAT EXTEND THE SAME SHAPE (rule "A shape states the inputs it covers"), each shown to fit or to widen:
- [FLIP-LOSSES] (E), per-state form: STAY on seed states (sibling note). FITS FU-1 and, under DIS-2 readings B-D, RM-1's reply (a walker kind
  "seed state", from the sibling note's RM-1 accessor); WIDENS S2/S3 if more than 4 states are proposed (SP-1).
- [OPT-3-RUNEND] (a), every self-looping state: built for scan-shaped self-loops (S7); for the rest FITS the same row
  (an admission change); WIDENS S2/S3 (SP-1). Its measured hazard (runs of 2-6 bytes, a ~19 c exit) is the row's regime
  evidence, not a shape question.
- [OPT-NEG], negated-class runs (`[^\n]*` by a byte search): FITS FU-1 (the kit has |EXIT| = 1, derived from STAY
  under DIS-1 reading B or stated under reading A, and chooses a byte search: a FORM of R-54's site at STAY, EDGE
  and VMSPAN; lossread C4's `(.*)$` is VMSPAN, C8 w1). Each site's form is its builder's FU-1 event. On a STAY site
  such a form does not read pcrec's `stay<K>` table; whether pcrec then learns it through a per-site `reads_table`
  reply, or the kit's row admits only forms that read the table, is DIS-6 (OPEN) [r239 G1].
- [PRIME-SPAN], the priming walk's and counters' class runs: the sync scan (S15 (a)) is a reverse one-set search,
  declared SKIP/ADVANCE in the manifest: FITS S6, or S10 only after S10 WIDENS for direction (H2) [r238 F17]; the row
  walk (S15 (b)) is a WALKER (FU-1's kind); the capped trailing run length (the row body's counter-with-reset, "the state is min(trailing run of the class,
  W) (manager's reading, hand-worked)", W = 300 in the witness) [r239 G16: rev 2 quoted a text that is not there] is a
  COUNTED, BACKWARD skip, which FU-1's range plus `span_hi`/`count` express forward today (VMSPAN) and the reverse STAY
  covers unbounded; a reverse capped ADVANCE is not in the vocabulary (Q-R10-2: strided is forward only;
  eng_compose_arch.md: "no backward ADVANCE site exists at T" for that shape). CONDITIONAL on [PRIME-SPAN]'s census
  (owner: "the general case and a census" first) and on `prime-span-in-unit`.
- [FIND-BOUNDARY-SIDE] (`[a-z]+\b`: scan for the other side): a FIND over a complement, i.e. this op: FITS S10.
- [OPT-A] (the byte pick, memchr2/3, multi-byte search): memchr2/3 are kit FORMS of the k = 1 find over a 2-3 byte
  set: pcrec's DESCRIBER fits (S10: the set is offered at every count, PR-1), but pcrec's row split and stamp values
  (1 / many) and the kit's E-stmt renderer set (no PAIR) do NOT: SP-2's event and KS4's row [r238 F16]; the rare-byte
  pick is a choice of WHICH set, pcrec's start analysis, untouched here.
- [CAND-SPAN]: k >= 2 (above; SP-3). [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD]: k = 1 over two members (above; KS1 PAIR, KS4).
- [MEMFN-SKIPSWITCH], [OPT-SIMD], [OPT-SIMD-REVWALK], [VM-CLSMASK]: kit forms (SIMD layer, D210: secondary) of the same
  sites; FIT FU-1. [OPT-SIMD-REVWALK] and D13's warning both concern the REVERSE machine's skip: H7.
- [FREESTANDING] (a libc-free scalar replacement for memchr): a kit scalar form of S10's sites; its sibling EXISTS:
  `mfind_text`'s swar form ("portable C", no libc call), unpicked under D197 [r238 F20].
- [OPT-5-PERIODK], [EDGE-STAMP]: EDGE's own rows; untouched (S7).

UNLOCKS, each with its trigger:
- U-1: the hybrid prefilter's STAY skip on a run-to-end-of-line state becomes a byte search (lossread C4's first
  walk), by the row admitting a one-byte-EXIT form. Trigger: the row's first [OPT-NEG] form; witness: logparse on
  `t-hyb-logline-16k` (hand-worked: rev 1's build compiled w1 as a plain VM, C8, so the hybrid's state was not
  observed).
- U-2: the resumable find (ideas 2026-12-15) as a kit form of S10: the scalar resumable memchr is REFUTED (flipspike,
  x1.14-1.47 slower); the kit's existing resumable sibling is `mfind_text`'s MASK stream (D190's "continue through the
  current mask") [r239 G16], a measuring instrument under D197. TRIGGER: D197's timing run reporting ("a fused WIN triggers
  building the ruled split shape, under its own owner go"), not "the kit's SIMD stage"; if taken it fires register row
  21 [r238 F20, F28].
- U-3: PRIMESYNC delegated (S15 (a)). Trigger: [PRIME-SPAN]'s schedule.
- NOT an unlock of this feature: lossread suggestion 3's second half ("a prefilter DFA that reaches a pure
  run-to-end-of-line state should stop walking"): that is an early hand-off at the hybrid/VM seam, [ENG-COMPOSE]'s
  HAND-OFF column and [PRIME-SPAN]'s owner link, not a class-run skip.

## Seams

| seam | writer | readers | facts down | facts up | new calls and their layer direction | text round trip |
|---|---|---|---|---|---|---|
| pcrec -> kit, the STAY site (MODULE seam, D146; contract memfn.h `MF_OP_SKIP`/`MF_H_ADVANCE`, integration.md §14.3, §15.7; binding tests site_manifest.tsv STAY, run_deleg_sites.sh C10, run_arm_pins.sh adv-stay-*, run_codegen_tests.sh, G2) | `stay_advance` via `pcrec_memfn_advance_site` | the kit's generic ADVANCE today (`stmt_advance`, KS7); under R-54 its class-run site and skip-or-step row (KS1 via KS2 under DIS-2 reading C; a cross-state home under B/D, OPEN) | TODAY: one SET term (STAY) per state pcrec CHOSE, plus opaque hooks. ADDED by RM-1, PER DIS-2 READING (RM-1's facts-down line) [r239 G6]: under B, C and D the offered states, each with its STAY set (once, or also as EXIT and a short list: DIS-1); eligible-only or declines-as-facts: OPEN (DIS-2's facts down); the ORDER KEY (the state index; lowest wins) only under the readings where the kit reproduces the order (B with a list field, D), and under C if fd's "pcrec needs a stated order/tie key" is ruled (DIS-2's facts down); the SCOPING fact that separates the STAY site from an unbounded EDGE site, as a stated field under B and C (C28; under A pcrec's own pre-pick scopes it, under D the STAY-only call does) [r239 G5]; under DIS-3 reading (ii) a budget, under (iii) the per-arm dispatch cost as a fact (one compare per step per arm until SP-1). Under DIS-2 A: nothing new. ADDED by FU-1 or RM-1 (DIS-5): the range as values (cursor, subject, end, holdback, direction); the walker kind; the run bound. Stated in words, no verb about the kit's use: "state K's step leaves the machine in K exactly on the bytes of this set"; "a skip from K must not pass position n - 1 under a view" | THE CHOICE REPLY, PER DIS-2 READING [r239 G3]: A none reaches pcrec before it writes the tables; B per-STATE results (one `mf_site` per define, no list field), or an ordered list if a list field is added (a SEAM event); C one verdict per state (`mf_ask`); D an ordered per-machine list from a new call (`REQ-OPEN R-54`). A SECOND, per-site `mf_result.reads_table` reply ("pcrec emits the site's table iff this is 1"; PF's product read today, `find_define`): DIS-6 (OPEN). The code facts any reading meets: today the table loop writes every chosen state's table unconditionally (14861-14863) and STAY takes the one-call door, which returns no reply outside the trace build (memfn_sites.c 985-991). Where the reply exists it is booked to FU-1's STAY-builder event with its gate and readers (Remodels, "DIS-6's reply") [r238 F6; r239 G1] | per DIS-2 reading: A none; B the existing define/defined (gen -> kit); C the existing `mf_ask` (gen -> kit, pure); D a new plan call (gen -> kit). Under the DIS-6 readings with a reply: the define/defined per site that `reads_table` needs (gen -> kit, as PF's define does). flipcand's column: "none new (gen states facts; the kit renders)", i.e. no NEW call, consistent with B and C [r239 G2]. All down-calls on a module seam | THE FACTS: yes (256-bit sets, a kind enum, bounds, an order key). THE FRAME: NO, today: a FUNCTION POINTER (`.member = adv_member`, memfn.h `const char *(*member)(void *u, uint32_t term, const char *byte_expr)`), an OPAQUE `void *u` (`PcrecMfU`: pcrec's `Ctx *`, the site, its own `PcrecAdvance`), C-expression TEXT in pcrec's naming (`.s/.more/.peek/.step/.cursor/.count`, e.g. "scan_position + 1 < subject_length") and pcrec's table name as C text (`member[0]` = "<p>_<m>_stay<K>[peek]") cross it; manifesto principle 9: "no pointers, callbacks, shared state or assumptions about the other side's language cross it". flipcand's column says the same ("THE FRAME: no (hooks)"); whether FU-1 or A-PLAN's step must CHANGE the frame is DIS-4 as re-posed [r238 F4; r239 G9]. THE REPLY: no trace record names the STAY statement or the chosen list today (MFROUTED prints site, kind, row only; no emitted comment, legend or stamp names the skip states: the legend footnotes scan edges only, 5830); H10 |
| pcrec -> kit, EDGE, VMSPAN, VMSTRIDE (MODULE seam, same contract) | `edge_advance`, `vm_span_advance` | the kit's generic ADVANCE; R-54's forms | ADDED (FU-1, each builder at its own event, R3): the range as values (`lim_` or `subject_length` STATED, not only spelled in `more`), the walker kind; `count`/`span_hi` as today (the {n,m} fact). Under DIS-2 B and C these sites must also read as NOT the STAY site (RM-1's scoping fact): today an unbounded EDGE site states exactly STAY's facts, and VMSPAN at stride 1 differs only by hook text (C28) [r239 G5] | `reads_table` does not apply (no pcrec table: the member is T4 text or the edge's class table, whose emission is pcrec's) | none new | FACTS yes / FRAME no (as above) |
| pcrec -> kit, the one-set FIND (PF, MLINE, LMHIT; MODULE seam, §15.7 "As BUILT", PR-1) | `find_site` (one) | KS1 via KS2 (`fd_scope`: forward, one term), the kit's PF rows (`pffind.c`) and generic FIND | UNCHANGED at k = 1 forward: the set at every count, the range, holdback, `site_kind`, `on_miss`; reverse members need a stated direction (S10, H2). Regime facts: `cand_ppm_*` is `MF_PPM_FULL` today (C14); whether a row needs a stated density is the kit's ask (`REQ-OPEN R-53`; D169 addendum: the WALK when the subject is not known; register rows 31/32 bear on how the kit reads density) | `reads_table` (product, `find_define`); the form's class (`mf_result.cls`, read today under the trace build only, `cand_asked_hold`) | none new | FACTS yes / FRAME no (the `table_name` callback, the `.s/.n/.lo` text hooks); MFPICK/MFROUTED trace records exist for FIND |
| ir -> gen, the pure-stay answer (LAYER, one way) | flipcand RM-5's primitive (dfa.c, per its text) | the offered-set statement (eligible-only or with declines as facts: DIS-2's facts down), the STAY term, `emit_stay_table` | per-state stay sets | none | gen calls ir (down) | n/a |
| gen internal: the chosen list (`DfaForm.skip`) | `dfa_form_derive` (RM-1: from pcrec's own pre-pick under DIS-2 A; from the per-state results or verdicts plus pcrec's order and cap under B (no list field) and C; from the kit's ordered list under B with a list field and D) [r239 G3] | check (b), the table loop, the dispatch chain | - | - | none | n/a |

No layer back-flow is added: every reply is a module-seam fact consumed in the same emitter pass; no driver, opt or
facts reader. The scan-edge pass (opt) keeps reading machine facts only; its soundness rests on pcrec's eligibility
declines, which both notes keep pcrec's (S17).

## What is deleted

- RM-A: nothing in this note (flipcand RM-5 governs: "the inline self-loop tests").
- RM-1: today's pcrec CHOICE moves only as DIS-2/DIS-3 rule. The `bestcnt = 191` bare literal leaves pcrec under DIS-2
  readings B, C and D (a labelled row condition, KS5); under reading A it stays in pcrec's pre-pick, labelled per
  D149 [r239 G6]. Under DIS-3 reading (i) (flipcand) `pick_skip_states` is deleted whole and the 4 leaves pcrec; under
  rev 1's reading (ii) its choice half goes and an eligibility half and a budget row remain; under (iii) the choice
  half goes and the cap becomes a stated cost. The citers of a function that no longer chooses are re-pointed: the
  THREE scanedge.c comment cites, and under (i) every other citer RM-1 lists [r239 G18b].
- SP-2 (at its event): the narrowed `DfaPfKind` split and its paired rows; two method claims in pcrec's emitted
  comments; the spec value text that names the table walk.
- FU-1 (per builder, at its event): the "descriptive only" clause of `PcrecAdvance`; the implicit "NULL subject" on
  STAY/EDGE. Under the DIS-6 readings with a reply, at FU-1's STAY event: the unconditional `stay<K>` table loop.
- At SP-1's event: the per-arm compare chain and the 4 as a dispatch cost. At SP-3's event: two of the three FIND
  describers' private statements. At SP-4's event (CONDITIONAL): the site-kind name copies.
- PREVENTED by the shape: a second finder for the class-run skip (R-54 composes R-53 k = 1 kit-side, through the
  kit's existing FIND/SKIP family, KS1-KS8); a pcrec `memchr2`/`memchr3` row or stamp beside `memchr`/`byte-class`
  (S12, SP-2); a second home for a two-member one-position find beside PAIR (F19); a second resumable-find form beside
  `mfind_text` (F20); a per-consumer skip site for E, [OPT-NEG], [OPT-3-RUNEND] or [PRIME-SPAN] (each is an admission
  or a form of one site). "A second kit selection table beside `fd_rows[]`" is PREVENTED only UNDER DIS-2 READING C,
  where the skip-or-step decision is a per-site row of KS1 [r239 G4]; and even then the kit already has more than one
  table answering a stretch's or a member set's form: `fn_rows[]` FN_BODY (KS1) and wfS's `wf_spanrows[]` (the
  one-class stretch's form, verify side) [r239 G25], so the shape PREVENTS a NEW one for the class-run skip, not the
  existing ones (whose union is the kit's call, D146). Under readings B and D the cross-state decision needs a home
  KS1 does not express today (OPEN with DIS-2/DIS-3).

## What the design step must decide

- H1 (S1, S2, S13; RM-1). THE REPLY'S SHAPE, once DIS-2 and DIS-3 are ruled: the reply record (a per-machine ordered
  list, or per-state verdicts that pcrec orders and caps), its carrier in the kit's existing calls or a new one, and
  the facts down that make "equal statements give equal picks" hold (the order key; the budget or cost, if any).
  Whether the soundness declines are applied before stating (only eligible states sent; fd) or stated per state as
  facts (flipcand S16), and whether an order key goes down: both are listed under DIS-2's facts down; the declines
  themselves are pcrec's proofs in both notes (D11/M6.2 wave B/[OPT-5]). THE SCOPING FACT's field under DIS-2 B and C
  (RM-1; C28): the walker kind, a new `mf_site_kind` value, or a "this skip is optional" fact. No leaning here: DIS-2
  and DIS-3 are main's [r238 F1, F2; r239 G5, G6].
- H2 (S5, S6, S8, S7, S10, S14, S15; FU-1). WHICH RANGE VALUES the ADVANCE statement carries and how the kit may test
  the set itself: widen ADVANCE (state `s`, an end expression, `end_back`, keep the hooks for pcrec-spelled forms), or
  spell the class-run site as SKIP/ASSIGN through `PcrecFind`'s frame (in the vocabulary today, S14) so one describer
  serves FIND and SKIP. In the same question [r238 F17]: WHICH DESCRIBER OWNS A REVERSE ONE-SET SEARCH (`PcrecFind`
  gains a stated direction, or reverse members stay S6's as the manifest declares PRIMESYNC and VALID). The walker
  kind's home: an `mf_site_kind` row (riding A-KIND's re-key first, SP-4) or its own fact with one name table (S13).
  Each new field's "unstated" value and its refusal (No silent defaults; KS6, including `serves[]`). Field names
  co-designed with [CAND-SPAN] (A-SKIP). THE KIT'S RENDER PATH for the class-run site (KS7): a second ADVANCE renderer
  beside `stmt_advance` (first branch) or `core()`'s `find_loop` (second branch); the complement's one home (KS8).
  The carrier of the walker kind and the bound (a STAY fact or a separate field) is DIS-5 (ii) [r239 G10, G21,
  G22].
- H3 (S3; SP-1). Only at SP-1's event: the one stop predicate for skip states and scan edges, the state renumbering it
  needs (edges already occupy the top rows), and the readers that assume skip states and edge heads are disjoint
  (check (b), scanedge.c precondition text).
- H4 (S10, S11; SP-3). k >= 2: which of the three describers takes k terms; whether OFS's window terms are R-53's k
  SET terms; the fact source ([CAND-SPAN]); KS2's widening to `nterm > 1` (kit).
- H5 (S12; SP-2). Whether the 1 / many split of `cand_rows[]` and its stamp values is re-keyed on the set fact (SP-2)
  or argued to be the stamp's caller-facing identity (a noted-deviation row); which kit form change first makes the PF
  comments and the `"byte-class"` spec value false; the pins and spec section it moves.
- H6 (all). THE D186 KIND AND THE EVIDENCE. RM-1 is no choice change. Every admission is a CHOICE change with
  per-regime evidence, scalar layer first (D210), under `flip-recovery-bar` (a losing regime goes to the owner before
  any narrowing), each new method with its measurement card in the same change (D176). The standing default for a
  set-FIND with an unknown subject is the WALK (D169 addendum), which binds |EXIT| > 1 class-run forms the same way.
  Regimes from the record: short non-periodic runs (opt3 §3's "skips only the 2nd..nth byte", [OPT-3-RUNEND]'s 2-6
  byte runs), long runs (opt3 §4's ~32-byte crossover is a SIMD figure), the flipspike K1 cells, lossread C4's 16 KiB
  line, rare and dense starts for k = 1 (C1's no-hit `t-1m` and quoted's `t-1m`), a random-like subject (D186 add. 2);
  the fail-fast census's run-length histograms per consumer ([CLASS-RUN-SKIP] next step).
- H7 (S5, the reverse machine). The reverse-machine warning in emit_dfa.c's comment above `pick_skip_states` ("measure
  the REVERSE machine specifically") and D13's measured 27% regression bind any admission on the reverse machine; a
  reverse byte search has no ISO C function (`memrchr` is a GNU extension; `fd_form`'s `FF_LIBC_BACK` exists kit-side): the
  kit's scalar form.
- H8 (C1's limit). lossread C1's two cells are SIMD-shaped (high-byte-run: vectorscan x11.1, jit x1.01; quoted: jit
  x4.0, a two-byte SIMD search); a scalar form that cannot close them is reported as such (R-53's D210 amendment).
- H9 (flags, stamps). A deny for the row: SETTLED AT DESIGN TIME by `flip-flag-budget` (RULED past T, 63aae94f0):
  "no public bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first"; a kit
  bit is a pcrec.h bit (register row 47), so no kit deny bit either; D195 (only if it can be slower on real input) and
  D148's deny-only precedent apply only after [FLAG-DEMOTE], and one more public bit meets register row 8's
  [IFACE-PUSH] hard trigger (5 bits free) [r239 G32].
  D81's owed stamp candidate for the M2.1 skip: once the kit chooses, any stamp naming it is an interface event (D207)
  and register row 7a RIDES FIRST (a new decision stamp) [r238 F7; r239 G32]. WHICH ABI CLAUSE a removed `stay<K>`
  table meets (DIS-6's reply): D207's "selection" clause (a (B) re-pin at the same abi) or match_api.md §6¶18's
  bump causes, which list "a moved table" beside "a changed comment": the design argues which governs [r239 G20].
- H10 (principle 9). A trace record for the STAY statement and its reply (none today), so the choice is listable
  (rule "Decisions are declared tables": observable). Its fields [r238 F5]: the machine and direction; per offered
  state its index (the order key, where one goes down: DIS-2's facts down), its stay set or stay count, and which decline (if any) excluded a state; the
  budget or cost fact if DIS-3 states one; the reply (the chosen states in emitted order, or each state's verdict); the
  kit row id that decided (`mf_result.row`).

## Disagreements with flipcand_arch.md (for main): DIS-1..DIS-6, each OPEN

Per R1, R2 and R3, LISTED, not resolved; ruled by the next main session. Each item quotes the flipcand_arch.md rev 3
sentences at T on its fact (`fc`; rev 2's claim to name "every" one was false, r239 G12: this revision adds fc's
Goals 1, General form, Planned rows and H12 sentences where they bear), and flipcand_design.md rev 0's row (`fd`,
PROPOSED, at d2821e351, past T: a requirement input, not a ruling). Nothing in this note's body decides any item:
where the body needs one, it reads "under reading X" [r238 F1-F4; r239 G1-G14]. A reading's cost is stated for every
reading that has one, so no reading is listed one-sided (R2) [r239 G11].

- DIS-1, THE FORM OF THE STAY FACT [r238 F3; r239 G13, G15]. OPEN.
  - fc Scope: "pcrec states, for the hosted DFA's states, the STAY/EXIT byte sets and the walker kind to the kit's
    skip site". fc S29: "new facts down: R-54's per-state STAY/EXIT, walker kind, bound, run bound". fc Seams (STAY
    row): "E ADDS (R-54's list): STAY/EXIT per ELIGIBLE state (every state pcrec's soundness exclusions admit, not the
    at-most-4 it chooses today), as a 256-entry table and a short byte list where |EXIT| <= 3". fc General form: "pcrec
    states facts (STAY/EXIT, walker kind, bound, run bound) and keeps the boundary transition; the kit owns the site
    and the skip-or-step row (D146, D157)". fc Planned rows: "Each states the same facts (STAY/EXIT, walker kind,
    bound); the shape fits all five by R-54's own list."
  - fd DIS-1 row: (i) "R-54's wording: STAY as a 256-entry table AND EXIT as a short list when |EXIT| <= 3" -> "pcrec
    derives both from RM-5's primitive in one place, and the short list is a second spelling pcrec must keep consistent
    (a D187 tension the ruling owns)"; (ii) "the kit note: STAY ONCE; EXIT and the list are the kit's derivations" ->
    "pcrec states the set only. Nothing else changes on pcrec's side".
  - Reading A (R-54's AND; flipcand's): each position stated in TWO shapes at once (a 256-entry table AND a short byte
    list when |EXIT| <= 3). Cost: a second shape per position and an agreement check (D187's hazard: "two shapes of one
    position cannot disagree").
  - Reading A' (R-53's OR, rev 2 had merged it into A): each position stated in ONE shape, a 256-entry table OR a short
    byte list, at pcrec's choice. Cost: no second shape beside the first, but two spellings of one fact at the seam,
    so every kit reader handles both and the choice of spelling is a pcrec decision about the kit's input (D187 asks
    for "the normal general set form").
  - Reading B (rev 1/rev 2's): the STAY set once (today's `pcrec_memfn_term_set`); EXIT and the short list are the
    kit's derivations (a popcount for |EXIT|; the complement in one kit place, KS8). Grounds: D187's owner words ("all
    positions to come through the normal general set form and be converted (back) into cubes for optimization"), the
    filer's Meaning line ("A cube ... is DERIVED from the set where an optimization wants it, never carried beside
    it"), and addendum 1, whose sentence "lossy cubes are a reader's method, never a second shape" is the FILER's,
    approved by the owner ("ok, that sounds good") [r239 G15]. Cost: the kit needs a complement primitive it does not
    have (kit_pos.c, KS8), and R-54's and R-53's wording is amended. Limits: D187 is END STATE, not a build order; at T a
    window position already crosses as a cube (`pcrec_memfn_wpos_cube`).
  - Owner CONFIRM `exit-set-form` (Open questions) is asked only AFTER main rules DIS-1, or by main alongside that
    ruling (R3); it does not settle DIS-1 before main.
- DIS-2, THE REPLY CALL ON THE STAY SEAM, AND THE FACTS DOWN THAT GO WITH IT [r238 F1; r239 G2, G3, G5, G6]. OPEN.
  Coupled to DIS-3.
  - fc Seams (STAY row), facts up: "REQ-OPEN R-54: which states the row chose (pcrec emits each chosen state's stay
    table, entry guard and accept store, and its form-time check (b) reads the chosen list)"; new calls: "none new (gen
    states facts; the kit renders)". fc A-PLAN: "R-54 changes how the STAY site's states are chosen: FIRES for R-54 (the
    kit's planning face takes the skip-or-step row)". fc S16: "`REQ-OPEN R-54` for the reply shape". fc THE M2.1
    DELEGATION: "a kit ROW event (D146) if the vocabulary carries the per-state facts, a kit SEAM event (`MF_SITE_ABI`)
    otherwise". fc H12: "pcrec's consumer of R-54's reply: the stay tables, the entry guards and the accept stores per
    chosen state, the form-time check (b) ("a stay skip and a scan edge"), and the 4-state cap's readers (`skip[4]`,
    `nskip`) once the choice is the kit's. `REQ-OPEN R-54`."
  - fd DIS-2 row: "(A) the arch note's "none new" (gen states facts, the kit renders)" -> "not buildable as stated
    (r238 SEAM-1): pcrec would still pre-pick"; (B) -> "a define per offered state and a read of which ones the row
    kept. r238: `mf_art_end` fails on a defined, never-used handle, so pcrec needs the kit's answer on how a declined
    define is released"; (C) -> "pcrec asks once per offered state, and keeps the ORDER and the CAP (so DIS-3 is
    decided with it). pcrec needs a stated order/tie key (r238 F5)"; (D) -> "pcrec offers every state of one form in
    one statement and reads back an ordered list. It needs `mf_result` (or a new reply) to carry the list, which it
    cannot today".
  - FLIPCAND'S POSITION, stated fairly [r239 G2]: "none new" is fc's NEW-CALLS column: no NEW call, with the reply's
    carrier `REQ-OPEN R-54` (fc S16). It is consistent with reading B (define/defined exist) and reading C (`mf_ask`
    exists); it is not the one-call door. (NOTE for main: fd's (A) row copies rev 2's framing of fc as the one-call
    door.)
  - Reading A (the one-call door ONLY; a reading no note holds, kept so its consequence is visible): no reply is
    reachable before pcrec writes the tables and check (b): `pcrec_memfn_emit` passes a NULL result outside
    `PCREC_CAND_TRACE` (memfn_sites.c 985-991: `#else kit_check(cx, art, mf_emit(art, s, h, &ps.s, NULL, NULL));`).
    Cost: no delegation occurs; pcrec still pre-picks, so R-54 (3) is not met.
  - Reading B (rev 1's: define-then-read, `pcrec_memfn_define` / `pcrec_memfn_defined`, PF's precedent
    `pf_define_find_at`; used today at PRE, PF, OFS, COVER, C27). Its reply is PER STATE: every existing call takes
    ONE `mf_site`, and `mf_result` has no list field (`form_id` "opaque; consumers never parse it", `row` "never a
    selection input", `moved` "never a pcrec guard input"), so the kit's row cannot apply a choice ACROSS states;
    pcrec keeps the order and the cap unless a list field is added (a kit SEAM event) [r239 G3]. Cost: `mf_art_end`
    "fails if a defined handle was never used (§14.0 item 1)" (memfn.h:1547), so defining every offered state breaks
    the art on each decline until the kit answers how a declined define is released; a SEAM event for the scoping
    field (RM-1).
  - Reading C (r238 SEAM-1): a PER-STATE skip-or-step verdict through the existing PURE `mf_ask` (memfn.h 1620-1638:
    "PURE: it writes no text, defines no handle ... Asked and never defined, a site leaves nothing behind"; 5 pcrec
    callers at T, C27; `mf_class.exists` = 0 already means "a form that searches nothing (NONE)"; `mf_wdecide`'s NONE
    call is "the decision only"). The ORDER and the CAP stay pcrec's, which decides DIS-3 for that part. Cost: a kit
    ROW event only if an existing field carries the scoping fact; none does at T (C28), so a SEAM event otherwise; a
    STEP pick (`FF_NONE`) needs `wf_support[]`/`ren_stream[]` rows to be renderable and `fd_holds` declines it today
    (KS4); `wf_wsearch[]` maps `FF_NONE` (and every unmapped pick) to `MF_WSEARCH_NONE`, so in the window reply a STEP
    pick reads the same as "no search rendered" [r239 G28].
  - Reading D (r238 SEAM-1): a PER-MACHINE plan call (facts for every offered state in, the chosen ordered list out):
    a new call and a kit SEAM event; the roadmap A-PLAN "next step" shape ("Split the site call into a plan call (facts
    and frame in, one plan out) and an emit call"); D186 Relations: "The choice table is the kit's PLANNING face". It
    reproduces "greedy top 4" inside the kit. A-PLAN's end state is "ONE plan per site", while D's call covers every
    STAY site of one machine: D either REDEFINES the STAY site per machine (an H-SITES change) or cites A-PLAN by
    analogy only (register row 12) [r239 G22c]. Cost: a new call, a reply type that carries a list, and the
    cross-state decision's kit home (KS1 does not express it).
  - THE FACTS DOWN THAT GO WITH THE REPLY (listed here because the notes differ on them and no item listed them in rev
    2) [r239 G6]:
    - ORDER KEY (today's tie rule: lowest state index wins). This note under C: none (pcrec keeps the order). fd (C):
      "pcrec needs a stated order/tie key (r238 F5)". fc Seams: no order key listed. Under B with a list field and
      under D the kit reproduces the order, so a key goes down. Readings: (a) no key (pcrec orders; C, B without a
      list field); (b) a stated key (the kit orders, or the kit's verdict depends on it); the reading follows from the
      DIS-2 reading except under C, where fd and this note differ.
    - ELIGIBLE-ONLY vs DECLINES-AS-FACTS. fc Seams: "STAY/EXIT per ELIGIBLE state (every state pcrec's soundness
      exclusions admit ...)"; fc S16: "pcrec keeps the SOUNDNESS exclusions (accept varies, scan-edge carrier,
      prefilter-owned `s0`) as stated facts, never as a pick" (fc is itself two-voiced); fd: "A declined state is never
      offered, and the trace names it with its exclusion". Readings: (a) eligible-only (declines applied before
      stating; the trace lists the declined, H10); (b) every state stated, each decline a fact the kit's row must
      respect. Cost of (b): a soundness fact the kit could ignore crosses the seam; of (a): the kit never sees the
      declined population except through the trace.
    - THE SCOPING FACT is NOT a difference between the notes (neither names it) but a fact RM-1 needs under every
      reading (RM-1; C28): its carrier per reading is stated there [r239 G5].
- DIS-3, WHO OWNS THE 4-STATE CAP, AND HOW MUCH OF `pick_skip_states` GOES [r238 F2; r239 G7, G11]. OPEN. Coupled to
  DIS-2 (under DIS-2 reading C, and B without a list field, the order and the cap stay pcrec's by construction).
  - fc Goals 1: ""which states take a stay skip" (today pcrec's `pick_skip_states`, a CHOICE on a delegated search
    site; it moves to the kit's row, R-54 (3), D146)". fc Scope: "the M2.1 stay skip's CHOICE (`pick_skip_states`, its
    192-of-256 rule and 4-state cap) is delegated there (R-54 (3))". fc What is deleted: "THE M2.1 DELEGATION
    ([CLASS-RUN-SKIP]'s unit): `pick_skip_states`, its 192 rule (`bestcnt = 191`) and its 4-state cap leave pcrec; the
    `skip[4]` choice becomes the kit's reply". fc H12: "the 4-state cap's readers (`skip[4]`, `nskip`) once the choice
    is the kit's". fc S16: "pcrec keeps the SOUNDNESS exclusions (accept varies, scan-edge carrier, prefilter-owned
    `s0`) as stated facts, never as a pick". fc Seams: "STAY/EXIT per ELIGIBLE state (... not the at-most-4 it chooses
    today)".
  - fd DIS-3 row: (i) -> "pcrec sizes `skip[]`/`nskip` from the reply's stated bound, never a literal"; (ii) -> "pcrec
    states the budget as a fact. If it is a new knee row, `--list-limits` and the limits_check manifest move (not
    byte-identical)"; (iii) -> "pcrec needs a measured per-arm cost (a census item: none is measured today)".
  - The DELETION differs too: flipcand deletes `pick_skip_states` WHOLE (its declines restated as facts); rev 1 deleted
    only its "choice half", keeping an eligibility half in pcrec.
  - Reading (i) (flipcand): the cap leaves pcrec with the choice; the kit's row holds the 4. Cost: the kit row reads an
    UNSTATED pcrec cost (the per-arm compare), so after SP-1 the same statement needs a different pick ("equal
    statements, equal picks" breaks) and `skip[4]` either widens or silently bounds the reply.
  - Reading (ii) (rev 1's H1 leaning): the 4 is pcrec's per-step DISPATCH cost, stated as a budget the row reads (a
    `limits.def` knee like `PCREC_MAX_SCAN_EDGES`); only the threshold and the order move. Code supports the premise:
    stay arms are per-step compares (`emit_scan_loop` 15076-15081, `kw` = "if"/"else if" per `f->skip[k]`;
    `dir_fwd_skip` emits `if (<state> == K)`, 10545); scanedge.c: each edge "WAS a compare against the state variable
    on the loop's generic path, which is what made it 'the same kind of budget `pick_skip_states` spends four of'".
    Cost: the precedent is an unmeasured knee whose hot-path reason has died (limits.def:397: "since [OPT-EDGE] STEP 1
    an edge costs NO compare on the emitted loop's generic path ..., so this is an emitted-bytes budget awaiting a
    measured re-choice"); a new caller-listed row (`--list-limits` bytes, the limits_check.sh manifest; no limits.md §3
    prose for a knee, limits.md §8b¶1) for a constant whose only reason SP-1 deletes; and a pcrec "how many" in
    tension with D157's Why ("any rule about which or how many positions to use is a method, and choosing methods is
    the kit's job", by analogy) and D161 ("Which span, which positions, which form, and when a span is worth using are
    the kit's").
  - Reading (iii) (r238 SEAM-2): pcrec states the per-arm dispatch COST as a FACT (one compare per step per arm until
    SP-1) and the kit's row decides the count. D157-shaped; "equal statements give equal picks" holds because the cost
    is stated; SP-1 then changes a stated fact rather than deleting a budget row. Cost [r239 G11]: pcrec needs a
    MEASURED per-arm cost (fd: "a census item: none is measured today"), and D149 binds that cost the same way it
    binds the 4 (measured, derived or labelled); until it is measured the stated cost is itself an unmeasured
    constant, labelled.
  - In EVERY reading the 192 and the 4 land measured, derived or labelled (D149; D198 (c), owner: "avoid arbitrary
    tuning constants like that"); today the 4 is three bare literals (`out[4]`, `pass < 4`: 5505-5509; `skip[4]`:
    6363), which limits_check.sh's part 3a does not see; a NAMED pcrec-side 4 must be a `limits.def` row or a cited
    allowlist entry (RM-1's gate) [r239 G7].
  - RM-1's gate under each reading: stated in RM-1.
- DIS-4, WHETHER THE FRAME MUST CHANGE (re-posed in rev 3) [r238 F4; r239 G9]. OPEN.
  - WHAT IS NO LONGER IN DISPUTE: the round-trip COLUMN. fc Seams (STAY row): "THE FACTS: yes (256-bit sets, a kind
    enum, bounds). THE FRAME: no (hooks). TODAY'S TEXT: none for the STAY statement (no trace record names it): R-54's
    design says whether the reply needs one (principle 9)". This note's Seams column now says the same (FACTS yes /
    FRAME no). fd DIS-4 row: "either way pcrec's hooks for the stay table read and the accept store stay. The ruling
    decides only what the round-trip column says". Rev 2's three readings all concluded "the frame fails", so as posed
    DIS-4 had no readings that differed; the column is AGREED, and main may record it closed.
  - WHAT REMAINS (an H2 / A-PLAN design question with readings that differ): must FU-1, or A-PLAN's next step, CHANGE
    the frame for this site? Code at T (C16): `.member = adv_member` (a function pointer), `.u = u` (an opaque
    `PcrecMfU *` holding `Ctx *cx`, the site and pcrec's own `PcrecAdvance`), `.s/.more/.peek/.step/.cursor/.count` as
    C text in pcrec's naming, `member[0]` = pcrec's table name in C; the FIND seam adds the `table_name` callback.
    Manifesto principle 9: "no pointers, callbacks, shared state or assumptions about the other side's language cross
    it".
    - Reading (a) (fd's "either way pcrec's hooks ... stay"): no; this feature keeps the frame as hooks; A-PLAN's
      principle-9 check stays failing for this site until A-PLAN's own step. Cost: a principle-9 failure carried by a
      new seam fact's site with no noted-deviation row naming it.
    - Reading (b): FU-1 changes it for the class-run site where H2's second branch is taken (SKIP/ASSIGN through
      `PcrecFind`'s frame retires `adv_member` for that site; the `.s/.n/.lo` text hooks and the `table_name` callback
      stay, so the frame still fails in part). Cost: it binds H2's choice to a principle-9 argument.
    - Reading (c): A-PLAN's next step (the plan call) is where the frame changes; FU-1 states facts only. Cost: the
      frame change waits on A-PLAN, which DIS-2 reading D alone carries.
- DIS-5, THE WALKER KIND AND THE BOUND: WHICH UNIT, AND WHICH CARRIER (re-posed in rev 3 as two questions) [r238 F4;
  r239 G10]. OPEN. Coupled to FU-1's per-builder events (R3).
  - fc Seams (STAY row): "E ADDS (R-54's list): STAY/EXIT per ELIGIBLE state ...; the walker kind (forward DFA state,
    hosted-DFA SEED state, and under the image form "seed image"); the bound (D11 rule 1, the view's n-1, carried in
    `more` today); unbounded or {n,m}". fc THE M2.1 DELEGATION: "This note names only its pcrec side: the facts down
    (Seams)". fc S29: "the seam E rides (new facts down: R-54's per-state STAY/EXIT, walker kind, bound, run bound)".
    fc Planned rows: "Each states the same facts (STAY/EXIT, walker kind, bound)".
  - fd DIS-5 row: "the walker kind and the bound: STAY facts (the arch note, this note's "fixed" list) or a separate
    field (the kit note's FU-1)" -> "either" -> "pcrec states the same two facts. Only their carrier differs". fd and
    this note both call their item DIS-5 but ask different questions, so one ruling must name which it settles.
  - DIS-5 (i), WHICH UNIT books them (this note's question):
    - Reading A (flipcand): E's additions on the STAY seam, booked with E. r238's verifier (docs/dev/reviews/
      2026-12-15-r238-memfn-spans/verify.md, its FIRSTUNIT-4 note): "this is a difference in how the facts are BOOKED,
      not in the delegation's own scope text".
    - Reading B (this note, FU-1): FU-1, PER BUILDER at each builder's first reading form (STAY, EDGE, VMSPAN/VMSTRIDE),
      with the "priming walk" value booked to U-3 / [PRIME-SPAN]'s event (R3) (D77: facts with a reader).
    - Reading C: they ride RM-1 (the delegation carries R-54's whole fact list), making RM-1's facts down the same as
      fc's Seams row. Cost: the walker kind and the bound would have no reader at RM-1's landing (D77), and RM-1's gate
      inherits FU-1's `MF_SITE_ABI` question. (The SCOPING fact RM-1 needs is a different fact WITH a reader at
      RM-1's landing; if the design chooses the walker kind as the scoping field, the walker kind rides RM-1 under
      every reading of (i), for that reason) [r239 G5].
  - DIS-5 (ii), WHICH CARRIER (fd's question):
    - Reading A (fc, fd's "fixed" list): STAY facts on the STAY statement (the per-state statement carries them).
    - Reading B (this note's FU-1): their own fields on the ADVANCE site (`mf_site` facts under H2's first branch, or
      `PcrecFind`'s frame under its second), stated by every ADVANCE builder, not only STAY's.
    - Cost of A: EDGE and VMSPAN, which R-54 also names, carry the same facts some other way, a second carrier; of
      B: a site-struct layout change (a SEAM event) for facts E needs only on STAY.
- DIS-6, THE PER-SITE `reads_table` REPLY ON STAY (new in rev 3) [r239 G1]. OPEN.
  - fc Seams (STAY row) new calls: "none new (gen states facts; the kit renders)"; facts up: only "which states the
    row chose (pcrec emits each chosen state's stay table, entry guard and accept store ...)". fc H12: "pcrec's consumer
    of R-54's reply: the stay tables, the entry guards and the accept stores per chosen state". fd "WHAT IS FIXED on
    pcrec's side, whatever the DIS rulings say": "WHAT pcrec EMITS once the choice is known, per chosen state, as
    today: the stay table (`emit_stay_table`), the entry guard, the accept store and the brace".
  - Code at T: the table loop in `emit_machine_tables` writes every chosen state's table unconditionally
    (14861-14863), before the scan loop; STAY takes the one-call door, which returns no reply outside the trace build
    (memfn_sites.c 985-991); PF reads `mf_result.reads_table` ("pcrec emits the site's table iff this is 1") through
    `find_define`.
  - Reading A (flipcand's and fd's, by implication): pcrec always emits `stay<K>` for every chosen state; the kit's row
    admits only forms that READ `stay<K>` (or a form that does not read it leaves the table as unread program bytes);
    no second reply, no define/defined on STAY for this purpose. Cost: a kit form searching for an EXIT byte ([OPT-NEG],
    U-1) leaves a dead 256-byte table per state, or is not admitted.
  - Reading B (rev 2's, stated there as "whatever DIS-2 rules"): a per-site `reads_table` reply; the STAY site moves to
    a define-then-use pattern at the first form that does not read `stay<K>`, and the table loop becomes conditional.
    Cost: STAY leaves the one-call door (a call change at FU-1's STAY event), and the removed table meets the abi
    question (D207's selection clause vs match_api.md §6¶18's "a moved table", H9) and the readers listed under
    "DIS-6's reply" (Remodels).
  - Reading C: the choice reply itself carries it (under DIS-2 B/C/D a form id or class whose meaning includes "reads
    the table"), so no second call. Cost: it couples DIS-6 to the DIS-2 carrier and to `mf_result`'s field rules
    (`form_id` "opaque; consumers never parse it").
  - Booking: under readings B and C, the reply is booked to FU-1's STAY-builder event with its gate and readers
    (Remodels, "DIS-6's reply"), not to RM-1; under A nothing is booked.

## Open questions for the owner

Grepped first: the answered lists of the accepted sibling note (flipcand_arch.md: `flip-recovery-bar` RULED),
decisions.md (D186, D187, D190, D197, D210), the plan rows' `ruling:` and status lines. Past T (FREEZE DRIFT):
`flip-flag-budget` and `flip-verify-home` are both RULED on origin/main (63aae94f0, 921f1eac6), so neither is open;
`flip-flag-budget` settles H9 at design time [r239 G32]. (NOTE for main: plan.md [FLIP-LOSSES] at d2821e351 still reads
"owner questions flip-verify-home, flip-flag-budget open" beside the two ruling lines.)

- `exit-set-form` (CONFIRM). ASKED ONLY AFTER MAIN RULES DIS-1, OR BY MAIN ALONGSIDE THAT RULING (R3, ruling r239
  G14): the kit does not pose it to the owner before then. THE QUESTION, in plain words: R-54 asks pcrec to send each stay set twice, as the full
  256-byte table AND as a short list of its exit bytes when there are at most three (R-53 likewise allows "a table or
  a short byte list"). Your D187 (2026-11-04) says "all positions to come through the normal general set form and be
  converted (back) into cubes for optimization", and its filed meaning reads that a shorter form is derived by whoever
  wants it, never carried beside the set. Confirm that pcrec sends the set only and the kit derives the exit list?
  TODAY: the STAY site sends one 256-entry set per state (`pcrec_memfn_term_set`), nothing else (C5); a window position
  already crosses as a cube (`pcrec_memfn_wpos_cube`). EXAMPLE (hand-worked): `(.*)$`'s run state stays on every byte
  but `\n`; pcrec sends that set; the kit computes the exit set {`\n`} (one byte) and may render a byte search.
  RECORDS: D187 (owner words; the Meaning line, the filer's) and its addendum 1 (the filer's sentence "lossy cubes are
  a reader's method, never a second shape", which the owner approved: "ok, that sounds good"); R-54's and R-53's fact
  lists (R-54: AND, two shapes; R-53: OR, one shape); DIS-1 (readings A, A' and B). LEANING: confirm D187 (set only); the manager amends
  R-54's and R-53's wording. CONSEQUENCE of the other answer: a second stated shape per position, and a check that the
  two agree. (Main rules DIS-1 first; the owner's answer then confirms or overrides it.)
- `prime-span-in-unit` (QUESTION, not a CONFIRM) [r238 F8]. THE QUESTION: is [PRIME-SPAN] (the priming walk's and
  counters' class runs) part of the kit's span work you started on 2026-12-15, or does it stay unscheduled as you
  filed it on 2026-12-09? Your 2026-12-15 words were "let's start kit on spans. Write it up and I'll start kit to take
  it on. It will do the same scalar work to start with anyway"; main's gloss in R-54 ("This LIFTS the 2026-10-11 ...
  ruling FOR THIS UNIT; the rest of [SPAN-ISEL] stays unscheduled") is main's, and it names [SPAN-ISEL], not
  [PRIME-SPAN]. R-54's Customer lists [PRIME-SPAN] among the five places the mechanism appears, and [CLASS-RUN-SKIP]'s
  refs list it as an instance. [PRIME-SPAN]'s own 2026-12-13 line is open: "UNSCHEDULED stays (owner); the owner is to
  see the witness before deciding whether it stays so." TODAY: the priming walk's sync scan is pcrec's own inline loop,
  `while (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;` (C8 w6), a pending manifest row
  PRIMESYNC "unscheduled" (C9); its row walk steps the run as a table chain (S15 (b)). EXAMPLE: `(?<!x{300})c+` on a
  300-byte `x` run (the row's own witness, x2.1-2.6 vs the VM); the 2026-12-13 witness logparse-atomic-removed large,
  x18.7 vs the engine (583,353 instr on t-hyb-logline-16k). RECORDS: [PRIME-SPAN] (owner 2026-12-09 filing; 2026-12-13
  witness line), R-54 (Customer; main's gloss), [CLASS-RUN-SKIP]'s refs. LEANING: keep [PRIME-SPAN] as filed (census
  first, no wiring in this unit); the walker-kind value "priming walk" is booked to that event (R3; S15 (b)); when
  taken, PRIMESYNC is a DELEG_SITES row through the describer H2 names, not a new mechanism.
  CONSEQUENCE of "in the unit": the census ([PRIME-SPAN] body) comes first inside this unit, and S15 (a) becomes a
  unit with a reverse describer decided in H2.

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT to the design (H6, H7, H8): throughput per regime (short non-periodic runs, long runs,
   rare and dense starts, the bench cells named), scalar layer first, Linux timing (memfn/NOTES.md: Linux verdicts
   only); a regime that flips a row's verdict is the row's condition, discussed with the owner before narrowing; the
   unknown-subject default is the WALK (D169 addendum). This note measured nothing timed: rev 1 ran 9 single compiles at
   T on the Mac (C8) for shapes only; rev 2 ran none.
2. Independent control: RELEVANT. RM-1, FU-1: byte identity of today's artifacts (emit_sweep at both bases) is the
   control, with the arm pins (adv-stay-*) and run_codegen_tests.sh's skip-state assertions, which are written against
   emitted text, not against the kit's row; the stay table itself is the soundness control (a skip the table does not
   license is a wrong answer the answer differential sees). The scoping fact's control is the EDGE and VMSPAN pins
   (r4h_target adv-edge-*, adv-vmspan*, arms.tsv), written before any row exists, so they do not share a source with
   the row they keep out; the `-fno-scan-edge` arm needs its `DIFFER_PINS` floor (RM-1) [r239 G5, G17b]. The choice
   reply's reader, the table loop and the two pcrec declines (`prefilter_owns_start`, `scan_span != 0`) have no
   sabotage anchor (C17 anchor map, C30): the design names a plant there [r239 G16b]. The kit's forms: G2 against the scalar byte loop and a
   generated predicate space (memfn/NOTES.md). The census populations (H6) are counted by a script, never by name (K35).
3. What moves when data is regenerated: the kit row's condition constants (today's 192, and the 4 wherever DIS-3 puts
   it) become measured or labelled data (KS5's `basis`, D149); a regenerated value that moves only program bytes re-pins
   (B) at the same abi; one that changes a stamp macro's NAME or its SET of values is an interface event (D207: "stamp
   macro names and their value sets"); one that moves a `--list-limits` row (DIS-3 (ii)'s knee) is a REGISTRY mover
   (the limits_check manifest, emit_sweep's `--list-*` stream), not an abi event, as RM-1 books it [r239 G19]; the
   census moves with the corpus. Nothing in this note is a pin.

## Appendix: declared-table census of the touched files (at T)

PCREC SIDE (rev 1's census, unchanged code). Command (C17), per file, for src/gen/emit_dfa.c, src/gen/emit_vm.c,
src/gen/memfn_sites.c, src/gen/memfn_sites.h, src/gen/memfn_sites.def, src/opt/scanedge.c, src/ir/dfa.c,
src/gen/clskit.c, src/gen/vm_stmt.c:
`GS FILE | grep -n -E '^\s*(static\s+(const\s+)?|const\s+)[A-Za-z_][A-Za-z0-9_ \*]*\b[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\](\[[^]]*\])*\s*=|^\s*\}\s*[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\]\s*='`
plus a broad pass for multi-word element types, uppercase names and non-static const locals. Hits: emit_dfa.c 19
(5 function-local), emit_vm.c 23 (14 function-local listing scratch), memfn_sites.c 7, clskit.c 6, ir/dfa.c 11 (3
local), vm_stmt.c 1, memfn_sites.h 0, memfn_sites.def 0 (X-macro rows), scanedge.c 0. Readers checked for a gating
`strcmp` or loop: only `cand_rows[]` has a `strcmp` reader (a self-check of two rows' `.axis`). Classed (HOME = the
feature adds a row, column, member or fact; READER = it reads what the feature changes; SIBLING = same decision family,
untouched; COPY = a narrowed copy of another unit's decision; - = unrelated):

| table | file:line | class |
|---|---|---|
| `pcrec_deleg_sites[DELEG_NSITES]` (memfn_sites.def's 12 `DELEG_SITE` rows) | memfn_sites.c:26 | HOME: STAY (RM-1, FU-1), VMSPAN/VMSTRIDE/EDGE (FU-1); PF/MLINE/LMHIT (R-53 k = 1, unchanged rows); S14's conditional `handoffs` bit; COVER/OFS (SP-3); a PRIMESYNC row at its own event (S15) |
| `site_kinds[]` | emit_dfa.c:1486 | HOME, CONDITIONAL (S13: walker-kind rows) |
| `cand_rows[]` (NEXT rows `memchr`, `byte-class`, `-bounded`, `first-*`) | emit_dfa.c:11642 | COPY + READER (S12: the 1 / many split keyed on `DfaPfKind`; SP-2) [r238 F16] |
| `find_table_tag[PCREC_FIND_NTABLE]` | emit_dfa.c:7643 | SIBLING (the FIND tables' names; unchanged at k = 1); H-SITES' WHERE |
| `dfa_edges[]` | emit_dfa.c:14137 | SIBLING (scan edge vs table walk; S7, SP-1's other half) |
| `dfa_reprs[]`, `dfa_views[]`, `dfa_seeds[]`, `dfa_accs[]` | emit_dfa.c:6784, 6903, 7292, 7532 | READER: `dfa_views[]` (the view bound a skip respects, the holdback fact), `dfa_accs[]` (the accept store at a skipped state); `dfa_reprs[]` (`cell_of`, the dispatch compare's value) READER under SP-1 only; `dfa_seeds[]` SIBLING (E's seed states, the sibling note's) |
| `pick_kind_name[]` | emit_dfa.c:12635 | COPY (positional, 6 of the 7 `MF_SK_*` names; S13) [r238 F18] |
| `next_keys[NK_N]`, `cand_nodes[]`, `cand_absent[]`, `revend_forms[]`, `acc_value_kinds[]`, locals `ins[]`, `machines[]`, `always_built[3]`, `vmh[]`, `hand[3]` | emit_dfa.c | - |
| `vm_rung_bit/kindname`, `vm_strat_*`, `vm_prune_*` | emit_vm.c:333-381 | SIBLING (the cursor rung family; S9 AS-IS) |
| `vm_ctx_forms[]`, `vm_revdet_slot_desc`, `vm_reseed_cal[2]`, listing locals | emit_vm.c | - |
| `routed_kind_name[]` | memfn_sites.c:791 | COPY (designated, 7 `MF_SK_*` names; prints MFROUTED; S13) [r238 F18] |
| `akind_state_map[]`, `akind_*_name[]`, `stmt_entry_name[]` | memfn_sites.c:272-841 | - |
| `ROWS[CLSR_NROWS]` (T4) | clskit.c:581 | READER: the member spelling pcrec keeps for ADVANCE sites whose form pastes it (D139 item 2); a kit search form does not ask it |
| `TAB_ROWS[]`, `LEAF[]`, `TABLE_COST[]`, `DENY_FLAG[]`, `FORM_NAMES[]` | clskit.c | SIBLING (`TAB_ROWS` chooses the VM member's table representation) / - |
| `vm_kind_rows[VK__COUNT]` | vm_stmt.c:694 | SIBLING (the VM span statement's record kinds, `VK_SPAN`: roadmap A-SKIP's prerequisite, register row 13) |
| `prime_walk_rows[]`, `prime_machine[2]` | dfa.c:1807, 1740 | SIBLING (S15: the priming walk's shapes; [PRIME-SPAN]'s competing home, eng_compose_arch.md) |
| `decline_rows[PCREC_DSITE_N]`, `ctx_rows[]`, `decline_kinds[DK_N]`, `chk_resolve`, `acc_admit`, `build_kinds[]`, locals | dfa.c | - |
| scanedge.c, memfn_sites.h | - | no declared tables (memfn_sites.h declares the enums `DelegBudget`, `DelegEntry`, `PcrecFindTable` and the records `PcrecFind`, `PcrecAdvance`: S6, S10) |

KIT SIDE (new in rev 2; r238's census lesson: the note covers the KIT site, so its census covers memfn/src) [r238 F15].
Commands at T, over every `memfn/src/*.c` and `*.h`: (a) C17's regex per file (`for f in $(git ls-tree --name-only -r
$T memfn/src | grep -E '\.(c|h)$'); do GS $f | grep -n -E 'C17 REGEX'; done`): 89 hits in 28 of 41 files (vrun.c 8,
window_ren.c 7, targets.c 6, finder.c 6, window_vform.c 5, window_floor.c 5, generic.c 5, formhash.c 5, pffind.c 4,
ofsskip.c 4, mismatch.c 4, gate.c 4, window_frame.c 3, runcmp.c 3, window_stop.c 2, window_margin.c 2, window_ask.c 2,
precheck.c 2, levels.c 2, compose.c 2, window_verify.c 1, window_span.c 1, window_find.c 1, window.h 1, vany.c 1,
presence.c 1, options.c 1, kit_pick.c 1; 0 in the other 13); (b) a broad pass for one-line anonymous-struct element
types the regex misses, `GG -P '(static|const|^\s*\}).*\b[A-Za-z_]\w*\s*\[[^]]*\](\[[^]]*\])*\s*=' memfn/src` : 100
lines, of which 4 more declared tables (`vocab[]` compose.c:1663, `fd_run_modes[]` finder.c:784, `include_c_table[]`
targets.c:213, `wr_members[]` window_ask.c:309) and 7 emitted-text literals or code lines (not tables): so at least 93
declared kit tables (a FLOOR: two regex families); (c) the 8 `static const kit_table` declarations (`GG 'static const
kit_table' memfn/src`): `arm_table` "arms" (compose.c:161), `fd_table` "fd" (finder.c:562), `fn_table` "fn"
(ofsskip.c:523), `rc_table` "runcmp" (runcmp.c:206), `wf_etable` "wfE" (window_frame.c:106), `wf_mtable` "wfM"
(window_margin.c:77), `wf_spantable` "wfS" (window_span.c:160), `wf_atable` "wfA" (window_stop.c:233); (d) the X-macro
`.def` files in memfn/src: fields.def, plan_cost.def, levels.def, levels_c.def, options.def, targets.def, targets_c.def,
includes_c.def. Classed:

| kit table | file:line | class |
|---|---|---|
| `fd_rows[]` + `fd_table` | finder.c:252, 562 | HOME, CONDITIONAL on DIS-2 (KS1: under reading C the skip-or-step choice as T-FIND rows; R-53 k = 1's forms; two-member sets: PAIR) [r239 G4] |
| `fd_scope` (an `if` pair, not a table) | finder.c:626 | CHAIN->TABLE (KS2) |
| `ff_name[]`, `fb_name[]`, `fd_named_id[]` | finder.c:69, 86, 358 | READER (form / basis / named-row names: a new form or row adds a name) |
| `use_none[]`, `use_kind[]` | finder.c:193, 194 | READER (the finder rows' declared `uses`: a row reading the walker kind or a new fact declares it here) |
| `fd_run_modes[]` | finder.c:784 | - (PRES rows' run stretch) |
| finder.c `MF_SK -> CL_*` switch and `kind_name` ternary chain (not tables) | finder.c:416-441 | COPY (S13's name copies, kit side) |
| `arms[]` + `arm_table` | compose.c:46, 161 | SIBLING (the renderer arms `select_arm` walks after KS1; KS3) |
| `vocab[]` | compose.c:1663 | HOME, CONDITIONAL (S14: SKIP/ASSIGN or SKIP/ADVANCE for the class-run site) |
| `kit_levers[]` | compose.c:1531 | SIBLING (test-only levers; `fn-mfind`'s probe lever, U-2) |
| `fn_rows[]` + `fn_table` | ofsskip.c:481, 523 | SHARED, NOT satisfied with KS1 (slot `FN_BODY` asks KS1's member-shape question for the OFS frame's body; the only `FF_NONE` picker at T: `fn-every-pos` FF_NONE, `fn-pair` FF_PAIR, `fn-mfind` FF_MFIND, `fn-memchr` FF_LIBC); HOME, CONDITIONAL if the skip-or-step row joins it (KS1); the k = 1 family members, F19, F20 [r239 G4] |
| `ofsskip_uses[]`; locals | ofsskip.c:983 | - |
| `ren_search[]` | window_ren.c:137 | HOME, CONDITIONAL (KS4: an in-loop frame row; E-stmt PAIR) |
| `ren_stream[]`, `wf_support[]` | window_ren.c:174, 225 | HOME, CONDITIONAL (KS4: under DIS-2 reading C a STEP pick's support and stream rows; NONE has no `wf_support[]` row at T, so no frame renders it) [r239 G4] |
| `ren_skel[]`, `ren_check[]`, `ren_fused[]`, `wf_srows[]` | window_ren.c:107-267 | SIBLING (D190's stream and check pieces and their support; `ren_fused[]` is register row 38's WHERE) |
| `wf_erows[]` + `wf_etable` (Table E) | window_frame.c:94, 106 | HOME, CONDITIONAL (KS4: the frame a class-run site renders in) |
| `use_e_none[]`, frame `names[]` | window_frame.c:67, 112 | READER (a new frame adds a name) |
| `fields[FLD_N]`, generated `class_names[CL_N]`; fields.def | gate.c:773, 839 | HOME (KS6: FU-1's facts and their `absent` class) |
| `generic_uses[]` | generic.c:773 | HOME (KS6: ADVANCE's declared hook uses; FU-1) |
| `param_decl[]`, locals | generic.c:628 | - |
| `stmt_keywords[]`, `mf_miss_n` | gate.c:226, 674 | - |
| `pf_memchr_uses[]`, `pf_memchr_bounded_uses[]`, `pf_walk_uses[]`, `pf_memchr_back_uses[]` | pffind.c:390-504 | SIBLING (PF's forms' declared uses; `pf_memchr_back` is the reverse one-shot, H7) |
| plan_cost.def `MF_COST` rows | plan_cost.def | HOME (KS5: a stated cost constant, if the 192 or a dispatch cost lands as one) |
| `entries[]`, `shapes[]`, `kept[]`, `DIGITS`, `WORD` | formhash.c:58-379 | READER (form ids per row: a new kit form adds an entry); register row 49 (NOTED, no product caller) disposed in the Register section [r239 G29] |
| `ops_of[]` (vany) | vany.c:100 | SIBLING ([MEMFN-PAIRSIMD]'s generalisation, unrouted; register row 51's event "its routing": Register section) [r239 G29] |
| `ops_of[]`, `vrun_over[]`, `vrun_w32_rungs[]`, `vrun_no_rungs[]`, `mfind_simd[]`, `mfind_over[]`, `mfind_w32_rungs[]`, `vrun_uses[]` | vrun.c:182-782 | SIBLING (the fused run scan over `fn-pair`; the inline one-member finder, D197; U-2, [FREESTANDING]) |
| `level_table[]`, `level_c[][]`, levels.def, levels_c.def; `family_table[]`, `target_table[]`, `target_names`, `family_names`, `family_c_table[]`, `target_c_table[]`, `include_c_table[]`, targets.def, targets_c.def, includes_c.def; `v_levels[]`, `nib_ops[]`, `tbl_ops[]` (window_vform.c) | levels.c, targets.c, window_vform.c | - (the SIMD layer's levels and targets: D210, secondary; READER only for a SIMD form) |
| `opt_table[]`, options.def | options.c | HOME, CONDITIONAL (options.def: "THE KIT'S OPTION REGISTRY"; "A kit change that moves an emitted byte adds its row HERE": a byte-moving skip-or-step row adds its option row here, H9) [r239 G27] |
| `rows[]` + `rc_table`, `runcmp_uses[]`, `rc_uses[]` | runcmp.c:108-620 | - (N7's run compare) |
| `inplace_uses[]`, locals | mismatch.c | - |
| `precheck_uses[]`, `precheck_assign_uses[]` | precheck.c:416, 422 | - |
| `run_modes[]` | presence.c:177 | - |
| `wf_ties[]` | kit_pick.c:23 | - |
| `wf_mrows[]` + `wf_mtable`, `use_alts[]`; `wf_arows[]` + `wf_atable`, `use_entry[]`; `wf_crows[]`; `wf_param_decl[]`, `wf_floor_uses[]`, locals; `wf_find_uses[]`; `nop_decl_rows[]`, `wr_members[]`; `use_nothing[]` | window_margin.c, window_stop.c, window_verify.c, window_floor.c, window_find.c, window_ask.c, window.h | - (the window site's own decisions; register rows 31/32 sit on `hors_facts`/`m_margin_holds`, noted) |
| `wf_spanrows[]` + `wf_spantable` (wfS); window_vform.c's V level table and block writers | window_span.c:160; window_vform.c | SIBLING (the kit's built run-form decision for ONE ONE-CLASS STRETCH: inline, span-loop, head, vector; the verify-side sibling of R-54's {n,m} run and the SIMD set-membership kernel; a NEW class-run form table beside it is what "What is deleted" prevents) [r239 G25] |
| `wf_wsearch[]` | window_ask.c:26 | COPY + READER (maps `fd_form` picks onto the public `mf_wsearch`, `_Static_assert(... == FF__COUNT)`; `FF_NONE` and `FF_MFIND` fall to `MF_WSEARCH_NONE`, so a STEP pick reads as "no search rendered" in the window reply: a new pick or a STEP pick on a window site changes this table; bears on DIS-2 C) [r239 G28] |

DELEG_SITE rows (12, C4): STAY = HOME (RM-1, FU-1); EDGE, VMSPAN, VMSTRIDE = HOME of FU-1's facts; PF, MLINE, LMHIT =
HOME of R-53 k = 1 (rows unchanged); COVER, OFS = HOME at SP-3 (two of the three k-term describers, S11) [r238 F27]; PRE =
SIBLING (ALL_PRESENT); VMRUN, N7 = -. MF_OP_* (5): FIND, SKIP = HOME; VERIFY, ALL_PRESENT, MISMATCH = -. MF_H_* (7):
ADVANCE, ASSIGN = HOME (S14's choice between them is H2); RETURN = SIBLING (OFS); ON_MISS, ON_CAND, BOOL, ON_DIFF = -.
MF_SK_* (7): HOME, CONDITIONAL (S13). `fd_form` (`FF_*`, 11 values with UNSTATED): NONE (step), LIBC, LIBC_BACK, WALK, PAIR, MFIND =
HOME/SIBLING as above; V1, W64, A3, HORS = -. The kit's `vocab[]` (15 rows, compose.c:1663-1680): SKIP/ADVANCE and
SKIP/ASSIGN = HOME; FIND/ASSIGN = HOME (k = 1); the rest -.
