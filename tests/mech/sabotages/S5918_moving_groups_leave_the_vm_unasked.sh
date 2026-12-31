# S5918 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A pattern whose groups move leaves the VM although nobody asked for the DFA.
# Meant for `(a)|b` (tests/captures/fixed_cases.tsv).
SAB_ID="S5918-moving-groups-leave-the-vm-unasked"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="fixedcaps"
SAB_DESC=$'a pattern whose groups move leaves the VM although nobody asked for the DFA'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5918"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)|b\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return q->cx->opt->engine == PCREC_ENGINE_DFA && q->fit->caps_verdict == CAPV_MOVING &&'
SAB_AFTER='    return q->fit->caps_verdict == CAPV_MOVING &&   /* SABOTAGE S5918 */'
