# S5777 (K271, lane k271; docs/spec/limits.md section 3.3.3) -- the limit is asked of a pattern with an `&`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5777-one-pass-work-bound-on-a-filter"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the limit on the one-pass search is asked of a pattern with an `&`, which has no VM to go to'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5777."
SAB_REACH='"$PCREC" -e utf8 --no-captures --features all,bool-ops -p rx -o - --pattern "(?:^|x)(?:\\d{3,6}\\w (?:\\p{Lu}\\S\\w+\\d{1,21})x\\w{1,13}&~zz)+ [ab]," 2>/dev/null | grep "^#define RX_DFA_SCAN \"unanchored\"" >/dev/null && echo REACH-DEAR-ONE-PASS'
SAB_REACH_EXPECT="REACH-DEAR-ONE-PASS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!nfa->lower.present || cx->span ||'
SAB_AFTER='    if (!nfa->lower.present ||   /* SABOTAGE S5777 */'
