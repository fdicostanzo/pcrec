#!/usr/bin/env bash
# S4506 (R-48 unit N3, lane neonn3, 2026-12-12; R-48's design note §8.3) -- r224 COND-B's plant V2: the V level table's row for the family level names no deny, so the change's own deny (D144 item 4) registers a name and denies nothing. Detector: the three pin cells of tests/memfn/span_pins.py at the family's target (run by C18, suite simdfloor): the deny cell reads 1 selector and 1 level helper where it wants 0.
# Re-aimed at R-64 U1 step 4 (walk_vector.md §3.2 H2, §9.1; lane r64u1): V's q16 row moved into formlevels.def (its deny is the row's `opt` cell), and V's level choice is kit_walk over those rows, so the deny is read through kit_walk's `opt` (kit_row_denied); the net and the reach are unchanged.
SAB_ID='S4506-q16-deny-column-null'
SAB_FILE='memfn/src/formlevels.def'
SAB_SUITES='simdfloor'
SAB_DESC='the family vector level row names no deny, so its --memfn deny denies nothing'
SAB_DOC_FIGURE='Read the current figure from a run (any host: the detector is text-only): bash tests/mech/run_sabotage_matrix.sh S4506. docs/dev/lanes/neonn3_report.md carries the lane run.'
SAB_REACH='"$PCREC" --features all -fmemfn-simd=armv8-a --memfn=no-span-vector-q16 -p rx -o - --pattern "[0-9a-f]{17}"'
SAB_REACH_EXPECT='#define RX_MEMFN_FORMS "none"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='MF_FORMLV(V_Q16, "span-vector-q16", "span-vector", LV_A64_Q16, "span-vector-q16",'
SAB_AFTER='MF_FORMLV(V_Q16, "span-vector-q16", "span-vector", LV_A64_Q16, NULL,   /* SABOTAGE S4506 */'
