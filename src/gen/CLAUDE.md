# src/gen — C code generation

Emits self-contained gcc-dialect C from the DFA machines and the VM program; the generated code has zero dependency on pcrec at build or run time. Two DFA engines (D7): ENG_UNANCH (patterns without `^`, `$`-bearing ones included, D8) = table-driven forward scan + reverse scan for the start, with a memchr/bitmap start prefilter; ENG_ATTEMPT (`^` patterns) = per-start computed-goto attempt loop with EOL-variant states. `emit_vm.c` is the backtracking-VM emitter (one function per pattern, computed goto, one `goto *` at the fail label plus one per shared callee body).

## Standing rules

### The memfn kit owns the search TEXT of delegated sites
- The text of the DELEG_SITES (PRE+SETREST, OFS, PF, MLINE, N7, STAY/EDGE/VMSPAN/VMSTRIDE, VMRUN, `cover`; list: `memfn_sites.def`) is the kit's (D146, `memfn/CLAUDE.md` "The boundary with pcrec"; D147 layers; `memfn/src/{precheck,ofsskip,pffind,mismatch,generic}.c`). Edit it in `memfn/`, not here: a change to what a delegated site EMITS is a kit change (own `--memfn=no-NAME` row, `tests/memfn/pins/arms.tsv` re-pin, same commit; abi only if interface, D207). A DECISION (admission, lead, runs, set, handoff, the description builders such as `req_site_define`, `find_site`) stays here. Read `memfn/CLAUDE.md` + D146/D147 before touching search/scan emission.
- Describe a site via `pcrec_emit_find` / `pcrec_memfn_emit` and let the kit write it; do not spell a find/skip loop locally. Generalize the shared description (`PcrecFind`, `PcrecAdvance`) rather than adding a parallel mechanism. Site description and the pcrec-side builders for one site come from ONE constructor each (`pf_site_of`, `mline_find_of`, ...).
- `memfn_sites.h` is the one pcrec header that includes the kit's (`memfn/include/memfn.h`). Checks: C10 `tests/memfn/run_deleg_sites.sh`, C5 `tests/memfn/run_arm_pins.sh`, C17 `tests/memfn/site_census.py`.
- pcrec -> kit carries FACTS only (D157); the kit's method is not presumed in fields or comments.
- Comments in the architecture-neutral emitter must stay ISA-neutral. A per-ISA SIMD form is reserved and ISA-NEUTRAL by ruling (R2): a form of the LOOP, never described as an x86 slot - the scalar loop is the portable baseline and stays the fallback forever. `tests/memfn/arch_blind_check.py` (C4, allowlist `tests/memfn/c4_allowlist.tsv`) counts architecture vocabulary in CLAUDE.md files: add none here.

### The `abi` number and emitted scaffolding
- `rx_info.abi` versions the emitted scaffolding as a whole (D76). Current value: `PCREC_ARTIFACT_ABI` (`emit_dfa.c`). The ONE canonical change log is `docs/dev/history/abi_changelog.md` (also spec `match_api.md` §6); `tests/codegen/run_codegen_tests.sh`'s transition string is a check message maintained FROM it, not a second home. Do not read an abi number in this file's history titles as the current one.
- Any change to emitted scaffolding is an abi bump + identity-gate re-pin in the same change (D76/D94): grep the tree for EVERY reader of the current number; run `make test-codegen`, then registry, codegen, rxtsource. Full text: NOTES.md.
- Spec in the SAME change: `docs/spec/match_api.md` §6.3 and `docs/spec/tuning.md`.

### Emitted text and comments
- **Every whole-line comment site is BRACKETED** `pcrec_sb_cmt_open`/`_close` ([EMIT-VERB], D112); an unbracketed site fails `tests/codegen/run_comments_axis.sh` arm 1. Detail: NOTES.md.
- Emitted text is ASCII-only, comments included (enforced by routing every echo through `pcrec_sb_ctext`; `tests/codegen/run_ctext_ascii.sh` checks it). Emitted code must stay warning-clean under `-Wall -Wextra -Werror` (the harness enforces).
- [M6-READ] full names for locally scoped identifiers; FROZEN: linkage names and the shared `PCREC_RX_ABI_H` block. Detail: NOTES.md "Moved from CLAUDE.md".
- `emit_rx_abi_types`: once per file under the `PCREC_RX_ABI_H` guard, fixed-literal ABI types, unprefixed universals ([ABI-NS]); names no encoding or prefix. Detail: NOTES.md.
- K79: emitters see the render PLACEHOLDER prefix; user-derived text in emitted C goes through `pcrec_sb_ctext` ONLY; a new inline escape loop is a finding. Detail: NOTES.md.
- Every stamp line is ONE helper call (`pcrec_sb_stampf`/`_stampwf`/`_stamp_str`); a new hand-written `#define %s_...` printf is a finding. Detail: NOTES.md.
- Emitted text: discovered-by-emitting facts, masked flags, noclone: moved verbatim to NOTES.md, the section of that title.
- The encoding seam ([M5-SEAM], D58): no encoding conditional in the emitter; adding one is a design stop. Detail: NOTES.md; `enc/CLAUDE.md`.
- Entry names come from `engine_entry_name()`/`derived_name()` only; file-scope names are per-prefix, locals are function-local (multi-engine naming surface, OS-0b), checked by the multi-engine block in `tests/codegen/run_codegen_tests.sh`.

