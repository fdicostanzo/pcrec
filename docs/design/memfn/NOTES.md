# docs/design/memfn — notes

History and full summaries moved out of CLAUDE.md (orientation only, 12 KB limit; 2026-11-10).

## Full index entries

- `window_site.md` — the UNIFIED WINDOW SITE design, rev 3.3 ACCEPTED 2026-10-24 (the S3 build; Goal 2's per-call layout allowance, the D176 known gaps), over rev 3.2 (D172; panels r2 and 2026-10-22-r1 + job 581 + verification critic V1-V7 + main's agreement notes 1-7 applied; design only, Frank's conditional build go): pcrec states spans (start, sets, required core, verify), an unordered set of alternatives each with its ENTRY fact (parked/reseed), and frequencies, never a plan; a two-phase ask (decision reply read by pcrec's NEXT rows and the OFFSETS stamp, then text); one row family (stop with adoption as one least-cost choice + the 2x MARGIN row, find form, verify plan incl. C-pin, resume incl. the PROVISIONAL Horspool row D-hors, frame; generic floor) carrying prefix_k's rules exactly over pcrec's byte-rate, its constants as a data table with box and basis; S1+S2 one branch of six commits (zero movers, one MF_SITE_ABI event), then S3 (REPORT routed + D-hors, judged on the scalar layer against DEF with every slower cell named and capped, SIMD-on reported); the reply owns the run pin and carries a RE-SEED bit; Appendix A is the S2 request text.
- `span_pick.md` — the kit's ONE "find the span" choice mechanism (PROPOSED rev 5.2, lane spanpick52, 2026-11-03: rev 5.1 plus the r2 diff check's C1-C8 (purity harness interleaving defines, census by name, 1g readers, ratchet deltas R20-R27); rev 5.1 = rev 5 plus review 2026-11-03 r2's ruled text fixes; the text the stage-1 build follows; design only): six question tables shared by every scenario, frame and method kept at text time through stage 1, today's plan as the default and the INCUMBENT of every priced comparison, ONE plan out with its trace; stage 1 = A-PLAN's first step as units 1a-1g (landing order 1a, 1f, 1g, 1b-1e; 1g takes the provenance off the seam); stage 2 (scalar and SIMD-form cards, `zen4-grid3`) follows directly; stage 3 = priced rows only, priced under ONE rate model per compile by a first-match rate-source table (`--analysis` bundle for the encoding, else the default prior for the encoding, else NONE = rules only), a departure only for the cheapest candidate beating the incumbent beyond measured noise; robustness measured by each row's regimes (a random-like one required); smp20 `(?i)x/1234` a WATCHED witness, blind "consistent with the default", with a text-like bundle '/' or '4'; a with-data compile never loses to blind on its bundle's subject kind; `span_pick/` — recount, pricing and witness instruments (own CLAUDE.md).
- `span_cards.md` — span_pick STAGE 2's design of record (PROPOSED rev 1.5, lane s2rev15, 2026-11-07: the second window's rulings, §R1.5: the fused-compare bound, the est commit, r_max measured; plus review r11's fixes, lane s2c15fix, §R1.5's r11 table, `[rev1.5 r11-<id>]`; over rev 1.4, §R1.4, and rev 1.3, lane s2c, 2026-11-06: review r7's READY-1..9 text fixes over rev 1.2 (s2rev12, after re-check r6 as ruled), plus code review r9's text (lane s2cfix, `[rev1.3 r9-<id>]`); read §R1.3, then §R1.2 first): the `kit-grid@3` scalar cards (`find_byte` with the unit `kit.find_byte.walk`, `find_hit` per density, `verify_cmp`, `enter`); row 1 prices the scalar layer, the SIMD `#if` arms the INTERIM; S2g (vrun) HELD until [XARCH-DEV]'s go; placement drawn per launch, seeded with the run id, a fixed control executable; the estimator and gates as `measures.md`'s new sections 3.4-3.5 (cells with `events`, a delta row's base named in its cells' ids, the NULL rule over the trimmed six, drift in standard errors, one first-match outcome table); a kit-side RUN RECORD for the floor, J1 and never-ran jobs; rows record `kit:form.<id>=<hash>` deps; set FORMAT 2 (noise and `class` in the digest; S2a, unchanged by rev 1.2); the embed cell-less; z = 3.0 in one kit policy table; census0 replaces smp20; DEFAULTS flips at S2e (R-35 (c)); units S2a-S2f + S2g. `span_cards/` — its drills (own CLAUDE.md).

