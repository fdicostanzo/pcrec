# S5287 -- lane notknownfix, 2026-12-23. review r324 F2: the refusal gives the reason and not which directory or file.
# Witness: tests/cli/run_cli_tests.sh, the K234 block.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5287
SAB_ID="S5287-refusal-names-the-bare-entry"
SAB_FILE="src/core/ksrc.c"
SAB_SUITES="cli"
SAB_DESC='a search that is refused names the entry it looked for, not the directory or file that could not be read'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5287."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        return ks_unread(w, k->entry_match == KS_ENTRY_EXACT ? dir : path, there.why);'
SAB_AFTER='        return ks_unread(w, entry, there.why);   /* SABOTAGE S5287 */'
