#!/usr/bin/env bash
# r69why timing_cmd.sh: the cause check's HAND timing (EVIDENCE FOR THE CAUSE ONLY; no verdict, no population). Lane r69why, R-69 NEED 1.
# Runs on main's word only. Linux = main's box (cycles and perf counters, taskset -c 6); Mac = directional (ns only), under the Mac lock.
# ONE command, from a copy of this directory:   bash timing_cmd.sh
# Reads beside it: c/{N,O}/, mkvar.py, drvd.c (the night driver, rx_search linked in and called DIRECTLY), cause.md's PROGS line below.
# Texts: the night run's natural texts (NR/bundle/t, sha256 checked against texts3's) and its made `none` (NR/bundle/b/ID/none).
# Writes ONLY under $OUT = $PCREC_TMPDIR/scratch/r69why/run-<box>/. Refuses if the 1-min load is over 1.5. Whole run under timeout 1500.
# Each program: 4 code placements (16-byte steps, the night's .p2align 6 + .skip Z), 3 processes a placement, each 5 reps of at least
# 50 ms (the driver's calibrated k). Expected wall: 38 programs x 4 placements x 3 processes x ~1.6 s = about 12 min (cap 1500 s).
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"
NR=${R69_NR:-$PCREC_TMPDIR/scratch/r67time/run-40810e1a3}
case "$(uname -s)" in
  Linux) BOX=linux; CC=gcc; TS="taskset -c 6"; PERF="-DLM_PERF"; load() { cut -d' ' -f1 /proc/loadavg; } ;;
  Darwin) BOX=mac; CC=gcc-16; TS=""; PERF=""; load() { sysctl -n vm.loadavg | awk '{print $2}'; } ;;
  *) echo "unknown box" >&2; exit 2 ;;
esac
if [ "${R69_INNER:-}" != 1 ]; then
  ld=$(load); awk -v l="$ld" 'BEGIN{exit !(l > 1.5)}' && { echo "REFUSED: 1-min load $ld > 1.5 (not quiet)"; exit 3; }
  echo "quiet: 1-min load $ld"; R69_INNER=1 exec timeout 1500 bash "${BASH_SOURCE[0]}"
fi
OUT=$PCREC_TMPDIR/scratch/r69why/run-$BOX; mkdir -p $OUT/var $OUT/exe $OUT/dis $OUT/tmp || exit 1
export TMPDIR=$OUT/tmp; set -e
T=$NR/bundle/t; B=$NR/bundle/b
for t in prose log source records; do
  h=$(sha256sum < $T/$t | cut -d' ' -f1); grep -q "^$t 262144 $h$" $H/texts3.sha256 || { echo "text $t differs from texts3.sha256"; exit 1; }
done
python3 -I $H/mkvar.py $H/c $OUT/var > $OUT/mkvar.log
# PROGS: ID.ARM[.VAR]   (the one-change programs are named in cause.md's PREDICTIONS; nothing else is timed)
PROGS="${R69_PROGS:-$(grep '^PROGS:' $H/cause.md | head -1 | cut -d: -f2-)}"
$CC -O2 -w $PERF -c -o $OUT/exe/drvd.o $H/drvd.c
for p in $PROGS; do i=${p%%.*}; a=$(echo $p | cut -d. -f2)
  case $p in *.*.*) src=$OUT/var/$p.c ;; *) src=$H/c/$a/$i.c ;; esac
  for z in 0 16 32 48; do
    printf '__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n#include "%s"\n' $z $src > $OUT/exe/$p.$z.c
    $CC -O2 -w -I$H/c/$a -c -o $OUT/exe/$p.$z.o $OUT/exe/$p.$z.c
    $CC -O2 -o $OUT/exe/$p.$z $OUT/exe/drvd.o $OUT/exe/$p.$z.o
  done
  # the machine code timed (placement 0), read beside the figures: rx__search as linked
  objdump -d --no-show-raw-insn $OUT/exe/$p.0 | awk '/^[0-9a-f]+ <_?rx__search>:/{f=1} f&&/^$/{f=0} f' > $OUT/dis/$p.dis || true
done
set +e
out=$OUT/timing.out; : > $out
for rep in 1 2 3; do for z in 0 16 32 48; do for p in $PROGS; do i=${p%%.*}
  X="$T/prose $T/log $T/source $T/records"; [ -f $B/$i/none ] && X="$X $B/$i/none"
  $TS $OUT/exe/$p.$z 5 50000000 $X | sed "s/^/$p $z r$rep /" >> $out
done; done; done
echo "timing done: $out ($(wc -l < $out) lines)"
# summary: program x text: cycles a byte (Mac: ns), mean over placements of the lowest of the 3 processes; instructions, jumps, misses a byte
python3 -I - "$out" "$BOX" <<'EOF' | tee $OUT/summary.txt
import sys, statistics as S
R = {}
for l in open(sys.argv[1]):
    f = l.split()
    if len(f) < 14: continue
    p, z, txt = f[0], f[1], f[3]
    R.setdefault((p, txt), {}).setdefault(z, []).append((float(f[13]) if sys.argv[2] == 'mac' else float(f[9]), float(f[10]), float(f[11]), float(f[12]), f[5], f[6]))
print('prog                 text     cy/B(mean of placement minima) [placement minima]          ins/B   jumps/B  misses/B  matches hash')
for k in sorted(R):
    zz = R[k]; mins = [min(x[0] for x in zz[z]) for z in sorted(zz, key=int)]; a = [x for z in zz for x in zz[z]]
    print('%-20s %-8s %7.4f [%s]  %7.3f %7.4f %8.5f  %s %s' % (k[0], k[1], S.mean(mins), ' '.join('%.3f' % m for m in mins),
          S.median(x[1] for x in a), S.median(x[2] for x in a), S.median(x[3] for x in a), a[0][4], a[0][5]))
EOF
tar -C $OUT -czf $OUT/r69why_timing.tgz timing.out summary.txt dis mkvar.log && ls -la $OUT/r69why_timing.tgz
