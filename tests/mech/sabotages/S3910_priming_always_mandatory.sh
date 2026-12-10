# S3910 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): IDENTITY-1: the priming walk declines as a MANDATORY machine whatever its host, so an optional primed build first over its Nfa refuses the compile
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3910
SAB_ID="S3910-priming-always-mandatory"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='IDENTITY-1: the priming walk declines as a MANDATORY machine whatever its host, so an optional primed build first over its Nfa refuses the compile'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3910."
SAB_REACH_POP="tests/core/product_check.c|CK_PRIMEDECLINE \}|1"
SAB_COUNT=1
SAB_BEFORE='                                    &prime_machine[a->optional]);'
SAB_AFTER='                                    &prime_machine[0]); /* SABOTAGE S3910 */'
