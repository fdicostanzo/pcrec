# S5159 -- K184 (lane oldcrash, 2026-12-23): the storage word of a kept entry is
# written before the scaffold bracket opens, so the bracket opens mid-line and
# every request that keeps `next` static is refused with an internal error.
# Witness: tests/compound check_entries.py's keep-next cells and
# check_entry_answers.py.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5159
SAB_ID="S5159-kept-next-bracket-mid-line"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="compound"
SAB_DESC='the kept iterator storage word (static) is written ahead of its scaffold bracket: the request is refused (K184 re-opened)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5159."
SAB_REACH='"$TREE/build/pcrec" -p rx -o - --pattern abc | grep -o "int rx_next(rx_iter" | head -1'
SAB_REACH_EXPECT='int rx_next(rx_iter'
SAB_COUNT=1
SAB_BEFORE='            if (SCAF) pcrec_sb_scaffold_open(sb);                            \
            if (l_ == PCREC_LINK_STATIC) pcrec_sb_puts(sb, "static ");       \'
SAB_AFTER='            if (l_ == PCREC_LINK_STATIC) pcrec_sb_puts(sb, "static ");       \
            if (SCAF) pcrec_sb_scaffold_open(sb); /* SABOTAGE S5159 */       \'
