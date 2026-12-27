#!/usr/bin/env bash
# S5802 (R-66, lane r66build) -- THE OWN-BYTE TEST IGNORES ITS DENY.
# `--memfn=no-pf-own-byte` (memfn/src/options.def) must give back the bare
# memchr on each memchr row. The plant stops reading it: the deny is listed and
# does nothing. No answer moves; tests/memfn/finder_check.py (arm memfnfinder)
# holds byte1t, hat1 and mline under the deny to the bare call.
SAB_ID='S5802-pf_own_byte_ignores_deny'
SAB_FILE='memfn/src/pffind.c'
SAB_SUITES='memfnfinder'
SAB_DESC='--memfn=no-pf-own-byte is listed and does nothing'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5802.'
SAB_REACH='"$PCREC" --features all -p rx --memfn=no-pf-own-byte -o - --pattern "q[^;]*;"'
SAB_REACH_EXPECT='const void *q = memchr(subject + scan_position, 113, subject_length - scan_position);'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (kit_opt_denied(r->site.opts, "pf-own-byte")) return;'
SAB_AFTER='    /* SABOTAGE S5802: the deny is not read */'
