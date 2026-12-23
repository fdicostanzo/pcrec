#!/usr/bin/env bash
# S452 ([OPT-LITSCAN] S4 C3, lane c3build) -- K65'S WHOLE-SET HALF MARKS A
# PAIR POSITION'S T AS PROVED.
#
# On a VM route with no DFA scan, K65's second half memchrs every necessary
# set member the run did not prove. At a pair position T is one member and
# the subject may hold the other, so T is not proved; this plant marks it.
# On `(x?)([a-z]+)+S\d(?i:s)qz\1` the set is {S, q, z}, the run's first T is
# S, K65's memchr('S') disappears, and a hostile subject turns from NOMATCH
# into a step give-up -- the direction D124 item 3 forbids. Detector: the
# harness on reqcube.rxt's S2c blocks (n -> gu), and reqcube_check.py's rq_set
# check. (Design's provisional S451.) RE-AIMED 2026-10-04 (lane k82fix): the
# original S2b witness `(x?)([a-z]+)+S\d(?i:select)\1` now tests 'S' by the
# admission's `set-leads` row ([K82], 'S' rarer than the scan pair), so this
# plant no longer reached a cell there; S2c is the same shape with 'S'
# commoner than the run's exact scan byte.
# [MEMFN] R17-b' B3b (lane b3b, 2026-10-18) RE-AIMED: the pre-check's presence
# decisions are the memfn kit's routed PRES rows (memfn/src/finder.c `fd_pres`,
# the ports in memfn/src/presence.c) and pcrec lays its parts out from their
# links, so the plant moves to the kit's line that makes the same choice.
# Here: the chain's coverage rule marks every whole-run position as proved,
# a pair position included (intent unchanged).
# RE-ANCHORED 2026-11-11 (lane k382, R-38 K38-2): the coverage rule reads the run REPLY's verified extent
# (mf_class.run) over the set-form span, a position covered where its set is one member;
# the plant covers every position, a pair position's both members included (intent
# unchanged).
# RE-AIMED 2026-11-13 (lane s2tri, [RUN-POS-SET] flip 2 -> 128): S2c is now
# `(x?)([a-z]+)+S.(?i:s)qz\1`; `\d` became a run position, the run S[0-9][sS]qz
# proved 'S' itself and rq_set emptied (the probe read MISSING). `.` keeps 'S'
# outside the run; rq_set is { 83 } again.
# RE-ANCHORED 2026-12-22 (lane keepbyte, R-58): the exact positions' bytes are
# gathered by fd_run_bytes, one spelling for the coverage rule and row PL
# (intent unchanged; the witness's route is REQUIRED, so PL is not asked).
SAB_ID="S452-set-rest-marks-masked"
SAB_FILE="memfn/src/finder.c"
SAB_SUITES="harness codegen"
SAB_HARNESS_TARGET="tests/litscan/reqcube.rxt"
SAB_DESC="K65's whole-set half marks every whole-run position's T as already proved, including pair positions, so a set member equal to such a T loses its memchr and a NOMATCH turns into a step give-up"
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/c3build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S452."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(x?)([a-z]+)+S.(?i:s)qz\\1" && grep -q "rq_set\[\] = { 83 }" "$REACH_TMP/o.c" && echo REACH-K65-REST'
SAB_REACH_EXPECT="REACH-K65-REST"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (kit_pos_count(rs->set[j]) == 1)
            for (unsigned x = 0; x < 32; x++) out[x] |= rs->set[j][x];'
SAB_AFTER='        if (1)   /* SABOTAGE S452: a pair position marked proved */
            for (unsigned x = 0; x < 32; x++) out[x] |= rs->set[j][x];'
