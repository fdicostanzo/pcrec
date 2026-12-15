# [CLASS-RUN-SKIP] R-54 with R-53 at k = 1: the class-run skip and the one-set find: architecture note
STATUS: DRAFT (lane spansarch, 2026-12-15; the critic round is r238, run by the manager)
FORM: full   (trigger: at least 8 existing decision sites touched that are neither AS-IS nor "already satisfied": S1,
S2, S3, S5, S8, S12, S13 and, conditionally, S11, S14, S15; mechanisms added: ONE seam fact sent UP on the existing
STAY site (which walker states the kit's skip-or-step row chose); the DOWN statement of the existing ADVANCE sites
widened (the run's range as values, the walker kind); no new table, pass, record kind, AST kind or option family in
pcrec)
TREE: T = bea851562 (lane/spansarch HEAD = the kit branch lane/memfn-spans at bea851562, itself on main's history;
`git -C <any checkout> rev-parse bea851562`). Every command below runs from any checkout as
`T=bea851562; git grep -n -E 'PATTERN' $T -- PATHS` (`GG`) or `git show $T:PATH` (`GS`); under zsh write `${T}:PATH`
(zsh reads `$T:p` as a modifier). "Built at T" = `build/pcrec` from this lane's worktree, built at T on the Mac with
`make -j8 CC=gcc-16 build/pcrec` (GNU gcc 16, exit 0); it ran 9 single compiles (C8), nothing else.
REQUIREMENTS (each read at T): memfn/docs/requests.md R-53 (its D210 amendment and its 2026-12-15 owner Note) and
R-54; plan rows [CLASS-RUN-SKIP], [FLIP-LOSSES], [OPT-3-RUNEND], [OPT-NEG], [PRIME-SPAN], [SPAN-ISEL], [MEMFN-PAIRSTOP],
[MEMFN-PAIRSIMD], [OPT-A], [FREESTANDING], [CAND-SPAN]; docs/design/dfa_engine/flipcand_arch.md rev 3 (ACCEPTED by
the manager's diff-check after r237: merge 3c64c8cc7, plan row [FLIP-LOSSES] "arch note flipcand_arch.md rev 3
ACCEPTED (r235, r237)"; its own header line still reads DRAFT rev 3); docs/dev/lanes/lossread_report.md (C1, C2,
C4), flipspike_report.md, jitloss_report.md; docs/dev/opt3_dfa_scan_measurement.md §3, §4, §7;
docs/design/eng_compose_arch.md (HAND-OFF column, [PRIME-SPAN]'s placement); docs/design/memfn/integration.md §2.4,
§14.3, §15.7, §15.9; memfn/NOTES.md "The boundary with pcrec"; memfn/docs/ideas.md (2026-10-10 VM start-set skip and
negated spans, 2026-12-09 [PRIME-SPAN], 2026-12-10 stride-sampled class runs, 2026-12-15 resumable memchr).
RULINGS: D210 (`simd-default`, 2026-12-14: "we pull out at the end when our competition is ourselves": scalar first);
owner 2026-12-15 on R-53: "the R53 item has a suggested approach of looking at the negative class but consider it a
suggestion." (a candidate arm, not binding); owner 2026-12-15 `negspan-design`: "let's start kit on spans. Write it up
and I'll start kit to take it on. It will do the same scalar work to start with anyway" (lifts the 2026-10-11
spans-unscheduled ruling FOR THIS UNIT only); owner 2026-12-15 `flip-recovery-bar`: D186's per-regime bar governs,
"confirm but discuss the narrowing when or if it occurs first"; owner 2026-11-02 "basic units" (compose, no second
finder); D146, D147, D157, D77, D200.
LANE RULINGS APPLIED: spansarch_rulings.md R1 (manager, 2026-12-15): flipcand_arch.md rev 3 is the map of pcrec's
CONSUMER side of the STAY seam (its S16, S29, RM-5, H12 and Seams row); this note CITES it and covers the KIT site, its
forms and its choice row, the M2.1 delegation remodel and the R-53 k-family shape. Where the two notes differ on a seam
fact, the difference is LISTED for main (section "Disagreements with flipcand_arch.md"), never resolved here (D157).
REGISTER READ: docs/dev/guide/architecture.md ride-along register @T (rows 1-54); docs/design/stream/roadmap.md @T
(A-SKIP, A-PLAN, A-KIND).
REQ-OPEN: R-54 and R-53 have NO kit response at T (`GS memfn/docs/responses.md | grep -c 'R-5[34]'` prints 0):
every site whose shape depends on the kit's reply form is marked `REQ-OPEN R-54` or `REQ-OPEN R-53`.

Scope. R-54 asks the kit for ONE site that answers "from walker position `at`, in a state (or loop) that stays on byte
set STAY, the first position whose byte is not in STAY, bounded", with a skip-or-step CHOICE ROW (D186), and asks that
the existing M2.1 stay skip (`pick_skip_states`, its 192-of-256 rule) be delegated to that row first. R-53 asks for
the find "first position whose byte is in S", k = 1 first. R-54 is R-53's k = 1 with S = EXIT, the complement of
STAY: composed, never a second finder. This note maps both onto today's tree: where pcrec describes these sites, what
it states and what it decides, what must change shape before the kit's rows can act, and what the design must
decide. It designs no kit form, no row condition and no fact layout. (E) of [FLIP-LOSSES] is the accepted sibling
note's; this note names it only as a consumer and contradicts none of its sites (S16, S29, RM-5 there).

THE SHAPE AT T IN ONE PARAGRAPH (C4-C7, C15, C16). Both operations already exist at the kit seam and in the kit's
vocabulary: `MF_OP_FIND` ("first cand in [lo,hi) satisfying the predicate") and `MF_OP_SKIP` ("first cand in [lo,hi)
whose byte is NOT in the one SET term"); the kit's generic renderer runs both through ONE loop
(`memfn/src/generic.c` `find_loop(..., s->op == MF_OP_SKIP, ...)`). pcrec describes them through two primitives:
`pcrec_emit_find` (`PcrecFind`: one SET term, the subject, the position, the length and the D11 holdback stated as
values; six builders; DELEG rows PF, MLINE, LMHIT) and `pcrec_memfn_advance_site` (`PcrecAdvance`: the set stated
"descriptive only", the membership test, the bound, the peek and the step passed as OPAQUE pcrec text; three
builders; DELEG rows STAY, EDGE, VMSPAN, VMSTRIDE). So the composition R-54 asks for is available kit-side today; what
blocks it is pcrec's side: an ADVANCE site does not state its range as values, so no kit form can search for the
first EXIT byte; and the STAY site's CHOICE (which states get a skip) is made by pcrec before any site is described.

## Goals served

- Goal 1 (one home per question). Two questions get one home each. "Which walker states take a class-run skip" moves
  from pcrec's `pick_skip_states` to the kit's skip-or-step row (R-54 (2)-(3), D146; the accepted sibling note's S16).
  "Find the first byte in a set" keeps its one pcrec describer at k = 1 (S10, already satisfied) and is shown to need
  one describer for k terms at k >= 2 (S11, a proposed register row). The class-run skip is the same kit question as
  the one-set find (SKIP over STAY = FIND over EXIT), so no second finder appears (owner 2026-11-02).
- Goal 2 (data with its code; a shape states its inputs). `PcrecAdvance` covers "paste pcrec's test" only; R-54's
  consumers need the run's range as stated values (S5, S6, S8: WIDEN). The pure-stay answer gets its one primitive
  (register row 52, S4).
- Goal 3 (seams). The STAY module seam gains one fact UP (the chosen states, S1); that is a module seam (pcrec <-> kit,
  D146), where facts may travel both ways. No layer back-flow is added.
- Goal 4 (ride-along). Register row 52 rides first (with the sibling note's RM-5, one unit); roadmap A-PLAN and A-KIND
  fire on R-54 and ride with the delegation unit (Register section).
- TRADED: none against a goal. Against the GATE: the first unit is byte-identical (the M2.1 delegation); every later
  admission (E's seed states, [OPT-3-RUNEND] (a), [OPT-NEG]'s forms) is a D186 CHOICE change carrying per-regime
  evidence under `flip-recovery-bar`.

## Requirements read

- R-54 (requests.md @T): the semantic operation, the facts per site ("STAY/EXIT as a 256-entry table and as a short
  byte list when |EXIT| <= 3; the walker kind (forward DFA state, hosted-DFA seed state, VM class loop, priming walk;
  direction); the bound the skip must respect (D-rule "bound every skip at n-1, not n"); whether the run is unbounded
  or {n,m}. The boundary transition stays pcrec's."), asks (1) contract and forms, scalar first; (2) the CHOICE ROW
  skip-or-step with per-regime evidence; (3) the M2.1 delegation first, "byte-identical or a declared mover list, so
  `pick_skip_states` and its 192 rule retire into the row".
- R-53 (requests.md @T): "find the first position p in [at, end) such that, for each i in 0..k-1, subject[p + i] is in
  byte set S_i"; k = 1 first (C1 and the scan share of C2); scalar first after D210; "say what pcrec must hand over
  that it does not today (main's side is plan [CAND-SPAN])"; fold or supersede [MEMFN-PAIRSTOP]/[MEMFN-PAIRSIMD].
  The owner's 2026-12-15 note makes [OPT-NEG] / lossread §3's negative-class approach a CANDIDATE arm only.
- CROSSED BY A RULING (not a stop: it changes a field's form, not what is built): R-54's "as a 256-entry table AND as a
  short byte list when |EXIT| <= 3" and "STAY/EXIT" both state one position twice. D187 (owner, END STATE, 2026-11-04):
  "all positions come through the normal general set form and be converted (back) into cubes for optimization"; "a
  cube is DERIVED from the set where an optimization wants it, never carried beside it". This note states the STAY set
  ONCE (as today's term, `pcrec_memfn_term_set`) and reads EXIT and the short list as the kit's derivations. Put to
  the owner as a CONFIRM (`exit-set-form`).
- The accepted sibling note (flipcand_arch.md rev 3), relied on, not re-derived: S16 (the choice moves to the kit's
  row, R-54 (3)), S29 (the STAY site and its builder), RM-5 (row 52's primitive), "THE M2.1 DELEGATION ... is
  [CLASS-RUN-SKIP]'s unit, NOT this note's", H12 (pcrec's consumer of R-54's reply), the A-PLAN/A-KIND readings.
- Measured records relied on: lossread C1 (`while (!table[s[p]]) p++` at 6-7 instr/byte, 22 of 70 capability
  patterns), C2, C4 (the VM span loop's bitmap test, 12 instr/B; the hybrid walks the same line); opt3 §3 (a skip
  entered after the step skips only the 2nd..nth byte of a run), §4 (the SIMD crossover is about 32-byte runs),
  [OPT-3-RUNEND] (runs of 2-6 bytes pay a ~19 c mispredicted exit: a net loss on non-periodic text); flipspike (E's K1
  movers x10-x25; the resumable scalar memchr REFUTED, x1.14-1.47 slower); jitloss (13 cells inside glibc memchr on a
  frequent byte: [OPT-A]'s); D13 (the relative "stay/live" rule measured a 27% REGRESSION on the reverse machine and
  was reverted: "Do not re-attempt without measuring the REVERSE machine specifically").
- RULINGS THIS NOTE CROSSES (grep of decisions.md @T for the vocabulary below, C19), each disposed: D11 rule 1 (bound
  every skip at n-1): RELIED ON (the holdback fact). D13: RELIED ON as the row's known hazard. D77: RELIED ON (P-1,
  P-3 wait for triggers). D82 ([OPT-NEG]'s original "axis-I addition ... own stamp value, deny/force flags"): CROSSED,
  superseded in practice by D146's delegation (the scan edge's loop is the kit's since R4h); [OPT-NEG]'s form is a kit
  form of R-54's site. D91 (budget 2, in-loop): RELIED ON (STAY/EDGE/VMSPAN are `DELEG_LOOP`). D139 item 2 (the scan
  edge's test comes from T4 `ROWS`): RELIED ON where pcrec still spells a member; NOT crossed by a kit form that
  searches the set (a search is not one-position membership). D146, D147, D157: RELIED ON. D169 (no choosing by subject
  at compile time): RELIED ON (the row reads stated facts). D186: RELIED ON (unit vs choice; the delegation is no
  choice change). D187: CROSSED by R-54's wording (above). D195 (a deny flag only if slower on real input): HANDED to
  the design (H9). D200: this note. D207 (the abi number marks the interface): RELIED ON for every gate. D210: RELIED
  ON. No other D-row names `pick_skip_states`, `stay_set`, `PcrecAdvance` or `pcrec_emit_find` (C19).
- BUILT OR SUPERSEDED AT T (`git log --oneline --grep` for each tag, C20): nothing of R-53, R-54 or [CLASS-RUN-SKIP] is
  built (their only commits are a731d243c, 2d11417f3, bea851562, 2d552809d: ledger, plan and D210 text). [OPT-NEG]'s
  "axis I ... range and bitmap" premise (2026-09-02) is SUPERSEDED: the scan edge's loop is a kit ADVANCE site (EDGE,
  R4h) and its test comes from T4 (D139 item 2). ideas.md 2026-10-10's "the VM attempt loop's start-set skip ... is
  NOT a kit site" is SUPERSEDED: it is PF's `vm_hat_find_of` today (S10).

VOCABULARY (nouns and verbs the feature acts on, with the tree's identifiers; each grepped at T, C1-C18):
- the class-run skip: `MF_OP_SKIP`, `MF_H_ADVANCE`, DELEG rows `STAY`, `EDGE`, `VMSPAN`, `VMSTRIDE`; `PcrecAdvance`,
  `pcrec_memfn_advance_site`, `adv_member`; `stay_advance`, `dir_fwd_skip`, `dir_rev_skip` (the `DfaDir.emit_skip`
  method), `edge_advance`, `vm_span_advance`, `vm_emit_span_scan`; manifest rows `PRIMESYNC`, `VALID` (pending).
- the choice: `pick_skip_states`, `bestcnt = 191`, `DfaForm.nskip`, `DfaForm.skip[4]`, `dfa_form_derive`,
  `emit_scan_loop`'s `kw` chain; the exclusions `state_acc_varies`, `DState.scan_span`, `DfaDir.prefilter_owns_start`.
- STAY / EXIT: `stay_set`, `emit_stay_table` (`<p>_<machine>_stay<K>`), `pcrec_memfn_term_set`. EXIT: ZERO hits as an
  identifier (`exit_set|EXIT_SET|exitset`: 0 in src, memfn/src, memfn/include): a new word, not a new shape (D187).
- the one-set find (R-53 k = 1): `MF_OP_FIND`, `MF_H_ASSIGN`; DELEG rows `PF`, `MLINE`, `LMHIT` (one term), `COVER`,
  `OFS` (k terms); `PcrecFind`, `pcrec_emit_find`, `find_site`, `find_define`, `find_use`; builders `pf_site_of`,
  `pf_find_of`, `vm_hat_find_of`, `cand_pf_site`, `mline_find_of`, `lm_find_of`; `pcrec_cover_site` (known.c);
  start-table rows `memchr`, `memchr-bounded`, `byte-class`, `byte-class-bounded`, `first-class`,
  `first-*-bounded` in `cand_rows[]`; tables `<p>_can_begin_match`, `<p>_start_set`, `<p>_start_bytes`,
  `<p>_landmark_bytes` (`PcrecFindTable`).
- the walker kind: `mf_site_kind` (`MF_SK_*`), `site_kinds[]`, `site_kind_of`, `SiteKindSite` (`SKS_PRE`, `SKS_PF`,
  `SKS_HAT`). "walker kind": ZERO hits (`walker_kind|walk_kind`). The hosted-DFA seed state: the sibling note's RM-1
  (seed-image membership accessor).
- the bound and the run bound: `holdback` (PcrecFind), `mf_site.end_back`, `more` (ADVANCE hook), `span_hi` /
  `MF_SPAN_UNBOUNDED`, `count`, `count_by_caller`.
- regime facts: `mf_site.cand_ppm_lo/hi` (pcrec writes only `MF_PPM_FULL`, C14), "run length": `run_len|runlen` hits
  24 in src, 60 in memfn, none a per-site statement; "skip-or-step" / "class run" as identifiers: ZERO hits
  (`skip_or_step`, `class_run|classrun|CLASS_RUN`).

## Site map

Per R1, rows S1, S2, S4 and S5 are pcrec's CONSUMER side, which flipcand_arch.md maps (S1 = its S16, S2 = its H12's
readers, S4 = its RM-5, S5 = its S29). They appear here ONLY as anchors for the kit-side row and the M2.1 delegation;
flipcand's rows govern them, and their class columns below restate flipcand's, adding nothing except where the
Disagreements section says so. The rows this note owns are the kit-side and k-family ones: S6-S17.

| # | site (file, function or table) | command (at T) | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | emit_dfa.c `pick_skip_states` (5505) | C1, C2 | pcrec CHOOSES up to 4 states per machine that stay on >= 192 of 256 bytes (`bestcnt = 191`, `stay > bestcnt`), greedily by stay count, lowest index on ties; it first DECLINES states whose accept varies by class (`state_acc_varies`), states carrying a scan edge (`scan_span != 0`) and the prefilter-owned `s0` (`exclude`) | NEW-SEAM (the CHOICE leaves for the kit's row; a fact UP names the chosen states: `REQ-OPEN R-54`); the three declines are SOUNDNESS and stay pcrec's, stated as eligibility (H1). SECONDARY: SHARED (its per-class `tr[cl] == i` count is a pure-stay read, register row 52) | goal 1; Across the kit boundary; D146 |
| S2 | emit_dfa.c `dfa_form_derive` (14481): the call at 14568; `DfaForm.nskip, skip[4]` (6363); readers: the form-time check (b) "state %d carries both a stay skip and a scan edge" (14600-14604), the table loop (14862-14863), the dispatch chain (15078-15079) | C3 | ONE writer, three readers, all in emit_dfa.c; the shape holds at most 4 | WIDEN, CONDITIONAL on the row admitting a fifth state on one machine (E's seed states, [OPT-3-RUNEND] (a)): `skip[4]` states it covers 4. Under the first unit (byte-identical, <= 4) the readers read the kit's reply and the shape is unchanged. Generic writers: `dfa_form_derive` alone writes `nskip`/`skip` by field (C3); three whole-`DfaForm` copies carry them along (C3b: 15190 `DfaForm f = *rev;`, 15879 `DfaForm rel = *rev;`, 16750 `DfaForm tf = *f;`), so a reply-backed list must stay a value (or be re-read) under copy | A shape states the inputs it covers |
| S3 | emit_dfa.c `emit_scan_loop` (14983): `if`/`else if (<state> == K) { <STAY site> }` per chosen state on the loop's GENERIC path (15076-15081); its sibling the [OPT-EDGE] stop predicate (`is_stop`, 6544-6600: every scan-edge head in the machine's top rows, one unsigned compare); the PF block at `s0` | C3, C12 | each chosen state costs one compare per step at every state; scanedge.c names it: "the same kind of budget `pick_skip_states` spends four of" (C12); edges stopped paying it at [OPT-EDGE] STEP 1 | CHAIN->TABLE, CONDITIONAL (same trigger as S2): three in-loop actions (stay skips, scan edges, the s0 prefilter) are dispatched by two mechanisms; the general form is one stop predicate for every state with an in-loop action. Proposed register row P-1, not a first unit (D77) | Notice siblings; Build under measurement |
| S4 | emit_dfa.c `stay_set` (5574), `emit_stay_table` (5584) | C1b | "the table below and the STAY site's term read this one derivation" | SHARED: register row 52 (one "is this edge a pure stay" question). RIDES FIRST as the sibling note's RM-5: ONE unit, not a second | One question, one primitive |
| S5 | emit_dfa.c `stay_advance` (10519), `dir_fwd_skip` (10542), `dir_rev_skip` (10573) | C5, C11 | the STAY site's builder: one SET term from `stay_set`; `member` = pcrec's `<p>_<m>_stay<K>[peek]`; `more` = `scan_position < subject_length` or `scan_position + 1 < subject_length` (views), or the reverse `scan_more`; `peek`/`step`/`cursor` from `DfaDir`; NO `subject`, NO length, NO holdback as a value; `site_kind` never set (C10) | WIDEN: the statement covers "paste pcrec's loop test" only; a kit form that searches for the first EXIT byte needs the run's range as values (cursor, subject, end, holdback) and the walker kind. `REQ-OPEN R-54` for which values the kit's forms read | A shape states the inputs it covers; Across the kit boundary |
| S6 | memfn_sites.c `pcrec_memfn_advance_site` (1058), `adv_member`; memfn_sites.h `PcrecAdvance` | C5, C11, C16 | the ONE ADVANCE describer (3 builders: S5, S7, S8); the set is "descriptive only"; `adv_member` ignores the kit's byte expression ("T4 stays pcrec's") | SHARED, already satisfied (one describer); it is the WIDEN's home for S5/S7/S8. Generic writers that the widening must guard: `*own = *a` (whole-struct copy), the three builders' compound literals (an unset field is zero/NULL: under "No silent defaults" a new fact must be refused when unstated, not read as NULL-means-something) | A shape states the inputs it covers; No silent defaults |
| S7 | emit_dfa.c `edge_advance` (14317), `emit_scan_edge` (14340); the chooser src/opt/scanedge.c | C5, C12 | EDGE: SKIP/ADVANCE with `count`, `span`, a peeled first step; WHICH chains get an edge is scanedge.c's MACHINE TRANSFORMATION (interior states deleted), not a render choice | AS-IS for the choice (it changes the machine; not a skip-or-step row's). A builder under S6's widening (it states the new facts or states them "none"). [OPT-NEG]'s DFA instance is a kit form of this site | goal 1 |
| S8 | emit_vm.c `vm_span_advance` (4946), `vm_emit_span_scan` (4986) | C5, C8 | VMSPAN (stride 1) / VMSTRIDE: `subject` stated; `more` = `<p>_span_cursor + W <= lim_` or `<= subject_length`; member = T4's `vm_cls_test` text; `it_` cap for {n,m}. C4's loop at T: `(.*)$`'s bitmap test (C8 w1, line 674) | WIDEN (as S5: the bound as a value; `lim_` vs `subject_length` stated, not only spelled). [OPT-NEG]'s VM instance and lossread C4's site | A shape states the inputs it covers |
| S9 | emit_vm.c `vm_cursor_rep` (5037), `vm_cursor_fits` (2102), `vm_det_seq` (1943) | C5b | the VM decides that a class run is a span LOOP (possessify, MRL, shape fit) | AS-IS: no skip-or-step choice exists here (the run is a loop either way; the kit's row chooses the loop's FORM). A-SKIP's second shape analysis (roadmap R02) is not touched | - |
| S10 | emit_dfa.c `pcrec_emit_find` (7901), `find_site` (7837), `find_define` (7915), `find_use` (7942); memfn_sites.h `PcrecFind`; its six builders `pf_site_of` (8068), `pf_find_of` (8093), `vm_hat_find_of` (9248), `cand_pf_site` (9537), `mline_find_of` (9551), `lm_find_of` (16464) | C6 | R-53 k = 1's home: ONE describer for every one-term FIND (PF: the DFA scan, hat, hybrid prefilter, VM attempt seek; MLINE; LMHIT); the set is offered at every count ("the kit decides whether its form reads the table", PR-1); `site_kind` stated (`find_site` refuses 0) | SHARED, already satisfied at k = 1. At k >= 2: WIDEN (one term; `table`/`set`/`offset` are singular) at the k-family's event (P-3) | One question, one primitive |
| S11 | known.c `pcrec_cover_site` (660), DELEG row COVER | C6b | the tree's one k-term FIND describer (FIND/ASSIGN over span 0's k SET terms plus context items), harness-only ("Routed only by the harness lever at Z2") | SHARED, CONDITIONAL on R-53 k >= 2: a second FIND describer beside S10 the moment a product site states k terms. Proposed register row P-3 | One question, one primitive, from the second caller |
| S12 | emit_dfa.c `cand_rows[]` NEXT rows `memchr`, `memchr-bounded`, `byte-class`, `byte-class-bounded` (11955-11980) and VM `first-class` (11949); `pf_comment_memchr` (7605), `pf_comment_bcls` (7618); docs/spec/match_api.md §6.3.4¶3's value table | C13 | the rows split by member count (`DFA_PF_ONE_BYTE` vs `DFA_PF_BYTE_CLASS`) and all call the SAME FIND; pcrec's comments assert the METHOD ("one memchr() replaces the steps"; "skip over bytes ... can_begin_match says which can"); the spec's `"byte-class"` value reads "a 256-entry `<prefix>_can_begin_match` bitmap walk" (its `"memchr"` value already reads "The value names pcrec's row, not the search's form") | SHARED: the method's one home is the kit's reply (`mf_result`) and its text; pcrec's text and the stamp's description state the SET fact. Not a register row: a unit (RM-2) that JOINS R-53 k = 1's first kit form change (that change's own abi event, memfn/CLAUDE.md "A kit byte move is a pcrec abi event in the SAME commit") | A decision is read from its record; One table per slot |
| S13 | emit_dfa.c `site_kinds[]` (1486), `site_kind_of` (1508), `SiteKindSite`; memfn.h `mf_site_kind` | C10 | consumer kinds are stated for PRE, PF and the hat only; no ADVANCE site states one (`pcrec_memfn_advance_site` never writes `site_kind`) | ROW (walker kinds as rows of `site_kinds[]`, `SiteKindSite` widened), CONDITIONAL on the kit's answer to "is the walker kind a consumer kind, or its own fact" (`REQ-OPEN R-54`); roadmap A-KIND fires (Register section) | Decisions are declared tables; One table per slot |
| S14 | src/gen/memfn_sites.def rows STAY, VMSPAN (`DELEG_H(MF_H_ADVANCE)`); the kit's `vocab[]` (compose.c 1664-1680: `SKIP/RETURN`, `SKIP/ASSIGN`, `SKIP/ADVANCE`, all `MF_TK_SET`) | C4, C15 | the class-run sites take ADVANCE only; SKIP/ASSIGN (a kit-tested SET term, result a position, PcrecFind's frame) is in the vocabulary and no DELEG row uses it | ROW, CONDITIONAL on the design spelling the class-run site as SKIP/ASSIGN (one frame with S10) instead of a widened ADVANCE: the rows' `handoffs` column gains a bit; C10 (`tests/memfn/run_deleg_sites.sh`) checks it against `mf_vocab_has` | Decisions are declared tables |
| S15 | emit_dfa.c `prime_walk_emit` (7151): SYNC-PRIME's `while (position > low && !<sync>[subject[position - 1]]) position--;` and its forward twin (7180-7186); manifest row PRIMESYNC `pending`, "unscheduled" | C8 (w6 line 88), C9 | an inline, undelegated one-set find (backward in the forward-direction walk), pcrec's scalar loop | ROW, CONDITIONAL on [PRIME-SPAN]'s schedule (owner 2026-12-09, UNSCHEDULED, census first): a DELEG_SITES row and the manifest's `delegated`, through S10's describer (reverse) or S6's. Owner CONFIRM `prime-span-in-unit` | Build the general form |
| S16 | src/enc/enc_utf8.c `u8_defs_valid_upto` (495): the ASCII SWAR skip; manifest row VALID `pending` | C9 | a byte-domain SKIP over {0x00..0x7F} inside the encoding's validator | AS-IS: its own pending row and trigger ("completeness, filed behind the C17 end state"); the same op, so it joins the family's shape when taken | - |
| S17 | src/opt/scanedge.c header, preconditions (2) and the head exclusion ("This is `pick_skip_states`' own rule"; "a chain head is excluded from `pick_skip_states`") | C12 | opt's soundness argument cites the function S1 retires | SHARED, already satisfied: the rule's one home is `state_acc_varies` plus the `scan_span` decline, which stay pcrec's eligibility; the delegation unit re-points the two comment cites (text only) | One question, one primitive |

Kit-side sites, named and NOT classed (D146: the kit's): memfn/src/generic.c `find_loop` and `stmt_advance` (FIND and
SKIP already share one loop; ADVANCE pastes pcrec's hooks), memfn/src/compose.c `vocab[]` and `skip_check`,
memfn/src/pffind.c (`pf_memchr`, `pf_memchr_bounded`, `pf_walk`, `pf_walk_bounded`: PF's forms), memfn/src/gate.c's
`generic_uses[]` ADVANCE rows (`step | more | peek` always; `count` when caller-counted; `s | cursor` at MANY), the
kit's census rows behind register rows 33-42.

Commands (all at T; hit counts are what each printed in this lane):
- C1 `GG 'pick_skip_states' src` : 9 hits (THE PREMISE TEST: the definition at src/gen/emit_dfa.c:5505, the call at
  14568, comment cites 14573, 14592, 15149, scanedge.c 72, 182, 227, src/gen/NOTES.md 10). The 192 rule is visible:
  C2 `GS src/gen/emit_dfa.c | sed -n '5505,5568p'` prints `int best = -1, bestcnt = 191;`, `for (int pass = 0; pass <
  4; pass++)`, `if (state_acc_varies(d, &d->st[i])) continue;`, `if (d->st[i].scan_span != 0) continue;`,
  `if (stay > bestcnt) { bestcnt = stay; best = i; }`. C1b `GS src/gen/emit_dfa.c | sed -n '5571,5596p'`.
- C3 `GG 'nskip|skip\[4\]|->skip\[' src/gen/emit_dfa.c` : 6363 (`int nskip, skip[4];`), 14568, 14600, 14602, 14604,
  14862, 14863, 15078, 15079. C3b `GG 'DfaForm [a-z_]+ *= *\*|\*f *= *\(DfaForm\)|memcpy\(f,' src/gen/emit_dfa.c` :
  3 hits (15190 `DfaForm f = *rev;`, 15879 `DfaForm rel = *rev;`, 16750 `DfaForm tf = *f;`: whole-form copies, generic
  writers of `nskip`/`skip`).
- C4 `GS src/gen/memfn_sites.def | grep -c '^DELEG_SITE('` : 12 rows (PRE, OFS, VMRUN, PF, STAY, EDGE, VMSPAN, VMSTRIDE,
  MLINE, N7, COVER, LMHIT); FIND rows 5 (OFS, PF, MLINE, COVER, LMHIT), SKIP rows 4 (STAY, EDGE, VMSPAN, VMSTRIDE).
- C5 `GG 'pcrec_memfn_advance_site\(' src` : 5 hits (the definition memfn_sites.c:1058, the declaration
  memfn_sites.h:386, callers emit_dfa.c 10558 and 10587 (STAY), 14399 (EDGE), emit_vm.c 4993 (VMSPAN/VMSTRIDE)) — 6
  lines with the prototype; three builders `GG '^static PcrecAdvance [a-z_]+\(' src` : `stay_advance`,
  `edge_advance`, `vm_span_advance`. C5b `GG '^static (int|bool|void) (vm_cursor_rep|vm_cursor_fits|vm_det_seq)\('
  src/gen/emit_vm.c` : 3.
- C6 `GG '^static PcrecFind [a-z_]+\(' src/gen/emit_dfa.c` : 6 (`pf_site_of`, `pf_find_of`, `vm_hat_find_of`,
  `cand_pf_site`, `mline_find_of`, `lm_find_of`); `GG 'pcrec_memfn_site\(cx, DELEG_' src` : OFS (8585), PRE (9908),
  COVER (known.c 664), N7 (memfn_sites.c 1010) build their sites directly; every other FIND goes through `find_site`.
  C6b `GS src/gen/known.c | sed -n '655,670p'`.
- C7 `GS memfn/include/memfn.h | sed -n '338,371p'` : the FIND and SKIP contracts quoted above.
- C8 THE WITNESS COMPILES (built at T, see TREE): `build/pcrec -p rx [FLAGS] -o $S/wN.c --pattern 'P'`, then
  `grep -nE 'while \(' wN.c`: w1 `^(?:(?:kern|user|mail|daemon|auth|syslog|cron)\.(?:emerg|alert|crit|err|warning|notice|info|debug)): (.*)$`
  (no flags; `RX_ENGINE "vm"` in this build, not the bench's hybrid): ONE bitmap span loop, line 674
  `while ((rx_span_cursor + 1 <= subject_length) && ((rx_class_bitmap3[...] >> ...) & 1))`, no stay skip, no memchr;
  w2 `[\x80-\xff]{2,4}`: `RX_ENGINE "dfa"`, line 171 `while (scan_position < subject_length &&
  !rx_can_begin_match[subject[scan_position]]) scan_position++;` (C1's loop); w3 `.*=.*`: two stay skips, the reverse
  machine's (226, `rx_reverse_stay0`) and the anchored machine's (337, `rx_anchored_stay0`); w4 `[01]*1[01]{8}`: no
  stay skip (D13's case), 2 memchr; w5 `(["'])(?:(?!\1)[^\\]|\\.)*\1` (`--features all`): `RX_VM_START_SCAN
  "first-class"`, lines 419/436 `while (attempt_position < subject_length && !rx_start_set[...]) attempt_position++;`
  (C1's second loop); w6 `(?<!.)x` (`--features all -e utf8`): no stay skip (the sibling note's C28), line 88
  `while (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;` (S15); w7
  `^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,}$` (`--features all`): `RX_ENGINE "vm"`, 5 bitmap span loops
  bounded by `lim_` (C4's pwd-strength).
- C9 `GS tests/memfn/site_manifest.tsv | grep -v '^#' | cut -f1,7` : 14 delegated, 2 pending (VALID, PRIMESYNC).
- C10 `GG 'site_kind' src/gen/memfn_sites.c src/gen/emit_dfa.c` : `find_site` writes `s->site_kind = f->kind` (7869);
  `site_kinds[]` (1486) rows key on `SKS_HAT`, `SKS_PRE`, `SKS_ANY`; `pcrec_memfn_advance_site` has no `site_kind`
  line (`GS src/gen/memfn_sites.c | sed -n '1058,1093p' | grep -c site_kind` : 0).
- C11 `GS src/gen/memfn_sites.h | sed -n '355,388p'` : `PcrecAdvance` and "`set` holds W byte sets ... descriptive
  only; `member` holds W texts".
- C12 `GS src/opt/scanedge.c | sed -n '68,75p;180,184p;222,232p'` (the budget sentence; precondition (2); the head
  exclusion); `GS src/gen/emit_dfa.c | sed -n '6544,6600p'` (the stop predicate).
- C13 `GS src/gen/emit_dfa.c | sed -n '7545,7556p;7605,7628p;8155,8200p;11949,11980p'`; `GS docs/spec/match_api.md |
  grep -n '"byte-class"'`.
- C14 `GG 'cand_ppm_(lo|hi)' src memfn/src` : pcrec writes only `s->cand_ppm_hi = MF_PPM_FULL` (memfn_sites.c 500).
- C15 `GS memfn/src/compose.c | sed -n '1664,1680p'` : 15 `vocab[]` rows, three of them SKIP (RETURN, ASSIGN, ADVANCE).
- C16 `GS src/gen/memfn_sites.c | sed -n '1046,1056p'` (`adv_member`: `(void)byte_expr;`).
- C17 the appendix census (its own commands there).
- C18 `GS docs/dev/guide/architecture.md | sed -n '/^# The ride-along register/,$p' | grep -n -E
  'emit_dfa|emit_vm|memfn_sites|scanedge|stay|skip|span|PcrecAdvance|PcrecFind|site_kind|CLASS-RUN|OPT-NEG|RUNEND|PRIME|CAND-SPAN|memfn'`.
- C19 `GS docs/dev/decisions.md | grep -n -i -E 'pick_skip_states|stay skip|self-loop skip|skip eligib|memchr2|negated
  class|D187|D139'` and the headers of D11, D13, D82, D91, D139, D146, D147, D157, D169, D186, D187, D195, D207, D210.
- C20 `for t in CLASS-RUN-SKIP R-54 R-53 OPT-NEG OPT-3-RUNEND PRIME-SPAN CAND-SPAN MEMFN-PAIRSTOP; do git log --oneline
  --grep="$t" $T | head -4; done` : no `src/` or `memfn/src` commit for R-53, R-54 or [CLASS-RUN-SKIP];
  [MEMFN-PAIRSTOP] none.
- Sabotage rows naming the touched functions (a FLOOR, by name; anchors by location are the design's to list with
  `scripts/anchor_map.py`): `GG -l 'pick_skip_states|dir_fwd_skip|dir_rev_skip|stay_advance|stay_set|emit_stay_table|vm_span_advance|vm_emit_span_scan|edge_advance|pcrec_memfn_advance_site|adv_member' tests/mech/sabotages`
  : 14 (S01, S72, S78, S227, S511, S512, S614, S615, S678, S680, S684, S706, S707, S710); for the FIND describer
  (`pcrec_emit_find|find_site|pf_comment_memchr|pf_comment_bcls|pf_emit_bcls|pf_emit_memchr|pf_find_of|pf_site_of|vm_hat_find_of|mline_find_of|lm_find_of`)
  : 4 (S68, S478, S524, S1085); for `site_kinds|site_kind_of` : 1 (S1102).

## Register rows looked up

Search: C18 over the register at T, plus the roadmap's A-SKIP, A-PLAN, A-KIND bodies (row 12). WHERE re-verified at T
for every matched row.

| register row | why it matches (file, function or tag) | rides first / joins <event> / not carried: reason |
|---|---|---|
| 52 one "is this edge a pure stay" question (WHERE: emit_dfa.c `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered`; scanedge.c; known.c) | S1, S4. WHERE re-verified: all five functions exist at T (`stay_set` 5574, `pick_skip_states` 5505, `cand_from_escapes` 4839, `dfa_reseed_exact` 9042, `dfa_s0_reentered` 10464); the pure-stay tests in `pick_skip_states` (5562) and known.c (117) found by `GG 'tr\[[^]]+\] *== *[a-z_>.-]+' src/gen/emit_dfa.c src/gen/known.c src/opt/scanedge.c` (5 hits, of which 10469 and scanedge.c 311/789 ask OTHER questions: "to s0", "same target", "to the advance state"); no drift | RIDES FIRST, as ONE unit with the sibling note's RM-5 (its event "any other change to those readers" fires: S1's retirement is a change to `pick_skip_states`). Not a second unit here |
| 12 the stream roadmap's areas: A-PLAN | trigger "any R-n that changes how a site is chosen": R-54 (3) moves the STAY choice to the kit | RIDES with RM-1 FOR THIS SITE: the STAY choice is asked through a define-then-read call (the existing `pcrec_memfn_define` / `pcrec_memfn_defined` pair, which PF already uses, `pf_define_find_at`) before pcrec writes the tables and the chain, never through the one-call door (`pcrec_memfn_emit`). The split of every site (A-PLAN's "next step") is NOT carried: only this site's choice needs it |
| 12, A-KIND | trigger "any [MEMFN] request that touches site kinds": R-54 asks pcrec to state the walker kind (S13) | JOINS the kit's answer (`REQ-OPEN R-54`): if the walker kind is a consumer kind, the re-key is the kit's abi event and pcrec's side is S13's rows; if it is its own fact, A-KIND is not fired by this feature |
| 12, A-SKIP | its ride-along list names [OPT-3-RUNEND], [OPT-NEG], [CAND-SPAN] | NOT CARRIED by the delegation (it adds no form and wires no consumer). Fires when [OPT-NEG] or [OPT-3-RUNEND] (a) is wired as a row admission; its end state "one SKIP record kind, one renderer body" is already true kit-side (S6, one `PcrecAdvance`); its pcrec half (two shape analyses: scanedge.c, `vm_det_seq`) is untouched here (S7, S9) |
| 9 split the shared artifact emitter out of emit_dfa.c | every pcrec site here is in emit_dfa.c | NOT CARRIED: its own event (A-SEAM / H-HEADER only; "a standalone move is churn") |
| 2 engine identity asked one way | `site_kind_of` (S13) reads the finisher and the route | NOT CARRIED: a walker-kind row reads the machine and the direction, not `fit.chosen == ENGM_*`; no new engine test is added |
| 42 generic.c `pred_test` (run chain); 33-41 the kit's second-guessing selectors | the kit's renderers of FIND/SKIP | NOT CARRIED by pcrec: the kit's census rows and triggers (canonical in the kit census); R-54's forms are new kit rows, the kit's call |
| 44 the per-level emission unit (a spelling table's next change) | a kit form for R-54/R-53 may add a spelling | NOT CARRIED by pcrec: the kit's trigger |
| 47 one deny mechanism at the seam | a kit deny bit for the skip-or-step row (bit 55's precedent) | CONDITIONAL: fires only if the design adds a kit deny bit or an `MF_D_*` bit (H9); serialise with [FLAG-DEMOTE] as the row says |
| 48 the renderer interface leaves the public structs | S5/S6's widening could add hook text to `mf_hooks` | NOT CARRIED: the leaning (H2) states FACTS on `mf_site` (values the kit computes on), not renderer hooks; if the design adds a hook, row 48's WHERE family grows and the kit decides |
| 6a / 6c (emitter-to-driver flags; emitter facts read back) | the new UP fact | NOT CARRIED: the reply crosses the pcrec <-> kit MODULE seam into gen, which consumes it in the same pass; no driver or opt reader |
| 21, 22 (the resume question; the asking cadence) | none of S1-S17 | NOT CARRIED (the sibling note's ruling: the skip-or-step choice is the kit's row, not pcrec's cadence) |

Noted-deviation rows (6c, 29-32, 49-51, 53) on touched sites: NONE (C18: row 53 names emit_dfa.c `acc_value_kinds[]`,
which no site here touches; 31-32 and 49-51 are kit files this note does not class).

Rows this note PROPOSES (register columns):
- P-1 | one in-loop dispatch for every state with an in-loop action: the stay-skip arms join the [OPT-EDGE] stop
  predicate (one compare for all), so the number of skip states stops being a per-step cost | Notice siblings (three
  in-loop actions, two dispatch mechanisms); A shape states the inputs it covers (`DfaForm.skip[4]`) | emit_dfa.c
  `emit_scan_loop` (the `kw` chain, 15076-15081), the stop predicate (6544-6600), `DfaForm.nskip/skip[4]` (6363),
  `dfa_form_derive` (14568, 14600-14604) | the skip-or-step row admitting a FIFTH state on one machine (E's seed states;
  [OPT-3-RUNEND] (a)), or a measured cost of the chain on a real cell | M; bytes move on every artifact with a stay skip
  (an abi event; a timing check on the affected cells) | the per-arm compare chain; the 4-arm budget as a cap | open
- P-3 | one FIND describer for k SET terms: `PcrecFind` widened from one term to k (or `pcrec_cover_site`'s k-term site
  built through it), so the first product k >= 2 site is not a second describer | One question, one primitive, from the
  second caller | emit_dfa.c `pcrec_emit_find`/`find_site`, memfn_sites.h `PcrecFind`; known.c `pcrec_cover_site` | R-53
  k >= 2's design (or [CAND-SPAN]'s), whichever states k terms on a product site first | S-M, no-mover at the
  widening (k = 1 byte-identical) | the second describer | open
- No noted-deviation row is proposed: no unit here goes against a goal.

## Remodels that land first

THE GATE for every unit (architecture.md tier 1; the owner's speed half): byte-identical emitted code is the proof,
shown by the instrument scripts/emit_sweep.py ([BSWEEP]) over the corpus at both bases (`-e` byte and `-e utf8`),
plus `make test-codegen` and the named checks; where bytes move, an abi event (D76/D94/D207) and a timing check.

- RM-A (= the sibling note's RM-5; register row 52; S1, S4). ONE pure-stay primitive (`stay_set` or its successor
  beside the machine) that `pick_skip_states`' count, the STAY term and the table read. ONE unit with RM-5, not two;
  this note adds no requirement to it beyond "S1's count reads it". Gate: no-mover, byte identity. Size M (row 52's).
  Checks: S01, S78 (named in `pick_skip_states`), S72 (`dir_rev_skip`), S614 (`dir_fwd_skip`'s `more`); `stay_set`
  and `emit_stay_table` carry no anchor (the sibling note's finding). Separable: yes. Deletes: the inline self-loop
  tests.
- RM-1, THE M2.1 DELEGATION (S1, S2, S17; R-54 (3); [CLASS-RUN-SKIP]'s first unit, the sibling note's "THE M2.1
  DELEGATION"). The choice "which eligible states take a skip, in which order" leaves pcrec: pcrec states the
  ELIGIBLE states (its soundness declines applied: accept varies by class, scan-edge carrier, prefilter-owned `s0`)
  with their stay sets, and reads the kit's ordered choice back BEFORE it writes the stay tables and the dispatch
  chain (A-PLAN's define-then-read shape for this site); the kit's first row reproduces today's rule exactly
  (>= 192 of 256 bytes, greedy by count, lowest index on ties, at most 4). Gate: byte-identical, or a DECLARED mover
  list (R-54's words); a kit ROW event (D146) if the existing vocabulary carries the eligible set and the reply, a kit
  SEAM event (`MF_SITE_ABI`) otherwise: `REQ-OPEN R-54`. Size M. Checks that bind the moved code: S01 (forces
  `pick_skip_states` to return 0: it must re-aim at the reply's reader or the kit's row), S78 (the accept-varies
  decline: it stays pcrec's, so S78 stays put), S227 (a comment cite), S72, S614; `dfa_form_derive`'s check (b),
  which must read the reply; site_manifest.tsv row STAY; `tests/memfn/run_deleg_sites.sh` (C10).
  SEPARABLE: yes, it lands answer-identical with no consumer wired. Its gate is speed-safe by byte identity: no choice
  changes (D186: neither a unit nor a choice change; a move of the row's home). Deletes: `pick_skip_states`' choice
  half, the `bestcnt = 191` constant from pcrec (rule "Tuning constants are suspect": it becomes the kit row's
  stated, labelled condition), the two scanedge.c comment cites of a function that no longer chooses.
- RM-2 (S12). THE PF ROWS STATE THE SET, NOT THE METHOD: `pf_comment_memchr`/`pf_comment_bcls` stop asserting the
  kit's form, and match_api.md §6.3.4¶3's `"byte-class"` value reads as its `"memchr"` value already does ("names
  pcrec's row, not the search's form"). Needed when R-53 k = 1's first kit form renders a several-byte set as
  something other than the table walk (then today's comment and the spec value are false). Gate: emitted comment bytes
  move: it JOINS that kit change's own abi event (same commit, memfn/CLAUDE.md), never a separate bump; the spec hunk
  rides it (D80). Size S. Checks: S524 (`c12_memchr_returns`), S68, the codegen identity pins the comment moves
  (found by grep at that change). Separable: yes (wording only). Deletes: two method claims and one spec value's
  method description. If the kit's first R-53 form changes no several-byte rendering, RM-2 waits for the one that does.

THE FEATURE'S OWN UNITS (new seam facts, not remodels; listed so their generic writers are named):
- FU-1 (S5, S6, S7, S8; WIDEN). Every ADVANCE builder states the run's RANGE as values the kit can compute on (the
  cursor, the subject, the end or the length with the D11 holdback, the direction) and the WALKER KIND; the term set
  becomes a fact the kit may test itself (the "descriptive only" clause retires). Byte-identical while no kit row reads
  the new facts. Generic writers to guard: `pcrec_memfn_advance_site`'s `*own = *a`; the three builders' compound
  literals (an unstated fact must be refused, not read as NULL); `adv_member`. Checks: S678 (`adv_member` ignores its
  term), S614, S615, S680, S684 (the VMSTRIDE render frozen by `tests/memfn/pins/m6_target/`), S706/S707/S710
  (VMSPAN's lazy cap), S511/S512 (the C17 manifest).
- FU-2 (S1, S2; NEW-SEAM). The fact UP: the kit's ordered choice of states (RM-1's reply). Its readers are exactly the
  three S2 readers.

Speed gate for the FEATURE (beyond RM-1): every later admission (a fifth state; a seed state below 192; a self-looping
state below 192; a memchr form on a one-byte EXIT) moves bytes and is a D186 CHOICE change, timed per regime (H6).

## The general form and its siblings

THE GENERAL FORM. ONE semantic operation: from a walker position (a DFA state's scan, a VM class loop, a priming
walk, a start search), the first position at or after it (before it, reversed) whose byte is in a set X, bounded by
the walker's stated range. The one-set find (R-53 k = 1) is X = S; the class-run skip (R-54) is X = EXIT, the
complement of the state's STAY set, stated as STAY (D187: one set; the complement is the reader's derivation). The kit
already holds both as one operation family (`MF_OP_FIND`, `MF_OP_SKIP`, one `find_loop`); pcrec holds the k = 1 find
behind one describer and the skip behind another, and keeps one CHOICE (which DFA states skip) on its side. The
feature's general form is therefore: pcrec STATES every walker position's set and range (S5, S8, S10, S13) and
never chooses a search form or a skip site by cost; the kit's rows choose (skip-or-step, D186) and render (scalar
first, D210; glibc memchr is the scalar layer, R-54 (1)).

THE FAMILY TODAY (C4, C8, C9): FIND, one term: PF (the DFA scan, the hat, the hybrid prefilter, the VM attempt seek),
MLINE (a byte at -1), LMHIT; FIND, k terms: COVER (harness-only), OFS (window), PRE's run (ALL_PRESENT); SKIP, one
term: STAY, EDGE (bounded, counted), VMSPAN (capped for {n,m}); SKIP, W terms: VMSTRIDE; pending: VALID (SKIP over
ASCII, the encoding's), PRIMESYNC (a reverse one-set find, S15); kit-side forms: `pf_memchr*`, `pf_walk*`, the
generic loop.

IS k = 1 THE FIRST MEMBER OF THE k-FAMILY? Yes. R-53's k-position find is `MF_OP_FIND` over k REQUIRED SET terms at
offsets 0..k-1 ("for each i, subject[p + i] in S_i"); k = 1 is that op with `nterm = 1`, which is S10's statement
today. What k >= 2 needs, not designed here: (i) the per-offset sets as pattern FACTS from one producer ([CAND-SPAN]'s
"per-offset byte set at a fixed offset from the found byte"; at T json-constant's `REQ_RUN` and union-select's
`SELECT@4` hold them, lossread suggestion 1), (ii) one describer for k terms (P-3: `PcrecFind` is singular; COVER
already states k terms through its own builder), (iii) the verify-after contract unchanged ("The site verifies after
the find as today"), (iv) the kit's fold of [MEMFN-PAIRSTOP] (a two-byte set at any window position is k = 2's row
contract) and [MEMFN-PAIRSIMD] (its SIMD kernel, D210: secondary): the kit's to say (R-53). NOT a member: VMSTRIDE
(it SKIPs while all W positions hold; the k-find stops at the first p where all k hold: different ops).

PLANNED ROWS THAT EXTEND THE SAME SHAPE (rule "A shape states the inputs it covers"), each shown to fit or to widen:
- [FLIP-LOSSES] (E), per-state form: STAY on seed states (sibling note). FITS FU-1 + FU-2 (a walker kind "seed state",
  from the sibling note's RM-1 accessor); WIDENS S2/S3 if more than 4 states are admitted (P-1).
- [OPT-3-RUNEND] (a), every self-looping state: FITS the same row (an admission change); WIDENS S2/S3 (P-1). Its
  measured hazard (runs of 2-6 bytes, a ~19 c exit) is the row's regime evidence, not a shape question.
- [OPT-NEG], negated-class runs (`[^\n]*` by a byte search): FITS FU-1 (the kit derives |EXIT| = 1 from STAY and
  chooses a byte search: a FORM of R-54's site at STAY, EDGE and VMSPAN; lossread C4's `(.*)$` is VMSPAN, C8 w1).
- [PRIME-SPAN], the priming walk's and counters' class runs: the sync scan FITS S10 (a reverse one-set find; S15);
  the capped trailing run length ("state = min(trailing run, 300)") is a COUNTED, BACKWARD skip, which FU-1's range
  plus `span_hi`/`count` express forward today (VMSPAN) and the reverse STAY covers unbounded; a reverse capped
  ADVANCE is not in the vocabulary (Q-R10-2: strided is forward only; eng_compose_arch.md: "no backward ADVANCE site
  exists at T" for that shape). CONDITIONAL on [PRIME-SPAN]'s census (owner: "the general case and a census" first).
- [FIND-BOUNDARY-SIDE] (`[a-z]+\b`: scan for the other side): a FIND over a complement, i.e. this op: FITS S10.
- [OPT-A] (the byte pick, memchr2/3, multi-byte search): memchr2/3 are kit FORMS of the k = 1 find over a 2-3 byte
  set: FITS S10 unchanged (the set is offered at every count, PR-1); the rare-byte pick is a choice of WHICH set,
  pcrec's start analysis, untouched here.
- [CAND-SPAN], [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD]: k >= 2 (above; P-3).
- [MEMFN-SKIPSWITCH], [OPT-SIMD], [OPT-SIMD-REVWALK], [VM-CLSMASK]: kit forms (SIMD layer, D210: secondary) of the same
  sites; FIT FU-1. [OPT-SIMD-REVWALK] and D13's warning both concern the REVERSE machine's skip: H7.
- [FREESTANDING] (a libc-free scalar replacement for memchr): a kit scalar form of S10's sites; FITS.
- [OPT-5-PERIODK], [EDGE-STAMP]: EDGE's own rows; untouched (S7).

UNLOCKS, each with its trigger:
- U-1: the hybrid prefilter's STAY skip on a run-to-end-of-line state becomes a byte search (lossread C4's first
  walk), by the row admitting a one-byte-EXIT form. Trigger: the row's first [OPT-NEG] form; witness: logparse on
  `t-hyb-logline-16k` (hand-worked: this build compiled w1 as a plain VM, C8, so the hybrid's state was not observed).
- U-2: the resumable find (ideas 2026-12-15) as a kit form of S10: REFUTED in scalar (flipspike); a SIMD-layer form is
  untested (D210: last lever). Trigger: the kit's SIMD stage.
- U-3: PRIMESYNC delegated through S10 (S15). Trigger: [PRIME-SPAN]'s schedule.
- NOT an unlock of this feature: lossread suggestion 3's second half ("a prefilter DFA that reaches a pure
  run-to-end-of-line state should stop walking"): that is an early hand-off at the hybrid/VM seam, [ENG-COMPOSE]'s
  HAND-OFF column and [PRIME-SPAN]'s owner link, not a class-run skip.

## Seams

| seam | writer | readers | facts down | facts up | new calls and their layer direction | text round trip |
|---|---|---|---|---|---|---|
| pcrec -> kit, the STAY site (MODULE seam, D146; contract memfn.h `MF_OP_SKIP`/`MF_H_ADVANCE`, integration.md §14.3, §15.7; binding tests site_manifest.tsv STAY, run_deleg_sites.sh C10, G2) | `stay_advance` via `pcrec_memfn_advance_site` | the kit's generic ADVANCE today; under R-54 its class-run site and skip-or-step row | TODAY: one SET term (STAY) per state pcrec CHOSE, opaque hooks. ADDED (FU-1, RM-1): the ELIGIBLE states (after pcrec's soundness declines) each with its STAY set; the range as values (cursor, subject, end, holdback, direction); the walker kind; the run bound (unbounded here). Stated in words, no verb about the kit's use: "state K's step leaves the machine in K exactly on the bytes of this set"; "a skip from K must not pass position n - 1 under a view" | NEW (FU-2): the ordered list of states the row chose (`REQ-OPEN R-54` for its carrier: an `mf_result` field read through `pcrec_memfn_defined`, or a reply record) | pcrec (gen) calls the kit's define and defined before it writes its tables: gen -> kit, a module call, as PF's define does today | THE FACTS: yes (sets, an enum, bounds). THE REPLY: today no trace record names a STAY statement (the sibling note); principle 9 asks for one (H10) |
| pcrec -> kit, EDGE, VMSPAN, VMSTRIDE (MODULE seam, same contract) | `edge_advance`, `vm_span_advance` | the kit's generic ADVANCE; R-54's forms | ADDED (FU-1): the range as values (`lim_` or `subject_length` STATED, not only spelled in `more`), the walker kind; `count`/`span_hi` as today (the {n,m} fact) | none | none new | as above |
| pcrec -> kit, the one-set FIND (PF, MLINE, LMHIT; MODULE seam, §15.7 "As BUILT", PR-1) | `find_site` (one) | the kit's PF rows (`pffind.c`) and generic FIND | UNCHANGED at k = 1: the set at every count, the range, holdback, `site_kind`, `on_miss`. Regime facts: `cand_ppm_*` is `MF_PPM_FULL` today (C14); whether a row needs a stated density is the kit's ask (`REQ-OPEN R-53`; D169: no subject-time choice) | the form's class (`mf_result.cls`, read today under the trace build only, `cand_asked_hold`) | none new | MFPICK/MFROUTED trace records exist for FIND |
| ir -> gen, the pure-stay answer (LAYER, one way) | dfa.c or emit_dfa.c's primitive (RM-A) | `pick_skip_states`' successor (the eligible-set statement), the STAY term, `emit_stay_table` | per-state stay sets | none | gen calls ir (down) | n/a |
| gen internal: the chosen list (`DfaForm.skip`) | `dfa_form_derive` (RM-1: from the kit's reply) | check (b), the table loop, the dispatch chain | - | - | none | n/a |

No layer back-flow is added: the reply is a module-seam fact consumed in the same emitter pass; no driver, opt or
facts reader. The scan-edge pass (opt) keeps reading machine facts only; its soundness rests on pcrec's eligibility
declines, which RM-1 keeps pcrec's (S17).

## What is deleted

- RM-A (with the sibling note's RM-5): the inline pure-stay tests (row 52's list).
- RM-1: `pick_skip_states`' CHOICE half; the 192-of-256 constant and the greedy order leave pcrec (into the kit's
  row, labelled with their evidence or "unmeasured default"); the scanedge.c comments that cite a chooser.
- RM-2: two method claims in pcrec's emitted comments; the spec value text that names the table walk.
- FU-1: the "descriptive only" clause of `PcrecAdvance`; the implicit "NULL subject" on STAY/EDGE.
- At P-1's event: the per-arm compare chain and the 4-arm cap. At P-3's event: the second FIND describer.
- PREVENTED by the shape: a second finder for the class-run skip (R-54 composes R-53 k = 1 kit-side); a pcrec
  `memchr2`/`memchr3` row or stamp beside `memchr`/`byte-class` (S12: the method is the kit's reply); a per-consumer
  skip site for E, [OPT-NEG], [OPT-3-RUNEND] or [PRIME-SPAN] (each is an admission or a form of one site).

## What the design step must decide

- H1 (S1, S2, S13; FU-2). THE REPLY'S SHAPE. One plan per (machine, direction) over the eligible states (the kit sees
  them all, so "the best 4" is reproducible) or one verdict per state (then something must still order and cap them).
  WHERE THE 4-ARM BUDGET LIVES until P-1: it is pcrec's dispatch cost (scanedge.c's own reading, C12), so the leaning
  is a pcrec-stated budget the row reads (a `limits.def` row like `PCREC_MAX_SCAN_EDGES`, labelled an unmeasured
  default; a limits row is caller-listed, so its spec hunk rides it, D80), not a constant inside the kit's row. Whether
  pcrec applies the soundness declines and sends only eligible states (the leaning: they are pcrec's proofs, D11/M6.2
  wave B/[OPT-5]) or states them as facts per state.
- H2 (S5, S6, S8, S7, S14; FU-1). WHICH RANGE VALUES the ADVANCE statement carries and how the kit may test the set
  itself: widen ADVANCE (state `s`, an end expression, `end_back`, keep the hooks for pcrec-spelled forms), or spell
  the class-run site as SKIP/ASSIGN through `PcrecFind`'s frame (in the vocabulary today, S14) so one describer
  serves FIND and SKIP. The walker kind's home: an `mf_site_kind` row (A-KIND) or its own fact. Each new field's
  "unstated" value and its refusal (No silent defaults).
- H3 (S3; P-1). Only when the row admits a fifth state: the one stop predicate for skip states and scan edges, the
  state renumbering it needs (edges already occupy the top rows), and the readers that assume skip states and edge
  heads are disjoint (check (b), scanedge.c precondition text).
- H4 (S10, S11; P-3). k >= 2: the describer's term array, the fact source ([CAND-SPAN]), and the kit's fold of
  [MEMFN-PAIRSTOP]/[MEMFN-PAIRSIMD].
- H5 (S12; RM-2). Which kit form change first makes the PF comments and the `"byte-class"` spec value false, and the
  pins and spec section it moves.
- H6 (all). THE D186 KIND AND THE EVIDENCE. RM-1 is no choice change. Every admission is a CHOICE change with
  per-regime evidence, scalar layer first (D210), under `flip-recovery-bar` (a losing regime goes to the owner before
  any narrowing). Regimes from the record: short non-periodic runs (opt3 §3's "skips only the 2nd..nth byte",
  [OPT-3-RUNEND]'s 2-6 byte runs), long runs (opt3 §4's ~32-byte crossover is a SIMD figure), the flipspike K1 cells,
  lossread C4's 16 KiB line, rare and dense starts for k = 1 (C1's no-hit `t-1m` and quoted's `t-1m`), a random-like
  subject (D186 add. 2); the fail-fast census's run-length histograms per consumer ([CLASS-RUN-SKIP] next step).
- H7 (S5, the reverse machine). D13's warning ("measure the REVERSE machine specifically") binds any admission on the
  reverse machine; a reverse byte search has no ISO C function (`memrchr` is a GNU extension): the kit's scalar form.
- H8 (C1's limit). lossread C1's two cells are SIMD-shaped (high-byte-run: vectorscan x11.1, jit x1.01; quoted: jit
  x4.0, a two-byte SIMD search); a scalar form that cannot close them is reported as such (R-53's D210 amendment).
- H9 (flags). A deny for the row (D195: only if it can be slower on real input; a kit bit is a pcrec.h bit, row 47;
  the sibling note's `flip-flag-budget` is the open owner question that covers it).
- H10 (principle 9). A trace record for the STAY statement and its reply (none today), so the choice is listable
  (rule "Decisions are declared tables": observable).

## Disagreements with flipcand_arch.md (for main)

Per R1, LISTED, not resolved (pcrec's facts are main's, D157). Each names both texts at T.

- DIS-1, THE FORM OF THE STAY FACT. flipcand Seams (STAY row): "STAY/EXIT per ELIGIBLE state ..., as a 256-entry table
  and a short byte list where |EXIT| <= 3" (R-54's wording). This note: the STAY set ONCE; EXIT and the short list are
  the kit's derivations (D187, END STATE). Put to the owner as `exit-set-form`; whichever answer, both notes then read
  the same.
- DIS-2, A NEW CALL ON THE STAY SEAM. flipcand Seams (STAY row), "new calls": "none new (gen states facts; the kit
  renders)"; its own A-PLAN reading says the row FIRES ("the kit's planning face takes the skip-or-step row"). This
  note: the reply must be known BEFORE pcrec writes the stay tables and the dispatch chain, so the site is asked
  through a define-then-read pair (`pcrec_memfn_define` / `pcrec_memfn_defined`, PF's precedent) rather than the
  one-call door: one new call pattern for this site (gen -> kit, down). Whether that is "a new call" is main's to rule.
- DIS-3, WHO OWNS THE 4-STATE BUDGET. flipcand H12 lists "the 4-state cap's readers (`skip[4]`, `nskip`) once the
  choice is the kit's" (the cap read as part of the choice that moves). This note (S3, H1): the cap is pcrec's
  per-step DISPATCH cost (scanedge.c's own reading, C12), so pcrec states it as a budget the kit's row reads, and only
  the order-and-threshold rule moves; P-1 removes the cost. Main rules which reading the delegation unit builds.

## Open questions for the owner

Grepped first: the answered lists of the accepted sibling note (flipcand_arch.md: `flip-recovery-bar` RULED;
`flip-verify-home`, `flip-flag-budget` OPEN there, not re-asked here), decisions.md (D186, D187, D210), the plan rows'
`ruling:` lines. Both questions below are CONFIRMs: the record already answers them.

- `exit-set-form` (CONFIRM). THE QUESTION, in plain words: R-54 asks pcrec to send each stay set twice, as the full
  256-byte table AND as a short list of its exit bytes when there are at most three. Your D187 (2026-11-04) says a
  position crosses the seam once, as a set, and any shorter form is derived by whoever wants it. Confirm that pcrec
  sends the stay set only and the kit derives the exit list? TODAY: the STAY site sends one 256-entry set per state
  (`pcrec_memfn_term_set`), nothing else (C5). EXAMPLE (hand-worked): `(.*)$`'s run state stays on every byte but
  `\n`; pcrec sends that set; the kit computes the exit set {`\n`} (one byte) and may render a byte search. RECORDS:
  D187 and its addendum 1 ("lossy cubes are a reader's method, never a second shape"); R-54's fact list; D157.
  LEANING: confirm D187 (set only); the manager amends R-54's wording. CONSEQUENCE of the other answer: a second
  stated shape per position, and a check that the two agree.
- `prime-span-in-unit` (CONFIRM). THE QUESTION: your 2026-12-15 `negspan-design` starts the kit on spans "for this
  unit"; [CLASS-RUN-SKIP] lists [PRIME-SPAN] as one of its instances, but your 2026-12-09 ruling keeps [PRIME-SPAN]
  UNSCHEDULED with "the general case and a census" first. Confirm that [PRIME-SPAN] stays as ruled (no wiring in this
  unit; its census first), while this note only shows its shape fits? TODAY: the priming walk's sync scan is pcrec's
  own inline loop, `while (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;` (C8 w6), a
  pending manifest row PRIMESYNC "unscheduled" (C9). EXAMPLE: `(?<!x{300})c+` on a 300-byte `x` run (the row's own
  witness, x2.1-2.6 vs the VM). RECORDS: [PRIME-SPAN] (owner 2026-12-09), R-54 ("the rest of [SPAN-ISEL] stays
  unscheduled"), [CLASS-RUN-SKIP]'s refs. LEANING: confirm: [PRIME-SPAN] stays unscheduled; when taken it is a
  DELEG_SITES row through S10's describer (S15), not a new mechanism.

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT to the design (H6, H7, H8): throughput per regime (short non-periodic runs, long runs,
   rare and dense starts, the bench cells named), scalar layer first, Linux timing (memfn/NOTES.md: Linux verdicts
   only); a regime that flips a row's verdict is the row's condition, discussed with the owner before narrowing. This
   note measured nothing timed: 9 single compiles at T on the Mac (C8), for shapes only.
2. Independent control: RELEVANT. RM-A, RM-1, FU-1: byte identity of today's artifacts (emit_sweep at both bases) is the
   control, and the stay table itself is the soundness control (a skip the table does not license is a wrong answer
   the answer differential sees). The kit's forms: G2 against the scalar byte loop and a generated predicate space
   (memfn/NOTES.md). The census populations (H6) are counted by a script, never by name (K35).
3. What moves when data is regenerated: the kit row's condition constants (today's 192 and 4) become the kit's
   measured or labelled data (its abi rule, D207: a regenerated value that moves a byte is an abi event); the census
   moves with the corpus. Nothing in this note is a pin.

## Appendix: declared-table census of the touched files (at T)

Command (C17), per file, for src/gen/emit_dfa.c, src/gen/emit_vm.c, src/gen/memfn_sites.c, src/gen/memfn_sites.h,
src/gen/memfn_sites.def, src/opt/scanedge.c, src/ir/dfa.c, src/gen/clskit.c, src/gen/vm_stmt.c:
`GS FILE | grep -n -E '^\s*(static\s+(const\s+)?|const\s+)[A-Za-z_][A-Za-z0-9_ \*]*\b[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\](\[[^]]*\])*\s*=|^\s*\}\s*[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\]\s*='`
plus a broad pass for multi-word element types, uppercase names and non-static const locals. Hits: emit_dfa.c 19
(5 function-local), emit_vm.c 23 (14 function-local listing scratch), memfn_sites.c 7, clskit.c 6, ir/dfa.c 11 (3
local), vm_stmt.c 1, memfn_sites.h 0, memfn_sites.def 0 (X-macro rows), scanedge.c 0. Readers checked for a gating
`strcmp` or loop: only `cand_rows[]` has a `strcmp` reader (a self-check of two rows' `.axis`). Classed (HOME = the
feature adds a row, column, member or fact; READER = it reads what the feature changes; SIBLING = same decision family,
untouched; - = unrelated):

| table | file:line | class |
|---|---|---|
| `pcrec_deleg_sites[DELEG_NSITES]` (memfn_sites.def's 12 `DELEG_SITE` rows) | memfn_sites.c:26 | HOME: STAY (RM-1, FU-1), VMSPAN/VMSTRIDE/EDGE (FU-1); PF/MLINE/LMHIT (R-53 k = 1, unchanged rows); S14's conditional `handoffs` bit; COVER (P-3); a PRIMESYNC row at its own event (S15) |
| `site_kinds[]` | emit_dfa.c:1486 | HOME, CONDITIONAL (S13: walker-kind rows) |
| `cand_rows[]` (NEXT rows `memchr`, `byte-class`, `-bounded`, `first-*`) | emit_dfa.c:11642 | READER (S12: the rows' comments, RM-2); no row added |
| `find_table_tag[PCREC_FIND_NTABLE]` | emit_dfa.c:7643 | SIBLING (the FIND tables' names; unchanged at k = 1) |
| `dfa_edges[]` | emit_dfa.c:14137 | SIBLING (scan edge vs table walk; S7, P-1's other half) |
| `dfa_reprs[]`, `dfa_views[]`, `dfa_seeds[]`, `dfa_accs[]` | emit_dfa.c:6784, 6903, 7292, 7532 | READER: `dfa_views[]` (the view bound a skip respects, the holdback fact), `dfa_accs[]` (the accept store at a skipped state); `dfa_reprs[]` (`cell_of`, the dispatch compare's value) READER under P-1 only; `dfa_seeds[]` SIBLING (E's seed states, the sibling note's) |
| `next_keys[NK_N]`, `cand_nodes[]`, `pick_kind_name[]`, `cand_absent[]`, `revend_forms[]`, `acc_value_kinds[]`, locals `ins[]`, `machines[]`, `always_built[3]`, `vmh[]`, `hand[3]` | emit_dfa.c | - (`pick_kind_name[]` prints `MF_SK_*` names: READER if S13 adds a kind) |
| `vm_rung_bit/kindname`, `vm_strat_*`, `vm_prune_*` | emit_vm.c:333-381 | SIBLING (the cursor rung family; S9 AS-IS) |
| `vm_ctx_forms[]`, `vm_revdet_slot_desc`, `vm_reseed_cal[2]`, listing locals | emit_vm.c | - |
| `akind_state_map[]`, `akind_*_name[]`, `routed_kind_name[]`, `stmt_entry_name[]` | memfn_sites.c:272-841 | READER: `routed_kind_name[]` (prints `MF_SK_*` in MFROUTED) if S13 adds a kind; the rest - |
| `ROWS[CLSR_NROWS]` (T4) | clskit.c:581 | READER: the member spelling pcrec keeps for ADVANCE sites whose form pastes it (D139 item 2); a kit search form does not ask it |
| `TAB_ROWS[]`, `LEAF[]`, `TABLE_COST[]`, `DENY_FLAG[]`, `FORM_NAMES[]` | clskit.c | SIBLING (`TAB_ROWS` chooses the VM member's table representation) / - |
| `vm_kind_rows[VK__COUNT]` | vm_stmt.c:694 | SIBLING (the VM span statement's record kinds, `VK_SPAN`: roadmap A-SKIP's prerequisite) |
| `prime_walk_rows[]`, `prime_machine[2]` | dfa.c:1807, 1740 | SIBLING (S15: the priming walk's shapes; [PRIME-SPAN]'s competing home, eng_compose_arch.md) |
| `decline_rows[PCREC_DSITE_N]`, `ctx_rows[]`, `decline_kinds[DK_N]`, `chk_resolve`, `acc_admit`, `build_kinds[]`, locals | dfa.c | - |
| scanedge.c, memfn_sites.h | - | no declared tables (memfn_sites.h declares the enums `DelegBudget`, `DelegEntry`, `PcrecFindTable` and the records `PcrecFind`, `PcrecAdvance`: S6, S10) |

DELEG_SITE rows (12, C4): STAY = HOME (RM-1, FU-1, FU-2); EDGE, VMSPAN, VMSTRIDE = HOME of FU-1's facts; PF, MLINE,
LMHIT = HOME of R-53 k = 1 (rows unchanged); COVER = HOME at P-3; OFS, PRE = SIBLINGS (k-term FIND / ALL_PRESENT);
VMRUN, N7 = -. MF_OP_* (5): FIND, SKIP = HOME; VERIFY, ALL_PRESENT, MISMATCH = -. MF_H_* (7): ADVANCE, ASSIGN = HOME
(S14's choice between them is H2); RETURN = SIBLING (OFS); ON_MISS, ON_CAND, BOOL, ON_DIFF = -. MF_SK_* (7): HOME,
CONDITIONAL (S13). The kit's `vocab[]` (15 rows, compose.c:1664-1680): SKIP/ADVANCE and SKIP/ASSIGN = HOME; FIND/ASSIGN
= HOME (k = 1); the rest -.
