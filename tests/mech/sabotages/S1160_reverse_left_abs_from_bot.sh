#!/usr/bin/env bash
# S1160 ([DD-11.5] P2a SP-11, lane ctxbuild; A1) -- A1's PLANT: `sides_of` sets
# `left_abs` from `bot_ok` in BOTH directions. Under R1's row gate only an
# absent-PREV-reading row reads `left_abs`, and every such row routes the
# pattern to ENG_ATTEMPT, which builds no reverse machine, or gives its
# machines the `present` row, which answers first; so no witness can
# reach the plant (ctx_span.md §4.2.3); a reverse machine that ever met such a
# row is refused by the closure's routing assertion. DECLARED UNREACHED.
# Asked again when the one-pass `^` search became the default (lane caretua4,
# 2026-12-27): 3,498 compiles of movers and generated patterns, none differs
# under the plant. The witness takes -fno-one-pass-caret: by default its machine
# has a reverse pass, and the present row.
SAB_ID="S1160-reverse-left-abs-from-bot"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_DESC='the reverse machine reads its left side as absent wherever bot_ok holds'
SAB_DOC_FIGURE='DECLARED UNREACHED by lane ctxbuild 2026-10-19: no artifact carries a reverse machine beside an absent-prev-reading row. Read the verdict from a run: bash tests/mech/run_sabotage_matrix.sh S1160.'
SAB_REACH='"$PCREC" --features all -fno-one-pass-caret -p rx -o "$REACH_TMP/o0.c" --pattern "(?m)^a+|b" >/dev/null 2>&1 && grep -c "_reverse_next_state\[" "$REACH_TMP/o0.c"'
SAB_REACH_EXPECT="1"
SAB_EXPECT='UNREACHED'
SAB_EXPECT_REASON='a pattern with (?m)^ is searched by ENG_ATTEMPT, which builds no reverse machine, or in one pass with the present row, whose bit answers in front of the planted arm; the REACH reads NOW REACHED if the attempt route ever builds a reverse machine'
SAB_COUNT='1'
SAB_BEFORE='                 : m->reverse ? false : bot_ok;'
SAB_AFTER='                 : bot_ok;   /* SABOTAGE S1160 */'
