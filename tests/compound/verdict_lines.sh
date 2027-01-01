# tests/compound/verdict_lines.sh -- the closing lines of run_compound_unit.sh, sourced by it and by the
# mech runner's self-test, so the runner's reader is tried on what the script really prints (r446 F1).
compound_verdict_lines() { # ONLY RAN RC
    [ -z "$1" ] || echo "test-compound: $2 group(s) run of COMPOUND_ONLY='$1'"
    [ "$3" -eq 0 ] && echo "test-compound: PASS" || echo "test-compound: FAIL"
}