## r45_reply.md (the full index line, moved out of CLAUDE.md by lane formsfixg, 2026-11-17; size limit)

- `r45_reply.md` — the kit's reply DRAFT to R-45, rev 10 (lane formsfixg, 2026-11-17, applying re-check r38: the twin term per pattern, launches in rounds, the class drill, the identity reach per source; over rev 9, lane formsfixe, applying re-check r37: the floor's twin term and the agreement gate over I's pools, the pool record and reach refusals; over rev 8, lane formsfixc, applying re-check r36 + rulings R1: per-(regime, layer) floor, I's reading pooled over arms with I's measured text, the shipped head must have won, CHOSEN top = largest R0 survivor, R3 over moving classes; over rev 7, lane formsfixa, applying code round r35: the floor sized to the rule's comparison count, bimodality defined, C3 at h*, gate fails are R0 and a void ships the largest R0-surviving head, the re-run step, the kit's regime approximations void by method, the identity census from the sweep; over rev 6 (lane r45f, 2026-11-16, applying review r25: mover predicate in the segmenter's terms (per-offset meet across spans, `\w{32}\B` witness, new `MFWSTMT` record for main), a void cell forces h* 64, identity check over every predicted mover, bench lever reader in the regimes fallback); over rev 5 (r45e, main's check r45read: dominance-cycle clause ruled, R1 over every §11.4 regime, all questions RULED, plan A of record), rev 4 (r45d, r23: dominance step, grid-top 64 CHOSEN), rev 3 (r45c, r22), rev 2 (r45b, r20) and rev 1 (r45); design only): span carrier to 4095 on every window span (arrays out of the seam structs; counted proof and plan lists in CALLER-supplied storage, `mf_rows`/`mf_rows_need`, the cover ask at the ceiling so B5 sees every over-read; three declared kit refusals; rows only for proving classes), `MF_MAX_TERM`/`MF_WMAX_SPAN` decoupled, forms I/L/H over the existing segmenter, default H(h*) from finite heads (dominated heads dropped, then largest among equals; all-inline the dial's reference), a test-only head lever with an identity check, the night order and cover_cap edits for main, plan A (forms now) RULED with its fallback, near-miss skip on a trigger (D77), one `MF_SITE_ABI` + `MF_CLASS_V` event; nothing open.

## CLAUDE.md before the D209 reshape (moved verbatim by lane neonk5, 2026-12-11; title line dropped, headings demoted one level)

`[MEMFN]` (docs/dev/plan.md, opened by Frank 2026-10-04): byte search/compare
kernels pcrec EMITS into its self-contained generated C. Ruled 2026-10-05
(D146, D147, Q35/Q36): the kit is pcrec-memory-functions, in-tree at
`memfn/` (own CLAUDE.md, journal, request ledger); THIS directory is its
DESIGN record. Design notes here are revision-stamped; each revision names
the section to read first (a `§R<rev>` table mapping changes/rulings/panel
finding ids to sections).

### Standing rules

- Maintenance: update this file when files are added/removed or change roles
  (and keep the current-revision line of a note in step with the note: stale
  rev lines were a panel finding, r5 B10).
- Design only: nothing here touches pcrec's emission (D91); probes are built
  into `build/memfn_probe/` (gitignored), never by pcrec's make.
- pcrec -> kit carries FACTS only (D157); delegation D146, layers D147
  (scalar arms are the live scalar layer; SIMD must beat the CURRENT scalar;
  SIMD switch `-fmemfn-simd` OFF by default; kit options via `--memfn=`).
- Mac numbers in probe transcripts are directional only (D144 add. 1);
  official SIMD verdicts are pcrec-bench runs on the targeted box (D144 add. 4).
- Changed text in a revision is marked (`[rev2]`, `[rev3]`, `[rev4]`,
  `[r9]`, `[r1 <id>]`...) and every panel finding id is dispositioned by id.
