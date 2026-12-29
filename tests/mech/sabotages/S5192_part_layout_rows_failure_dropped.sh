# S5192 -- K99 (review r312 F3, lane oldcrashfix, 2026-12-23): the facts listing's
# second buffer. Witness: alloc_check.c W10 row `pcrec_emit_facts with parts`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5192
SAB_ID="S5192-part-layout-rows-failure-dropped"
SAB_FILE="src/dump/facts_dump.c"
SAB_SUITES="resource"
SAB_DESC='the part-layout rows are copied into --emit-facts without their buffer'\''s allocation failure, so the listing ships short as if whole'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5192."
SAB_REACH='"$TREE/build/pcrec" --emit-facts --pattern "a(b|c)+d" | grep -m1 -o "^#section part-layout"'
SAB_REACH_EXPECT='#section part-layout'
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_splice(&s, &r.sec[FD_PLPARTS]);'
SAB_AFTER='    pcrec_sb_puts(&s, r.sec[FD_PLPARTS].p ? r.sec[FD_PLPARTS].p : "");   /* SABOTAGE S5192 */'
