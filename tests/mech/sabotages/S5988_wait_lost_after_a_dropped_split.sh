# S5988 -- [K278 with ENG-TDFA U4d-iv] a compile that dropped its VM-free search does not note the row that waits, so the second round never comes and the pattern is refused.
SAB_ID="S5988-wait-lost-after-a-dropped-split"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a waiting row is not noted in a compile that dropped its VM-free search'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5988."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "([A-Z])\p{L}{1,80}, \p{Lu}\p{L}{1,80}" -o - 2>/dev/null | grep -o "SEARCH \"vm\"\|size cap retry, hybrid"'
SAB_REACH_EXPECT='SEARCH "vm"
size cap retry, hybrid'
SAB_BEFORE='            if (fit_row_waits(&fs, labels, rung)) this_run->row_waits = true;'
SAB_AFTER='            if (!finisher_struck && fit_row_waits(&fs, labels, rung)) this_run->row_waits = true;   /* SABOTAGE S5988 */'
