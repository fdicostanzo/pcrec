# PROVENANCE — where each kit source file's text comes from

`third_party/`'s PROVENANCE shape applied inside the kit (integration.md
§20.3; D145, D147 addendum 1). One row per file under `include/` and
`src/` — every kit file whose text can reach a generated artifact, and the
rest of the kit's sources with them, so the table and the tree are compared
as two whole sets.

- **source** — `original` for the kit's own text; for translated text, the
  upstream project, its version and the file translated.
- **licence** — the SPDX id the file's own header carries. It must be one
  of D145's injectable licences: `0BSD` (the kit's own text, and pcrec's
  text moved into the kit by a migration step: pcrec's author relicenses it
  0BSD, D145 addendum 1; its source reads `pcrec <commit> (relicensed
  0BSD by its author, D145 addendum 1)`), `Unlicense`
  (text translated from Rust `memchr`, taking that crate's `Unlicense` arm
  of `Unlicense OR MIT`), or `CC0-1.0`. MIT/BSD/Apache text is ideas-only
  and never appears here.
- **what derives from it** — which emitted text, or which kit function,
  the file is the origin of.

The check is C16 (`tests/memfn/run_link_checks.sh`): every file in scope
carries an SPDX line with an id from the list above and a `Provenance:`
line; every file has exactly one row here, every row names a file that
exists, and the row's licence equals the file's SPDX id. Add the row in
the change that adds the file.

