# S5775 (K271, lane k271; docs/spec/limits.md section 3.3.3) -- the limit is asked under `--engine=dfa` too.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5775-one-pass-work-bound-under-engine-dfa"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the limit on the one-pass search is asked where the caller named the DFA engine: a pattern it can build is given to the attempt scan'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5775."
SAB_REACH='"$PCREC" -e utf8 --engine=dfa -p rx -o - --pattern "(?:^|x)(?:\\d{3,6}\\w (?:\\p{Lu}\\S\\w+\\d{1,21})x\\w{1,13})+ [ab]," 2>/dev/null | grep "^#define RX_DFA_SCAN \"unanchored\"" >/dev/null && echo REACH-DEAR-ONE-PASS'
SAB_REACH_EXPECT="REACH-DEAR-ONE-PASS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        cx->opt->engine != PCREC_ENGINE_AUTO ||
        pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER))'
SAB_AFTER='        pcrec_opt_has(cx->opt, PCREC_FORCE_PREFILTER))   /* SABOTAGE S5775 */'
