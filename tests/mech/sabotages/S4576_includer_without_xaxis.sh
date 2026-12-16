#!/usr/bin/env bash
# S4576 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- a non-first axes.def includer omits its PCREC_XAXIS definition: the #error in axes.def refuses the build
# Figure: bash tests/mech/run_sabotage_matrix.sh S4576 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4576-includer_without_xaxis'
SAB_FILE='src/dump/axes_dump.c'
SAB_SUITES='core'
SAB_DESC='a non-first axes.def includer omits its PCREC_XAXIS definition: the #error in axes.def refuses the build'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4576.'
SAB_EXPECT=BUILD-REFUSED
SAB_REFUSAL_RE='error: #error "an includer of core/axes.def must define'
SAB_COUNT=1
SAB_BEFORE='    if ((fm) && (uint64_t)(fm) == force) f = ff;
#define PCREC_XAXIS(n, NAME, lever, defst)   /* internal keys: no public bit */'
SAB_AFTER='    if ((fm) && (uint64_t)(fm) == force) f = ff;   /* SABOTAGE S4576 */'
