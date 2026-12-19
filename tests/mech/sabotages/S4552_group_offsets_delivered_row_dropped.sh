# S4552 — [ENG-TDFA] U3 (fixcap_design.md section 9, the U3 row's sabotage
# row (9); review r240 F3): [ENG-TDFA] group_offsets: the `tracked (read: delivered)` row never answers, so a delivered destination slot (no A_CAP occurrence anywhere) reads `dead`, every group of a delivering composition is dead, the derived live_capture bit clears and the DFA takes the pattern: every delivered span would read UNSET
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups] (c), the composition
# ROUTES: deliver_forms `selfcall`/`sitecall` must stay `vm` with 6 slots
# (the listing cannot take a `.rxt` file, R-2, so the route is the net).
SAB_ID="S4552-group-offsets-delivered-row-dropped"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: the delivered row never answers, so a delivering composition's destination slots read dead, the derived live_capture bit clears and the DFA takes a pattern whose delivered spans it cannot write"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] (c) routes (selfcall, sitecall: want vm/6, got dfa/6). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4552."
SAB_COUNT=1
SAB_BEFORE='static bool go_t_delivered(const GoWalk *g, int n) { return g->deliv[n]; }'
SAB_AFTER='static bool go_t_delivered(const GoWalk *g, int n) { (void)g; (void)n; return false; }   /* SABOTAGE S4552 */'
