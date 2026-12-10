#!/usr/bin/env bash
# S1077 ([COMPOUND] E0c, lane e0c; docs/design/compound_entries.md §4.1, §5.1 E0c; docs/dev/lanes/e0c_report.md) -- the locate-then-finish emitter reads the linkage of `<prefix>_search` for every body it writes, so the VM hybrid's embedded search is exported.
SAB_ID='S1077-e0c-locate-finish-storage-of-search'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='compound codegen'
SAB_DESC='the hybrid'"'"'s <prefix>_prefilter is defined without `static` (no storage class written for the PREFILTER row): an artifact exports an internal entry the closure keeps static'
SAB_DOC_FIGURE='OWED: the single-row mech figure at the slot (lane e0c chain, build/v/mech-S1077.log); hand validation in docs/dev/lanes/e0c_report.md.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2026-10-18 (lane e1, [ENTRY-TABLE] E1): the DFA engine body takes its ENTRY
# row (the search head reads its linkage and its part-layout mark from it), so the
# plant names the search entry's row where the body's own belongs; same defect.
# RE-AIMED 2026-12-10 (lane s1077tri, [U3 3d-C]): the entry row no longer picks the body's
# NAME (the search entry's name comes from the accessor, so naming SEARCH's row for the
# prefilter body defined `rx__search` twice and left `rx_prefilter` undeclared: the plant
# did not compile). The defect is aimed at the storage call itself: the prefilter's
# definition writes no storage class; same defect (an internal entry exported).
SAB_BEFORE='    pcrec_entry_def_storage(cx, c, ent);'
SAB_AFTER='    if (ent != PCREC_ENTRY_PREFILTER) pcrec_entry_def_storage(cx, c, ent);   /* SABOTAGE S1077 */'
