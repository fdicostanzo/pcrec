#!/usr/bin/env bash
# S4589 ([FLAG-DEMOTE] C5, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the class-form table deny mapping (pcrec_clskit_deny_of) stops reading a row internal key, so the cls-fold lever no longer removes the byte-fold rows
# Figure: bash tests/mech/run_sabotage_matrix.sh S4589 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4589-clskit_deny_ignores_xkey'
SAB_FILE='src/gen/clskit.c'
SAB_SUITES='tunedial clspack'
SAB_DESC='the class-form table deny mapping (pcrec_clskit_deny_of) stops reading a row internal key, so the cls-fold lever no longer removes the byte-fold rows'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4589.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_denied(dn, DENY_FLAG[d].flag, DENY_FLAG[d].xkey)) m |= 1u << d;'
SAB_AFTER='        if (dn.flags & DENY_FLAG[d].flag) m |= 1u << d;   /* SABOTAGE S4589 */'
