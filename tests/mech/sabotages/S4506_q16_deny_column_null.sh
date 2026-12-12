#!/usr/bin/env bash
# S4506 (R-48 unit N3, lane neonn3, 2026-12-12; R-48's design note §8.3) -- r224 COND-B's plant V2: the V level table's row for the family level names no deny, so the change's own deny (D144 item 4) registers a name and denies nothing. Detector: the three pin cells of tests/memfn/span_pins.py at the family's target (run by C18, suite simdfloor): the deny cell reads 1 selector and 1 level helper where it wants 0.
SAB_ID='S4506-q16-deny-column-null'
SAB_FILE='memfn/src/window_vform.c'
SAB_SUITES='simdfloor'
SAB_DESC='the family vector level row names no deny, so its --memfn deny denies nothing'
SAB_DOC_FIGURE='Read the current figure from a run (any host: the detector is text-only): bash tests/mech/run_sabotage_matrix.sh S4506. docs/dev/lanes/neonn3_report.md carries the lane run.'
SAB_REACH='"$PCREC" --features all -fmemfn-simd=armv8-a --memfn=no-span-vector-q16 -p rx -o - --pattern "[0-9a-f]{17}"'
SAB_REACH_EXPECT='#define RX_MEMFN_FORMS "none"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { LV_A64_Q16, vs_tbl_b, "span-vector-q16" },   /* R-48 (neon_v.md §5) */'
SAB_AFTER='    { LV_A64_Q16, vs_tbl_b, NULL },   /* SABOTAGE S4506 */'
