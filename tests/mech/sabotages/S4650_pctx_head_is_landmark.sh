#!/usr/bin/env bash
# S4650 ([MEMFN] R-55 unit LC-0, lane lc0, 2026-12-19) -- pctx-head-is-landmark:
# THE HEAD READ AS THE LANDMARK.
#
# WHAT IT BREAKS. landctx_design.md rev 3.1 ("The readers raised", [r252 F1])
# keeps two questions apart: kit_pres_head ("which entry is part 0", any
# handoff, run tested or not: pres_layout_check's own loop, moved) and
# kit_pres_landmark ("which entry `ret_pred` names", defined ON the head).
# The plant wires pres_layout_check's head to the landmark (rev 1's wiring,
# the review's plant `rev1sub`). An ON_MISS member head has no landmark (-1),
# a lead + tested run and a pure run landmark hand it the RUN entry, so
# mf_define refuses the layout: 4 of the design's 5 PREMISE TEST 3
# witnesses (`a.*z`, `[a-c]z.{0,3}done`, `z\w*done`, `(?<=item )done`; the
# byte landmark `(?<=abc)z` agrees and compiles). Measured by lane lc0 on a
# planted build: exactly those 4 refuse, "the memfn kit refused a site".
#
# WHERE IT IS SEEN. Every corpus compile of such a pattern fails; the harness
# arm over tests/litscan/spanarms.rxt (bench 258's `(?<=item )done`, and
# member/run pre-check sites throughout) reads it.
SAB_ID="S4650-pctx-head-is-landmark"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC="pres_layout_check takes its HEAD from kit_pres_landmark (the entry ret_pred names) instead of kit_pres_head (part 0's entry): ON_MISS member heads, lead + tested-run sites and the pure run landmark are refused at mf_define"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc0 2026-12-19 (planted build, the 5 PREMISE TEST 3 witnesses): 4 of 5 refused at mf_define, the control (?<=abc)z compiles; see docs/dev/lanes/lc0_report.md \"Plants\". Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4650."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(?<=item )done"; "$PCREC" --features all -p rx -o - --pattern "a.*z"'
SAB_REACH_EXPECT='static inline size_t rx_reqrun__body(const unsigned char *subject, size_t n, size_t pos)
!memchr(subject + search_from, 122, subject_length - search_from))'
SAB_REACH_POP='tests/litscan/spanarms.rxt|^pattern \(\?<=item \)done$|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    int run = kit_pres_run(s), head = kit_pres_head(s, c), member = 0;'
SAB_AFTER='    int run = kit_pres_run(s), head = kit_pres_landmark(s, c), member = 0;   /* SABOTAGE S4650 */'
