# S4736 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- the ask order's tie flipped
#
# pcrec asks in (stay count desc, index asc) order and keeps the first CAP accepted: today's greedy, lowest index on
# a tie. Flipped, N2's forward machine (six states at 254) chooses 7, 5, 4, 3 instead of 1-4.
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 block (N2's tables move).
SAB_ID="S4736-u1-sort-tie-flipped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC='the stay order'"'"'s tie broken by index DESCENDING: N2 chooses the highest-index states'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): N2'"'"'s stay tables move; codegen R-54 U1 block red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4736).'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f" | grep -qF "rx_forward_stay4[256]" && echo REACH-U1-N2-STAY4'
SAB_REACH_EXPECT='REACH-U1-N2-STAY4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return (a->st > b->st) - (a->st < b->st);    /* index ascending on a tie */'
SAB_AFTER='    return (a->st < b->st) - (a->st > b->st);    /* SABOTAGE S4736 */'
