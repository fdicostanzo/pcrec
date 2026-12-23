# S5266 (K168, lane lbcount) -- THE SEARCH OF A `{0}` BODY ENTERS ITS DEFINE
# BODIES. libpcre2 skips a DEFINE wherever a lookbehind's own text holds it,
# under `{0}` too; only a lookahead's DEFINE bodies count. The plant drops the
# skip, so (?<=a(?:(?(DEFINE)(?<=bcd))){0})x has rx_VALID_LB 3, not 1.
# Detector: tests/lookaround/vlb_accept.py's K168 cells.
SAB_ID="S5266-lb-zero-count-define-searched"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround"
SAB_DESC='a lookbehind in a DEFINE body under {0} in another lookbehind raises rx_VALID_LB'
SAB_DOC_FIGURE='HAND-MEASURED by lane lbcount 2026-12-23 (the plant applied to a tree copy): vlb_accept.py bad=1 (clean 0).'
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(?<=a(?:(?(DEFINE)(?<=bcd))){0})x" | grep -o "define rx_VALID_LB [0-9]*"'
SAB_REACH_EXPECT='define rx_VALID_LB 1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                s->skipdef = true;'
SAB_AFTER='                s->skipdef = false;   /* SABOTAGE S5266 */'
