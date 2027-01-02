# How hard a step is to guess is asked of all bytes the walk goes on with, those that stay among them.
# Seen by the number of steps by a table in `^[a-z]*(?:in|10|error|warning|POST|to|of)[xyz]`, tests/core/state_code_check.py (review r457 F7).
SAB_ID="S6154-state-code-staying-bytes-left-out-of-the-share"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the bytes that stay do not count in the whole of which one way may take nine tenths'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6154"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^[a-z]*(?:in|10|error|warning|POST|to|of)[xyz]\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLE'
SAB_REACH_EXPECT="REACH-TABLE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    uint64_t most = mass(w, s->stay), all = most;'
SAB_AFTER=$'    uint64_t most = mass(w, s->stay), all = 0;   /* SABOTAGE S6154 */'