- Each subdirectory below has its own CLAUDE.md.

### Files

- `requirements.md` — R1: function menu F1-F13, binding-form criterion,
  requirements RB-*, non-functional N-*, rubric, questions.
- `survey.md` — R2: 21 projects scored against the rubric; per-F verdicts.
- `isa_selection.md` — R1b: dynamic vs declared-ISA selection options, stamps.
- `isa_evaluation.md` — R1c: approaches x use cases matrix, deployment table.
- `integration.md` — R1d, revs 1-4.9: inventory of pcrec's scan/verify/classify
  first-match tables (T1-T9, N1-N7), the kit boundary, the site contract
  (rev 3 delegation; rev 4 EXPR/STMT/FUNC forms; 4.2 layers; 4.3-4.8 rulings;
  4.9 SIMD layer design pass: floor rule, per-row acceptance, D155).
- `twins.md` — tailored-vs-generic kernel measurement (D77); evidence in
  `probes/twins/`, `probes/out/twins/`.
- `linux_results.md` — Linux x86 results for the owed questions (lane lxread).
- `probes/` — measured probes (`callcost.c`, `isacost.c`, `isanote`,
  `fmvdarwin`, `linux_run.sh`, survey harness `survey_*`, `probes.mk`,
  `r17/`, `rowcon/`); `probes/out/` archived transcripts with provenance
  headers (`probes/out/linux/`, `probes/lxrun/`).
- `regime_eval.md` — [REGIME-EVAL] replay evaluator for the knowledge-filtered
  regime table (revs 1-2.4; evaluator-params kind in
  `regime_eval/regime-eval.evaluator-params.tsv`, [KNOW-SRC]).
- `regime_eval/` — in-sample replay prototype and rev 2.2 instruments (own CLAUDE.md).
- `setfind.md` — R-17 revs 2-2.3: small-set FIND as the degenerate window
  search; stateful `pf_terms_mask` form; shared per-width helper blocks.
- `setfind_bench_request.md` — bench request DRAFT gating R17-b (relayed
  I-148); `setfind_bench_corrigendum_I148.md` — its gate-rule corrigendum.
- `window_search_game.md` + `window_search_game/` — D161 "search for the
  window" gamed out (counts only; own CLAUDE.md).
- `r17b_prime.md` — R17-b' candidate-finder table `fd_rows[]` design, revs
  1-4.1 (rev 4.1 per Frank's Q-R17P-26/27); `r17b_prime/` — its
  compile-only instruments (own CLAUDE.md).
- `window_contract.md` — D161 contract note, revs 1-3.1 (site/spans/stream
  reply, analysis object, the span slice's fact (deleted by [COVER-CAP]
  stage 1), E-1 build step);
  `window_contract_rev3/`, `window_contract_rev31/` — evidence dirs (own CLAUDE.md).
- `row_contracts.md` — [MEMFN-ROWCON] first-match table mechanism exported by
  the kit (`fields.def`, `honours` allowlists, reach counters); evidence in
  `probes/rowcon/`.
