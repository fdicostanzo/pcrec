#!/usr/bin/env bash
# S4590 ([FLAG-DEMOTE] C5, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the in-emitter deny map (pcrec_memfn_denies) stops reading a row internal key, so the run-overlap lever sends no MF_D_RUN_OVERLAP and the kit still renders word compares
# Figure: bash tests/mech/run_sabotage_matrix.sh S4590 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4590-memfn_deny_map_ignores_xkey'
SAB_FILE='src/gen/memfn_sites.c'
SAB_SUITES='codegen'
SAB_DESC='the in-emitter deny map (pcrec_memfn_denies) stops reading a row internal key, so the run-overlap lever sends no MF_D_RUN_OVERLAP and the kit still renders word compares'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4590.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_denied(dn, deny_map[i].flag, deny_map[i].xkey)) d |= deny_map[i].mf;'
SAB_AFTER='        if (dn.flags & deny_map[i].flag) d |= deny_map[i].mf;   /* SABOTAGE S4590 */'
