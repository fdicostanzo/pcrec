# Without byte rates 245 of the 256 byte values say nothing about a text, and under utf8 `.` alone has seven ways on.
# Seen by the form of `^.*healthcheck` under -e utf8 in tests/core/state_code_check.py, which becomes a list of words.
SAB_ID="S6135-state-code-list-of-words-without-rates"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a walk without byte rates is judged by the number of the bytes, as if that were rates'
SAB_DOC_FIGURE="docs/dev/lanes/walkutf_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6135"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-UTF8'
SAB_REACH_EXPECT="REACH-UTF8"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    const bool ask_rates = many * 2 > all, tells = ask_rates && pcrec_find_byte_rate_tells(w->m->cx);'
SAB_AFTER=$'    const bool ask_rates = many * 2 > all, tells = ask_rates && (pcrec_find_byte_rate_tells(w->m->cx) || all);   /* SABOTAGE S6135 */'
