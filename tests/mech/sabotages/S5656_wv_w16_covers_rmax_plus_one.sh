#!/usr/bin/env bash
# S5656 -- R-64 U3: w16 covers() admits R_MAX + 1 ranges, the writer writes R_MAX (two sites: wv_alg's bound, and the ranges writer's four loops capped at WF_WV_RMAX). Net: G2-WV at x86-64 over its R_MAX + 1 sets (floor FLOOR_RMAX1). Witness judged by cloud mechrows on this Mac (an x86-64 level; on an arm64 Mac G2WV_ROSETTA=1 runs it under Rosetta, a reading).
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5656-wv-w16-covers-rmax-plus-one'
SAB_FAMILY=amd64   # w16 is an amd64 level: on a host of another family the row reads SKIPPED-other-family (its reach still runs)
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='g2wv'
SAB_DESC='the w16 walk body is chosen for a set of R_MAX + 1 ranges while its writer writes R_MAX of them, so members of the last range are never found'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5656. docs/dev/lanes/r64u3_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all,bool-ops --no-captures -p rx -o - -fmemfn-simd=x86-64 --pattern "[\\x10-\\x20\\x30-\\x40\\x50-\\x55\\x60-\\x70\\x90-\\x99]" | grep -qF "walk-vector@w16"; then echo RMAX1-COVERED; else echo RMAX1-NOT-COVERED; fi; if "$PCREC" --features all,bool-ops --no-captures -p rx -o - --pattern "[\\x10-\\x20\\x30-\\x40\\x50-\\x55\\x60-\\x70\\x90-\\x99]" | grep -q "_MF1_WV("; then echo RMAX1-WALK; else echo RMAX1-NOT-WALK; fi'
SAB_REACH_EXPECT='RMAX1-NOT-COVERED
RMAX1-WALK'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (wv_mem[r].alg == WV_RANGES && x->nr > WF_WV_RMAX) return -1;'
SAB_AFTER='    if (wv_mem[r].alg == WV_RANGES && x->nr > WF_WV_RMAX + 1) return -1;   /* SABOTAGE S5656 */'
SAB_FILE2='memfn/src/window_find.c'
SAB_BEFORE2='< x->nr; j++)'
SAB_AFTER2='< (x->nr > WF_WV_RMAX ? WF_WV_RMAX : x->nr); j++)'
SAB_COUNT2=4
