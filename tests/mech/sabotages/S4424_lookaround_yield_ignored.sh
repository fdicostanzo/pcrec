# S4424 -- [CHECKERS] U3 step 2 (lane u3s2, 2026-12-08; r193 F1, r194 F7): row 2's `yields_to` ignored: `look_row_admits` skips the yield test, so under the lever `-fprefilter` no longer passes the `product` row and `(?<=ab)c` refuses (a DFA-hosted product leaves no VM to attach the forced prefilter to)
#
# Witness: tests/core/run_core_tests.sh's lever leg, the yield row (r194 F7):
# `(?<=ab)c` under `-fprefilter` must compile to the VM hybrid, and the twin
# pins (review r232 F2) hold its bytes to the pre-flip default's hash; the
# plant makes it refuse. No other make test suite composes the product row
# with `-fprefilter`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4424
SAB_ID="S4424-lookaround-yield-ignored"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="core"
SAB_DESC='look_row_admits ignores yields_to: -fprefilter leaves the product row live under the lever, so the forced hybrid refuses (U3 step 2)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4424."
SAB_REACH='"$TREE/build/pcrec-harness" -fprefilter -p rx --features lookaround -o r.c --pattern "(?<=ab)c" && grep -h "RX_VM_PREFILTER \"" r.c'
SAB_REACH_EXPECT='#define RX_VM_PREFILTER "hybrid"'
SAB_COUNT=1
SAB_BEFORE='    if (r->yields_to && pcrec_opt_has(cx->opt, r->yields_to)) return false;'
SAB_AFTER='    if (0 && r->yields_to && pcrec_opt_has(cx->opt, r->yields_to)) return false; /* SABOTAGE S4424 */'
