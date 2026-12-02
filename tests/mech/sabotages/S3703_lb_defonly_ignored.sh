# S3703 — [VLOOKBEHIND] stage 2's sabotage SV12 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: ((?<=\2))(a(?(DEFINE)(?<=\1))) refused re-entry @1 (it compiles, LB 1)
# Detector: gate 1 (tests/lookaround/d27/vlb2_match.rxt M127), gate 3 (accept set)
# RE-AIMED 2026-12-02 (lane vlbfix2, the owner's ruling "zero-count-accept:
# width"): a {0} section is width 0 now, so a DEFINE read as a plain {0} no
# longer changes any width, and the old witnesses (?<=a(?(DEFINE)(?<g>b+)))x
# and ((?<=x(?(DEFINE)\1))a) compile on the plant too. The mark's one reader
# left is the judging walk: a plain {0} body is SEARCHED for lookbehinds, a
# definition-only body is not (src/parse/mod_lookaround.c, the A_REP arm), so
# on the plant the DEFINE's lookbehind is walked on the open path and re-enters.
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
# Each witness is LABELLED in the probe (review r146 SAB-4, lane vlbfix
# 2026-12-02): both print the same LB line, so one unlabelled EXPECT line could
# not see the second witness expire.
SAB_ID="S3703-lb-defonly-ignored"
SAB_FILE="src/parse/mod_recursion.c"
SAB_SUITES="lookaround reject"
SAB_DESC='the definition-only mark is never set: a DEFINE body is read as a plain {0} body, which the judging walk searches for lookbehinds, so ((?<=\2))(a(?(DEFINE)(?<=\1))) walks the DEFINE'\''s lookbehind on the open path and is refused re-entry @1 (libpcre2 accepts, LB 1)'
SAB_REACH='printf W1:; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''((?<=\2))(a(?(DEFINE)(?<=\1)))'\'' 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='W1:define rx_VALID_LB 1'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV12): (?<=a(?(DEFINE)(?<g>b+)))x refused, ((?<=x(?(DEFINE)\1))a) refused. Detector: gate 3 (accept set), gate 1. HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): (?<=a(?(DEFINE)(?<g>b+)))x refused unbounded @0, ((?<=x(?(DEFINE)\1))a) refused re-entry @1. RE-MEASURED by lane vlbfix2 2026-12-02 (plant.sh S3703, after the zero-count width): the old witnesses compile on the plant; ((?<=\2))(a(?(DEFINE)(?<=\1))) is refused re-entry @1. Canonical figure owed from run_sabotage_matrix.sh S3703.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    a->u.rep.defonly = true;'
SAB_AFTER='    /* SABOTAGE S3703: a->u.rep.defonly = true; */'
