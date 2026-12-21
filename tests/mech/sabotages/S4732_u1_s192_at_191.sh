# S4732 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- S192's threshold one too low
#
# At 191 a state staying put on 191 bytes is admitted: the N7 witness `a[\x41-\xff]*\n` (tests/base/high_bytes.rxt,
# added at U1) gains stay tables it has never had.
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 witness `a[\x41-\xff]*\n` (191 bytes) gains stay tables.
SAB_ID="S4732-u1-s192-at-191"
SAB_FILE="memfn/src/finder.c"
SAB_SUITES="codegen"
SAB_DESC='S192'"'"'s threshold lowered to 191: a state staying put on 191 bytes is admitted, so the N7 witness gains a stay table'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): `a[\x41-\xff]*\n` gains stay tables under the plant; codegen R-54 U1 block red on that witness. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4732).'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a[\x41-\xff]*\n" | grep -qF "_stay" || echo REACH-U1-S191-STEPS'
SAB_REACH_EXPECT='REACH-U1-S191-STEPS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='enum { FD_STAY_UNIFORM_MIN = 192 };'
SAB_AFTER='enum { FD_STAY_UNIFORM_MIN = 191 };   /* SABOTAGE S4732 */'
