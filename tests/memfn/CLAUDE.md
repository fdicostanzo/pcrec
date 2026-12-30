# tests/memfn — pcrec's side of the memfn kit's checks ([MEMFN])

pcrec's checks on the search-code kit (`memfn/`, D146/D147; `docs/design/memfn/integration.md`). The kit's own tests live under `memfn/tests/`, not here.

editing here: read NOTES.md first (full per-check entries, the runner-plants rule, "Maintaining it": new search form, respelled form, REPLACE commit).

## Files

- site_manifest.tsv — the checked site manifest: one row per search or span-compare site pcrec emits.
- search_vocab.tsv — the search-form vocabulary: text shapes that count as a search form.
- c17_lex.py — the emitter reader (C17).
- site_manifest_check.py — C17 itself.
- site_census.py — C17 rule 2: `find_callers` attribution of `mf_define`/`mf_emit` calls.
- run_site_manifest.sh — entry point, `make test-memfn-manifest`.
- arch_blind_check.py / run_arch_blind.sh / c4_allowlist.tsv — C4, the architecture-vocabulary detector (`make test-memfn-arch`).
- run_class_population.sh — the options.def rows vs tests/axes/memfn_arm.py MEMFN_CLASS keys, no compile, then the D252 check (`make test-memfn-rows`; sabotages S5845, S5999).
- compiler_agnostic_check.py — the D252 check (R-67 U1): no kit table, option, probe or environment read names a compiler, emitted compiler conditions only in listed form writers, sizes read the whole text; four in-script controls.
- walkloop_mixed.rxt — R-67's mixed-set answer pins (RECHECK-1): classes whose loop stop is a compare chain, subjects at bytes 0 and 255.
- c4_populations/ — C4's committed compiler populations (macro dumps per flag set).
- form_checks.py / run_form_checks.sh / c12_ceilings.tsv — C12, C13, C14 (`make test-memfn-forms`).
- run_handoff_reach.sh — the VM routes' handoff reach floors, and the kept gates' cost (`make test-memfn-reach`).
- routing_shape.py — C18's routing leg: shape of every offset-skip / pre-check function in an artifact.
- run_link_checks.sh — `make test-memfn-link`: C15, C16, the kit stack-frame check and R-59.
- run_nomem.sh / nomem_check.c / nomem_inject.h — R-59 (K222): every refused kit heap block answers MF_NOMEM (run by run_link_checks.sh).
- c15_allowlist.txt — C15's exceptions, one symbol per line with its reason.
- arm_fixtures.c / run_arm_pins.sh / pins/ — C5 arm fixtures and pins (`make test-memfn-arms`); pins/ holds frozen targets.
- run_deleg_sites.sh — C10 delegated-site checks.
- c10_onebyte.tsv / c10_presence.tsv — C10's one-byte and presence fixtures.
- rows.tsv / row_floors.tsv / rows_check.py / run_rows.sh — the row manifest and floors (`make test-memfn-rows`).
- row_map.py / row_map.tsv — the one parser of the row map and its table.
- renderer_rows.tsv / stream_support.tsv — renderer rows and stream-support declarations.
- decider_census.py / decider_census.tsv — the decider census: every kit function deciding a "find the span" question.
- reach_equal.py — reach equality between two trace builds (opt-in, no make target).
- mk_mftrace_lib.sh — builds the traced library the rows half links against.
- occurrence_oracle.py / occurrence_oracle_selftest.py — the occurrence oracle and its self-test.
- compile_class_selftest.py — K187 drill: refused = pcrec's own diagnostic, a kill/timeout/crash RAISES at the kit sites; its `run_sweep` drills emit_sweep.py COLLECTING the same failures per cell and ending RED (both run by simd_floor_check.py).
- run_n2_sample.sh / n2_sample_patterns.txt — N2 sample run and its patterns (`make test-memfn-n2sample`).
- run_finder.sh / finder_check.py — the finder table's B1 checks (`make test-memfn-finder`).
- proven_check.c / mass_check.c / run_decide_check.c / policy_check.c / prov_check.c — finder unit checks (prov_check.c is build-only).
- run_proof.sh / proof_check.c / proof_run.c / proof_meta.h — R-26 per-offset proof and context spans.
- run_wreply.sh — the window family's reply check (opt-in, no make target).
- run_simd_guarded.sh / simd_guarded_check.py / simd_bounds.tsv — `make test-memfn-guarded`.
- run_simd_floor.sh / simd_floor_check.py / simd_accept.tsv — the SIMD floor rule (`make test-memfn-simdfloor`).
- simd_levels.c / target_text.py / targets_check.c / run_targets.sh — kit target table checks (`make test-memfn-targets`); the dumper's `host` row via `target_text.host_family` is the ONE host-family probe runners read (run_targets.sh/targets_check.c stay its independent control).
- libc_census.py / run_libc_census.sh — C11, the stamps' census (`make test-memfn-stamps`).
- stamp_mover_census.py — every artifact moves by exactly the two kit stamp lines.
- run_d27_region.sh / run_d27_frame.sh / d27_region/ / d27_frame/ — D27 region and frame checks.
- run_pres_picks.sh / pres_pick_witnesses.tsv — the five-pick shadow's witnesses.
- run_pr11.sh / pr11_front.py / pr11_witnesses.tsv — PR-11's control for the hybrid prefilter.
- run_presence.sh — B3b's light checks on the routed presence decision.
- run_arm_reach.sh — arm-entry counter reach (harness-only).
- run_purity_reach.sh / purity_rows.tsv — the purity harness's per-row reach table.
- run_rank.sh / rank_check.py — the position-ranking claim (inverted since D172).
- run_d3floor.sh / d3_floor.py / d3_floor.tsv / d3_census.tsv — D3 floor gate (`make test-memfn-d3floor`).
- span_seed.rxt / gen_span_seed.py / span_pins.py / span_ksource.py / span_vector_identity.py / g1_span_vector.py — SPAN-SEED (span_seed.rxt is GENERATED); span_vector_identity.py is the wrap identity gate per form (`--form span-vector|walk-vector`).
- wrap_shape_check.py — the wrap identity check's make-tier arm (R-64 U2', R-67 U1): default vs deny of each wrapping form (the walk macro, the loop macro) in its declared shape, same binary, via run_simd_floor.sh.
- timing/ — R-64 U2''s census tools, opt-in, never run by `make` (its own CLAUDE.md): the two proofs (tokens, machine code with the FUNC control) and the x86 box job `300-kit-u2pcensus`.
- DIRECTORY WALKS ARE EXACT-PINNED (D209 item 4; lane kitpins, docs/dev/lanes/kitpins_report.md): every check here (and memfn/tests/run_g2_{win,pres}.sh) that walks memfn/src, src/, memfn/data, measure_store or pins/ reads its count BY NAME from tests/lib/populations.tsv (kit_src_c/_ch/_chdef, kit_files_c16, genenc_ch, srccli_files, kit_cards/_sets, measure_sets, *_target, c4_pop_*): adding or deleting a kit source = a row edit in the same change.
