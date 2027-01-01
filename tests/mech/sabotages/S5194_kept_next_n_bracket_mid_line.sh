# S5194 -- K184 (review r312 F7, lane oldcrashfix, 2026-12-23): S5159's defect on
# `next_n` alone, which only the `keep-next_n` request keeps. Witness here: group k184
# (K184's answers). check_entries.py (B0) sees it too; this row does not run it.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5194
SAB_ID="S5194-kept-next-n-bracket-mid-line"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k184"
SAB_DESC='the kept batch iterator'\''s storage word is written ahead of its scaffold bracket: a request that keeps next_n is refused (K184 for that entry alone)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5194."
SAB_REACH='"$TREE/build/pcrec" -p rx -o - --pattern abc | grep -o -m1 "size_t rx_next_n(rx_iter"'
SAB_REACH_EXPECT='size_t rx_next_n(rx_iter'
SAB_COUNT=1
SAB_BEFORE='            if (SCAF) pcrec_sb_scaffold_open(sb);                            \
            if (l_ == PCREC_LINK_STATIC) pcrec_sb_puts(sb, "static ");       \'
SAB_AFTER='            const bool late_ = (E) == PCREC_ENTRY_NEXT_N && l_ == PCREC_LINK_STATIC; /* S5194 */\
            if (SCAF && !late_) pcrec_sb_scaffold_open(sb);                  \
            if (l_ == PCREC_LINK_STATIC) pcrec_sb_puts(sb, "static ");       \
            if (SCAF && late_) pcrec_sb_scaffold_open(sb);                   \'
