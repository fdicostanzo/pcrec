# S4734 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- pcrec reads the admission inverted
#
# pick_skip_states reads the kit's answer as `cls.exists` (SKIP: exists 1). Inverted, every admitted state steps
# and every stepped one is chosen: N2's stay1..4 vanish, small stay sets gain tables.
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 block (N2's twelve tables; `a(b|c)+d` gains tables).
SAB_ID="S4734-u1-exists-inverted"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC='pick_skip_states reads the kit'"'"'s admission inverted: admitted states step and stepped states get stay tables'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): N2 and `a(b|c)+d` move; codegen R-54 U1 block red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4734).'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f" | grep -qF "rx_forward_stay4[256]" && echo REACH-U1-N2-STAY4'
SAB_REACH_EXPECT='REACH-U1-N2-STAY4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        int accepted = cls.exists;'
SAB_AFTER='        int accepted = !cls.exists;   /* SABOTAGE S4734 */'
