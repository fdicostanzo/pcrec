# S3701 — [VLOOKBEHIND] stage 2's sabotage SV10 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (?<=\1)(a) CRASHES the compiler (SIGSEGV, rc 139): the parse-time
# walk meets a reference whose group is not parsed yet (no table).
# Detector: gate 3 (the cell is declared accept, libpcre2 accepts, so the
# pcre2only count grows), gate 1. Since review r146 SAB-3 (lane vlbfix,
# 2026-12-02) vlb_accept.py's pcrec_judge scores a crash (rc < 0 or >= 128) as
# BAD on every cell, so a crash no longer passes as a refusal.
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
# vlbmerge (2026-12-03): re-anchored, intent unchanged: on the merged tree the
# parse-time judge runs after the lowering row, and its condition spans two
# lines; the plant still drops the reference arm of the deferral predicate.
SAB_ID="S3701-lb-deferral-has-call-only"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the deferral predicate stays pcrec_has_call: a lookbehind holding a reference and no call is judged at parse with no table, so the compiler crashes (SIGSEGV) on (?<=\1)(a) instead of compiling it'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=\1)(a)'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='define rx_VALID_LB 1'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV10): (?<=\1)(a) refused at parse. Detector: gate 3, gate 1. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): the compiler SEGFAULTS on (?<=\1)(a) (the parse-time walk meets a reference whose group is not parsed yet: no table, refs unresolved); a crash, not a clean refusal. Canonical figure owed from run_sabotage_matrix.sh S3701.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        && !pcrec_has_call(body) && !pcrec_has_bref(body)) {'
SAB_AFTER='        && !pcrec_has_call(body)) {   /* SABOTAGE S3701 */'
