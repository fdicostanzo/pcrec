#!/usr/bin/env bash
# S4504 (R-48 unit N3, lane neonn3, 2026-12-12; R-48's design note §8.3) -- P1's row (the design note §3.8): restores the stand-in early return of pcrec_memfn_target_headers (written against pcrec_memfn_target_has_region: the region_placed field it read was dropped at N3), so a region-less target's artifact with a vector block loses its level header line and does not compile. REACH at the region-less target. Detectors: run_targets.sh's consumer cells for that target (suite memfntargets) and C9's cells of the family (suite simdfloor).
SAB_ID='S4504-p1-header-writer-region-gated'
SAB_FILE='src/gen/memfn_targets.c'
SAB_SUITES='memfntargets simdfloor'
SAB_FAMILY=arm64
SAB_DESC='the target-headers writer returns no header line at a target with no region (P1 undone)'
SAB_DOC_FIGURE='Read the current figure from a run on a host of SAB_FAMILY: bash tests/mech/run_sabotage_matrix.sh S4504. docs/dev/lanes/neonn3_report.md carries the lane run.'
SAB_REACH='"$PCREC" --features all -fmemfn-simd=armv8-a -p rx -o - --pattern "[0-9a-f]{17}"'
SAB_REACH_EXPECT='#include <arm_neon.h>'
# The defect IS a compile failure (the level header line is gone, so the artifact's vector types
# are undeclared): a designed compile-time catch, DETECTED-BUILD (first lane run: ANOMALY under
# DETECTED, memfntargets' consumer cell failing to compile the artifact; simdfloor 257 fails).
SAB_EXPECT=COMPILE-CATCH
SAB_COUNT=1
SAB_BEFORE='    const PcrecCompShell *sh = cx->job->comp_shell;
    uint32_t inc = pcrec_memfn_art_includes(cx);'
SAB_AFTER='    if (!pcrec_memfn_target_has_region(cx)) return "";   /* SABOTAGE S4504 */
    const PcrecCompShell *sh = cx->job->comp_shell;
    uint32_t inc = pcrec_memfn_art_includes(cx);'
