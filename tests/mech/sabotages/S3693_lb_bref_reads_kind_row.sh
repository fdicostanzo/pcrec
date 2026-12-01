# S3693 — [VLOOKBEHIND] stage 2's sabotage SV1 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a|bc)(?<=\1)x refused (libpcre2 accepts, lb 2)
# Detector: gate 3 (vlb_accept.py: pcre2only grows), gate 1 (vlb2_cells.py), the reject accept control (a)(?<=\1)x
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3693-lb-bref-reads-kind-row"
SAB_FILE="src/opt/mrl.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the scoped walk'\''s A_BREF arm reads the kind row (ANY) instead of its group'\''s row, so every backreference in a lookbehind is a match-time length and (a|bc)(?<=\1)x is refused as not implemented'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a|bc)(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='define rx_VALID_LB 2'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV1): (a|bc)(?<=\1)x refused (libpcre2 accepts, lb 2). Detector: gate 3 (vlb_accept.py: pcre2only grows), gate 1 (vlb2_cells.py), the reject accept control (a)(?<=\1)x. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the witness is refused with the not-implemented sentence @6. Canonical figure owed from run_sabotage_matrix.sh S3693.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            return wm_add(m, acc, m->tab ? wm_bref(m, a) : row_cwmax(a, m->any));'
SAB_AFTER='            return wm_add(m, acc, row_cwmax(a, m->any));   /* SABOTAGE S3693 */'
