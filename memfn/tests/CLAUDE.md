# memfn/tests/ — G2, the kit's own tests

G2 checks the kit's rendered code against its OWN scalar byte loop over a GENERATED predicate space, never against another output of the kit's generator (integration.md §10.2, §14.6). The pcrec-side kit checks (C4, C5, C9-C17, pins) live in pcrec's `tests/memfn/`, not here.

Editing here: read NOTES.md first ("CLAUDE.md before the D209 reshape": independence rules, family RNG streams, enforced classes, witnesses W1-W3, floors, per-file detail).

## Files

- `NOTES.md` — the standing rules, per-family detail and history moved out of this guide.
- `run_g2.sh` — the one command: builds the generator, renders, compiles, runs driver and W1-W3, holds floors.
- `g2_units.tsv` — the shard selector's units and declared weights (R-39).
- `g2_parts.py` — the shard selector: `assign`, `reweight`, `predict`.
- `g2_parts_selftest.sh` — the shard selector's self-test.
- `run_g2_gate.sh` — the landmark `gate` family standalone (~30 s).
- `run_g2_mfind.py` — the ONE-MEMBER family (run_g2.sh section 4z, unit `mfind`).
- `run_g2_simd.py` — SIMD-family runner (run_g2.sh section 4a).
- `run_g2_any.py` — the FIND-ANY family runner (section 4y); its `g2/g2_any_gen.c`, `g2/g2_any_driver.c`.
- `run_g2_win.sh` — the WINDOW family runner (section 4w, ~150 s).
- `run_g2_pres.sh` — the PRESENCE family runner (section 4p).
- `run_g2_pctx.sh` — the LANDMARK-CONTEXT family runner (R-55 LC-1b; called from `run_g2_pres.sh`).
- `run_pctx_card.sh` — NOT G2: the kit card `pc` (R-55 LC-1b; information only, instructions:u on Linux), its `g2/g2_pctx_card.c`.
- `g2_vspan.py` — G2-V, the vector span (block_span.md §10.2; `run_g2_win.sh` section V).
- `run_g2_wv.py` — G2-WV, the walk's vector levels against the scalar byte loop (walk_vector.md §9; `run_g2_win.sh` section WV, `--wv`).
- `g2/` — the families' generators, references and drivers (`g2.h`, `g2_gen.c`, `g2_ref.c`, `g2_driver.c`, `g2_k1.c`, the simd, win, pres, pctx, vspan, mfind and any files).
- `g2/pctx_oracle/` — the landmark-context ORACLE (D27-authored by lane lcg2; own CLAUDE.md).
- `g2n/` — G2-N, the D27-blinded NEON V test (own CLAUDE.md).
- `span_forms/` — NOT G2: the span-form measurement cards and rules (own CLAUDE.md).
- `check_run_comment_order.sh` — NOT G2: the necessary-run comment precedes `rx_reqrun__body` in the `-fcomments` artifact (mech S4651's detector; hosted by `tests/memfn/run_handoff_reach.sh`, `make test-memfn-reach`).
- `run_g2_render.sh` — NOT G2: THE RENDER DIFF of two built trees (R-64 U1; `make test-memfn-render RENDER_REF=`, opt-in), `--reach` its plant's reach.
- `g2_gen_render.sh` — the render diff's renderer: vany/vrun/mfind via G2's generators, V via build/pcrec.
- `g2_render_plant.py` — the render diff's REACH PLANT (one byte per member's level line, a copy only).
- `check_targets.sh` — NOT G2: the kit's CPU TARGET TABLE CHECK (K0, R-36).
- `parpool.py` — NOT G2: ordered unit pool (`-j N`).
- `G2M4_REPORT.md`, `G2M6_REPORT.md`, `G2M7_REPORT.md`, `G2ROWS_REPORT.md`, `G2U_REPORT.md`, `G2X_REPORT.md` — lane reports.

## Pointers

`docs/design/memfn/integration.md` (§8.3, §10.2, §14, §15.x, §R4.7), `memfn/include/memfn.h`, `docs/dev/lanes/memfng2_report.md`, `tests/memfn/`, `../CLAUDE.md`, D27, K35.
