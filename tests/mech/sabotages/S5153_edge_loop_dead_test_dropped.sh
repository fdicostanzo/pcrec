# S5153 -- K224's class (review r311 F1, 2026-12-23): the loop of a machine
# with scan edges loses the dead test behind its `is_stop` test, so a step that
# lands dead reads the accept table at the sentinel. `is_stop` is true at the
# dead state and at an edge head alike, so the artifact rule
# (scan_set_check.py) must not take it for a dead test: the row holds that.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5153
SAB_ID="S5153-edge-loop-dead-test-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="scanedge"
SAB_DESC="emit_scan_loop's edge arm no longer leaves on a dead state: the accept probe behind it reads the table at the sentinel; the census's state-write rule names the step"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5153."
SAB_REACH='"$PCREC" --engine=dfa -p rx -o r.c --pattern "[a-c]{1,3}d" && grep -h "continue;   // the generic path" r.c'
SAB_REACH_EXPECT='continue;   // the generic path'
SAB_COUNT=1
SAB_BEFORE='continue;   // the generic path\n",
              ind, f->p, f->dir->c.name, f->dir->statev);
    pcrec_sb_printf(c, "%s    if (%s_%s_is_dead(%s)) break;   // dead: no match can continue\n",
              ind, f->p, f->dir->c.name, f->dir->statev);'
SAB_AFTER='continue;   // the generic path\n",
              ind, f->p, f->dir->c.name, f->dir->statev);   /* SABOTAGE S5153 */'
