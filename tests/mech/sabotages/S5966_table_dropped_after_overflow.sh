# S5966 -- [K281] the premultiplied table's drop asked again after a DFA overflow, where the only DFA artifact is the empty one.
SAB_ID="S5966-table-dropped-after-overflow"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a very long pattern that can never match ends in "internal error" instead of a size refusal'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5966."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}(?!a)a" -o - 2>/dev/null | grep -o "ENGINE_SEL \"collapsed-prefilter\"\|DFA_TABLE \"none\""'
SAB_REACH_EXPECT='ENGINE_SEL "collapsed-prefilter"
DFA_TABLE "none"'
SAB_BEFORE='    return s->size_drop_rung < SDR_NO_PREMUL && !s->dfa_disabled &&'
SAB_AFTER='    return s->size_drop_rung < SDR_NO_PREMUL &&   /* SABOTAGE S5966 */'
