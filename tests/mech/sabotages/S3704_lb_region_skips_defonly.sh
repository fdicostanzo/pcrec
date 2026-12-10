# S3704 — [VLOOKBEHIND] stage 2's sabotage SV13 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a(?(DEFINE)(?<g>(?<=\1)b)))x compiles
# Detector: gate 7, gate 3
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3704-lb-region-skips-defonly"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the judging walk'\''s numbering skips a definition-only node'\''s subtree too, so a lookbehind inside a DEFINE has no place in its group'\''s region and (a(?(DEFINE)(?<g>(?<=\1)b)))x compiles (libpcre2 err 125)'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?(DEFINE)(?<g>(?<=\1)b)))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(pattern offset 17)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV13): (a(?(DEFINE)(?<g>(?<=\1)b)))x compiles. Detector: gate 7, gate 3. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness compiles, LB 1. Canonical figure owed from run_sabotage_matrix.sh S3704.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        lj_vpush(cx, &stk, &ns, &cs, NULL);
        const Ast *k[2];
        const int nk = lj_kids(a, k);'
SAB_AFTER='        lj_vpush(cx, &stk, &ns, &cs, NULL);
        const Ast *k[2];
        const int nk = (a->k == A_REP && a->u.rep.defonly) ? 0 : lj_kids(a, k);   /* SABOTAGE S3704 */'
