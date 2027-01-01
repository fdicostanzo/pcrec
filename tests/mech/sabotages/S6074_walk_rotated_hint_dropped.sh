#!/usr/bin/env bash
# S6074 -- R-72 (D258; the owner's note, R-70 R-8: "Add notes around that loop code if it passes so it doesn't get
# edited away in the future"): the rotated walk's HINT is edited away. pf_walk writes the rotated loop's guard as a
# bare `if ((C))` instead of `if (__builtin_expect(C, 1))`, in the default's gcc arm (the walk macro's first #define,
# written by the same line) and in the forced text. The hint is for GCC'S LAYOUT: without it gcc 15.2 placed R-70's
# rotated loop out of line, after the function's `ret`, and short walks lost 32 gcc cells (r70why_report.md finding 1);
# hinted, gcc places it inline and its stop falls through (finding 2, exp1, the form R-71 timed; r71c_report.md). So the
# plant is not "only for clang": clang reads the #else arm by default and never this line (review r454 F5).
# Answer-identical (the same positions in the same order), so no .rxt answer, oracle or identity gate of another row sees
# it: only the shape check does. The check reads our text, not what a later compiler makes of it (the owner's LIMIT).
# (Lane r72, 2027-01-01; id reserved by main for this row, r72_rulings.md R-0. RE-AIMED REACH by lane r72fix,
# 2027-01-01, review r454 F1: the default's rotated arm is the walk macro's first #define, over its parameters.)
# Detector: tests/codegen/run_landmark_walk.sh §5 (arm landwalk), the shape check: every `walk` witness's DEFAULT
# artifact no longer holds the walk macro's five-line #if block with the hinted rotated arm, and the forced one no longer
# holds the hinted rotated line.
SAB_ID="S6074-walk-rotated-hint-dropped"
SAB_FILE="memfn/src/pffind.c"
SAB_SUITES="landwalk"
SAB_DESC='the default rotated walk loses its __builtin_expect hint (the guard written as a bare if), the form R-71 timed edited away'
SAB_DOC_FIGURE="tuning.md §2.66; memfn/src/pffind.c pf_walk_use's note; read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6074."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "\\p{Lowercase}+\\p{Uppercase}" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "^#define RX_MF[0-9]*_PFWALK(S, N, LO, T) if (__builtin_expect(LO < N && !T\[S\[LO\]\], 1)) do LO++; while" "$REACH_TMP/o.c" && echo REACH-S6074'
SAB_REACH_EXPECT='REACH-S6074'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        kit_out(o, "%sif (__builtin_expect(%s < %s && !%s[%s[%s]], 1)) do %s++; "'
SAB_AFTER='        kit_out(o, "%sif ((%s < %s && !%s[%s[%s]])) do %s++; "   /* SABOTAGE S6074 */'
