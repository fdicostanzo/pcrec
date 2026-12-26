# S316 — [FINDINGS] B2 F-12: K65's FIX REVERTED, SEEN THROUGH THE ANALYSES
# (src/gen/emit_dfa.c, `emit_req_set_rest`): a VM artifact with no DFA scan
# in front tests only the PICKED member of the necessary set again, so
# whether a subject lacking another member answers NOMATCH or gives up
# follows the pick — and under [FINDINGS] B2 the pick is whatever a user's
# bundle makes it, so every bundle becomes a give-up switch (design §6.2a,
# [r2 S-F1]; docs/dev/known_issues.md K65).
#
# THE SAME PLANT AS S277, A DIFFERENT DETECTOR, and that is the point of the
# row: S277 proves the corpus sees the revert under the DEFAULT's pick; this
# row proves the findings suite sees it under BUNDLES that move the pick —
# run_findings_tests.sh §9 compiles K65's repro under a bundle picking `Z` and
# one picking `@` and requires NOMATCH (exit 1) on every subject lacking
# either member; the sabotaged tree gives up (exit 3) under one of them.
# [MEMFN] R17-b' B3b (lane b3b, 2026-10-18) RE-AIMED: the pre-check's presence
# decisions are the memfn kit's routed PRES rows (memfn/src/finder.c `fd_pres`,
# the ports in memfn/src/presence.c) and pcrec lays its parts out from their
# links, so the plant moves to the kit's line that makes the same choice.
# Here: the same plant as S277's re-aim (a REST member never verified).
# [K262] TWO SITES since 2026-12-25 (lane k262late): a search asks for the whole
# set before it gives up (src/gen/emit_vm.c `vm_emit_gave_up_exit`), so the
# revert alone no longer moves an answer (S277 sees its text). The row takes
# both away; the promise §9 tests is held by either.
SAB_ID="S316-findings-k65-pick-decides-giveup"
SAB_FILE="memfn/src/finder.c"
SAB_SUITES="findings"
SAB_DESC="the [K65] whole-set pre-check is never emitted, so on a VM route with no DFA front only the picked member is tested and a bundle that moves the pick turns a NOMATCH into a step-budget give-up — a rate switching a give-up, the transition design §6.2a forbids"
SAB_DOC_FIGURE="findings red on §9 (K65 witness cells exit 3 under the bundle whose pick misses the absent member, and under the default's). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S316."
SAB_REACH='python3 "$TREE/tests/findings/res_fixtures.py" "$REACH_TMP/r" && "$PCREC" --features all -p rx -I "$REACH_TMP/r/A" --analysis picka -o "$REACH_TMP/o.c" --pattern "(x?)([a-z]+)+Z.@\\1" && grep -q "^#define RX_VM_PREFILTER \"none\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_BYTE \"64\"" "$REACH_TMP/o.c" && grep -q "static const unsigned char rq_set\[\] = { 90 };" "$REACH_TMP/o.c" && echo REACH-FINDINGS-K65-WHOLE-SET-UNDER-BUNDLE'
SAB_REACH_EXPECT="REACH-FINDINGS-K65-WHOLE-SET-UNDER-BUNDLE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        k->order = FD_ORDER_REST;'
SAB_AFTER='        k->verify = 0;   /* SABOTAGE S316: the K65 whole-set half never emitted */'
SAB_FILE2="src/gen/emit_vm.c"
SAB_COUNT2=1
SAB_BEFORE2='        "        return %s__gave_up(subject, subject_length, attempt_position, (int)result);\n"'
SAB_AFTER2='        "        (void)%s__gave_up; return (int)result; /* SABOTAGE S316 */\n"'
