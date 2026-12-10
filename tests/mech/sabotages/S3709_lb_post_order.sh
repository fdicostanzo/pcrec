# S3709 — [VLOOKBEHIND] stage 2's sabotage SV18 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a(?<=b+(?<=(?1))))x refused @8 (the nested lookbehind; the design's
# @7 was miscounted, review r146 SAB-5), (?<=b+(?<=c+))x @6
# Detector: gate 7 (its rows pin @2 and @0)
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3709-lb-post-order"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='post-order: every lookbehind nested in another is judged before the one containing it (rev 5.1'\''s order), so a nested refusal is reported at the nested offset'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?<=b+(?<=(?1))))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=b+(?<=c+))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(this one is unbounded) (pattern offset 2)
(this one is unbounded) (pattern offset 0)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV18): (a(?<=b+(?<=(?1))))x refused @7, (?<=b+(?<=c+))x @6. Detector: gate 7 (its rows pin @2 and @0). HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): (a(?<=b+(?<=(?1))))x refused re-entry @8 (the design'\''s @7 is the nested lookbehind'\''s offset, which is 8), (?<=b+(?<=c+))x refused unbounded @6. Canonical figure owed from run_sabotage_matrix.sh S3709.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const LbRefusal pass = { NULL, NULL };
    const int base = j->nfr;'
SAB_AFTER='    const LbRefusal pass = { NULL, NULL };
    {   /* SABOTAGE S3709: post-order, nested lookbehinds first */
        const Ast **s = NULL;
        int sn = 0, sc = 0;
        lj_vpush(j->cx, &s, &sn, &sc, l->l);
        while (sn) {
            const Ast *q = s[--sn];
            if (pcrec_lookaround_width_pending(q)) {
                const LbRefusal r = lj_walk(j, (Ast *)q);
                if (r.x) return r;
                continue;
            }
            const Ast *k[2];
            const int nk = lj_kids(q, k);
            for (int i = 0; i < nk; i++) lj_vpush(j->cx, &s, &sn, &sc, k[i]);
        }
    }
    const int base = j->nfr;'
