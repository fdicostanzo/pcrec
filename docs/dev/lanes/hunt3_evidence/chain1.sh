#!/bin/bash
# chain1.sh : the hunt's first chain, each run about 8 minutes in 10 processes
E=$(dirname "$(readlink -f "$0")"); r() { "$E/waitbox.sh" || exit 1; "$E/run.sh" "$@"; }
r b1 2000 480                                     # everything mixed, texts well-formed
PROF=6 r b2 2100 300; PROF=7 r b3 2200 300        # utf8, caseless and not
O2=10 NEED=no-req-handoff r n1 2300 240; O2=10 NEED=no-start-pinned r n2 2400 240
O2=10 NEED=no-start-landing r n3 2500 240; O2=10 NEED=no-start-width r n4 2600 240
O2=10 NEED=no-end-window r n5 2700 240; O2=10 NEED=no-landmark-walk r n6 2800 300
O2=10 NEED=no-offset-skip r n7 2900 240; O2=10 NEED=m:no-window-skip r n8 3000 240
O2=10 NEED=one-pass-caret r n9 3100 240; NEED=vm,no-start-set r n10 3200 240
NEED=no-rev-end-onewalk r n11 3300 240; NEED=prefilter,no-req-handoff r n12 3400 240
CALLOUTS=1 r c1 3500 300; SIMD=1 r s1 3600 480; O3=10 r o1 3700 240; BROKEN=1 PROF=7 r i1 3800 240
echo ENDED > /var/tmp/pcrec-pcrec/scratch/hunt3/out/chain1.end
