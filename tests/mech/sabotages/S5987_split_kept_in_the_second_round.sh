# S5987 -- [K278 with ENG-TDFA U4d-iv] a VM-free search that failed is dropped in the first round only: in the second, where the kept prefilter may go, its failure is the refusal. A pattern the denied build compiles is refused.
SAB_ID="S5987-split-kept-in-the-second-round"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a VM-free search that does not fit is not dropped in the round that drops the prefilter'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5987."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "([A-Z])\p{L}{1,80}, \p{Lu}\p{L}{1,80}" -o - 2>/dev/null | grep -o "SEARCH \"vm\"\|size cap retry, hybrid"'
SAB_REACH_EXPECT='SEARCH "vm"
size cap retry, hybrid'
SAB_BEFORE='            if (split_declines(&cx, labels)) {'
SAB_AFTER='            if (!this_run->dial_spent && split_declines(&cx, labels)) {   /* SABOTAGE S5987 */'
