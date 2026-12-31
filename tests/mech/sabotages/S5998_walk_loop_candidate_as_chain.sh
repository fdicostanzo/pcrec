#!/usr/bin/env bash
# S5998 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): a bit-test candidate (3 or more compares, members or non-members within 64, §2.5) is written with the compare chain: answers and clang unchanged, gcc may lay it out with a forward jump (§2.5's static scan would see it). Detector: wrap_shape_check.py --form walk-loop's bit-test clause, the literal (suite simdfloor; witness `(?:[.!?])`, THE RED LINE `RX_MF1_WL: the gcc arm is not the design's literal`).
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.) The witness set also holds R-9's mixed set `[\xbe\xc3\xc8-\xff]` (the chain, never a wrapped mask; its answers pinned in tests/memfn/walkloop_mixed.rxt). Red by hand (lane r67u1, the plant tree, --every 50): the `(?:[.!?])` witness at every target.
SAB_ID='S5998-walk-loop-candidate-as-chain'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the one loop writes a bit-test candidate'"'"'s stop as the compare chain'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5998. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "(?:[.!?])" | grep -q "0x40002001ull >> "; then echo WL-BITTEST; else echo no-wl-bittest; fi'
SAB_REACH_EXPECT='WL-BITTEST'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!wl_bits(w->set[i], &mask, &lo, &span, &neg)) return wf_member_of(rc, b, (unsigned)i, byte.p);'
SAB_AFTER='    if (1 || !wl_bits(w->set[i], &mask, &lo, &span, &neg)) return wf_member_of(rc, b, (unsigned)i, byte.p);   /* SABOTAGE S5998 */'
