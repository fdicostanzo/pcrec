# S3710 — [VLOOKBEHIND] stage 2's sabotage SV19 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (?<=\1)(b(?<=\2))(c(?<=\1))x refused @0
# Detector: gate 7 (its row pins @19). [r124 V3-5] @0 is also an answer a naive order gives, so read this red with gate 7's pin, not alone
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3710-lb-path-stop-blames-lowest"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='a path stop on a reference is blamed on the LOWEST open walk instead of the innermost lookbehind being walked'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=\1)(b(?<=\2))(c(?<=\1))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(pattern offset 19)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV19): (?<=\1)(b(?<=\2))(c(?<=\1))x refused @0. Detector: gate 7 (its row pins @19). [r124 V3-5] @0 is also an answer a naive order gives, so read this red with gate 7'\''s pin, not alone. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness turns into an internal error @0 (@0 blamed, and @0'\''s own rule finds nothing). Canonical figure owed from run_sabotage_matrix.sh S3710.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const JStop st = lj_edge(j, it, it->u.bref.refs[0], blame, zero, &target);
            if (st != JS_NONE) return lj_stop(j, blame, st, target);'
SAB_AFTER='            const JStop st = lj_edge(j, it, it->u.bref.refs[0], blame, zero, &target);
            if (st != JS_NONE) return lj_stop(j, st == JS_REENTRY && j->onpath[target] ? j->fr[base].blame : blame, st, target);   /* SABOTAGE S3710 */'
