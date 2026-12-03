# S3777 -- the owner's ruling 2026-12-02 "zero-count-accept: width" (lane
# vlbfix2). The judging walk ENTERS a plain {0} body again (as stage 2 did,
# with its ceiling-free flag gone), so a reference, a call or a ceiling term
# inside the vanished section is judged: a re-entry stop and the per-body
# ceiling come back.
# Witness: ((?<=x(?:\1){0})a), (a(?1){0})(?<=\1)x and
# (?<=(?:a{30000}b{35536}){0}x)y move from a compile to a refusal.
# Detector: tests/lookaround/d27/vlb2_match.rxt P10, vlb_accept.py's zc and
# ceil0 pins.
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the compile and its LB, or the refusal and its offset), each LABELLED, so a
# witness that stops reaching its site is a REACH failure, not a silent
# UNDETECTED.
SAB_ID="S3777-lb-walk-enters-zero-count"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround"
SAB_DESC='the judging walk enters a repeat of maximum 0 that is not definition-only: a self-reference or self-call under {0} reads as a re-entry and a {0} body past 65535 as a ceiling fault, so ((?<=x(?:\1){0})a) and (a(?1){0})(?<=\1)x are refused'
SAB_REACH='printf W1:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?<=x(?:\1){0})a)'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; printf W2:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a(?1){0})(?<=\1)x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; printf W3:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=(?:a{30000}b{35536}){0}x)y'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='W1:define rx_VALID_LB 1
W2:define rx_VALID_LB 1
W3:define rx_VALID_LB 1'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbfix2 2026-12-02 (tools/review/plant.sh S3777): ((?<=x(?:\1){0})a) refused re-entry @1; (a(?1){0})(?<=\1)x @10 and (?<=(?:a{30000}b{35536}){0}x)y @0 stop with the walk'\''s no-rule INTERNAL ERROR (the walk stops inside the {0} body; the width table, which reads it as width 0, finds nothing to report); each is a refusal of a pattern the clean tree compiles. Canonical figure owed from run_sabotage_matrix.sh S3777.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (it->u.rep.rmax != 0) {'
SAB_AFTER='            if (it->u.rep.rmax != 0 || !it->u.rep.defonly) {   /* SABOTAGE S3777 */'
