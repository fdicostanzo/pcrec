# memfn/ — pcrec-memory-functions, the in-tree search-code kit

[MEMFN] (D146, D147): pcrec describes a search SITE; the kit returns its C text and owns every choice inside the site. Also a stand-alone product (K3); pcrec's requests come first.

Editing here: read NOTES.md first ("memfn/: CLAUDE.md before the D209 reshape": the standing rules in full, the layers, the option namespace, the stack bar, the boundary, history). The binding rules a kit worker must not miss, one line each, full text in NOTES.md:

- Layers (D147): ONE SIMD switch `-fno-memfn-simd`/`-fmemfn-simd`, OFF by default; the scalar layer is live and a SIMD layer must beat it; no CPU `#if` and no `#include` in kit text.
- Option namespace (D147 add. 9): per-form switches are `--memfn=<opt>`; a byte-moving change that CAN BE SLOWER adds its own `no-NAME` row in `src/options.def` in the SAME commit; an answer- and speed-neutral one by construction (a re-homed loop) gets a test-only OFF arm (D195 caller-effect rule; main 2026-12-20, r262 F77).
- A kit byte move lands with its pins in the SAME commit (Q36, D207): re-pins found by grep (program bytes: a (B) re-pin), a pcrec `abi` bump ONLY where it changes interface or scaffolding bytes, `docs/spec/` hunk, G1 alpha at both layers; a split commit is a delivery failure.
- Boundary: pcrec reaches the kit ONLY through `include/memfn.h`; the kit links nothing from `src/`, `cli/`, `lib/`; generated artifacts never depend on the kit.
- Symbols: every external symbol via `MF_NS(name)` -> `pcrec_mf_name`, internals `static` (C15).
- Licence: 0BSD (`LICENSE`, D145); an SPDX line + provenance header on every file that can reach an artifact, its row in `PROVENANCE.md` (C16).
- Stack bar (R-28): no kit function has a stack frame over 4 KB (`tests/memfn/run_link_checks.sh` holds it).

## Files

- `NOTES.md` — the standing rules in full, history, and the notes moved out of the `src/` and `include/` guides.
- `README.md` — stand-alone pitch, licence, status.
- `LICENSE` — 0BSD.
- `PROVENANCE.md` — file -> source -> licence -> derivations, one row per file under include/ and src/.
- `include/` — `memfn.h`, the one header pcrec includes.
- `src/` — the kit's sources: composer, rows, finder, window family, CPU target table (own CLAUDE.md).
- `tests/` — G2, the kit's own tests (own CLAUDE.md).
- `data/` — measured data: method cards (`data/cards/`), measurement sets (`data/sets/`) (own CLAUDE.md).
- `docs/` — ledger pair (requests/responses), journal, wake template (own CLAUDE.md).

## Pointers

NOTES.md "memfn/: CLAUDE.md before the D209 reshape" (Pointers); design record `docs/design/memfn/` (`integration.md` first); decisions D144-D166.
