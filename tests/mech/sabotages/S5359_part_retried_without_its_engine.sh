# S5359 -- [K235, r343 F1] a DFA-bound compound part over a limit is retried without the lookaround DFA, ends in "requires the VM engine", and the whole pattern is refused.
# Witness: tests/compound/compound_drive.c `walk-faults`, its last pattern.
SAB_ID="S5359-part-retried-without-its-engine"
SAB_FILE="src/core/compile.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k235"
SAB_DESC='the lookaround retry row is offered to a compound part bound to the DFA'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5359."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|^"\$DRIVE" walk-faults|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_is_part(s->cx) && s->cx->opt->engine == PCREC_ENGINE_DFA) return false;'
SAB_AFTER='    if (0 && pcrec_is_part(s->cx) && s->cx->opt->engine == PCREC_ENGINE_DFA) return false;   /* SABOTAGE S5359 */'