### DFA emitter organization ([ENG-FORM], D82; note `docs/design/emitter_form.md`)
- Layer 1/Layer 2 form and token rules, ONE-derivation-N-readers, cost/soundness hazards, wave knobs/gates, stamp-scope rule, `--emit-ir`, `emit_state_legend`, entry linkage: moved verbatim to NOTES.md, section "DFA emitter organization: ...".

## Files

- `emit_dfa.c` — both DFA engine emitters (`emit_unanchored`, `emit_attempt`), the six+ axis lists and `cand_rows[]`, naming helpers, shared prologue/ABI types/`rx_info`/`main`/info emission, stamps, `pcrec_emit_find`, start-set/landing/cover rows, the pre-check admission (`req_*`), scan edge, `emit_state_legend`, residual decls/defs, `PCREC_ARTIFACT_ABI`. AXIS D `primed` (U2e-2 (a)): `prime_pool_emit`, `dfa_prime_of`; dead entries: K176.
- `tblpool.c` — the content-keyed TABLE POOL (`pcrec_tbl_ref`/`_emit`/`_done`); NOTES.md "tblpool".
- `emit_code.c` — module `code-c`'s tail (match_api §11.9): `#undef` block, `code-header` includes, per-segment macro set + `#line` + function.
- `emit_vm.c` — the backtracking VM emitter (rungs, MRL pruning, lookaround, atomic, backreferences, calls/splice, island, entry ladder, hybrid prefilter/re-seed, `--emit-ir` listing, VM stamps). Body text only via `vm_stmt`.
- `vm_stmt.c` / `.h` — [VMREC] the VM body as typed records: ONE renderer per kind (`vm_kind_rows[]`), tiling, respell, the matcher frame. The only `vmsb` writer (ST check).
- `emit_comb.c` — combinator emitters: every exported entry via `pcrec_emit_entry` (`forward`, `finish-at`, `locate-then-finish`, `first-nonzero`).
- `emit_compound.c` — compound artifact shell: parts' texts and the controller (`first-nonzero`).
- `callsite_rows.c` / `.h` — the ONE call-site return table (`part`, `matchfn` conventions): compound part calls and callout sites (`vm_callout`).
- `entries.c` — entry table, linkage closure, the ONE TWIN RULE (`pcrec_entry_call_name`, NOTES.md); checks `tests/compound/`.
- `part_layout.c` — [ENTRY-TABLE] part-layout tables (art/part/wrap/head rows), marks, render, listings; checks `tests/partlayout/`.
- `attr_text.c` — [ATTR-TABLE] the one value-to-guarded-text table for function-linkage attributes.
- `memfn_sites.c` / `memfn_sites.h` / `memfn_sites.def` — pcrec's side of the kit's sites: DELEG_SITES, the `mf_art`, sink, constructors, define/use wrappers, `PcrecFind`, analysis/measures builders, deny map.
- `memfn_targets.c` — [XARCH-DEV] P1/U3: CPU target set, art target, guard/region (NOTES.md).
- `memfn_stamps.c` — the kit's every-artifact stamps (`_MEMFN_FORMS`, `_MEMFN_LIBC`, `_SIMD_GUARDED_BYTES`) and pcrec's knowledge stamps (`_FINDINGS`, `_MEASURES`) rendered over marks after emission; check `tests/memfn/run_libc_census.sh`.
- `clskit.c` / `clskit.h` — [CLS-TREE] class-matcher kit: leaf forms, sectioning DP, `ROWS`/`TAB_ROWS` first-match tables, byte test spellings (VM and scan edge callers); reference `studies/cls_tree_study/`, tests `tests/clskit/`.
- `emit_subst.c` — [M4-SUBST] the subst artifact (`docs/spec/subst_api.md`): the subst types block, the element `<prefix>_render`, the record and stamps, the support unit (`--emit-support`), module subst-extended; sections in NOTES.md.
- `lmwalk.c` — [LANDWALK] the `landmark-walk` row's admission (`lmwalk_conj[]`, memo, build gate); emits nothing.
- `known.c` / `known.h` — [KIT-VERIFY] `cover` decision (`cover_conj[]`, `MkEnd`) and its REPORT site; routed by default since D172 S3 (C13 asks the kit; `--memfn=no-window-search` declines it); checks `tests/kitproof/`.
- `stamp_kinds.c` — [COMPOUND] the STAMP CATALOGUE (match_api.md §6.3): every stamp classified by what it is a fact about, deciding its value on a compound.

## Pointers

`APPROACH.md`; `docs/design/emitter_form.md` (D82); `docs/design/start_table.md`, `docs/design/startset.md` (D148); `docs/design/compound.md`, `compound_entries.md`; `docs/design/memfn/integration.md`; `docs/spec/match_api.md` §6 (stamps, abi), `docs/spec/tuning.md`, `docs/spec/ir_listing.md`; `docs/dev/history/abi_changelog.md`; `docs/dev/coding_guide.md`; `docs/dev/decisions.md` (D7, D11, D37, D44, D46, D58, D63, D75, D76, D82, D94, D105, D106, D112, D135, D146-D148); `src/core/CLAUDE.md`, `src/enc/CLAUDE.md`, `memfn/CLAUDE.md`.

History (long narrative, dated notes, measurements, per-lane records; not auto-injected): docs/dev/history/claude_md/src__gen.md

See also NOTES.md in this directory (history, lessons, rationale, moved detail).
- **emit_iter.c** — [FINDALL-NEXT] I1+I4: `<prefix>_next`, `_next_n`, residual twins, scaffold bracket; sections in NOTES.md.
