#!/usr/bin/env bash
# S4505 (R-48 unit N3, lane neonn3, 2026-12-12; R-48's design note §8.3) -- rule 4's empty-needs row (the design note §8.4 rule 4, moved to N3 by r214 ENUM-4): levels.def's level row needs token emptied. Detector: memfntargets, the needs-suffice cell (the level's G2-rendered text compiled at the family floor plus each need, now none, so the floor refuses the level header); it must be caught by needs-suffice, not by admission.
SAB_ID='S4505-q16-needs-empty'
SAB_FILE='memfn/src/levels.def'
SAB_SUITES='memfntargets'
SAB_FAMILY=arm64
SAB_REACH_FAMILY=arm64
SAB_DESC='the family vector level declares no needs, so its text is admitted where its extension is not enabled'
SAB_DOC_FIGURE='Read the current figure from a run on a host of SAB_FAMILY: bash tests/mech/run_sabotage_matrix.sh S4505. docs/dev/lanes/neonn3_report.md carries the lane run.'
SAB_REACH='"$TREE/memfn/tests/check_targets.sh"'
SAB_REACH_EXPECT='needs suffice: level LV_A64_Q16 (stamp q16) compiled at'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='MF_LEVEL(LV_A64_Q16, "arm64", "neon", MF_INC_LEVEL_Q16, 16, "armv8-a",'
SAB_AFTER='MF_LEVEL(LV_A64_Q16, "arm64", "", MF_INC_LEVEL_Q16, 16, "armv8-a",   /* SABOTAGE S4505 */'
