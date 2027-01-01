# A newline that comes back and writes (a group over it) is no part of the loop: its write would be lost.
# Witness `^(?:a|(\n))*$` under --engine=dfa: group 1 is the last newline.
SAB_ID="S6130-state-code-newline-loop-over-a-way-that-writes"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="assertions"
SAB_DESC=$'the row loop-back takes a way back that writes, and the write is left out'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6130"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern \'^(?:a|(\\n))*$\' | grep -F \'__groups(const\' >/dev/null && echo REACH-GROUP-WALK'
SAB_REACH_EXPECT="REACH-GROUP-WALK"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (!back || back->go.writes || s->writes) return false;'
SAB_AFTER=$'    if (!back || s->writes) return false;   /* SABOTAGE S6130 */'
