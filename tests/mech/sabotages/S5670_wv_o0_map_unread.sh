#!/usr/bin/env bash
# S5670 -- R-64 U3: The -O0 map reads V's `pshufb`/`tbl` cell for a WV row (leg (2)'s generalisation not read; r396 READY-U3-2). Net: C9's -O0 leg (2) on an eq-OR w16 walk site at x86-64, `([.!?])\s`, whose -O0 caller holds `pcmpeqb`/`pmovmskb` and no `pshufb`: `C9 ... -O0: ... which calls rx_mf1_wv, holds no pshufb`. amd64 toolchain: witness judged by cloud mechrows on this Mac (the arm64 host's q16 bitmap body holds `tbl`, so V's cell passes there and the row reads UNDETECTED on arm64).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5670-wv-o0-map-unread'
SAB_FAMILY=amd64   # the detector needs an x86 -O0 object (V's tbl cell is also q16's): on a host of another family the row reads SKIPPED-other-family (its reach still runs)
SAB_FILE='tests/memfn/simd_floor_check.py'
SAB_SUITES='simdfloor'
SAB_DESC='the -O0 rule reads V'"'"'s pshufb/tbl cell for a walk selector, so an eq-OR or ranges walk body, which holds neither, is read as having no level code'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5670. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=x86-64 --pattern "([.!?])\\s" | grep -qF -- "walk-vector@w16"; then echo EQOR-W16; else echo NO-EQOR-W16; fi'
SAB_REACH_EXPECT='EQOR-W16'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if re.search(r'"'"'_mf\d+_wv$'"'"', fn) and WV_INSN is not None:'
SAB_AFTER='    if False:   # SABOTAGE S5670'
