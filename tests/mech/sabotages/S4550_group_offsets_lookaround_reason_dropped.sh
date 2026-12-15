# S4550 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (8)): [ENG-TDFA] group_offsets: a group inside a lookaround body is not given the lookaround reason, so it falls through to tracked(width) (or later rows) -- a wrong reason on the listing U4's WHY and gate arms read
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups]: its hand rows
# (written from design 2.1) and the manifest arms (group_offsets_check.py,
# the model's committed output, oracle-checked against libpcre2) share no
# source with src/facts/groups.c.
SAB_ID="S4550-group-offsets-lookaround-reason-dropped"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: a group inside a lookaround body is not given the lookaround reason, so it falls through to tracked(width) (or later rows) -- a wrong reason on the listing U4's WHY and gate arms read"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] hand rows ((?!(a))b lists tracked(width), want tracked(lookaround)) and the manifest's lookaround witness. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4550."
SAB_COUNT=1
SAB_BEFORE='            if (!path) path = PF_GR_LOOKAROUND;'
SAB_AFTER='            (void)0;   /* SABOTAGE S4550 */'
