# S4548 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (3)): [ENG-TDFA] group_offsets: an exact repeat does not add (count-1) x body width before its last iteration, so a group in (?:(a)b){3} reads the FIRST iteration's offset where every match sets the last
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups]: its hand rows
# (written from design 2.1) and the manifest arms (group_offsets_check.py,
# the model's committed output, oracle-checked against libpcre2) share no
# source with src/facts/groups.c.
SAB_ID="S4548-group-offsets-repeat-drops-iterations"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: an exact repeat does not add (count-1) x body width before its last iteration, so a group in (?:(a)b){3} reads the FIRST iteration's offset where every match sets the last"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] hand rows ((?:(a)b){3} lists g1=S+0..S+1, want S+4..S+5) and the manifest's census arm. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4548."
SAB_COUNT=1
SAB_BEFORE='                   ? go_add(so, go_mul(a->u.rep.rmin - 1, bw)) : go_var;'
SAB_AFTER='                   ? so : go_var;   /* SABOTAGE S4548 */'
