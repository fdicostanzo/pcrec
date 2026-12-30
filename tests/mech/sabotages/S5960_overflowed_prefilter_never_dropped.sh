# S5960 -- [K278] the fault itself: after a DFA overflow the prefilter is never dropped for its size (limits.md §8.4¶5a).
SAB_ID="S5960-overflowed-prefilter-never-dropped"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a pattern whose collapsed prefilter alone is too large is refused after a DFA overflow'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5960."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}" -o - 2>/dev/null | grep -o "size cap retry, hybrid"'
SAB_REACH_EXPECT='size cap retry, hybrid'
SAB_BEFORE='           (!s->dfa_disabled || s->dial_spent) &&'
SAB_AFTER='           !s->dfa_disabled &&   /* SABOTAGE S5960 */'
