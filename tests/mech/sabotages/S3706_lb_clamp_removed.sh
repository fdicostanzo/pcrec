# S3706 — [VLOOKBEHIND] stage 2's sabotage SV15 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: the 25-step chain and (?<=(?:(?:a{65535}){65535}){65535})x print the unbounded sentence
# Detector: gate 7 (its rows pin the ceiling sentence and its figure); tests/core/sat_arith_check.c CHECK 7
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
# SV15's SECOND plant (the clamp put back at 65536 instead of removed) has no
# row of its own: by reading, gate 7's row (a{65535})(\1\1)(?<=\2)x, which pins
# "(this one has 131070) (pattern offset 16)" (tests/reject/
# run_reject_tests.sh), turns red under it too, since that plant prints 65536
# there (review r146 SAB-7, DOC; lane vlbfix 2026-12-02).
SAB_ID="S3706-lb-clamp-removed"
SAB_FILE="src/opt/mrl.c"
SAB_FILE2="src/opt/mrl.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the clamp removed: the lookbehind entries'\'' arithmetic saturates finite lengths at UNBOUNDED, so a length past 2^40 reads as unbounded and (?<=(?:(?:a{65535}){65535}){65535})x prints the unbounded sentence instead of the ceiling'\''s'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=(?:(?:a{65535}){65535}){65535})x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(this one has more than 65535) (pattern offset 0)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV15): the 25-step chain and (?<=(?:(?:a{65535}){65535}){65535})x print the unbounded sentence. Detector: gate 7 (its rows pin the ceiling sentence and its figure); tests/core/sat_arith_check.c CHECK 7. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness prints the unbounded sentence @0. Canonical figure owed from run_sabotage_matrix.sh S3706.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_sat_add(a, b, PCREC_W_UNBOUNDED - 1);'
SAB_AFTER='    return pcrec_sat_add(a, b, PCREC_W_UNBOUNDED);   /* SABOTAGE S3706 */'
SAB_COUNT2=1
SAB_BEFORE2='    return pcrec_sat_mul(a, b, PCREC_W_UNBOUNDED - 1);'
SAB_AFTER2='    return pcrec_sat_mul(a, b, PCREC_W_UNBOUNDED);   /* SABOTAGE S3706 */'
