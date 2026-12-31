# S6021 ([ENG-TDFA] U4d-iv, lane capu4d7; D257, TEMPORARY: goes with the row it guards) -- the landmark walk takes a pattern with groups that the window search left to the forward scan.
# Detector: tests/captures/run_split.sh (its text part asks libpcre2 how many byte values each place admits, and holds the scan to the answer).
SAB_ID="S6021-kept-scan-row-gone-from-landmark-walk"
SAB_FILE="src/gen/lmwalk.c"
SAB_SUITES="vmfree"
SAB_DESC='the landmark walk takes a pattern with groups that the window search left to the forward scan'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6021."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "([aeiou])[bcdfg][hjklm][npqrs][tvwxz][AEIOU][BCDFG][HJKLM][NPQRS][TVWXZ]" | grep "^#define RX_DFA_SCAN \"unanchored\"" >/dev/null && echo REACH-KEPT'
SAB_REACH_EXPECT="REACH-KEPT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static bool lc_narrow(LmSt *st) { return !pcrec_wide_groups(st->cx); }'
SAB_AFTER='static bool lc_narrow(LmSt *st) { (void)st; return true; }   /* SABOTAGE S6021 */'
