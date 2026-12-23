# S3816 -- [CHECKERS] U2c-1 INTERN-FAMILY (lane u2c1, 2026-12-03; r153 INTERN-FAMILY): `resolve_into`, the ONE home of §3.4's obligation resolution that `pay_resolve` (byte step, END view) and `pay_add` (an upcoming checker crossed) now share, KEEPS a discharged obligation.
#
# Witness: tests/core/product_check.c (core), the checker product against libpcre2 below any
# emitter. Drilled on lane u2c1's tree: product_check 116 passed, 113 failed (pinned 309).
# Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3816
SAB_ID="S3816-resolve-into-keeps-discharged"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='resolve_into keeps an obligation its checker discharged: every payload that should resolve stays pending, so a lookaround that holds never certifies its accept'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3816."
SAB_REACH_POP="tests/core/product_check.c|a\(\?=bc\)b\?|1"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case RS_DISCHARGE: return n;'
SAB_AFTER='    case RS_DISCHARGE: return obl_insert(pr, tmp, n, c, q);   /* SABOTAGE S3816 */'
