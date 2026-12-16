#!/usr/bin/env bash
# S4572 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- the shipped CLI's axis arm accepts an internal key's lever spelling (a test-only denial reachable from build/pcrec)
# Figure: bash tests/mech/run_sabotage_matrix.sh S4572 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4572-shipped_cli_accepts_lever'
SAB_FILE='cli/main.c'
SAB_SUITES='axesreg'
SAB_DESC='the shipped CLIs axis arm accepts an internal keys lever spelling (a test-only denial reachable from the shipped binary)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4572.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if ((fm) && (ff)[0] && !strcmp(a, (ff))) { *flags |= (fm); return 1; }
#define PCREC_XAXIS(n, NAME, lever, defst)   /* internal keys: no public bit */'
SAB_AFTER='    if ((fm) && (ff)[0] && !strcmp(a, (ff))) { *flags |= (fm); return 1; }
#define PCREC_XAXIS(n, NAME, lever, defst) if (!strcmp(a, (lever))) return 1;   /* SABOTAGE S4572 */'
