#!/usr/bin/env bash
# S5994 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): a bit-test stop's MASK loses its largest member's bit (§2.5), so the one loop never stops on that byte. Detectors: wrap_shape_check.py --form walk-loop (suite simdfloor: the check recomputes MASK from the walk macro's own compares; witness `(?:[.!?])`, THE RED LINE `RX_MF1_WL: the gcc arm is not the design's literal`); outside mech, the census's guard-page answer leg at the bit-test rows (r67_census.py --plants p94).
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.) The witness set also holds R-9's mixed set `[\xbe\xc3\xc8-\xff]` (the chain, never a wrapped mask; its answers pinned in tests/memfn/walkloop_mixed.rxt). Red by hand (lane r67u1, the plant tree, --every 50): the `(?:[.!?])` witness at every target.
SAB_ID='S5994-walk-loop-bit-mask-member-lost'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the one loop'"'"'s bit-test mask leaves out a member of the stop'"'"'s set'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5994. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "(?:[.!?])" | grep -q "0x40002001ull >> "; then echo WL-BITTEST; else echo no-wl-bittest; fi'
SAB_REACH_EXPECT='WL-BITTEST'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if ((!kit_pos_in(set, (unsigned)x)) == side) *mask |= 1ull << (x - a);'
SAB_AFTER='            if ((!kit_pos_in(set, (unsigned)x)) == side && x != z) *mask |= 1ull << (x - a);   /* SABOTAGE S5994 */'
