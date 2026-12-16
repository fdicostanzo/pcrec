#!/usr/bin/env bash
# S4568 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- the dial's min-size row stops denying the premul-table key, so --tune=-2 keeps the premultiplied table
# Figure: bash tests/mech/run_sabotage_matrix.sh S4568 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4568-dial_min_size_no_xkey'
SAB_FILE='src/core/tune.c'
SAB_SUITES='tunedial'
SAB_DESC='the dials min-size row stops denying the premul-table key, so --tune=-2 keeps the premultiplied table'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4568.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.deny = { .flags_or = 0, .xdeny_or = PCREC_XSET_INIT(PREMUL_TABLE) },'
SAB_AFTER='.deny = { .flags_or = 0, .xdeny_or = { 0 } },   /* SABOTAGE S4568 */'
