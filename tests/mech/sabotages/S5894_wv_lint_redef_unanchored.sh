#!/usr/bin/env bash
# S5894 -- R-64 U3: The lint's redefinition pattern loses its `$` anchor (rev 4.1 W6). Net: the lint's in-script walk control `an extra statement after the call` (`.. = <H>wv(..); <H>c++`) must red; with the plant it passes, so the suite reds. THE RED LINE: `walk control an extra statement after the call NOT rejected by guard lint`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5894-wv-lint-redef-unanchored'
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='the exclusivity lint'"'"'s redefinition pattern loses its `$` anchor, so a redefinition with an extra statement after the call is admitted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5894. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                        r'"'"'(?P<stem>%s)wv\((?P=p1), (?P=p2), (?P=p3)\);$'"'"' % (WALK_NAME, ID, ID, ID, ID))'
SAB_AFTER='                        r'"'"'(?P<stem>%s)wv\((?P=p1), (?P=p2), (?P=p3)\);'"'"' % (WALK_NAME, ID, ID, ID, ID))   # SABOTAGE S5894'