- `NOTES.md` — history and full summaries moved out of this index.
- `window_site.md` — the UNIFIED WINDOW SITE design (rev 3.3 ACCEPTED 2026-10-24, D172/D176): pcrec states spans, alternatives and frequencies, never a plan; a two-phase ask; one row family carrying prefix_k's rules. Revision history and the full summary: NOTES.md.
- `vrun_bench_request.md` — bench request DRAFT (lane vrunreqd, 2026-11-02): the official verdict on the built vrun SIMD family (14 CANDIDATE lines), arms, gate rule, the known pc16 and sp/n04/v17 questions; job 640 predates D172 S3.
- `pricing_requirements.md` — STRATEGY PRICING requirements, draft rev 1 (2026-10-31; placement HELD for the bake-off, Frank's survey -> requirements -> design -> critics order): goals G1-G5, the front-end/back-end/kit split and the seam rule, couplings, one unit and no free parameters, measurement and regret validation, the multi-variable guard, the backend-only trace; open questions O1-O5. Input: `docs/dev/lanes/pricesurvey_report.md`.
- `units_inventory.md` — the kit's BASIC-UNITS INVENTORY under D186 (TRIAL; lane unitinv, 2026-11-02; an inventory, not a design or build go): units and their implementations, choice questions and their rows with evidence, what fits neither kind, duplicates to unify (smp20 A-model vs A-mass first), pcrec-side findings.
- `span_pick.md` — the kit's ONE "find the span" choice mechanism (rev 5.2, 2026-11-03): six question tables shared by every scenario, today's plan the incumbent; stage 1 units 1a-1g, stage 2 cards, stage 3 priced rows. `span_pick/` — its instruments (own CLAUDE.md). Full summary: NOTES.md.
- `span_cards.md` — span_pick STAGE 2's design of record (rev 1.5, 2026-11-07): the `kit-grid@3` scalar cards, the estimator and gates (measures.md 3.4-3.5), the run record, units S2a-S2g. `span_cards/` — its drills (own CLAUDE.md). Revision history: NOTES.md.
- `span_runs_sheet.md` — R-38's INTERFACE SHEET (rev 1, lane r38s1, 2026-11-09, applying review 2026-11-09 r2 r38s as ruled; design only): the necessary run as ONE uncut presence span in set form; the reply (scan + verified extent, one decision) rides `mf_ask`'s class at pre-check SITE construction in src/gen (no new entry); the earned skip is pcrec's on SUFFICIENT + OUTPUTS-DETERMINED; signed `omin`/`head_max` (position-0 K); controls C1-C4 with reaching witnesses; units K38-1, K38-2a (G2 presence family), K38-2 (one MF_SITE_ABI event + a pcrec abi event), K38-3; §6 Q1-Q6 RULED, Q7 open.
- `part_d.md` — the kit's answer to R-38 Part D (rev 4, lane pdrev4, 2026-11-12, applying re-check review 2026-11-12 r3 memfn-partd3 as ruled (FIX-1 joint: the shadow's `dominated`/`rdom` retire too, [SHADOW-TABLE]), over revs 3 (r2) and 2 (r1); design only): run positions of 1-128 members; scan findable-only; the derived run part a DIRECT TRANSLATION of the reply (wide positions SET terms by `kit_set_test`, a scoped ofsskip admission); R on window sites BY ROLE (one `MF_SITE_ABI` event); a stated decline after P2 (a no-scan run is run-less in P2), REQUIRED runs verified scan-less (K66) by the `fn-every-pos` body (own UNMEASURED card); one `MF_CLASS_V` event; units D0-D3 (D3's record `run_part_terms`); pcrec-side facts for stage 3 (§9).
- `target_seam.md` — the per-target code path seam (PROPOSED rev 1, lane xarchrev1, 2026-11-07, applying review 2026-11-07-r1-xarch; design only, [XARCH-DEV]): pcrec's one target table (family rows with an `#error` guard, target rows with additive region attributes), the list as the single axis (`-fmemfn-simd` = the family's default list), one kit art per (part, target) with `family && needs ⊆ features` admission and no `#if`, `<prefix>__<target>` stems, a CPU variant as a compound part with the elision fact and a per-call probe; default `{generic}` = today's bytes; the first size measurement and benefit trigger.
- `target_seam_units.md` — the target seam's BUILD as ordered units (rev 1, lane xarch1, 2026-11-07, under the [XARCH-DEV] go and the lane's R3/R4: pcrec carries NO CPU knowledge, targets are opaque tokens, the target table is the kit's, tokens parsed by the kit at option parse): cite check at main; K0 (kit table, FIRST) -> P1 (pcrec structure, 0 bytes) -> U2+U3 (kit `#if`-free admission + pcrec places the kit's region/guard text, one landing) -> K2 -> U4 -> M1 -> U5 (HELD); spec hunks, requirement amendments, the superseding D146 addendum draft; rev 0's withdrawn U1 measurements.
- `plan_frame.md` — span_pick unit 3.0, "the plan takes the frame" (PROPOSED rev 2.2, lane u30d4, 2026-11-07: review r13 as ruled (R1 narrow agreement, R2 `stop_test`); over rev 2.1 (u30d3, Q13), rev 2 (u30d2, r12), rev 1, rev 0; read §R2.2 first; design only): the phase-1 ask states its NEXT rows' frame plus hooks and an `mf_wcall` call kind; the find-then-verify plan is the triple (search, candidate stream RESTART/MASK/SHIFT, check), each a fact table, one stream rule (Table S; ST-many a named refusal); the reply gains frame row, method, search, stream, fused (an enum), per-position and stop test kinds (SIMD rungs NOT listed: §2.3's gap, plan row RUNG-LIST); the asker fact retires into one search renderer table keyed by T-FRAME ids, Table B splits into skeleton, search, stream and check rows (zero movers); units 3.0a (kit-only, what the define renders) and 3.0b (seam plus pcrec asks, one MF_SITE_ABI event, a D27 seam author); row 1 waits for the inline one-member finder.
- `r45_reply.md` — the kit's reply DRAFT to R-45, rev 11 (lane formsfixi, 2026-11-17, applying re-check r39: layout twins for the exe level, reading B, one owed list; revs 1-10 and the draft's full summary: NOTES.md "r45_reply.md"; design only): span carrier to 4095 on every window span, forms I/L/H with the default H(h*) from the cards' rule, a test-only head lever with an identity check, the night order and cover_cap edits for main, plan A (forms now) RULED with its fallback, one `MF_SITE_ABI` + `MF_CLASS_V` event; nothing open.
- `block_span.md` — R-47/D201 design (rev 4.1, lane bsu1, 2026-11-21: review r71 applied over rev 4 (r69); U1 being built, U2 onward waits on owner question `scalar-check-cut`, which replaced `wrap-differs`): 710's vector span as rows of one span-form table (D-hors 16..1000, R7w 24..64, C-own) with a stretch list stored once, ofsskip's selector writer lifted, deny `span-vector`, SIMD-off census (no timing), card C6 (CANDIDATE until every bench box), SPAN-SEED as a committed `.rxt`, C18 amendment drilled at B 16/32, identity-gate mask drilled (M1-M9), the abi package, movers.
- `window_split.md` — the window family SPLIT design (rev 2.1, lane wsplitd3, 2026-11-24: review r98 applied (gates green at the base on the Mac, binders.py's per-commit population with floors, drilled; `kit_run_set`/`kit_run_at` to kit_pos.c); rev 2 lane wsplitd2 (r95); rev 1 lane wsplitd; ARV-9/16/5 + ARV-7's leaf of `memfn/docs/arch_review_2026-11.md`, owner's one-table-one-file rule D204; design only): 22 small files (19 `window_*.c`, `kit_pos.c`, `kit_pick.c`, `kit_kb.c`) + the private header `window.h`, ASSEMBLED by a committed assembler and compiled (`gcc-16 -fsyntax-only`, 82/82 with and without MF_TRACE); accessors, commit order C0-U24 with derived re-point lists, binder re-aim table, gates by box and plant. `window_split/` — its assembler and census instruments (own CLAUDE.md).
- `neon_v.md` — R-48 NEON V design (PROPOSED rev 2.2, lane neonvd4, r214 applied; earlier r212, r209): bitmap tbl block, V level table + deny column, N0-N4 + P1, c6n clauses, N0 cell drilled; `neon_v/` its probes and drills.
- `walk_vs_v1_record.md` — the CLOSED record of the set-FIND form question (2026-10-21): walk vs V1, flattening, M64, the adaptive loop; measurements, sizes, Frank's ruling (the walk when the subject is unknown), what not to retry and when to re-open. Read it before proposing a non-walk default.

### Pointers

D91, D144, D146, D147 (+ addenda), D155, D157, D161-D169; `memfn/CLAUDE.md`,
`memfn/docs/requests.md` / `responses.md`; panel records under
`docs/dev/reviews/` (`2026-10-05-r3-*`, `r5-*`, `2026-10-08-r9-*`,
`2026-10-12-r4-*`, `2026-10-14-r1-*`, `2026-10-16-r1-memfn-r17bp.md`);
lane reports under `docs/dev/lanes/`.

History (long narrative, dated notes, measurements, per-lane records; not auto-injected): docs/dev/history/claude_md/docs__design__memfn.md
