# S3708 — [VLOOKBEHIND] stage 2's sabotage SV17 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: ((?=(?<=\2)))(a(?=(?<=\1))) compiles, and so does ((?<=\2))(a(?=(?<=\1)))
# Detector: gate 3 (accept set: a pcrec-only accept), gate 7; the opposite plant to S1455 (SV8), the pair brackets the rule
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3708-lb-walk-skips-lookahead"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the judging walk skips a lookahead'\''s body whole (K127'\''s A_LOOK arm), so it never meets a lookbehind nested in a lookahead: ((?=(?<=\2)))(a(?=(?<=\1))) compiles (libpcre2 err 125)'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?=(?<=\2)))(a(?=(?<=\1)))'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?<=\2))(a(?=(?<=\1)))'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(pattern offset 4)
(pattern offset 1)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV17): ((?=(?<=\2)))(a(?=(?<=\1))) compiles, and so does ((?<=\2))(a(?=(?<=\1))). Detector: gate 3 (accept set: a pcrec-only accept), gate 7; the opposite plant to S1455 (SV8), the pair brackets the rule. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): both witnesses compile, LB 1. Canonical figure owed from run_sabotage_matrix.sh S3708.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (!it->u.look.behind) {
                JFrame *s = lj_push(j, JF_SEARCH, blame, zero);
                lj_vpush(j->cx, &s->v, &s->n, &s->cap, it->l);
            } else'
SAB_AFTER='            if (!it->u.look.behind) {   /* SABOTAGE S3708: a lookahead skipped whole */
            } else'
