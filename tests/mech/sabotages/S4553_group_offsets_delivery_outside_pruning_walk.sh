# S4553 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (10), its second clause; review r240 F3): [ENG-TDFA] group_offsets: the delivered set D is collected outside the pruning walk, so a delivering call under a zero-count repeat (which emits no code) still delivers, its slots read tracked and the pattern leaves the DFA it takes today
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups] (c), the composition
# ROUTES: deliver_zerocall `zerocall` must stay `dfa` with 6 slots. Row (10)'s
# FIRST clause (D keyed on the callee's `deliver_from` groups) moves no route
# (the pattern stays live either way) and needs a composition LISTING: it is
# U4's, with that surface (R-2, the fixcap_design.md rev 3 addendum).
SAB_ID="S4553-group-offsets-delivery-outside-pruning-walk"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: a delivering call is collected into D even under a zero-count repeat, so x(?:(?&s=piece)){0}y's slots read tracked and the pattern moves dfa -> vm"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] (c) routes (zerocall: want dfa/6, got vm/6). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4553."
SAB_COUNT=1
SAB_BEFORE='            if (live) go_deliver(g, a);'
SAB_AFTER='            go_deliver(g, a);   /* SABOTAGE S4553 */'
