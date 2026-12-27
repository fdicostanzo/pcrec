#!/usr/bin/env bash
# S5800 (R-66, lane r66build) -- THE OWN-BYTE TEST READS PAST THE END.
# pf_memchr_use's own_byte_test (memfn/src/pffind.c) writes `lo < n && ` in
# front of `s[lo] == b` on an AT_N site (pf_memchr_back, the (?m)^ attempt
# loop's skip), whose lo may equal n. The plant drops the guard, so the text
# reads s[n]. The detector is C5's pin of the pf-memchr-back fixture
# (tests/memfn/run_arm_pins.sh, arm memfnarms); G2's own-byte subjects
# (memfn/tests/g2/g2_driver.c run_own_byte, every lo in [0, n] over MLINE
# sites, the read-limit layouts) read it as a FAULT, but run_g2.sh is no mech
# arm.
SAB_ID='S5800-pf_own_byte_atn_guard_dropped'
SAB_FILE='memfn/src/pffind.c'
SAB_SUITES='memfnarms'
SAB_DESC='the memchr below the candidate tests the byte at lo with no lo < n guard on its AT_N range'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5800.'
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(?m)^abc"'
SAB_REACH_EXPECT='const void *q = start < subject_length && subject[start] == 10 ? subject + start : memchr(subject + start, 10, subject_length - start);'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (r->site.empty == MF_EMPTY_AT_N) kit_out(o, "%s < %s && ", h->lo, h->n);'
SAB_AFTER='    (void)0;   /* SABOTAGE S5800: the AT_N guard dropped */'