| file | source | licence | what derives from it |
|---|---|---|---|
| `include/memfn.h` | original | 0BSD | the contract's types and entry points; no artifact text |
| `src/kit.h` | original | 0BSD | the kit's internal types; no artifact text |
| `src/compose.c` | original | 0BSD | K2's selection, handles and artifact queries; no artifact text of its own (its text buffer and sink writers moved to `src/kit_kb.c`, window_split.md C0b) |
| `src/kit_kb.c` | original (moved from `src/compose.c`, window_split.md C0b) | 0BSD | THE TEXT BUFFER and the sink writers (ARV-7's leaf): the buffer every renderer's artifact text is written through |
| `src/kit_pos.c` | original (window.c's set family, U2, and kit_run_member, U3; presence.c's kit_mass, kit_run_set and kit_run_at, U3; window_split.md) | 0BSD | THE POSITION QUESTIONS (ARV-5, ARV-16): a 256-bit position set's membership, count, first member, shape, members and fullness, a position multiset's mass, the run member pick and the run set; a pure query, no artifact text |
| `src/kit_pick.c` | original (window.c's TIE table and its searchers, window_split.md U3) | 0BSD | THE TIE TABLE and the functions that search it (the pick's one before-relation, the two TIE predicates); a pure query, no artifact text |
| `src/generic.c` | original | 0BSD | THE GENERIC SCALAR ROW: the text of every site it renders (no pcrec site reaches it at R4c) |
| `src/ofsskip.c` | pcrec 691a8b7c (relicensed 0BSD by its author, D145 addendum 1): `src/gen/emit_dfa.c` (`ofs_test_emit_fn`, `ofs_test_emit_pair`, `ofsk_emit_verify`, `ofsk_emit_params`, `pf_block_ofs`'s comment), transcribed at R4c | 0BSD | THE OFFSET-SKIP FUNCTION: every artifact's `<p>_ofsskip` block, its comment and its calls, and the pre-check's `<p>_reqrun`/`<p>_reqrun_whole` functions; since R4e'.0b/R-13 (original kit text) the routing (`<fn>__body`, the selector) and, at `-fmemfn-simd`, the seam's level-block directives and the selector's `#if` chain |
| `src/precheck.c` | pcrec 691a8b7c (relicensed 0BSD by its author, D145 addendum 1): `src/gen/emit_dfa.c` (`emit_req_one_byte`, `emit_req_run_check`'s call lines, `emit_req_handoff`'s declaration and miss test, `emit_req_set_rest`'s block, `pcrec_emit_req_run_blocks`' comment), transcribed at R4c; `landmark` (R-15, lane r15b) original kit text | 0BSD | THE PRE-CHECK COMPOSITE: every artifact's necessary-byte/run pre-check statements and its run blocks' comments |
| `src/runcmp.c` | pcrec 993f8c1d (relicensed 0BSD by its author, D145 addendum 1): `src/gen/runcmp.c` (the row table and its walk, `rc_emit_words`, `rc_emit_bytes`, `pcrec_emit_run_compare`, `pcrec_runcmp_prepare`, `pcrec_emit_runcmp_helpers`, `pcrec_emit_runcmp_stamp`'s count), transcribed at M1b | 0BSD | THE RUN COMPARE: every artifact's literal-run compares (the VM's literal runs and island chains, the offset-skip function's run term), the `<p>_w<W>` word-load helpers and their comment, the `RUN_WORDS` count, and the `run-overlap` rows `--list-axes` prints |
| `src/pffind.c` | pcrec 5e9ec93c (relicensed 0BSD by its author, D145 addendum 1): `src/gen/emit_dfa.c` (`pcrec_emit_find`'s two forms, `pf_emit_memchr`'s NULL test and position store, `pf_emit_memchr_bounded`'s clamped store), transcribed at R4g | 0BSD | THE PREFILTER FIND: every artifact's PF statement (the DFA prefilter's `memchr`/`memchr-bounded`/`byte-class`/`byte-class-bounded` and the DFA hat's `first-*-bounded` skip statements, and the VM hat's attempt seek) |
| `src/mismatch.c` | pcrec 1adead14 (relicensed 0BSD by its author, D145 addendum 1): `src/enc/enc_byte.c` (the compare loops of `defs_bref`, `defs_bref_ci`, `defs_bref_ci_ucp`) and `src/enc/enc_utf8.c` (`u8_defs_bref`'s), transcribed at M7 | 0BSD | THE MISMATCH (F8): the compare loop of every artifact's `<p>_span_match` and byte-wise `<p>_span_match_caseless` (the generic row's exact and expression-fold shapes, the row `mismatch_inplace`'s in-place fold) |
| `src/k1_ref.c` | original | 0BSD | K1's reference functions (G2's oracle); never artifact text |
| `src/options.c` | original | 0BSD | `mf_options()` / `mf_opts_check()`; the `--list-axes` `memfn` section's rows |
| `src/options.def` | original | 0BSD | the kit's option registry (empty at R4a; R4e' batch 1's `vrun-*` deny rows since R-13) |
| `src/levels.def` | original | 0BSD | the kit's ISA levels (R4e' batch 1, R-13): every level's needs, header bit (an mf_includes fact since review 2026-11-08 r5 X-1) and level token a SIMD-on artifact carries |
| `src/levels.c` | original | 0BSD | `mf_levels()` / `kit_level()` over levels.def, `kit_level_c()` over levels_c.def, `mf_formlv[]` over formlevels.def; THE LEVEL BLOCK `kit_level_block` (the bracket pair and the blank line of every level block) and THE TOKEN `kit_note_form` (R-64 U1, walk_vector.md §3.2 H6) |
| `src/levels_c.def` | original (lane neonn1, 2026-12-10, R-48 unit N1: ARV-11) | 0BSD | the C emitter's spelling of each ISA level's vector ops (types, loads, the V block writers' ops): the intrinsic names a SIMD-on artifact's V level block carries |
| `src/formlevels.def` | original (lane r64u1, 2026-12-27, R-64 unit U1: walk_vector.md §3.2 H2) | 0BSD | THE ONE (form, level) TABLE: each SIMD form's level rows (vrun, mfind, vany, span-vector), their denies, ladders, bounds, contracts, writers and lane-mask facts; its strings (mask types, ctz builtins) reach a SIMD-on artifact's level helpers |
| `src/targets.def` | original (unit K0, lane k0, 2026-11-07); its rows are rev 0's withdrawn pcrec-side table (lane xarch1, commit 171bdb343), checked against gcc's own `-march` | 0BSD | the kit's CPU target table's FACTS (R-36): families with their default lists, targets with their family, needs and features; tokens only, no emitter text (the owner's ruling 2026-11-07); no artifact text of its own |
| `src/targets_c.def` | original (unit K0, lane k0, 2026-11-07); the guard predicates are rev 0's (commit 171bdb343) | 0BSD | the C emitter's spelling of each family's guard condition and the kit's host chain; the family guard text an artifact will carry from unit U3 (none before) |
| `src/includes_c.def` | original (lane u2rev, 2026-11-08, review r5 X-1) | 0BSD | the C emitter's spelling of each mf_includes bit: the `#include` lines a host writes at file scope ahead of the target region (string.h and each level's compiler header) |
| `src/targets.c` | original (unit K0, lane k0, 2026-11-07) | 0BSD | the target entries: the facts' (`mf_targets`, `mf_families`, `mf_target_parse`, `mf_family_parse`, `mf_portable_target`, `mf_host_defaults`) and the C spellings' (`mf_target_c_of`, `mf_family_c_of`: the region pair from a target's needs and the family guard, target_seam.md §6.1) |
| `src/vrun.c` | pcrec 631771b7 (relicensed 0BSD by its author, D145 addendum 1): `docs/design/memfn/probes/twins/tb_r4b.c` (`f_ffl`, R-1's hand twin: the block loop, lane mask and overlapped final block), transcribed at R-13; the vector operations are the compiler's documented intrinsics, named, no third-party text | 0BSD | THE FIRST SIMD ROWS `vrun-w16`/`vrun-w32` (R4e' batch 1): the body of every guarded `<fn>__w16`/`<fn>__w32` helper a `-fmemfn-simd` artifact carries |
| `src/vany.c` | original (lane simdset, 2026-10-29): the block loop and overlapped final block follow `src/vrun.c`'s; the compare-each-byte-and-OR idea is the textbook one (Rust memchr's memchr2/memchr3 among others), an idea only, no text taken; the vector operations are the compiler's documented intrinsics, named | 0BSD | A STANDALONE KERNEL, NOT ROUTED: `mf_kernel_find_any`'s text (find any of 2-3 bytes; `<fn>__body`, the per-level `<fn>__w16`/`<fn>__w32` helpers, the selector). No pcrec artifact carries it: only the kit's G2 (`tests/run_g2_any.py`) and the measurement script render it |
| `src/fields.def` | original | 0BSD | the row contracts' field and class table ([MEMFN-ROWCON] N1); no artifact text |
| `src/gate.c` | original | 0BSD | the row-contract gate and the MF_TRACE records ([MEMFN-ROWCON] N1); no artifact text |
| `src/finder.c` | original | 0BSD | THE FINDER TABLE (R17-b' B1): `fd_rows[]`, its walk, lookups and pay rule, the routed decisions' `MFTRACE FDROUTE`/PRES `MFTRACE FD` records and the `mf_finder_rows()` listing; no artifact text of its own (it names the arm that renders a pick) |
| `src/presence.c` | original | 0BSD | THE FIVE-PICK PORTS (R17-b' B3a, KW-8): `mf_pres_ports`, the kit's ports of the host's priced presence picks over the stated presence spans and the analysis object's frequency kind; a pure query, no artifact text (the PRES rows route over it at B3b) (kit_mass, kit_run_set and kit_run_at moved to `src/kit_pos.c`, window_split.md U3) |
| `src/window.h` | original (window.c's types and the family's vocabulary, window_split.md U4) | 0BSD | THE WINDOW FAMILY's private header (window_*.c only): its types, the row contracts' vocabulary, the names one family file defines and another uses; no artifact text |
| `src/window_vform.c` | original (window.c's text, window_split.md U6) | 0BSD | THE V FORM: wf_span_v, its define and the level admission block (where NEON V's text lands, §9). (its renderers' text reaches artifacts) |
| `src/window_find.c` | original (window.c's text, window_split.md U7) | 0BSD | E-FIND's TEXT (D172 S3): the B rows' functions, its contract and its arm wf_find_arm. (its renderers' text reaches artifacts) |
| `src/window_floor.c` | original (window.c's text, window_split.md U8) | 0BSD | THE FLOOR ROW (E-generic): its text, its contract and its arm wf_floor_arm. (its renderers' text reaches artifacts) |
| `src/window_test.c` | original (window.c's text, window_split.md U9) | 0BSD | THE CANDIDATE TEST text (wf_test_to), shared by E-find and the floor. (its renderers' text reaches artifacts) |
| `src/window_text.c` | original (window.c's text, window_split.md U10) | 0BSD | THE TEXT KIT every renderer calls: wf_rc's writers and the H form. (its renderers' text reaches artifacts) |
| `src/window_span.c` | original (window.c's text, window_split.md U11) | 0BSD | THE SPAN FORM TABLE (wfS; block_span.md §3) and its searchers (wf_stretches, wf_span_render, wf_span_define, wf_span_check). (its renderers' text reaches artifacts) |
| `src/window_efind.c` | original (window.c's text, window_split.md U12) | 0BSD | E-FIND's PLAN (wf_find_prepare): C-run's compares and D-hors's window. (its renderers' text reaches artifacts) |
| `src/window_ren.c` | original (window.c's text, window_split.md U13) | 0BSD | THE TRIPLE's renderer tables (plan_frame.md §2.5): skeleton, search, stream, check, fused, the support table and Table S, with their searchers (ren_find and the kit.h entries). (its renderers' text reaches artifacts) |
| `src/window_frame.c` | original (window.c's text, window_split.md U14) | 0BSD | TABLE E, T-FRAME, the frame (window_site.md §2.6; span_pick 1e), and its searchers: wf_plan_site, wf_prepare, wf_frame_name, wf_tables_check. (no artifact text) |
| `src/window_legacy.c` | original (window.c's text, window_split.md U15) | 0BSD | TABLE E's legacy rows: the plan as today's row's site (legacy_ok, run_bytes, run_rank, translate). (its renderers' text reaches artifacts) |
| `src/window_parts.c` | original (window.c's text, window_split.md U16) | 0BSD | THE PARTS (window_site.md §1.2's pre-check row): wf_has_parts, wf_parts_check, wf_parts_prepare. (no artifact text) |
| `src/window_ask.c` | original (window.c's text, window_split.md U17) | 0BSD | THE FRAMED ASK (plan_frame.md §2.2-§2.3): mf_wdecide (memfn.h) and its MF_TRACE agreement wf_agree. (no artifact text) |
| `src/window_plan.c` | original (window.c's text, window_split.md U18) | 0BSD | THE PLAN the text tests (phase 2): offer_at, plan_of and the wf_plan_* accessors (kit.h). (no artifact text) |
| `src/window_check.c` | original (window.c's text, window_split.md U19) | 0BSD | THE STATEMENT'S RULES (wf_check). (no artifact text) |
| `src/window_cands.c` | original (window.c's text, window_split.md U20) | 0BSD | THE DECISION's candidate list (span_pick.md §The shape step 2): cands, rd_set, rd_core, wf_extent, run_role, pinned_yes. (no artifact text) |
| `src/window_verify.c` | original; its C-model rows transcribe pcrec 7050f8652 `src/opt/prefix_k.c` (relicensed 0BSD by its author, D145 addendum 1) (window.c's text, window_split.md U21) | 0BSD | TABLE C, the verify plan (window_site.md §2.3), and its searcher c_plan. (no artifact text) |
| `src/window_margin.c` | original (window.c's text, window_split.md U22) | 0BSD | TABLE M, the MARGIN, the choice over alternatives (window_site.md §2.1), and its searcher wf_m_choose. (no artifact text) |
| `src/window_stop.c` | original; its A-model rows transcribe pcrec 7050f8652 `src/opt/prefix_k.c` (relicensed 0BSD by its author, D145 addendum 1) (window.c's text, window_split.md U23) | 0BSD | TABLE A, the stop per alternative (window_site.md §2.1), and its searchers (wf_a_choose, wf_a_path, wf_a_is_model). (no artifact text) |
| `src/window_decide.c` | original (window.c, renamed at window_split.md U24; the family's prefix_k transcription is window_stop.c's and window_verify.c's rows) | 0BSD | THE DECISION (phase 1): decide, the one walker over Tables A, M and C through their searchers; rows_hold; reply_of (no artifact text) |
| `src/plan_cost.def` | pcrec 7050f8652 `src/opt/prefix_k.c`'s cost constants and `src/core/limits.def`'s PCREC_OFSK_MAX_SET (relicensed 0BSD by its author, D145 addendum 1) | 0BSD | the window family's cost table (window_site.md §3.3): no artifact text (its values decide a stop, a plan and the MARGIN) |
| `src/formhash.c` | original | 0BSD | `mf_form_hash()` / `mf_form_hash_text()` (R-MS3): a form's normalized-text identity, over the declared entry table's canonical instances (S2c: + `mf_form_site_text`, `mf_form_hash_cls`, `mf_form_row`, the entry accessors; the span_cards cell text; R-47 U5: the `span-vector` instances, one window stretch at k >= 1, `mf_form_entry.k` and `.ppm`, the SPAN shape folded into WINDOW at review r79); no artifact text |

`data/` (R17-b′ B1) is outside C16's table (include/ and src/ only): the method
cards and the measurement sets, original kit text, 0BSD; the interim set's
values are bench grid1's (gridread, cited in `data/sets/generate.py`). No
artifact text; no compile reads them but through `--harness=measures=`.
