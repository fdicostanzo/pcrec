# S3705 — [VLOOKBEHIND] stage 2's sabotage SV14 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (\2)(\3)(a)(?<=\1)x refused (row 1 reads rows 2 and 3 at the top)
# Detector: gate 3, gate 7
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3705-lb-loop-topological-order"
SAB_FILE="src/opt/callgraph.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the one loop evaluates the components in TOPOLOGICAL order (callers first) instead of reverse topological, so a row reads its successors while they are still unsettled: (\2)(\3)(a)(?<=\1)x is refused'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(\2)(\3)(a)(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='define rx_VALID_LB 1'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV14): (\2)(\3)(a)(?<=\1)x refused (row 1 reads rows 2 and 3 at the top). Detector: gate 3, gate 7. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness is refused unbounded @11. Canonical figure owed from run_sabotage_matrix.sh S3705.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (int c = 0; c < l->ncomp; c++) {'
SAB_AFTER='    for (int c = l->ncomp - 1; c >= 0; c--) {   /* SABOTAGE S3705: callers first */'
