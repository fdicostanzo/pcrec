#!/usr/bin/env bash
# S5897 -- R-64 U3: Leg (b)'s substitution test loosened to "the statement line changed" (rev 4.1 W7). Net: the in-script walk control "the call plus one other token" on the preprocessed ON statement line must red by (b). Host-family toolchain (leg (b) is toolchain-bound): on an arm64 host the control runs at armv8-a, on amd64 at x86-64 / x86-64-v3. THE RED LINE: `walk control "the call plus one other token" NOT rejected by (b)`.
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5897-wv-b-any-line-change'
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='leg (b) admits any change of the walk'"'"'s statement line, so a preprocessed redefinition that adds a token past the call is not seen'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5897. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" | grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);"; then echo PAIR; else echo "miss: no pair"; fi'
SAB_REACH_EXPECT='PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED by lane r64u3fix (review r424 C18-6): leg (b) now takes each inserted line once (a list, consumed); the plant drops the substitution test and the consumption alike, same net.
SAB_BEFORE='            if name not in used and exp and exp in l and sub in insleft:
                insleft.remove(sub)'
SAB_AFTER='            if name not in used and exp and exp in l:   # SABOTAGE S5897
                pass'
