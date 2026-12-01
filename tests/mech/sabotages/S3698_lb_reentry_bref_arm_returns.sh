# S3698 — [VLOOKBEHIND] stage 2's sabotage SV6 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a(?<=\1))x compiles
# Detector: gate 3, gate 7
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3698-lb-reentry-bref-arm-returns"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the judging walk'\''s A_BREF arm returns (stage 1'\''s): a reference is a leaf read off the table, never an edge, so (a(?<=\1))x compiles (libpcre2 err 125)'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?<=\1))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='a lookbehind'\''s length may not depend on a group that contains it (pattern offset 2)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV6): (a(?<=\1))x compiles. Detector: gate 3, gate 7. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness compiles, LB 1. Canonical figure owed from run_sabotage_matrix.sh S3698.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        case A_BREF: {
            if (it->u.bref.nrefs > 1) return lj_stop(j, blame, JS_FAULT, -1);
            int target = -1;
            const JStop st = lj_edge(j, it, it->u.bref.refs[0], blame, zero, &target);
            if (st != JS_NONE) return lj_stop(j, blame, st, target);
            continue;
        }'
SAB_AFTER='        case A_BREF:   /* SABOTAGE S3698: a reference is a leaf */
            break;'
