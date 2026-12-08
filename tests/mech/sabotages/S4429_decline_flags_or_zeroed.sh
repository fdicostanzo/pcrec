# S4429 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product's flags_or zeroed: the retry re-admits the product (r193 F5)
#
# Witness: the --engine=dfa arm only (r197 F9): its refusal names the decline's WHY instead of today's node text, so the pins' stderr compare against -fno-long-lookaround-dfa reddens. The auto arm is byte-equal to today bar the stamps and the trace invariant does NOT fire: the retry's `look-declined` analyses row (src/opt/select_engine.c) excludes the DFA, so the product node is never product-bearing (fallbacktable's lever trace witness, `(?<=a{65535})x`, stays green; it fires only when that row is removed too).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4429
SAB_ID="S4429-decline-flags-or-zeroed"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product'"'"'s flags_or zeroed: the retry re-admits the product (r193 F5) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4429."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'A-x65'"'"', '"'"'dfa'"'"', '"'"'A'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, PCREC_NO_LONG_LOOKAROUND_DFA,'
SAB_AFTER='      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0,'
