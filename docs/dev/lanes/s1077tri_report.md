# s1077tri report

STATE: complete (cloud proof owed, see STATE AT HANDOFF)

## Summary
Mech row S1077's plant stopped compiling on the 3d-C landing branch (abi 115). It was re-aimed at the storage call in `src/gen/emit_dfa.c`; the plant now compiles and is detected. Only S1077 was fixed.

## Diagnosis
The old plant passed `PCREC_ENTRY_SEARCH` as the entry row of the prefilter body (`pcrec_emit_dfa_engine(cx, t->body, PCREC_ENTRY_SEARCH)`, emit_comb.c). Since 3d-C, `emit_search_head` (emit_dfa.c:2058) takes the function NAME from the accessor when `ent == PCREC_ENTRY_SEARCH` (`pcrec_entry_call_name`) and only otherwise from `fn`. The planted prefilter body was therefore written as `rx__search` (a second definition) and `rx_prefilter` was never defined: `p0.plain.c:368:13: implicit declaration of function 'rx_prefilter'`. Reproduced locally on a git-archive copy of the tip with the old plant: same error at the same line (compound unit B0, EVERY=40).
Exposure (D203 class: a plant's AFTER names an entry row/name whose meaning a later change moved): the cloud run 48511645306 covered all 90 shards; its only compile ANOMALY rows are S1077 and S222 (S222 is the known earlier sibling, fixed elsewhere). Count of other rows with this exposure: 0 (no other plant ANOMALY in the run).

## Fix
`tests/mech/sabotages/S1077_e0c-locate-finish-storage-of-search.sh`: SAB_FILE `src/gen/emit_dfa.c`; BEFORE `    pcrec_entry_def_storage(cx, c, ent);` (count 1); AFTER skips the call when `ent == PCREC_ENTRY_PREFILTER`, so the prefilter is defined with no storage class (same defect as the header: an internal entry exported). Local check on a fresh archive copy with the plant: compiles; compound B0 fails `export-search: globals ['rx_prefilter','rx_search'], expected ['rx_search']` (and keep-search, keep-f) on every sampled pattern. VALIDATE_ONLY=1 `FIELDS OK`. The full single-row matrix run could not be done on the box (box lock held by a queued make test); the cloud run is the proof.

## STATE AT HANDOFF
Nothing in the box queue. A cloud run was dispatched at ef5aaa101 on branch cloud/s1077tri/mechrows/s1077tri.rows.S1077; its verdict arrives as CLOUD-DONE.
