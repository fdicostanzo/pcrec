#!/usr/bin/env bash
# S4570 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- a compound part compiles without its parent's internal deny set (the carrier is dropped)
# Figure: bash tests/mech/run_sabotage_matrix.sh S4570 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4570-compound_part_drops_xdeny'
SAB_FILE='src/core/compound.c'
SAB_SUITES='compound island'
SAB_DESC='a compound part compiles without its parents internal deny set (the carrier is dropped)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4570.'
SAB_EXPECT=
SAB_COUNT=1
SAB_BEFORE='                             .xdeny = xdeny };'
SAB_AFTER='                             };   /* SABOTAGE S4570 */'
