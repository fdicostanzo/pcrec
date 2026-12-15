# S4551 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (11)): [ENG-TDFA] group_offsets: \\K is not recorded, so a group after (or before) a start reset reads S-fixed from a start \\K moves -- the unsound direction U4 would write as a wrong offset
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups]: its hand rows
# (written from design 2.1) and the manifest arms (group_offsets_check.py,
# the model's committed output, oracle-checked against libpcre2) share no
# source with src/facts/groups.c.
SAB_ID="S4551-group-offsets-start-reset-dropped"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: \\K is not recorded, so a group after (or before) a start reset reads S-fixed from a start \\K moves -- the unsound direction U4 would write as a wrong offset"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] hand rows (a\\K(b) lists g1=S+1..S+2, want tracked(start-reset)) and the manifest's start-reset witness. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4551."
SAB_COUNT=1
SAB_BEFORE='            g->kreset = true;'
SAB_AFTER='            (void)0;   /* SABOTAGE S4551 */'
