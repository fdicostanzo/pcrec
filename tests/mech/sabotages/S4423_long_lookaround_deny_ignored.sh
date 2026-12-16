# S4423 -- [CHECKERS] U3 step 2 (lane u3s2, 2026-12-08; D119 item 5, r193 F22): row 2's deny ignored: `look_row_admits` skips its `deny` test, so `-fno-long-lookaround-dfa` no longer passes the `product` row and a lever compile under the deny still hosts the lookaround on the DFA
#
# A dead deny passes every answer-level re-aim (the VM and the product agree by
# design), so this row is the deny's only binding.
# Witness: tests/core/run_core_tests.sh's lever leg, the deny row (r194 F6):
# `(?<=ab)c` under `-fno-long-lookaround-dfa` must read
# RX_ENGINE "vm" with the fallback's WHY, and the twin pins (review r232 F2) hold its bytes to the pre-flip default's hash; the plant
# makes it "dfa". The plant is NARROW: only row 2's deny is skipped, row 1's
# `--harness=no-ctx-node` deny still holds (r196 CHECKS-5).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4423
SAB_ID="S4423-long-lookaround-deny-ignored"
SAB_FILE="src/parse/ctxnode.c"
SAB_SUITES="core"
SAB_DESC='look_row_admits ignores the row deny: -fno-long-lookaround-dfa leaves the product row live (U3 step 2; re-aimed at 4a: the probe without the lever)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4423."
SAB_REACH='"$TREE/build/pcrec" -fno-long-lookaround-dfa -p rx --features lookaround -o r.c --pattern "(?<=ab)c" && grep -h "RX_ENGINE \"" r.c'
SAB_REACH_EXPECT='#define RX_ENGINE "vm"'
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_denied(pcrec_cx_denies(cx), r->deny, r->xdeny)) return false;'
SAB_AFTER='    if (r->deny != PCREC_NO_LONG_LOOKAROUND_DFA && pcrec_denied(pcrec_cx_denies(cx), r->deny, r->xdeny)) return false; /* SABOTAGE S4423 */'
