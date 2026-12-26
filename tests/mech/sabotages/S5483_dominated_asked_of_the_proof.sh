# S5483 -- [K262] THE COST ROW ASKED FOR A PROOF (src/gen/emit_dfa.c,
# `req_dominated_applies`; review r379 B): whether a test in front of the scan
# pays for itself is asked of the statement that holds the unproven run as
# REQUIRED. The kit never calls that run proven, the row declines nothing, and
# the test stands in front of a scan that is one memchr: a text without the
# first byte is compared at every position. No answer moves.
SAB_ID="S5483-dominated-asked-of-the-proof"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prechecks"
SAB_DESC="the dominated row reads the statement of the test and not of its cost, so a needed run the scan does not prove keeps the test in front of a one-byte scan that refuses the text by itself, up to 280 times dearer"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "Z(\\w+)\\s[A-Z]{3}(?=(\\d))" && grep -q "^#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-K262-RUN-BEHIND-MEMCHR'
SAB_REACH_EXPECT="REACH-K262-RUN-BEHIND-MEMCHR"
SAB_COUNT=1
SAB_BEFORE='req_walk_pres(s, REQ_ASK_COST, &pf, NULL);'
SAB_AFTER='req_walk_pres(s, REQ_ASK_FRONT, &pf, NULL);   /* SABOTAGE S5483 */'
