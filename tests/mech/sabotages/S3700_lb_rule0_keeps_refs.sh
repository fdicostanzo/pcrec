# S3700 — [VLOOKBEHIND] stage 2's sabotage SV9 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a+)(?<=\1)x prints the rule-0 sentence
# Detector: gate 7 (it pins order 4's sentence)
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3700-lb-rule0-keeps-refs"
SAB_FILE="src/opt/mrl.c"
SAB_SUITES="reject"
SAB_DESC='rule 0 keeps references: the lexical bound hs reads a backreference as the kind row'\''s ANY (1) rather than its group'\''s hs, so (a+)(?<=\1)x prints the rule-0 (not implemented) sentence instead of the unbounded one'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a+)(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(this one is unbounded) (pattern offset 4)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV9): (a+)(?<=\1)x prints the rule-0 sentence. Detector: gate 7 (it pins order 4'\''s sentence). HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness prints the not-implemented (rule-0) sentence @4. Canonical figure owed from run_sabotage_matrix.sh S3700.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            return wm_add(m, acc, m->tab ? wm_bref(m, a) : row_cwmax(a, m->any));'
SAB_AFTER='            return wm_add(m, acc, m->tab && m->col != WCOL_HS ? wm_bref(m, a) : row_cwmax(a, m->any));   /* SABOTAGE S3700 */'
