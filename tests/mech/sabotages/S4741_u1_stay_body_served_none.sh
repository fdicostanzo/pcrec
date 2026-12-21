# S4741 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- the STAY rows serve `body` no class
#
# THE STAY ROWS' GATE CONTRACT (r263 F84): the house FD_CT line serves every DEFINE field a STAY site states. With
# `body` served no class, every STAY site DECLINES both rows (R2), fd_admit answers no row and every eligible state is
# admitted through `generic` (r264: 1,728 c-default movers, 0 c-vm).
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 witnesses `a(b|c)+d` and `.*=.*` gain tables.
SAB_ID="S4741-u1-stay-body-served-none"
SAB_FILE="memfn/src/finder.c"
SAB_SUITES="codegen"
SAB_DESC='the STAY rows serve `body` no class: every STAY site declines both rows and every eligible state is admitted'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): the premise sweep (r264 text prototype, same plant) 1,728 c-default / 0 c-vm movers; codegen R-54 U1 block red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4741).'
SAB_REACH='"$PCREC" -p rx -o - --pattern ".*=.*" | grep -qF "rx_reverse_stay0[256]" && echo REACH-U1-H-STAY'
SAB_REACH_EXPECT='REACH-U1-H-STAY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='FD_CT(ct_s192, "S192", use_none,   KD_ALL,            NEED_ALL,        MF_ANY,      LY_ALL)
FD_CT(ct_sstep, "S-step", use_none, KD_ALL,            NEED_ALL,        MF_ANY,      LY_ALL)'
SAB_AFTER='FD_CT(ct_s192, "S192", use_none,   KD_ALL,            NEED_ALL,        0,           LY_ALL)   /* SABOTAGE S4741 */
FD_CT(ct_sstep, "S-step", use_none, KD_ALL,            NEED_ALL,        0,           LY_ALL)'
