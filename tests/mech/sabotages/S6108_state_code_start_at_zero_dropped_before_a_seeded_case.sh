# The case "at 0" is dropped only before a case that does not ask the byte before: behind it, that byte is read at subject[-1].
# No answer shows it; state_code_check.py asks the text of the machine `zerofirst`. (`(?<=b)\G` is a pattern whose text it changes.)
SAB_ID="S6108-state-code-start-at-zero-dropped-before-a-seeded-case"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a start drops its case at 0 in front of one that reads the byte before the start'
SAB_DOC_FIGURE="docs/dev/lanes/walkerfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6108"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'(?<=b)\\\\G\' | grep -F $\'if (at == 0) goto \' >/dev/null && echo REACH-ZERO'
SAB_REACH_EXPECT="REACH-ZERO"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'while (n > 1 && c[n - 2].nway == 1 && c[n - 1].nway == 1 &&'
SAB_AFTER=$'while (n > 1 && c[n - 2].nway == 1 &&   /* SABOTAGE S6108 */'
