# S3776 -- the owner's ruling 2026-12-02 "zero-count-accept: width" (lane
# vlbfix2; ids S3776-S3779 from its brief). The successor of S3695, retired
# with the site it planted: the bound `hs` is arithmetic now, and this plant
# puts stage 2's LEXICAL bound back (a repeat maximum of 0 walked as 1, in
# `hs` only; `lo`/`hi` keep 0).
# Witness: (?<=(?:a+){0}x)y, (?<=(?:a{0})*b)x and (a(?1){0})(?<=\1)x move from
# a compile (LB 1) to the unbounded refusal.
# Detector: tests/lookaround/d27/vlb2_match.rxt P10 (lookaround's corpus
# section), vlb_accept.py's zc pin (gate 3).
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the compile and its LB, or the refusal and its offset), each LABELLED, so a
# witness that stops reaching its site is a REACH failure, not a silent
# UNDETECTED.
SAB_ID="S3776-lb-zero-count-lexical"
SAB_FILE="src/opt/mrl.c"
SAB_SUITES="lookaround"
SAB_DESC='the bound hs walks a repeat of maximum 0 as if its maximum were 1 (stage 2'\''s lexical bound, superseded by the owner'\''s ruling): a {0} section is no longer width 0, so (?<=(?:a+){0}x)y and (a(?1){0})(?<=\1)x are refused unbounded instead of compiling'
SAB_REACH='printf W1:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=(?:a+){0}x)y'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; printf W2:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=(?:a{0})*b)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; printf W3:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?1){0})(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='W1:define rx_VALID_LB 1
W2:define rx_VALID_LB 1
W3:define rx_VALID_LB 1'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbfix2 2026-12-02 (tools/review/plant.sh S3776, the SAB_REACH witnesses on the planted compiler): (?<=(?:a+){0}x)y and (?<=(?:a{0})*b)x refused unbounded @0, (a(?1){0})(?<=\1)x refused unbounded @10; the definition-only control (?<=a(?(DEFINE)(?<g>b+)))x still compiles. Canonical figure owed from run_sabotage_matrix.sh S3776.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (reps == 0) return acc;
            return wm_add(m, acc, wm_mul(m, reps, cwmax_walk(a->l, m)));'
SAB_AFTER='            if (reps == 0) return m->col == WCOL_HS && !a->u.rep.defonly ? wm_add(m, acc, cwmax_walk(a->l, m)) : acc;   /* SABOTAGE S3776 */
            return wm_add(m, acc, wm_mul(m, reps, cwmax_walk(a->l, m)));'
