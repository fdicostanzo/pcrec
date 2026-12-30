# docs/design/memfn/ — the [MEMFN] memory-functions kit's design record

The DESIGN record of pcrec-memory-functions (the in-tree kit at `memfn/`, D146/D147): revision-stamped design notes, their probes and drills. Design only (D91).

Editing here: read NOTES.md first (standing rules, the full index lines, history and pointers).

## Files

- `NOTES.md` — standing rules, full index entries, history and pointers moved out of this guide.
- `requirements.md` — R1: function menu F1-F13, binding-form criterion, requirements, rubric.
- `survey.md` — R2: 21 projects scored against the rubric; per-F verdicts.
- `isa_selection.md` — R1b: dynamic vs declared-ISA selection options, stamps.
- `isa_evaluation.md` — R1c: approaches x use cases matrix, deployment table.
- `integration.md` — R1d (revs 1-4.9): pcrec's scan/verify/classify inventory, the kit boundary, the site contract.
- `twins.md` — tailored-vs-generic kernel measurement (D77).
- `linux_results.md` — Linux x86 results for the owed questions (lane lxread).
- `probes/` — measured probes and archived transcripts with provenance headers.
- `regime_eval.md` — [REGIME-EVAL] replay evaluator for the knowledge-filtered regime table.
- `regime_eval/` — its in-sample replay prototype and instruments (own CLAUDE.md).
- `setfind.md` — R-17: small-set FIND as the degenerate window search.
- `setfind_bench_request.md` — bench request DRAFT gating R17-b (relayed I-148).
- `setfind_bench_corrigendum_I148.md` — that request's gate-rule corrigendum.
- `window_search_game.md` — D161 "search for the window" gamed out (counts only).
- `window_search_game/` — its instruments (own CLAUDE.md).
- `r17b_prime.md` — R17-b' candidate-finder table `fd_rows[]` design.
- `r17b_prime/` — its compile-only instruments (own CLAUDE.md).
- `window_contract.md` — D161 contract note (site/spans/stream reply, analysis object).
- `window_contract_rev3/` — window_contract rev 3 evidence (own CLAUDE.md).
- `window_contract_rev31/` — window_contract rev 3.1 evidence (own CLAUDE.md).
- `row_contracts.md` — [MEMFN-ROWCON] first-match table mechanism exported by the kit.
- `window_site.md` — the UNIFIED WINDOW SITE design (rev 3.3 ACCEPTED, D172/D176).
- `vrun_bench_request.md` — bench request DRAFT: the official verdict on the vrun SIMD family.
- `pricing_requirements.md` — STRATEGY PRICING requirements, draft rev 1 (placement HELD).
- `units_inventory.md` — the kit's basic-units inventory under D186 (TRIAL).
- `span_pick.md` — the kit's ONE "find the span" choice mechanism (rev 5.2).
- `span_pick/` — its recount, pricing and witness instruments (own CLAUDE.md).
- `span_cards.md` — span_pick STAGE 2's design of record (rev 1.5): the scalar cards, estimator, gates.
- `span_cards/` — its drills (own CLAUDE.md).
- `span_runs_sheet.md` — R-38's interface sheet: the necessary run as one uncut presence span.
- `part_d.md` — the kit's answer to R-38 Part D (rev 4).
- `target_seam.md` — the per-target code path seam (PROPOSED rev 1, [XARCH-DEV]).
- `target_seam_units.md` — the target seam's build as ordered units (rev 1).
- `plan_frame.md` — span_pick unit 3.0, "the plan takes the frame" (PROPOSED rev 2.2).
- `r45_reply.md` — the kit's reply DRAFT to R-45 (rev 11): span carrier to 4095, forms I/L/H.
- `block_span.md` — R-47/D201 vector span design (rev 4.1): span-form table, C18 amendment.
- `window_split.md` — the window family SPLIT design (rev 2.1, D204).
- `window_split/` — its assembler and census instruments (own CLAUDE.md).
- `neon_v.md` — R-48 NEON V design (PROPOSED rev 2.2): bitmap tbl block, V level table, N0-N4.
- `neon_v/` — its probes and drills.
- `neon_v_d27_extract.md` — the G2-N D27 blinded author's cut extract of `neon_v.md` (re-cut, never edited alone).
- `walk_table.md` — the byte loop's table form, a row above B-walk (PROPOSED, D238, R-62; lands only if `docs/dev/lanes/loopmend_rule.md` holds).
- `hop_limits.md` — R-68/D251 in two units: (a) the hop declined at a window of two positions or fewer, (b) the byte walk's one-row table floor (PROPOSED rev 3, after r428's re-check; rules `docs/dev/lanes/r68time_rule.md`, `r68floor_rule.md`).
- `walk_vs_v1_record.md` — the CLOSED record of the set-FIND form question (read before proposing a non-walk default).
- `walk_vector.md` — R-64/D239/D240 vector form of the window search's byte loop: the loop as a named file-scope macro by default and the inline function under a vector level (D240 add. 1), SIMD rows as its bodies (PROPOSED rev 4.1, after r414).
- `walk_loop.md` — R-67/D249: the window search's loop as ONE loop for gcc, today's loop for every other compiler, both in the text and chosen by a file-scope `#if` (PROPOSED rev 2, after r425).
- `landctx_design.md` — R-55 landmark context on PRE presence entries: the kit design (rev 3.1, r254 text fixes applied).
- `look_locate_arch.md` — architecture note (ACCEPTED rev 3): [LOOK-LOCATE] searching a lookbehind span by its rarest byte, and the [UTF8-RATE] table.
- `look_locate.md` — its design (PROPOSED rev 5, after reviews r275, r277, r278 and r280): units RM, KEEP, PAIR, SPAN, TABLE; the note's twelve items.
