# S4739 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- the ride-along stay primitive inverted
#
# pcrec_dstate_stays (src/core/internal.h, register row 52's ride-along) is the tree's one spelling of a pure stay:
# the stay set, pick_skip_states' count, cand_from_escapes and scanedge.c's three self-loop tests read it. Inverted,
# every stay set is its complement.
# NET: tests/codegen/run_codegen_tests.sh (the R-54 U1 block and the older skip-state checks); answers move too.
SAB_ID="S4739-u1-dstate-stays-ne"
SAB_FILE="src/core/internal.h"
SAB_SUITES="codegen"
SAB_DESC='pcrec_dstate_stays answers `!=`: every stay set is its complement (stay tables, exit sets and scan-edge self-loops all move)'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): every witness moves; codegen red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4739).'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f" | grep -qF "rx_forward_stay4[256]" && echo REACH-U1-N2-STAY4'
SAB_REACH_EXPECT='REACH-U1-N2-STAY4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return d->tr[cls] == self;'
SAB_AFTER='    return d->tr[cls] != self;   /* SABOTAGE S4739 */'
