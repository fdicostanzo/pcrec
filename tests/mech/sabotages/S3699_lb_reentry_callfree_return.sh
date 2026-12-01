# S3699 — [VLOOKBEHIND] stage 2's sabotage SV7 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a(?<=\1))x compiles; ((?<=\2)a)(b(?1))?x stays refused (the pair discriminates)
# Detector: gate 7's call-free row
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3699-lb-reentry-callfree-return"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='the re-entry stop keeps stage 1'\''s call-free early return: in a pattern with no call a re-entered group is read as a settled one, so (a(?<=\1))x compiles while ((?<=\2)a)(b(?1))?x stays refused'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?<=\1))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?<=\2)a)(b(?1))?x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(pattern offset 2)
(pattern offset 1)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV7): (a(?<=\1))x compiles; ((?<=\2)a)(b(?1))?x stays refused (the pair discriminates). Detector: gate 7'\''s call-free row. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): (a(?<=\1))x compiles, LB 1; ((?<=\2)a)(b(?1))?x stays refused @1. Canonical figure owed from run_sabotage_matrix.sh S3699.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (lj_contains(j, rid, lj_id(j, item)) || j->onpath[rid]) {
        *target = rid;'
SAB_AFTER='    if (lj_contains(j, rid, lj_id(j, item)) || j->onpath[rid]) {
        if (!pcrec_has_call(pcrec_group_root(j->tab, 0)))   /* SABOTAGE S3699: the call-free early return */
            return lj_check(j, &j->fr[j->nfr - 1], item) ? JS_FAULT : JS_NONE;
        *target = rid;'
