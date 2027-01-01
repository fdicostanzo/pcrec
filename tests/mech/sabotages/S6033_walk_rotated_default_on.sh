#!/usr/bin/env bash
# S6033 -- R-72 (D258): the DEFAULT loses its #if arms: pf_walk reads an unset `walk-rotated` as FORCED, so the default
# text is the rotated line alone for every compiler, and clang reads the loop R-71's clang timing gave no reason to
# take (326 cells gain, 274 lose, medians 0.98 to 1.02, D258) (one text still, D252, but the compiler split gone).
# (Lane r70, 2026-12-31, as "the deny unread"; re-aimed by lane r71, 2026-12-31, as "the rotated walk is the default";
# RE-AIMED by lane r72, 2027-01-01: R-72 turns the rotated walk on by default behind the text's own
# `#if defined(__GNUC__) && !defined(__clang__)`, so the defect worth this row is the default dropping that #if and
# its plain #else arm. File name kept: the default takes the lever's form, as before.)
# (Review r454 F1, lane r72fix: the default's two arms are now one file-scope walk macro `<UP>_MF<h>_PFWALK` and its
# use; the same plant, read at define and at use, writes the rotated line alone and no macro.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk): every `walk` witness's DEFAULT artifact no longer
# holds the walk macro's five-line #if block and its use, and it differs from the force and the deny in more than them.
SAB_ID="S6033-walk-rotated-default-on"
SAB_FILE="memfn/src/pffind.c"
SAB_SUITES="landwalk"
SAB_DESC='the default rotated walk loses its #if arms (an unset walk-rotated read as forced: every compiler reads the rotated loop)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6033."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "\\p{Lowercase}+\\p{Uppercase}" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -qx "#if defined(__GNUC__) && !defined(__clang__)" "$REACH_TMP/o.c" && echo REACH-S6033'
SAB_REACH_EXPECT='REACH-S6033'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           ? kit_opt_state(r->site.opts, "walk-rotated") : -1;'
SAB_AFTER='           ? (kit_opt_state(r->site.opts, "walk-rotated") < 0 ? -1 : 1) : -1;   /* SABOTAGE S6033 */'
