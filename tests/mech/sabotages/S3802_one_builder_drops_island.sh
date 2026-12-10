# S3802 -- [CHECKERS] U2b r154 (lane gfu2bfix2, 2026-12-03; review r154 UNPLANTED-NETS, the critic's V4): the one NFA builder (`pcrec_build_nfa`, r153 ISLAND-VARIANT) drops its record's `island` member: an island lowering builds a byte NFA, and every character-stepped compile refuses (LOUD) instead of building its character-stepped machine.
#
# Witness: the character-stepped corpus (tests/ucp/island.rxt through
# tests/ucp/run_charstep_tests.sh). product_check is GREEN under it (no
# checker host is an island, DFA_INVARIANT forbids one); review r154's
# verify measured `-e utf8 --ucp '\bé\b'` refusing on the plant. Read the
# current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3802
SAB_ID="S3802-one-builder-drops-island"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="charstep"
SAB_DESC='the one NFA builder ignores its lowering record'\''s island member: an island NFA is built as a byte NFA, so every character-stepped (UCP \b under utf8) compile refuses instead of building its character-stepped DFA'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3802."
SAB_REACH='"$PCREC" -e utf8 --ucp --features all -p rx -o "$REACH_TMP/o0.c" --pattern "\\bé\\b" >/dev/null 2>&1 && grep -c "RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o0.c"'
SAB_REACH_EXPECT="1"
SAB_COUNT=1
SAB_BEFORE='    NB b = { cx, nfa, reverse, 0, collapse, lower, 0, lower->island, optional };'
SAB_AFTER='    NB b = { cx, nfa, reverse, 0, collapse, lower, 0, false, optional }; /* SABOTAGE S3802 */'
