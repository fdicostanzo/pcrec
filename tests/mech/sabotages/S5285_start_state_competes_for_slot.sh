# S5285 (lane utfmemfix, K237, r328 F2) -- the unowned start state competes for
# the four skip slots by state number again, so it takes one a later state
# wants.
#
# Detector: tests/codegen/run_codegen_tests.sh, the `startlast` cell: the
# four-slot pattern skips in four states and not in its start state.
SAB_ID="S5285-start-state-competes-for-a-slot"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC="the start state is picked like any other, so it displaces a later state's skip"
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5285. First run: docs/dev/lanes/utfmemfix_report.md.'
SAB_REACH='"$PCREC" -p rx -e byte --features all -o "$REACH_TMP/o.c" --pattern '\''(?<=a)|b[^c]*c[^d]*d[^e]*e[^f]*f'\'' && grep -q '\''rx_forward_stay8'\'' "$REACH_TMP/o.c" && echo REACH-SITE'
SAB_REACH_EXPECT='REACH-SITE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (i == last) { lastok = stay > 191 && !onedst; continue; }'
SAB_AFTER='if (i == last && (onedst || stay <= 191)) continue;   /* SABOTAGE S5285 */'
