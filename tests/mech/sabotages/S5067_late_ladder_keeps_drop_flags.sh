#!/usr/bin/env bash
# S5067 (lane stackfix, review r304 UNROLL-2) -- the late ladder starts under the deny flags and internal keys the drop rows left, so a rung it measured is not what the final attempt compiles and the compile ends in an internal error; run_size_term.sh 3d, 'dropped parts come back'
SAB_ID='S5067-late_ladder_keeps_drop_flags'
SAB_FILE='src/core/compile.c'
SAB_SUITES='sizeterm'
SAB_REACH_POP='tests/codegen/run_size_term.sh|^WORDS=|1'
SAB_DESC='the late ladder starts under the deny flags and internal keys the drop rows left, so a rung it measured is not what the final attempt compiles and the compile ends in an internal error; run_size_term.sh 3d, '"'"'dropped parts come back'"'"''
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5067.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    *rs = late.rows;
'
SAB_AFTER='                    { const uint64_t f = rs->flags; const PcrecXSet x = rs->xdeny;
                      *rs = late.rows; rs->flags = f; rs->xdeny = x; }   /* SABOTAGE S5067 */
'
