# S4742 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- the STAY rows serve `need` OPTIONAL only
#
# The same class as S4741 (r264's second plant shape): pcrec states MF_REQUIRED on every ADVANCE site, so served
# CM(N_OPTIONAL) only, every STAY site declines both rows and every eligible state is admitted (1,728 / 0).
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 witnesses `a(b|c)+d` and `.*=.*` gain tables.
SAB_ID="S4742-u1-stay-need-optional-only"
SAB_FILE="memfn/src/finder.c"
SAB_SUITES="codegen"
SAB_DESC='the STAY rows serve `need` OPTIONAL only: every (REQUIRED) STAY site declines both rows and every eligible state is admitted'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): r264'"'"'s second plant shape (1,728 / 0); codegen R-54 U1 block red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4742).'
SAB_REACH='"$PCREC" -p rx -o - --pattern ".*=.*" | grep -qF "rx_reverse_stay0[256]" && echo REACH-U1-H-STAY'
SAB_REACH_EXPECT='REACH-U1-H-STAY'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='FD_CT(ct_s192, "S192", use_none,   KD_ALL,            NEED_ALL,        MF_ANY,      LY_ALL)
FD_CT(ct_sstep, "S-step", use_none, KD_ALL,            NEED_ALL,        MF_ANY,      LY_ALL)'
SAB_AFTER='FD_CT(ct_s192, "S192", use_none,   KD_ALL,            CM(N_OPTIONAL),  MF_ANY,      LY_ALL)   /* SABOTAGE S4742 */
FD_CT(ct_sstep, "S-step", use_none, KD_ALL,            CM(N_OPTIONAL),  MF_ANY,      LY_ALL)'
