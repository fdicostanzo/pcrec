# S4549 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (4)): [ENG-TDFA] group_offsets: a utf8 class member is counted as one byte whatever its encoded length (code points read as bytes), so the structural walk disagrees with the lowered tree's and the E2 seal (pf_check_e1) refuses the compile
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups]: its hand rows
# (written from design 2.1) and the manifest arms (group_offsets_check.py,
# the model's committed output, oracle-checked against libpcre2) share no
# source with src/facts/groups.c.
SAB_ID="S4549-group-offsets-utf8-class-one-byte"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: a utf8 class member is counted as one byte whatever its encoded length (code points read as bytes), so the structural walk disagrees with the lowered tree's and the E2 seal (pf_check_e1) refuses the compile"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] hand rows under -e utf8 (x(é)y refused: internal error, group_offsets sealed at E1 disagrees with the lowered tree's) and the manifest's utf8 census rows. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4549."
SAB_COUNT=1
SAB_BEFORE='    if (!g->e || g->e->max_char_bytes == 1) return 1;'
SAB_AFTER='    if (g->e || !g->e) return 1;   /* SABOTAGE S4549 */'
