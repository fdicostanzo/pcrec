# S3703 — [VLOOKBEHIND] stage 2's sabotage SV12 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (?<=a(?(DEFINE)(?<g>b+)))x refused, ((?<=x(?(DEFINE)\1))a) refused
# Detector: gate 3 (accept set), gate 1
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
# Each witness is LABELLED in the probe (review r146 SAB-4, lane vlbfix
# 2026-12-02): both print the same LB line, so one unlabelled EXPECT line could
# not see the second witness expire.
SAB_ID="S3703-lb-defonly-ignored"
SAB_FILE="src/parse/mod_recursion.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the definition-only mark is never set: a DEFINE is read as {0}, which the lexical bound counts as 1, so (?<=a(?(DEFINE)(?<g>b+)))x is refused (a stage-1 regression; libpcre2 accepts)'
SAB_REACH='printf W1:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<=a(?(DEFINE)(?<g>b+)))x'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"; printf W2:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?<=x(?(DEFINE)\1))a)'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='W1:define rx_VALID_LB 1
W2:define rx_VALID_LB 1'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV12): (?<=a(?(DEFINE)(?<g>b+)))x refused, ((?<=x(?(DEFINE)\1))a) refused. Detector: gate 3 (accept set), gate 1. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): (?<=a(?(DEFINE)(?<g>b+)))x refused unbounded @0, ((?<=x(?(DEFINE)\1))a) refused re-entry @1. Canonical figure owed from run_sabotage_matrix.sh S3703.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    a->u.rep.defonly = true;'
SAB_AFTER='    /* SABOTAGE S3703: a->u.rep.defonly = true; */'
