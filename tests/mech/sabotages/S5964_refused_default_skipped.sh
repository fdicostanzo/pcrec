# S5964 -- [K278] the comparison (run_fallback_table.sh section (h)) drops a default that is refused with the limits out
# of the way instead of asking the other forms: the gap that hid K179 and K207. The floor of refused defaults asked reds.
SAB_ID="S5964-refused-default-skipped"
SAB_FILE="tests/codegen/fallback_forms.py"
SAB_SUITES="fallbacktable"
SAB_DESC='a refused default is skipped by the comparison of forms instead of asked'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5964."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        dflt, rows, why = run()'
SAB_AFTER='        dflt, rows, why = run()
        if dflt is None:  # SABOTAGE S5964
            return name, 0, 0, 0, []'
