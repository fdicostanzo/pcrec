# S5152 -- K224's class (lane revend, 2026-12-23): the phase switch's twin
# write loses the dead test behind it, so a twin that is dead is stepped from.
# The row for the ARTIFACT RULE on a writer that is not the scan edge:
# scan_set_check.py holds every loop write of a walk's state to "a live
# constant, or a dead test before the next read", and this write is neither.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5152
SAB_ID="S5152-twin-dead-test-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="scanedge"
SAB_DESC="emit_resolve_switch writes the twin state and no longer tests it for dead: the step below it reads the tables from the sentinel; the census's state-write rule names the line"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5152."
SAB_REACH='"$PCREC" --engine=dfa -p rx --features all -o r.c --pattern "(?<=[^a]a)a{1,2}\$" && grep -h "_twin\[" r.c'
SAB_REACH_EXPECT='reverse_state = rx_reverse_twin['
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sif (%s_%s_is_dead(%s)) break;\n", ind, f->p, m, f->dir->statev);
}'
SAB_AFTER='    /* SABOTAGE S5152: the twin is not tested */
}'
