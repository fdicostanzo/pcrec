# S4547 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (2)): [ENG-TDFA] group_offsets: an alternation does not mark its branches unset-path, so a group in one branch of equal-width arms reads FIXED though a match through the other branch leaves it unset
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups]: its hand rows
# (written from design 2.1) and the manifest arms (group_offsets_check.py,
# the model's committed output, oracle-checked against libpcre2) share no
# source with src/facts/groups.c.
SAB_ID="S4547-group-offsets-alt-not-unset-path"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: an alternation does not mark its branches unset-path, so a group in one branch of equal-width arms reads FIXED though a match through the other branch leaves it unset"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] hand rows ((a)|b lists g1=S+0..S+1, want tracked(unset-path)) and the manifest's decline rows. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4547."
SAB_COUNT=1
SAB_BEFORE='                unsigned char p = path ? path : PF_GR_UNSET_PATH;'
SAB_AFTER='                unsigned char p = path;   /* SABOTAGE S4547 */'
