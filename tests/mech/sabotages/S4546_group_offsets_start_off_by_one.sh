# S4546 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (1)): [ENG-TDFA] group_offsets: an S-fixed start endpoint is spelled one byte late (S+k+1), so every S-anchored group lists the wrong offset
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups]: its hand rows
# (written from design 2.1) and the manifest arms (group_offsets_check.py,
# the model's committed output, oracle-checked against libpcre2) share no
# source with src/facts/groups.c.
SAB_ID="S4546-group-offsets-start-off-by-one"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: an S-fixed start endpoint is spelled one byte late (S+k+1), so every S-anchored group lists the wrong offset"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] hand rows (foo(bar) lists g1=S+4..S+6) and the manifest's census/gate/selftest arms. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4546."
SAB_COUNT=1
SAB_BEFORE='    if (so >= 0) o->start = (PfGoBound){ PF_GO_AT_MATCH_START, so };'
SAB_AFTER='    if (so >= 0) o->start = (PfGoBound){ PF_GO_AT_MATCH_START, so + 1 };   /* SABOTAGE S4546 */'
