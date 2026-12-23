# S5085 (K221) -- THE MACRO NAMES POINT INTO THE TEXT THAT GROWS. code_undef_live keeps the names as pointers into the
# artifact's own buffer and then appends to it, as it did until K221: when the buffer moves, the compiler reads freed
# memory. Witness: tests/code/run_code_tests.sh, "K221: the macro undefines survive a growing artifact".
SAB_ID="S5085-code-undef-names-point-into-buffer"
SAB_FILE="src/gen/emit_code.c"
SAB_SUITES="code"
SAB_DESC="the names of the macros to undefine are kept as pointers into the buffer the undefines are appended to, so a large artifact with a code callout crashes the compiler"
SAB_REACH='"$PCREC" --allow-code=c -p rx -o - --pattern '\''a(?C`c: return RX_PASS;`)b'\'' | grep -m1 -oE "^#undef RX_"'
SAB_REACH_EXPECT='#undef RX_'
SAB_COUNT=1
SAB_BEFORE='                        pcrec_sb_fragf(&cx->arena, "%.*s", (int)n, nm), n, false };'
SAB_AFTER='                        nm, n, false };   /* SABOTAGE S5085 */'
