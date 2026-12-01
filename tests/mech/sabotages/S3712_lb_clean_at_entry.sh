# S3712 — [VLOOKBEHIND] stage 2's sabotage SV21 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (?<=(x(?<=\2)))(b\1)y compiles
# Detector: gate 7 (its row pins @6, order 3)
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3712-lb-clean-at-entry"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="reject"
SAB_DESC='the CLEAN mark set at ENTRY instead of at return, so a group re-met inside its own walk is skipped as settled: (?<=(x(?<=\2)))(b\1)y COMPILES (a silent accept) instead of refused @6'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=(x(?<=\2)))(b\1)y'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='(pattern offset 6)'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV21): (?<=(x(?<=\2)))(b\1)y compiles. Detector: gate 7 (its row pins @6, order 3). HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness compiles, LB 2 (a silent accept). Re-aimed from the design'\''s site: the judging walk tests the PATH before the mark at a reference (lj_edge), so a mark set at entry there is never read before the path bit; the inline-group arm (A_CAP) is the site where an entry-time mark is read, and the witness'\''s group 1 is entered there. Canonical figure owed from run_sabotage_matrix.sh S3712.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            JFrame *g = lj_push_alt(j, it->l, blame, zero);
            g->item = it;
            g->mark = id;'
SAB_AFTER='            JFrame *g = lj_push_alt(j, it->l, blame, zero);
            g->item = it;
            g->mark = id;
            if (id >= 0) j->clean[id] = 1;   /* SABOTAGE S3712: CLEAN at entry */'
