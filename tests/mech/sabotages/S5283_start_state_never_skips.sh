#!/usr/bin/env bash
# S5283 (lane utfmemchr, K237 ride-along) -- the start state is excluded from
# the stay skips whether or not a prefilter owns it.
#
# Detector: tests/codegen/run_codegen_tests.sh, the `startskip` cell: `$[^\n]*`
# starts in a state with no prefilter and must skip there.
SAB_ID="S5283-start-state-never-skips"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC="a start state no prefilter owns gets no stay skip, so \$[^\\n]* steps byte by byte"
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5283. First run: docs/dev/lanes/utfmemchr_report.md.'
SAB_REACH='"$PCREC" -p rx -e byte -o "$REACH_TMP/o.c" --pattern '\''$[^\n]*'\'' && grep -q '\''rx_forward_stay'\'' "$REACH_TMP/o.c" && echo REACH-SITE'
SAB_REACH_EXPECT='REACH-SITE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='dir->prefilter_owns_start && f->pf->u.pf.emit'
SAB_AFTER='dir->prefilter_owns_start /* SABOTAGE S5283 */'
