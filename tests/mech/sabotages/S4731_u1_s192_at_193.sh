# S4731 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- S192's threshold one too high
#
# S192 admits a DFA_STAY state staying put on >= 192 of 256 bytes (M2.1's threshold, today's). At 193 the
# states at exactly 192 step: the 5 corpus tables at 192 vanish (an emitted-bytes move, answers unchanged).
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 witness `a[\x40-\xff]*\n` (192 bytes) loses its stay tables.
SAB_ID="S4731-u1-s192-at-193"
SAB_FILE="memfn/src/finder.c"
SAB_SUITES="codegen"
SAB_DESC='S192'"'"'s threshold raised to 193: a state staying put on exactly 192 bytes is no longer admitted, so its stay table vanishes'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): plant built (-DPROTO-style define off the same source) and `a[\x40-\xff]*\n` emits no stay table; codegen R-54 U1 block red on that witness. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4731).'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a[\x40-\xff]*\n" | grep -qF "rx_forward_stay1[256]" && echo REACH-U1-S192-AT-192'
SAB_REACH_EXPECT='REACH-U1-S192-AT-192'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='enum { FD_STAY_UNIFORM_MIN = 192 };'
SAB_AFTER='enum { FD_STAY_UNIFORM_MIN = 193 };   /* SABOTAGE S4731 */'
