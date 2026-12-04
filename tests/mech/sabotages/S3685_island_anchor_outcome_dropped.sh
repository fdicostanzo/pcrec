# S3685 ([CHECKERS] U1) -- THE ISLAND ROW LOSES ITS ANCHOR OUTCOME.
#
# THE CLAIM (checkers.md §2.3: the island stays an `analyses[]` per-PATTERN
# row with THREE outcomes): a start anchor beside a Unicode word boundary admits
# NO engine (the character-stepped machine has no attempt form), which no
# per-node row of `engine_answer_rows[]` could carry. No row anchored the anchor
# outcome before U1.
#
# THE SABOTAGE answers DFA-only whatever the anchor. Witness: `(*UCP)^\bfoo`
# under `-e utf8` refuses (rc 1, ISLAND_ANCHOR_WHY) today; under the plant it
# still refuses, but through a downstream internal error rather than the
# anchor's own diagnostic (review r143 CHECK-5), which the reject suite sees.
SAB_ID='S3685-island-anchor-outcome-dropped'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='reject ucp'
SAB_DESC='forces_island answers DFA-only beside a start anchor instead of no engine, so (*UCP)^\bfoo under -e utf8 refuses through a downstream internal error instead of naming the anchor (ISLAND_ANCHOR_WHY)'
SAB_DOC_FIGURE='checkers.md §2.4 (the island plant). Hand-checked at lane gfu1: today rc 1 with ISLAND_ANCHOR_WHY. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3685'
SAB_REACH='"$PCREC" -p rx -e utf8 --features all -o "$REACH_TMP/o.c" --pattern "(*UCP)^\\bfoo" 2>&1 | grep -qF "beside a word boundary over the Unicode word set" && echo REACH-ISLAND-ANCHOR'
SAB_REACH_EXPECT='REACH-ISLAND-ANCHOR'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    { ISLAND_ANCHOR_WHY,  ix_start_anchor, 0u },'
SAB_AFTER='    { ISLAND_ANCHOR_WHY,  ix_start_anchor, ENGM_DFA },   /* SABOTAGE S3685 */'
# re-anchored by u2e2b1 (U2e-2 R10, 2026-12-04): forces_island reads the exclusion list (x = the excluded node)
# re-anchored and NARROWED by u2e2b1fix (r170 CHECKSMOVED-1 + MEMSTRUCT-3, 2026-12-04): the island table's
# `mask` column; only the start-anchor row admits the DFA, the product row (S4006's) keeps admitting none
