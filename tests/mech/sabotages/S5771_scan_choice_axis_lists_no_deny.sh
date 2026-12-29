# S5771 ([ENG-ABS-CARET] U-A4, lane caretua4; docs/spec/tuning.md section 2.64) -- `--list-axes` lists the scan-choice table without its public denial, so no reader of the listing learns of `-fno-one-pass-caret`.
#
# WHERE IT IS SEEN. tests/registry/axes_registry_check.sh: a bit of axes.def that no row of the dump carries.
SAB_ID="S5771-scan-choice-axis-lists-no-deny"
SAB_FILE="src/dump/axes_dump.c"
SAB_SUITES="axesreg"
SAB_DESC='`--list-axes` lists the scan-choice rows without the switch `-fno-one-pass-caret`'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5771."
SAB_REACH='"$PCREC" --list-axes | grep "^scan-choice.*PCREC_NO_ONE_PASS_CARET" >/dev/null && echo REACH-LISTED'
SAB_REACH_EXPECT="REACH-LISTED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                          pcrec_scan_rows[i].deny, none, 0, "", pcrec_scan_rows[i].desc);'
SAB_AFTER='                          0, none, 0, "", pcrec_scan_rows[i].desc);   /* SABOTAGE S5771 */'
