# memfn/src/ — the kit's sources

Built into `libpcrec.a` by pcrec's Makefile (`KITSRCS`, `KITFLAGS`: no `-Ilib`/`-Isrc`, so nothing here can include pcrec); pcrec's emitters render sites through the kit (`src/gen/memfn_sites.c`, DELEG_SITES).

Editing here: read ../NOTES.md first ("memfn/src: CLAUDE.md before the D209 reshape": the standing rules, one walk, row contracts, finder, window family, stack; no NOTES.md sits in this directory because C16 holds every file here to a PROVENANCE row). One line: external symbols via `MF_NS`, an SPDX line + provenance header on every file, a byte-moving change adds its own `--memfn=no-NAME` row in `options.def` in the SAME commit.

## Files

- `kit.h` — INTERNAL header: `kb` text over the caller's `mf_arena`, `mf_art` and site records, arm interface, sink writers, `kit_table`/`kit_walk`.
- `compose.c` — K2, the composer: `mf_art`, define/use split, `site_check` rules, `kit_walk`, first-match arm table, `select_arm`.
- `kit_kb.c` — the text buffer `kb`, its sink `kb_sink`, and the sink writers `kit_fail`/`kit_flush`/`kit_sink_ok`/`kit_out`/`kit_compiler_block` (the ONE writer of a compiler block's `#define` lines): the kit's leaf.
- `kit_pos.c` — the position questions: the set family `kit_pos_*` (ranges: `kit_pos_ranges`), `kit_mass`, `kit_run_member`, `kit_run_set`/`kit_run_at`.
- `kit_pick.c` — the TIE table `wf_ties` and its searchers: `kit_pick_takes`, `kit_tie_exchanges`, `kit_tie_reseeds`.
- `generic.c` — the generic scalar row: plain byte loop for every vocabulary site; last row of every table.
- `ofsskip.c` — offset-skip arm: `fn_rows[]` BODY and PREFIX slots, `ofs_fn_define` (= `ofs_fn_decide` + `ofs_fn_render`), `ofs_pair_text`.
- `vrun.c` — the fused run-scan SIMD form `vrun` and the inline one-member finder `fn-mfind`/`mfind`: their writers (their level rows are in `formlevels.def`).
- `vany.c` — STANDALONE kernel, NOT ROUTED: `mf_kernel_find_any`, find any of 2-3 bytes.
- `levels.def` — the ISA levels' facts (`MF_LEVEL`).
- `levels.c` — `mf_levels()`, `kit_level()`, `kit_target_levels()`; `mf_formlv[]` (formlevels.def); the shared level-block and token writers `kit_level_block`, `kit_note_form`.
- `levels_c.def` — the levels' C spellings (ARV-11, `kit_level_c`).
- `formlevels.def` — THE ONE (form, level) TABLE (`MF_FORMLV`): each SIMD form's level rows, index `FLV_*` (walk_vector.md §3.2 H2).
- `targets.def` — the CPU target table's FACTS (tokens only; families, default lists, needs, features).
- `targets_c.def` — the target table's C spellings (region pair, family guard, host chain).
- `targets.c` — the target table's loader and C section.
- `includes_c.def` — each `mf_includes` bit's `#include` line.
- `precheck.c` — pre-check composite: `precheck_arm` (ON_MISS), `precheck_assign_arm`, `precheck_assign_byte_arm`.
- `runcmp.c` — run compare row table (`words`, `overlap`, `bytes`, `memcmp`), `run_cmp_render[_trim|_pad|_lead]`, `mf_run_rows`.
- `pffind.c` — prefilter find rows (`pf_memchr`, `pf_memchr_bounded`, `pf_walk`, `pf_walk_bounded`, `pf_memchr_back`).
- `mismatch.c` — F8 mismatch loop (`mm_render`, `mismatch_inplace_arm`).
- `k1_ref.c` — K1 reference functions (`mf_ref_*`); never artifact text.
- `fields.def` — the field/class X-macros (`MF_CLASS`, `MF_FIELD`) of the row contracts.
- `gate.c` — row-contract gate: classifiers, `gate_check`, `gate_describe`, MF_TRACE records.
- `options.def` — option registry `MF_OPT(...)`, one table for `--list-axes` and `--memfn=`.
- `options.c` — `mf_options`, `mf_opts_check`, `kit_opt_denied` (`no-<name>`).
- `finder.c` — the finder table (`fd_rows[]`, `fd_decide`, `fd_find` (T-FIND, one walk), `mf_finder_rows`).
- `presence.c` — KW-8 ports `mf_pres_ports` / `kit_pres_picks`; the entries' accessors `kit_pres_*` (R-55 LC-0); THE RUN DECISION `kit_run_decide`; `kit_byte_rate`.
- `formhash.c` — `mf_form_hash[_text]` (R-MS3): the ENTRY TABLE of form hashes.
- `plan_cost.def` — the window family's cost table `MF_COST(name, value, unit, provenance, box, basis)`.
- `window.h` — the window family's private header (window_*.c only): shared types, row vocabulary, crossing names, the two arms.
- `window_decide.c` — THE DECISION (`decide`, Tables A/M/C through their searchers).
- `window_ask.c` — `mf_wdecide`, the window family's entry.
- `window_cands.c` — the candidate list.
- `window_check.c` — `wf_check`: the window site's statement rules.
- `window_efind.c` — E-find's plan.
- `window_find.c` — E-find's text.
- `window_floor.c` — the floor row.
- `window_frame.c` — Table E.
- `window_legacy.c` — the legacy rows.
- `window_margin.c` — Table M.
- `window_parts.c` — the parts.
- `window_plan.c` — the plan.
- `window_ren.c` — the renderer tables and Table S.
- `window_span.c` — Table wfS.
- `window_stop.c` — Table A.
- `window_test.c` — the candidate test.
- `window_text.c` — `wf_rc`'s text kit.
- `window_verify.c` — Table C.
- `window_vform.c` — the V form.

## Pointers

`../NOTES.md` (the moved detail); `docs/design/memfn/integration.md` (§R4.7, §R4.9), `row_contracts.md`, `window_contract.md`; `../docs/trace_format.md`; D145, D147, D149.
