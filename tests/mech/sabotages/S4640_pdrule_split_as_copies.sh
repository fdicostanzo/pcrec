#!/usr/bin/env bash
# S4640 (lane flipref3, 2026-12-18; [FLIP-LOSSES] unit 2d, flipcand_design.md
# "Sabotage rows" [2d] `pdrule-split-as-copies`) -- THE DESCRIPTION'S PER-KIND
# RULE DESCRIBES `X{m,n}` AS ITS `m` COPIES.
#
# The piece description's per-kind rule (src/facts/desc.c `pcrec_pd_rep_form`,
# the mirror of the head's `pcrec_ph_node`) decides a repeat's description:
# the unit for a width-0 body, the copies for an exact `X{m}`, none for a
# repeat that is not fixed-width. This plant answers "copies" for every
# repeat, so `x(?:ab){1,2}(?:y|zz)` lists the 4- and 5-wide pieces `xaby` /
# `xabzz` as if every match took one copy, while `xababy` matches. ONE plant,
# TWO readers (r246 lesson 2): at unit 2d the run walk's split row (T2 row 3)
# writes the rule's decision (F7 (B)), so the planted line runs and the
# listing moves; at unit 4 the lookbehind-descriptions fact reads the same
# rule (its witness `(?<=ab{1,2})c` joins then). Detector:
# tests/codegen/run_facts_checks.sh [facts-rep], the `x(?:ab){1,2}(?:y|zz)`
# cell (`req_pieces` `none`, `decline:not-fixed-width`). The one-group
# `x(?:ab){1,2}y` would move only the `why` column (r248 F9), so it is not the
# witness.
SAB_ID="S4640-pdrule-split-as-copies"
SAB_FILE="src/facts/desc.c"
SAB_SUITES="facts"
SAB_DESC="the piece description's per-kind rule describes a repeat X{m,n} that is not fixed-width as its m copies instead of none, so req_pieces lists widths no match of the variable repeat is bound to"
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/flipref3_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4640."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''x(?:ab){1,2}(?:y|zz)'\'' | grep -qP '\''^byte\treq_pieces\t([^\t]*\t){4}none\tdecline:not-fixed-width\t'\'' && echo REACH-PDRULE-SPLIT'
SAB_REACH_EXPECT="REACH-PDRULE-SPLIT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return a->u.rep.rmin == a->u.rep.rmax ? PD_REP_POW : PD_REP_NONE;'
SAB_AFTER='    return PD_REP_POW;   /* SABOTAGE S4640 */'
