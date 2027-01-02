# Flat rates are no more a claim than none, and have to choose alike (findings.md section 4).
# Seen by the forms under the flat analysis in tests/core/state_code_check.py.
SAB_ID="S6138-findings-flat-rates-tell-bytes-apart"
SAB_FILE="src/core/findings.c"
SAB_SUITES="core"
SAB_DESC=$'a flat byte-rate table counts as one that tells bytes apart'
SAB_DOC_FIGURE="docs/dev/lanes/walkutf_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6138"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-UTF8'
SAB_REACH_EXPECT="REACH-UTF8"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    return pcrec_find_normalize(equal, flat) != 0 || memcmp(rate, flat, sizeof flat) != 0;'
SAB_AFTER=$'    return pcrec_find_normalize(equal, flat) == 0;   /* SABOTAGE S6138 */'
