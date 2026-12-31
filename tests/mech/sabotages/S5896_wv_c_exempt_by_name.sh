#!/usr/bin/env bash
# S5896 -- R-64 U3: Leg (c)'s walk exemption keyed by the selector's NAME alone ("wholly inserted" and "named by an admitted pair" dropped; rev 4.1 W7). Net: the in-script walk control `a walk selector present at OFF` (S5658's shape as text) must still red by (c) `replaced no floor call`. THE RED LINE: `walk control a walk selector present at OFF NOT rejected by (c)`. CONTROL TIGHTENED (lane r64u3, 2026-12-30): the first matrix run read UNDETECTED (0 fail): the in-script control accepted ANY `(c)` line, and a selector moved into OFF also shrinks the inserted bytes, so (c)'s byte count stayed red under the plant; the control now requires `(c) SIMD FUNC ... replaced no floor call` (simd_floor_check.py W_PLANTS), measured red under the plant and green clean.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5896-wv-c-exempt-by-name'
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='leg (c) exempts the walk selector by its name alone, so a walk selector present at OFF (a level row admitted there) passes (c)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5896. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if fn in walk_stems(walks) and walk_wholly_inserted(fn, ton, toff, ins_code):'
SAB_AFTER='            if re.search(r'"'"'_mf\d+_wv$'"'"', fn):   # SABOTAGE S5896'
