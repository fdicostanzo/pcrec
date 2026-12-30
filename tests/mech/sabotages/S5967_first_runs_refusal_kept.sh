# S5967 -- [K278, r422 F1] the first run's refusal put back over the asked position's last one: it names no option that works.
SAB_ID="S5967-first-runs-refusal-kept"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a refusal names no option although the second round measured that --unroll=3 fits'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5967."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "$(sed -n "s/^W_REFADV=.\(.*\).$/\1/p" "$TREE/tests/codegen/run_fallback_table.sh")" -o - 2>&1 >/dev/null | grep -o "try --unroll=3"'
SAB_REACH_EXPECT='try --unroll=3'
SAB_BEFORE='            if (rc != 0 && err && run.end != RUN_BROKEN) first = *err;'
SAB_AFTER='            /* SABOTAGE S5967: the first run'"'"'s text stands */'
