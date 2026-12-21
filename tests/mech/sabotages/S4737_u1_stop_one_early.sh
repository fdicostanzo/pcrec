# S4737 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- the cap's stop one early
#
# pcrec stops asking when PCREC_STAY_SKIP_CAP states are accepted. One early, N2 keeps three tables per machine.
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 block (N2's stay4 tables vanish).
SAB_ID="S4737-u1-stop-one-early"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC='pick_skip_states stops at CAP - 1 accepted states: N2'"'"'s stay4 tables vanish'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): N2'"'"'s stay4 tables vanish; codegen R-54 U1 block red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4737).'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f" | grep -qF "rx_forward_stay4[256]" && echo REACH-U1-N2-STAY4'
SAB_REACH_EXPECT='REACH-U1-N2-STAY4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (nout >= PCREC_STAY_SKIP_CAP) break;'
SAB_AFTER='        if (nout >= PCREC_STAY_SKIP_CAP - 1) break;   /* SABOTAGE S4737 */'
