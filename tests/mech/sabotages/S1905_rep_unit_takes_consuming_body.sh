#!/usr/bin/env bash
# S1905 (lane sae1, 2026-11-09; span_arms E1, witness S-g spelled for E1's site,
# docs/design/span_arms.md §4.5) -- T2 ROW 1 TAKES A CONSUMING BODY.
#
# Row 1 of the necessary-run walk's repeat table (src/facts/req.c
# `rb_rep_rows`) makes a repeat of a WIDTH-0 body CAT's unit, so the run joins
# across it; at the default arms its decision is the piece description's rule
# (src/facts/desc.c `pcrec_pd_rep_form`). This plant counts a body with NO
# description as width 0 (a backreference is a wall, no groups), which sends a consuming kind (a backreference, TEXT ANY) to the
# unit: `(ab)x\1*y` claims `abxy` and the pre-check deletes `abxaby`. Detector:
# the harness on tests/litscan/spanarms.rxt (both engines).
SAB_ID="S1905-rep-unit-takes-consuming-body"
SAB_FILE="src/facts/desc.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC="the necessary-run walk's width-0 repeat decision (desc.c) counts a body with no description as width 0 instead of reading its widest group, so a consuming body (a backreference) becomes the unit, a run is claimed across it and the pre-check deletes its matches"
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/sae1_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S1905."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(ab)x\\1*y" && grep -qE "^#define RX_REQ_RUN \"616278@[0-9]\"$" "$REACH_TMP/o.c" && echo REACH-SG-RUN-ABX'
SAB_REACH_EXPECT="REACH-SG-RUN-ABX"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (body.ng >= 1 && body.g[body.ng - 1].w == 0) return PD_REP_UNIT;'
SAB_AFTER='    if (body.ng < 1 || body.g[body.ng - 1].w == 0) return PD_REP_UNIT;   /* SABOTAGE S1905 */'
# RE-AIMED (lane flipref3, 2026-12-18, [FLIP-LOSSES] unit 2d, flipcand_design.md F7 (B)): at the
# default arms T2 row 1's predicate is now the piece description's per-kind rule's REPEAT decision
# (src/facts/desc.c `pcrec_pd_rep_form`, asked once per repeat by `rb_rep_val`); `runs.maxw == 0`
# survives only under a restored arm, where this plant would certify nothing. The plant is the same
# defect at its new site: a body with NO description (a backreference is a wall, no groups) is read
# as width 0, the vacuous reading r248 F8 named. Same witness, same reach, same detector.
