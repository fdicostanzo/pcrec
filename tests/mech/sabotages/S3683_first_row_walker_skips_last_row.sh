# S3683 ([GRAPH-FORM] U1, register row 19) -- THE ONE FIRST-ROW WALKER NEVER
# REACHES ITS LAST ROW.
#
# THE CLAIM (docs/design/graph_form.md §2.4; internal.h `PCREC_FIRST_ROW`): a
# declared first-match table is walked by ONE walker, which returns the first
# row whose test holds and takes the table's LAST row (its fallback) when none
# before it does. Before U1 three hand-written walkers carried this loop
# (`pflw_walk`, `st_why_walk`, `pf_admit_walk`) and no sabotage row anchored
# any of them.
#
# THE SABOTAGE stops the walk one row early, so a table whose earlier rows all
# decline answers its SECOND-TO-LAST row instead of its fallback. Witness, from
# `pf_admit_walk`'s table (`pf_admits[]`, src/opt/select_engine.c): the plain
# VM pattern `(a)b` reaches the `default` row (RX_VM_PREFILTER "hybrid"); under
# the plant it answers `forced-off` (RX_VM_PREFILTER "none"), a stamp the
# emit sweep's default stream sees.
SAB_ID="S3683-first-row-walker-skips-last-row"
SAB_FILE="src/core/internal.h"
SAB_SUITES="prefilter"
SAB_DESC="PCREC_FIRST_ROW stops one row early: a first-match table whose earlier rows decline answers its second-to-last row, never its fallback (pf_admits: a default VM pattern loses its hybrid prefilter)"
SAB_DOC_FIGURE="docs/design/graph_form.md §2.4 (the first-row walker's own plant). Hand-checked at lane gfu1: \`(a)b\` default RX_VM_PREFILTER \"hybrid\" -> \"none\". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3683"
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "(a)b" && grep -qF "#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && echo REACH-PFA-DEFAULT'
SAB_REACH_EXPECT="REACH-PFA-DEFAULT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (; pfr_i_ + 1 < sizeof (tab) / sizeof (tab)[0]; pfr_i_++) {'
SAB_AFTER='        for (; pfr_i_ + 2 < sizeof (tab) / sizeof (tab)[0]; pfr_i_++) {   /* SABOTAGE S3683 */'
