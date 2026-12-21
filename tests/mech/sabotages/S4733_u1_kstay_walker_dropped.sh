# S4733 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- K-stay admits any walker
#
# K-stay scopes slot STAY to DFA_STAY sites. Dropped, the scan edge's and the VM span's unbounded, uncounted ADVANCE
# sites enter slot STAY, S-step decides them (their sets are below 192) and the define REFUSES them (a step verdict
# is answered by mf_ask only).
# NET: tests/memfn/run_arm_pins.sh check 1: the adv-edge-unbounded / adv-vmspan fixtures no longer render.
SAB_ID="S4733-u1-kstay-walker-dropped"
SAB_FILE="memfn/src/finder.c"
SAB_SUITES="memfnarms"
SAB_DESC='the walker term dropped from K-stay: EDGE and VMSPAN ADVANCE sites enter slot STAY, decide S-step and are refused at the define'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): the EDGE/VMSPAN fixtures refuse (run_arm_pins check 1). The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4733).'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           s->walker == MF_WK_DFA_STAY &&'
SAB_AFTER='           /* SABOTAGE S4733: walker term dropped */'
