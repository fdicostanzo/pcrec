#!/usr/bin/env bash
# S5895 -- R-64 U3: The lint's stem no longer tied to the name (any `<prefix>_mf<k>_` accepted; rev 4.1 W6). Net: the lint's in-script walk control `another site's stem` (`= rx_mf2_wv(` under `RX_MF1_WV`) must red. THE RED LINE: `walk control another site's stem NOT rejected by guard lint`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5895-wv-lint-stem-untied'
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='the exclusivity lint no longer ties the redefinition'"'"'s stem to the macro'"'"'s name, so a redefinition that assigns from another site'"'"'s selector is admitted'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5895. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if not (p3.endswith('"'"'_c'"'"') and m.group('"'"'stem'"'"') == p3[:-1] and m.group('"'"'stem'"'"').upper() == name[:-2]):'
SAB_AFTER='    if not (p3.endswith('"'"'_c'"'"') and re.match(r'"'"'\w+_mf\d+_$'"'"', m.group('"'"'stem'"'"'))):   # SABOTAGE S5895'
