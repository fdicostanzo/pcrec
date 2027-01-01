#!/usr/bin/env bash
# S5670 -- R-64 U3: The -O0 map reads V's `pshufb`/`tbl` cell for a WV row (leg (2)'s generalisation not read; r396 READY-U3-2). Nets: (1) C9's -O0 leg (2) on an eq-OR w16 walk site at x86-64, `([.!?])\s`, whose -O0 caller holds `pcmpeqb`/`pmovmskb` and no `pshufb` (an x86 host); (2) on ANY host, the walk's per-writer -O0 control (simd_floor_check.py WV_O0_WITNESS), whose expected mnemonics are written there, not read from WV_INSN: under the plant the arm64 bitmap control says `holds no tbl` where `holds no cmtst/shrn/tbl` is required (measured on the Mac by lane r64u3, gcc-16 and clang).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5670-wv-o0-map-unread'
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='the -O0 rule reads V'"'"'s pshufb/tbl cell for a walk selector, so an eq-OR or ranges walk body, which holds neither, is read as having no level code'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5670. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=x86-64 --pattern "([.!?])\\s" | grep -qF -- "walk-vector@w16"; then echo EQOR-W16; else echo "miss: no eqor w16"; fi'
SAB_REACH_EXPECT='EQOR-W16'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if re.search(r'"'"'_mf\d+_wv$'"'"', fn) and WV_INSN is not None:'
SAB_AFTER='    if False:   # SABOTAGE S5670'
