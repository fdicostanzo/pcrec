# S5284 (lane utfmemfix, K237, r328 F1) -- the unowned start state takes a stay
# skip even where every step of the machine has one target, so `(?s).*` reads a
# table per byte where gcc had deleted the loop.
#
# Detector: tests/codegen/run_codegen_tests.sh, the `startonedst` cells: no
# stay table in '(?s).*', and (where perf counts) one search costs the same at
# 64, 1000 and 10000 bytes.
SAB_ID="S5284-start-skip-on-one-target-machine"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC="the start state takes a stay skip on a machine whose every step has one target, so a constant-time search becomes linear in the text"
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5284. First run: docs/dev/lanes/utfmemfix_report.md.'
SAB_REACH='"$PCREC" -p rx -e byte -o "$REACH_TMP/o.c" --pattern '\''(?s).*'\'' && grep -q '\''DFA_PREFILTER "none"'\'' "$REACH_TMP/o.c" && echo REACH-SITE'
SAB_REACH_EXPECT='REACH-SITE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='lastok = stay > 191 && !onedst;'
SAB_AFTER='lastok = stay > 191; (void)onedst;   /* SABOTAGE S5284 */'
