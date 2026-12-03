# S3697 — [VLOOKBEHIND] stage 2's sabotage SV5 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (?J)(?:(?<n>a)|(?<n>b))(?<=\k<n>)x compiles
# Detector: gate 3, gate 7
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3697-lb-dupname-dropped"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the duplicate-name rule dropped: the judging walk reads a reference by a duplicated name through its first group, so (?J)(?:(?<n>a)|(?<n>b))(?<=\k<n>)x compiles (libpcre2 err 125)'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?J)(?:(?<n>a)|(?<n>b))(?<=\k<n>)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='a lookbehind may not contain a backreference by a duplicated group name (pattern offset 23)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV5): (?J)(?:(?<n>a)|(?<n>b))(?<=\k<n>)x compiles. Detector: gate 3, gate 7. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness compiles, LB 1. Canonical figure owed from run_sabotage_matrix.sh S3697.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (it->u.bref.nrefs > 1) return lj_stop(j, blame, JS_FAULT, -1);'
SAB_AFTER='            /* SABOTAGE S3697: the duplicate-name stop dropped */'
