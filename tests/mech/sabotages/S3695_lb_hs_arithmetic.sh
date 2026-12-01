# S3695 — [VLOOKBEHIND] stage 2's sabotage SV3 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a(?1){0})(?<=\1)x, (a(?1){0})(?<=(?1))x and (?<=(?:a+){0}x)y compile
# Detector: gate 3 (accept set), gate 7
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3695-lb-hs-arithmetic"
SAB_FILE="src/opt/mrl.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the lexical bound hs reads a repeat maximum of 0 arithmetically (counted as 0, not 1), so an unbounded body hidden under {0} is bounded: (?<=(?:a+){0}x)y compiles (libpcre2 err 125)'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?1){0})(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=(?:a+){0}x)y'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(this one is unbounded) (pattern offset 10)
(this one is unbounded) (pattern offset 0)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV3): (a(?1){0})(?<=\1)x, (a(?1){0})(?<=(?1))x and (?<=(?:a+){0}x)y compile. Detector: gate 3 (accept set), gate 7. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witnesses do NOT compile: (a(?1){0})(?<=\1)x stays refused unbounded @10 (group 1 is a cycle, so its row saturates whatever hs reads), and (?<=(?:a+){0}x)y turns into an internal error @0 (the walk'\''s own item check under the {0} still stops it; the width table then finds nothing to report). Design §6.2.7'\''s "compile" does not hold; the red is gate 7'\''s sentence pin. Canonical figure owed from run_sabotage_matrix.sh S3695.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (reps == 0 && m->lexical && !a->u.rep.defonly) reps = 1;'
SAB_AFTER='            /* SABOTAGE S3695: a maximum of 0 counted as 0 in hs */'
