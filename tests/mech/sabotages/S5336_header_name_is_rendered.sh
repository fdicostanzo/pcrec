# S5336 -- lane readfix, 2026-12-24. K252: the output name in #include is caller text the rendering reads.
# Witness: tests/cli/run_cli_tests.sh, the K252 rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5336
SAB_ID="S5336-header-name-is-rendered"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="cli"
SAB_DESC='the header name goes into the artifact as plain text, so the prefix rendering rewrites the bytes that look like its placeholder'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5336."
SAB_REACH_POP='tests/cli/run_cli_tests.sh|included "\$\(hn_try .*-p myfn|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_sb_verbatim(c, cx->opt->header_name);'
SAB_AFTER='        pcrec_sb_puts(c, cx->opt->header_name);   /* SABOTAGE S5336 */'
