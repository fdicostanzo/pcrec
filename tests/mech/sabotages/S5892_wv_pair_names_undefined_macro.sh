#!/usr/bin/env bash
# S5892 -- R-64 U3: The inserted pair names a macro the OFF text does NOT define (`#undef RX_MF999_WV` / `#define RX_MF999_WV(..) ..`; rev 4.1 W6: "a name OFF does not define"). Net: C18's amended exclusivity lint, its name rule (make tier, any host). THE RED LINE: `guard lint: '#undef RX_MF999_WV' inserted`. Its answers are unchanged (the statement keeps the loop), so only the lint sees it. `%.0s` consumes each name argument and prints nothing. RE-PLANTED (lane r64u3, 2026-12-30): the first plant renamed the real pair, so the selector went unused and clang -Werror,-Wunused-function failed the C9 compile (matrix ANOMALY, 7187 checks red); the plant now inserts an EXTRA pair naming `RX_MF999_WV`, which no OFF text defines, ahead of the real one, so the artifact compiles warning-clean and the red is the name rule's alone.
# (Lane r64u3, 2026-12-30: walk_vector.md rev 4.1 §6, its sabotage table; the kit manager's ruling R-1 on u3-sab-scope, every U3 row lands with U3.)
SAB_ID='S5892-wv-pair-names-undefined-macro'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk'"'"'s vector redefinition pair names a macro the OFF text does not define, so the statement keeps the scalar loop and the pair redefines nothing the artifact uses'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5892. docs/dev/lanes/r64u3_report.md carries the lane run.'
# REACH DISCRIMINATES (review r424 CHECKS-3): the clean text holds the site's own pair and ONE `#undef` of a walk macro (`_WV`: R-69's PLACE CLAUSE adds `#undef RX_MF1_WL` at this WL site, so a count of every `#undef` read EXTRA-PAIR on the clean text, r448 ROWS-3), no RX_MF999_WV; the plant's text prints EXTRA-PAIR (it greps the real pair, which the plant leaves in place, so a bare grep printed PAIR on both).
SAB_REACH='"$PCREC" --features all -p rx -o - -fmemfn-simd=armv8-a --pattern "\\d{8}" > a.c; if grep -q RX_MF999_WV a.c || [ "$(grep -c "^#undef RX_MF[0-9]*_WV$" a.c)" != 1 ]; then echo EXTRA-PAIR; elif grep -qF -- "define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) rx_mf1_c = rx_mf1_wv(rx_mf1_s, rx_mf1_n, rx_mf1_c);" a.c; then echo ONE-PAIR; else echo NO-PAIR; fi'
SAB_REACH_EXPECT='ONE-PAIR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = %s(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,'
SAB_AFTER='    kit_out(o, "#undef RX_MF999_WV\n#define RX_MF999_WV(s, n, c) 0\n");   /* SABOTAGE S5892 */
    kit_out(o, "#undef %s\n#define %s(%s, %s, %s) %s = %s(%s, %s, %s);\n", rc->WV, rc->WV, rc->S,'
