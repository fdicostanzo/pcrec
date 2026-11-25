# memfn/src/ — the kit's sources

Built into `libpcrec.a` by pcrec's Makefile (`KITSRCS`, compiled with `KITFLAGS`: no `-Ilib`/`-Isrc`, so nothing here can include pcrec). Every file includes its headers by relative path. pcrec's emitters render sites through the kit (`src/gen/memfn_sites.c`, DELEG_SITES): offset-skip block, pre-check composite, the VM's literal-run compare (VMRUN, runcmp.c), the prefilter find (PF, pffind.c).

## Standing rules

- External symbols go through `MF_NS` (`pcrec_mf_*`; C15), everything else `static`; an SPDX line and a provenance header on every file, with its row in `../PROVENANCE.md` (C16); nothing included from pcrec's `src/`/`cli/`/`lib/`. Scalar-arm provenance lines read `pcrec <commit> (relicensed 0BSD by its author, D145 addendum 1)` (R-4 Q1).
- The scalar arms are the LIVE scalar layer (D147): improvable kit code. Each byte-moving change adds its own `--memfn=no-NAME` deny row in `options.def` in the SAME commit, raises the floor in `docs/spec/registry.md` §6, and — where it moves a pcrec byte — is a pcrec abi event with `tests/memfn/pins/arms.tsv` re-pinned in the same commit. See `../CLAUDE.md` "The kit's option namespace".
- Selection is ONE walk, `kit_walk` (integration.md §R4.9.2.3): per row of the asked slot, in table order: deny, gate, predicate; first match; an empty slot is no selection and records nothing. Arms (`select_arm`), the run compare (`rc_row_of`) and `fn_rows[]` (`fn_select`) all call it. Do not add a parallel walk (T-FIND is ONE walk, `fd_find`, for both askers; `fd_nested_walk` retired with RPT).
- ROW CONTRACTS ([MEMFN-ROWCON], `docs/design/memfn/row_contracts.md`): every arm declares `ct` (`uses`/`serves` with a citation per declaration at the end of the row's own file); the gate ENFORCES (a failing row is declined, a site no row serves is refused naming the fields, `mf_use` re-checks). Each row checks its own contract (K96); unstated fields are refused. Every arm declares `arm.tests` (`ARM_TESTS_EVERY`/`_REQUIRED`/`_UNSTATED`; an UNSTATED FIND row is refused by `mf_define`/`mf_ask`).
- Field/class space: `fields.def` classes and fields are bit sets; classes are FULL at 64 and fields at 64 (a 128-bit `kit_set` since R-26 Zk); a new class/field needs a wider mask. Any site-vocabulary move bumps `MF_SITE_ABI` / `MF_CLASS_V`.
- Vocabulary rules every site must pass live in `site_check` (`pred_kinds`, `rank_ok`, `window_check`, `kit_presence_check`, `kit_proof_check`, `pres_layout_check`; a window site's own statement rules, the renderer-interface refusal included, are window.c's `wf_check`); out-of-vocabulary shapes are REFUSED loudly. An UNSTATED `body` is refused (R-23); a PARAM body until B8.
- No tuning constant without a D149 label (derive, measure, or label unmeasured); overlap lengths and width rules are DERIVED.
- Generic row (`generic.c`) is the last row of every table, tests every term, honours `floor`/`n`/`end_back`/empty on every op, reads nothing for an empty range (§R4.7 F1). Its `stmt_advance` is pcrec's in-loop skip text for ADVANCE delegated sites (frozen target tests/memfn/pins/r4h_target/; sabotage S214, S616 anchored on its cap line).
- Finder (`finder.c`): `fd_rows[]` 11 rows (dead ids reserved, `memfn/docs/finder_history.md`; D-hors first since span_pick 1e; PAIR holds where the asker's frame renders it: `wf_renders`, 3.0a); LOCKDOWN: every row decides, no `routed` bit, no held row, R7w (the walk) the MEASURED default for every set FIND; a key ABSENT from the measurement set does not hold (never 0; S917, UNREACHED since no deciding row reads a key); one decision is the first row that holds (the residual N step and the pay rule retired with R8/R1/R2, span_pick 1f); a refusal is ONE path (`define_sel`); the trace-only shadow is retired. `fd_find` is T-FIND's one walk (`st` NULL: the composer; else E-find's stop); each asker states its frame; the search renderer table's rows on it render the pick. Moved rows: `tests/memfn/row_map.tsv`. `memfn/docs/finder_history.md` logs routing.
- MF_TRACE (compile-time, off by default; format `../docs/trace_format.md`): `MFTRACE` records and reach counters; `REACH_DROPPED n=N` when the 32-row registry fills; `chosen=N asked=A`; keep `would_decline` meaning "the gate moved this selection".
- Zero-mover seam rules (R17-a): storage point protocol (`mf_locals` refused where `decl_point` is 0, twice, or with other `s`/`n` text; `mf_art_end` refuses "never placed"/"placed, never read" before "never used").
- SIMD rows (`vrun.c`): deny-able, read the art's target (U2), no CPU `#if`; `policy` (INLOOP/SIZE/NONE) a row must serve fully; scalar contracts serve MF_ANY; each SIMD form must beat scalar or show a named benefit (memory pcrec-post-spine-direction).
- STACK (R-28): no function over a 4 KB frame (`tests/memfn/run_link_checks.sh` holds it; the peak is stated in `../CLAUDE.md` "Compile-time stack"). A table that would pass it goes on the heap with a refusal path (`formhash.c`), or a narrower type.
- Keep `mf_options()` (`--list-axes`) and `mf_opts_check()` (`--memfn=` acceptance) one table (`options.def`).
- THE WINDOW FAMILY (window_site.md rev 3.3) routes EVERY site stating window facts; its rules, Table E's rows and G2 family: ../NOTES.md "memfn/src: the window family".

## Files

- `kit.h` — INTERNAL header: `kb` text over the caller's `mf_arena`, `mf_art` and site records, arm interface (an arm writes straight to the sink), sink writers, `ofs_fn_*` renderer, `kit_table`/`kit_walk`, `gate_contract`, MF_TRACE calls, `MF_SERVES_*_TODAY`, `kit_set`. Included outside this directory only by tests/memfn/{proven,mass}_check.c, arm_fixtures.c.
- `compose.c` — K2, the composer: `mf_art`, define/use split (`mf_define`/`mf_use`/`mf_emit`/`mf_call`/`mf_art_end`), `site_check` rules, `kit_walk`, first-match arm table (an old-field REPORT site refused), `select_arm` (a T-FIND pick's arm: window.c's E-stmt search rows), `kit_legacy_arm`, the MF_TRACE agreement, `mf_ask`/`kit_class`/`proven[]`, `mf_locals`, `mf_defined`, stamps (`mf_stamps`: `RUN_WORDS`, `MEMFN_FORMS`, `MEMFN_LIBC` via `mf_art_note_libc`), `mf_reach`, `mf_lever` (test-only levers, `kit_levers[]`).
- `kit_kb.c` — the text buffer `kb` (over the caller's `mf_arena`) and the sink writers `kit_fail`/`kit_flush`/`kit_sink_ok`/`kit_out`: the kit's leaf (ARV-7, moved from compose.c, window_split.md C0b).
- `kit_pos.c` — the position questions: the set family `kit_pos_*` ("only one" = `kit_pos_count(s) == 1`), `kit_mass`, `kit_run_member`, `kit_run_set`/`kit_run_at`.
- `kit_pick.c` — the TIE table `wf_ties` and its searchers: `kit_pick_takes` (every argmin asks it), `kit_tie_exchanges`, `kit_tie_reseeds`.
- `generic.c` — the generic scalar row (plain byte loop for every vocabulary site; STMT/FUNC/EXPR; its context-span test left with `ctx`/`absent` at D172 S2 commit 6).
- `ofsskip.c` — offset-skip arm: `fn_rows[]` BODY (`fn-every-pos`, `fn-pair`, `fn-mfind`, `fn-memchr`; pick column) and PREFIX slots, `ofs_fn_define` (`ofs_fn_define_at` for a site that is not the record's: E-find's B-fn; `ofs_fn_define_lead`, R-30: the verify chain's run compare led by a slice) routed as `<fn>__body` + `<fn>` selector, `ofs_fn_serves` (BODY pick column); trace table `fn`; `ofs_pair_text` (+ `ofs_pair_decl`), the ONE two-stream (PAIR) renderer, bounded look-aheads so a find-all stays linear: fn-pair's body and window.c's B-pair.
- `vrun.c` — fused run-scan SIMD rows `vrun-w16`/`vrun-w32` (KB second filter, trim, padded verify; denies `no-vrun-kb`/`-trim`/`-pad`); the inline one-member finder `fn-mfind`/`mfind-w16`/`-w32` (MASK stream; lever `mfind` only).
- `vany.c` — STANDALONE kernel, NOT ROUTED (no row, no deny, no pcrec caller): `mf_kernel_find_any`, find any of 2-3 bytes, `<fn>__body` + per-level helpers + selector (lane simdset). Its tests: `../tests/run_g2_any.py`; its card: `../data/cards/kit-kernels.tsv`.
- `levels.def`, `levels.c` — ISA levels (`MF_LEVEL`, `mf_levels()`, `kit_level()`, `kit_target_levels()`); `targets*`, `includes_c.def` — CPU targets, header lines; facts apart from C.
- `precheck.c` — pre-check composite: `precheck_arm` (ON_MISS), `precheck_assign_arm`, `precheck_assign_byte_arm` (deny `precheck-assign-byte`; pcrec states the shape from [REQ-HANDOFF-L1] only). The run part is the ONE part the kit derives from the run span and its reply (R-38 K38-2); its floor is `kit_run_floor` (presence.c), which generic.c reads too.
- `runcmp.c` — run compare row table (`words`, `overlap`, `bytes`, `memcmp`), `run_cmp_render[_trim|_pad|_lead]` (`_lead`, R-30: a slice compared first, then the words outside it), `mf_flush_helpers`, `mf_run_rows`, `run_cmp_row`; THE NORMAL FORM's one spelling `run_cmp_sat` / `run_pos_sat` (span_pick 1d: gate.c's CL_UNSAT class, `kit_presence_check` and generic.c's RUN chain ask it).
- `pffind.c` — prefilter find rows (`pf_memchr`, `pf_memchr_bounded`, `pf_walk`, `pf_walk_bounded`, `pf_memchr_back`).
- `mismatch.c` — F8 mismatch loop (`mm_render`, `mismatch_inplace_arm`).
- `k1_ref.c` — K1 reference functions (`mf_ref_*`); never artifact text.
- `fields.def` — the field/class X-macros (`MF_CLASS`, `MF_FIELD`) of the row contracts.
- `gate.c` — row-contract gate: classifiers, `gate_check`, `gate_describe`, `MF_MISS_N`/`mf_miss_n`, `kit_is_ident`, shape helpers, MF_TRACE records, `policy` `class_set_of`.
- `options.def`, `options.c` — option registry `MF_OPT(...)`; `mf_options`, `mf_opts_check`, `kit_opt_denied` (`no-<name>`).
- `finder.c` — the finder table (`fd_rows[]`, `fd_decide`, `fd_find` (T-FIND, one walk), `hors_facts`, `fd_pres`, `mf_finder_rows`).
- `window.c` — the window family (D172 S2 commit 1); its file-by-file detail: ../NOTES.md "memfn/src: window.c" (F1, window_split.md §13).
- `window.h` — the family's private header (window_*.c only): the shared types, the row vocabulary (`WF_SERVES_*`, `NU`, `use_nothing`), each crossing name (MF_NS), the two arms.
- `window_*.c` — the family's files, one table with its searchers each (window_split.md §3): `vform` the V form;
- `plan_cost.def` — the window family's cost table `MF_COST(name, value, unit, provenance, box, basis)`: prefix_k's integers verbatim (window_site.md §3.3) and D-hors's PROVISIONAL `HORS_MIN` (S3).
- `presence.c` — KW-8 ports `mf_pres_ports` / `kit_pres_picks` (read by the routed PRES slot); THE RUN DECISION `kit_run_decide` (K38-1: a run's scan and verified stretch; readers P3, the twin, window.c's verify-YES member, ranking, in-run stop (K38-2a); ties per `kit_run_opts_of`, leftmost under the lever `run-tie-left`); the byte-rate `kit_byte_rate` (its mass primitive `kit_mass` and the run-position-to-set conversion `kit_run_set`/`kit_run_at` are kit_pos.c's). Picks ask `kit_pick_takes`.
- `formhash.c` — `mf_form_hash[_text]` (R-MS3): the ENTRY TABLE (span_cards §3.2; folds per id; heap; six shapes (RUNPART `every-pos`; `span-vector` = WINDOW at k>0)); TEST entries: kit.h.

## Pointers

../NOTES.md: detail moved out of the orientation text (no notes file here: C16 holds every file in this directory).

`docs/design/memfn/integration.md` (§R4.7, §R4.9, §14-15), `row_contracts.md`, `r17b_prime.md`, `setfind.md`, `window_contract.md`; `../docs/trace_format.md`; D145, D147, D149, D155, D157.

History (long narrative, dated notes, measurements, per-lane records; not auto-injected): docs/dev/history/claude_md/memfn__src.md
