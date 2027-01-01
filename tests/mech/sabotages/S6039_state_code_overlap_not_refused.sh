# state_code_check.c hands the writer records that break a promise of state_code.h, one a clause of the check; each has to be refused by its own reason.
SAB_ID="S6039-state-code-overlap-not-refused"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the record check lets a byte take two ways'
SAB_DOC_FIGURE="docs/dev/lanes/onewab_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6039"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'            if (pcrec_code_meet(x[i].in, x[j].in)) refuse(w, s, "a byte takes two ways");\n'
SAB_AFTER=$'            if (false && pcrec_code_meet(x[i].in, x[j].in)) refuse(w, s, "a byte takes two ways");   /* SABOTAGE S6039 */\n'
