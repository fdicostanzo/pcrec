# S5264 (K168, lane lbcount) -- A DEFINE-HELD LOOKBEHIND NO LOOKBEHIND REACHES
# COUNTS TOWARD LB AGAIN. The pending driver's last pass judges it without
# counting it; the plant counts it, so rx_VALID_LB of
# (?<=a(?(DEFINE)(?<=bcd)))x is 3 where libpcre2's MAXLOOKBEHIND is 1, and
# -futf-check refuses a subject libpcre2 matches.
# Detectors: tests/lookaround/vlb_accept.py's K168 cells; tests/utfcheck's LB
# table and its rows of that pattern.
SAB_ID="S5264-lb-define-held-counts"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround utfcheck"
SAB_DESC='a lookbehind in a DEFINE body in another lookbehind, reached by no lookbehind, raises rx_VALID_LB'
SAB_DOC_FIGURE='HAND-MEASURED by lane lbcount 2026-12-23 (the plant applied to a tree copy): vlb_accept.py bad=6 (clean 0); tests/utfcheck 37 checks fail (clean 0).'
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(?<=a(?(DEFINE)(?<=bcd)))x" | grep -o "define rx_VALID_LB [0-9]*"'
SAB_REACH_EXPECT='define rx_VALID_LB 1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        j->uncounted = pass == 1;'
SAB_AFTER='        j->uncounted = false;   /* SABOTAGE S5264 */'
