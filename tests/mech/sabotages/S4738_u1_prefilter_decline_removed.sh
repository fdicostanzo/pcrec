# S4738 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- the prefilter-owned s0 decline removed
#
# The SEARCH scan never skips out of its own start state when the prefilter owns it (`prefilter_owns_start`). Removed,
# `.*=.*` at the default engine (whose forward s0 the prefilter owns) is asked about s0 and gains a forward table.
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 witness `.*=.*` (no forward stay table today).
SAB_ID="S4738-u1-prefilter-decline-removed"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC='pick_skip_states no longer declines the prefilter-owned start state: `.*=.*` gains a forward stay table on s0'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): `.*=.*` moves; codegen R-54 U1 block red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4738).'
SAB_REACH='"$PCREC" -p rx -o - --pattern ".*=.*" | grep -qF "rx_reverse_stay0[256]" && echo REACH-U1-H-STAY'
SAB_REACH_EXPECT='REACH-U1-H-STAY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (i == exclude) { MFSTAY_DECLINE(i, "prefilter-s0"); continue; }'
SAB_AFTER='        (void)exclude;   /* SABOTAGE S4738: decline removed */'
