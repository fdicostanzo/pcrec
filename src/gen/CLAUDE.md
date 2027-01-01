# src/gen — C code generation

Emits self-contained gcc-dialect C from the DFA machines and the VM program; the generated code has no dependency on pcrec. Two DFA engines (D7): ENG_UNANCH (forward scan + reverse scan for the start) and ENG_ATTEMPT (per-start attempt loop, its states written as code by `state_code.c`); `emit_vm.c` is the backtracking-VM emitter.

editing here: read NOTES.md first (the memfn kit owns the text of delegated search sites; the `abi` bump rule; emitted-text and comment rules; the DFA emitter organization). Also `memfn/CLAUDE.md` before touching search/scan emission.

## Files

- attr_text.c — [ATTR-TABLE] the one value-to-guarded-text table for function-linkage attributes.
- callsite_rows.c / callsite_rows.h — the one call-site return table (compound part calls, callout sites).
- clskit.c / clskit.h — [CLS-TREE] class-matcher kit: leaf forms, sectioning DP, first-match tables, byte test spellings.
- emit_code.c — module `code-c`'s tail: `#undef` block, `code-header` includes, per-segment macros, `#line`, function.
- emit_comb.c — combinator emitters: every exported entry via `pcrec_emit_entry`.
- emit_compound.c — compound artifact shell: the parts' texts and the controller.
- emit_dfa.c — both DFA engine emitters, axis lists, shared prologue/ABI types/`rx_info`/`main`, stamps, `pcrec_emit_find`, `PCREC_ARTIFACT_ABI`.
- emit_finish.c — [ENG-TDFA] `<prefix>__groups`: the finish as C, the walk over a match that finds its moving groups; its states are records for state_code.c.
- emit_iter.c — [FINDALL-NEXT] `<prefix>_next`, `_next_n`, residual twins, scaffold bracket.
- emit_subst.c — [M4-SUBST] the subst artifact: types block, `<prefix>_render`, record and stamps, support unit.
- emit_vm.c — the backtracking VM emitter (rungs, lookaround, atomic, backreferences, calls, island, entry ladder, `--emit-ir`).
- entries.c — entry table, linkage closure, the one twin rule (`pcrec_entry_call_name`).
- known.c / known.h — [KIT-VERIFY] the `cover` decision and its report site.
- lmwalk.c — [LANDWALK] the `landmark-walk` row's admission; emits nothing.
- scan_asks.def — the readers of "what does the scan prove" (`pcrec_scan_says`, emit_dfa.c), each with its question.
- memfn_sites.c / memfn_sites.h / memfn_sites.def — pcrec's side of the kit's sites: DELEG_SITES, constructors, `PcrecFind`, deny map.
- memfn_stamps.c — the kit's every-artifact stamps and pcrec's knowledge stamps, rendered after emission.
- memfn_targets.c — [XARCH-DEV] CPU target set, artifact target, guard/region.
- part_layout.c — [ENTRY-TABLE] part-layout tables, marks, render, listings.
- stamp_kinds.c — [COMPOUND] the stamp catalogue: each stamp classified by what it is a fact about.
- state_code.c / state_code.h — THE ONE WRITER of a DFA written as code: a customer gives a record a state, three first-match tables pick the text.
- tblpool.c — the content-keyed table pool (`pcrec_tbl_ref` / `_emit` / `_done`).
- vm_stmt.c / vm_stmt.h — [VMREC] the VM body as typed records: one renderer per kind, tiling, the matcher frame.
