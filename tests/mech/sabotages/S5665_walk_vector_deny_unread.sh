#!/usr/bin/env bash
# S5665 -- R-64 U2 (walk_vector.md §6, its sabotage table): the function slot's deny is unread (the slot's `opt` accessor names no option for any row), so `--memfn=no-walk-vector` still renders the walk function: the deny's artifact equals the default's.
# (Lane r64u2, 2026-12-28.) Not "default = denied", which an unread deny passes (r390 F24): the detector is tests/axes/memfn_arm.py's walk-vector DIFFER rows (suite axesmemfn: MEMFN_EVERY=40, REACH_ONLY), whose named witnesses (`\d{8}` B-walk, `\w` B-walk-table, byte and utf8, both layers) are evaluated whatever the sampling; the floors red too at a full `make test-axes`. The wrap identity check's deny arm (tests/memfn/span_vector_identity.py --form walk-vector) reds at delivery.
SAB_ID='S5665-walk-vector-deny-unread'
SAB_FILE='memfn/src/window_ren.c'
SAB_SUITES='axesmemfn'
SAB_DESC='the function slot reports no deny option for its row, so --memfn=no-walk-vector compiles the default and the walk-vector DIFFER rows witnesses must red'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5665. docs/dev/lanes/r64u2_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - --memfn=no-walk-vector --pattern "\\d{8}" | grep -q "_wv("; then echo DENY-IGNORED; else echo DENY-HONOURED; fi; if "$PCREC" --features all -p rx -o - --pattern "\\d{8}" | grep -q "_wv("; then echo DEFAULT-WV; else echo DEFAULT-NO-WV; fi'
SAB_REACH_EXPECT='DENY-HONOURED
DEFAULT-WV'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return ren_fn[i].opt;'
SAB_AFTER='    (void)i; return NULL;   /* SABOTAGE S5665 */'
