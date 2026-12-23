# S5151 -- K224 (lane revend, 2026-12-23): a bounded scan edge whose
# fall-through is DEAD stores the dead cell again and falls to the view select,
# behind the loop's dead test, so the next step indexes the tables with the
# sentinel: a crash (or an answer read from whatever lies there) on
# `[^a]aa?$` over "aaaa".
#
# TWO ARMS. `harness` is the behaviour (tests/assertions/dead_edge.rxt, every
# walk but the anchored one); `scanedge` is the text rule (scan_set_check.py:
# no loop write of a walk's state is the dead cell), which needs no subject
# that fills the run.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5151
SAB_ID="S5151-scanedge-dead-fallthrough-stored"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness scanedge"
SAB_HARNESS_TARGET="tests/assertions/dead_edge.rxt"
SAB_DESC="emit_scan_edge writes the dead cell where a bounded run's fall-through is dead instead of leaving the walk (K224): the next step indexes the tables with the sentinel"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5151."
SAB_REACH='"$PCREC" -p rx -o r.c --pattern "[^a]aa?\$" && grep -h -A1 "if (scan_run_length == 2UL) {" r.c | tr -s " \\n" " "'
SAB_REACH_EXPECT='if (scan_run_length == 2UL) { break; // dead: no match can continue'
SAB_COUNT=1
SAB_BEFORE='    if (nx < 0)
        pcrec_sb_printf(c, "%s        break;   // dead: no match can continue\n", ind);
    else
        pcrec_sb_printf(c, "%s        %s = %d;\n", ind, f->dir->statev,
                  f->repr->cell_of(nx, f->d));'
SAB_AFTER='    pcrec_sb_printf(c, "%s        %s = %d;\n", ind, f->dir->statev,   /* SABOTAGE S5151 */
              nx < 0 ? f->repr->dead_cell : f->repr->cell_of(nx, f->d));'
