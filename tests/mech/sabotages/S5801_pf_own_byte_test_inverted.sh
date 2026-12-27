#!/usr/bin/env bash
# S5801 (R-66, lane r66build) -- THE OWN-BYTE TEST ANSWERS ON THE WRONG BYTE.
# pf_memchr_use's own_byte_test (memfn/src/pffind.c) answers `s + lo` when the
# byte at lo IS the byte sought. The plant inverts the compare, so a site whose
# byte at lo is any other byte answers lo. Wrong answers: G2's window family
# (memfn/tests/run_g2_win.sh, arm g2win) runs its E-stmt memchr sites (form
# pf_memchr) from every lo against its reference; C5's pins move too (memfnarms).
SAB_ID='S5801-pf_own_byte_test_inverted'
SAB_FILE='memfn/src/pffind.c'
SAB_SUITES='g2win memfnarms'
SAB_DESC='the memchr rows answer lo when the byte at lo is NOT the byte sought'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5801.'
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "q[^;]*;"'
SAB_REACH_EXPECT='const void *q = subject[scan_position] == 113 ? subject + scan_position : memchr(subject + scan_position, 113, subject_length - scan_position);'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "%s[%s] == %d ? %s + %s : ", h->s, h->lo, b, h->s, h->lo);'
SAB_AFTER='    kit_out(o, "%s[%s] != %d ? %s + %s : ", h->s, h->lo, b, h->s, h->lo);   /* SABOTAGE S5801 */'
