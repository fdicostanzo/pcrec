# S3702 — [VLOOKBEHIND] stage 2's sabotage SV11 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a|\2)(b|\1)(?<=\1)x moves from the unbounded refusal @12 to the
# walk's no-rule INTERNAL-ERROR default @12 ("a lookbehind's walk stopped with
# no rule to report"): the path stop still meets the cycle and the zero rows
# leave the width table nothing to report. It does NOT compile.
# Detector: gate 7 (the sentence/offset pin). Gate 3 cannot see it: the
# witness is refused on both sides. (Re-cut 2026-12-02, lane vlbfix, review
# r146 SAB-2; design §6.2.7 SV11 is corrected at its next revision.)
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3702-lb-cycle-starts-at-zero"
SAB_FILE="src/opt/callgraph.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the cycle saturation bypassed: a row of the followed column starts at 0 instead of the top, so a reference cycle reads [0,0] (an UNDER-estimate) and the refusal of (a|\2)(b|\1)(?<=\1)x falls to the no-rule internal-error default'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a|\2)(b|\1)(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(this one is unbounded) (pattern offset 12)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV11): (a|\2)(b|\1)(?<=\1)x compiles. Detector: gate 3, gate 7. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness turns into an internal error @12 (the walk'\''s path stop still meets the cycle; the zero rows leave the width table nothing to report). Design §6.2.7'\''s "compiles" does not hold; the red is gate 7'\''s sentence pin. Canonical figure owed from run_sabotage_matrix.sh S3702.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    t->lo[g] = PCREC_MINW_MAX;
    t->hi[g] = PCREC_W_UNBOUNDED;
    t->hs[g] = PCREC_W_UNBOUNDED;'
SAB_AFTER='    t->lo[g] = 0;   /* SABOTAGE S3702: the saturation bypassed */
    t->hi[g] = 0;
    t->hs[g] = 0;'
