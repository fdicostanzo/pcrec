# S3683 ([CHECKERS] U1, register row 19) -- THE ONE FIRST-ROW WALKER NEVER
# REACHES ITS LAST ROW.
#
# THE CLAIM (docs/design/checkers/checkers.md §2.4; internal.h `PCREC_FIRST_ROW`): a
# declared first-match table is walked by ONE walker, which returns the first
# row whose test holds and takes the table's LAST row (its fallback) when none
# before it does. Before U1 three hand-written walkers carried this loop
# (`pflw_walk`, `st_why_walk`, `pf_admit_walk`) and no sabotage row anchored
# any of them.
#
# THE SABOTAGE stops the walk one row early, so a table whose earlier rows all
# decline answers its SECOND-TO-LAST row instead of its fallback. The macro is
# SHARED, and one of its tables, the engine verdict's `engine_answer_rows[]`
# (src/opt/select_engine.c), is walked on EVERY node of every pattern: planted,
# every non-splice node answers `look-row`, whose `pcrec_look_row_of` refuses a
# node that is not a lookaround. So every compile fails LOUDLY ("internal error:
# a lookaround's lowering row was read from a node that has none") before
# `pf_admits[]` is reached; the row is detected as that whole-compiler refusal,
# not as one table's lost fallback (review r143 F7: a per-table form would need
# a per-site walker, which is what the one walker removed). REACH: `(a)b` takes
# `pf_admits[]`' `default` row (RX_VM_PREFILTER "hybrid") today.
SAB_ID="S3683-first-row-walker-skips-last-row"
SAB_FILE="src/core/internal.h"
SAB_SUITES="prefilter"
SAB_DESC="PCREC_FIRST_ROW stops one row early: a first-match table whose earlier rows decline answers its second-to-last row, never its fallback; engine_answer_rows (walked per node) then sends every node to look-row, whose accessor refuses it, so every compile is a loud internal error"
SAB_DOC_FIGURE="docs/design/checkers/checkers.md §2.4 (the first-row walker's own plant). Review r143 CHECK-1: every pattern refuses (before the accessor: rc 139); after it, the named internal error. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3683"
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "(a)b" && grep -qF "#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && echo REACH-PFA-DEFAULT'
SAB_REACH_EXPECT="REACH-PFA-DEFAULT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (; pfr_i_ + 1 < sizeof (tab) / sizeof (tab)[0]; pfr_i_++) {'
SAB_AFTER='        for (; pfr_i_ + 2 < sizeof (tab) / sizeof (tab)[0]; pfr_i_++) {   /* SABOTAGE S3683 */'
