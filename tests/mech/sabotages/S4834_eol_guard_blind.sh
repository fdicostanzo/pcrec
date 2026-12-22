# S4834 -- K193/K200 (lane subsetwide, 2026-12-22): eol guard blind.
#
# Drilled by hand on a scratch build (lane subsetwide2): 6 cases of step_memo.rxt, the `$` block: lines 74, 75, 77, 78, 80, 81.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4834
SAB_ID="S4834-eol-guard-blind"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/step_memo.rxt"
SAB_DESC="the build never sees that its machine has a \$ (N_EOL), so the \$ view is taken as the interior view and \`\$\` holds nowhere but at the subject's end"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4834."
SAB_REACH_POP="tests/assertions/step_memo.rxt|^pattern |8"
SAB_COUNT=1
SAB_BEFORE='        case N_EOL: has_eol = true; break;'
SAB_AFTER='        case N_EOL: break;   /* SABOTAGE S4834 */'
