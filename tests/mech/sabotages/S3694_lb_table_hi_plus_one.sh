# S3694 — [VLOOKBEHIND] stage 2's sabotage SV2 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a|bc)(?<=\1)x: rx_VALID_LB 3, libpcre2 2
# Detector: gate 3's VALID_LB compare (the only red below the cap, F10); EXTRA's cap cells (a{1,255})(?<=\1)x and (a{1,127})(?<=\1\1)x cross 255 under the plant, so VLB_ACC_EXPECT goes red too ([vlb3 G12])
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3694-lb-table-hi-plus-one"
SAB_FILE="src/opt/callgraph.c"
SAB_SUITES="lookaround"
SAB_DESC='the group table'\''s hi is one too wide on a varying row (lo < hi), so (a|bc)(?<=\1)x steps back one too far: rx_VALID_LB 3 where libpcre2 says 2'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a|bc)(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='define rx_VALID_LB 2'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV2): (a|bc)(?<=\1)x: rx_VALID_LB 3, libpcre2 2. Detector: gate 3'\''s VALID_LB compare (the only red below the cap, F10); EXTRA'\''s cap cells (a{1,255})(?<=\1)x and (a{1,127})(?<=\1\1)x cross 255 under the plant, so VLB_ACC_EXPECT goes red too ([vlb3 G12]). HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): rx_VALID_LB 3. Canonical figure owed from run_sabotage_matrix.sh S3694.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    t->hi[g] = pcrec_lbw_hi(b, t);'
SAB_AFTER='    t->hi[g] = pcrec_lbw_hi(b, t) + (pcrec_lbw_lo(b, t) < pcrec_lbw_hi(b, t));   /* SABOTAGE S3694 */'
