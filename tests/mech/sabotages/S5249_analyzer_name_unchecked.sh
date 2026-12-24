# S5249 — K230: THE ANALYZER TAKES ANY --name, the compiler only a
# lowercase one (shared/ks_name.h), so it writes a bundle nobody can name.
#
# Detector: run_findings_tests.sh §16 (analyzer_forms.py), its NAMES table.
SAB_ID="S5249-name-unchecked"
SAB_FILE="analyze/main.c"
SAB_SUITES="findings"
SAB_DESC="pcrec-analyze accepts a name the compiler refuses, rc 0 (K230)"
SAB_DOC_FIGURE="findings red on §16. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5249."
SAB_REACH='printf "ab" | "$TREE/build/pcrec-analyze" --name r --retrieved d > /dev/null && echo REACH-ANALYZER-NAME'
SAB_REACH_EXPECT="REACH-ANALYZER-NAME"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_ks_name_ok(name, strlen(name))) return 0;'
SAB_AFTER='    if (pcrec_ks_name_ok(name, strlen(name)) || name) return 0;   /* SABOTAGE S5249 */'
