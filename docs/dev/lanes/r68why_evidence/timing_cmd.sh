#!/usr/bin/env bash
# r68why timing_cmd.sh: the cause checks' timing. It is EVIDENCE FOR THE CAUSE ONLY; no verdict is read from it.
# Runs on the manager's word only, and on the Mac with the box lock taken in its own command first.
# ONE command:  bash timing_cmd.sh   (Linux = main's box: verdict figures, perf counters; Mac = directional, ns only)
# Needs beside it: mkvar.py, drv_len.c. Writes ONLY under $O/run-<box>/ (O = this file's dir, under scratch/r68why/).
# Bounded: the whole run under `timeout 1200`. It refuses if the 1-min load is over 1.5. It is pinned with taskset -c 6 on Linux.
# drv_len.c = the leg's tools/drv.c plus ONE change: a *.set text's expansion takes R68WHY_FREQ_LEN (default 65536)
# and R68WHY_FREQ_RUNS=R (default 0 = drv.c's i.i.d. draw; R = 8: the same half mass in runs of mean 8).
# With neither set it is byte-equal to drv.c's text (checked on the Mac against u2time's freq).
set -u
O=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
case "$(uname -s)" in
  Linux) BOX=linux; CC=gcc; TS="taskset -c 6"; PERF="-DLM_PERF"; LIBS="-ldl"; TO=timeout
         L=/var/tmp/pcrec-pcrec/scratch/r68a/run-x86-gcc-O2-86e0f37e2
         load() { cut -d' ' -f1 /proc/loadavg; } ;;
  Darwin) BOX=mac; CC=gcc-16; TS=""; PERF=""; LIBS=""; TO=timeout
         L=/var/tmp/pcrec-claude/scratch/r68a/run-mac-gcc-O2-86e0f37e2
         load() { sysctl -n vm.loadavg | awk '{print $2}'; } ;;
  *) echo "unknown box" >&2; exit 2 ;;
esac
if [ "${R68WHY_INNER:-}" != 1 ]; then
  ld=$(load); awk -v l="$ld" 'BEGIN{exit !(l > 1.5)}' && { echo "REFUSED: 1-min load $ld > 1.5 (not quiet)"; exit 3; }
  echo "quiet: 1-min load $ld"
  R68WHY_INNER=1 exec $TO 1200 bash "${BASH_SOURCE[0]}"
fi
R=$O/run-$BOX; mkdir -p $R/so $R/var || exit 1
C=$L/c; B=$L/bundle/b
export TMPDIR=$R; set -e
python3 -I $O/mkvar.py $C $R/var > $R/mkvar.log
for a in H W; do for i in 009 025 043 040 026; do $CC -O2 -w -shared -fPIC -I$C/$a -o $R/so/$a.$i.so $C/$a/r68a_$i.c; done; done
for f in $R/var/*.c; do n=$(basename $f .c); a=${n%%.*}; $CC -O2 -w -shared -fPIC -I$C/$a -o $R/so/$n.so $f; done
$CC -O2 -w $PERF -o $R/drv_len $O/drv_len.c $LIBS
set +e
out=$R/timing.out; : > $out
one() { # LABEL COND SO TEXT..   (env passes through)
  for r in 1 2 3 4 5; do $TS $R/drv_len $R/so/$3.so 5 1000000 "${@:4}" | sed "s/^/$1 $2 r$r /" >> $out; done; }
# 1. the one-change variants against their arms (freq.set = the leg's 64 KB i.i.d. text)
for p in H.009 W.009 W.009.c2walk W.009.cmp H.009.vol H.025 W.025 W.025.c2walk H.043 W.043 W.043.c2walk; do
  i=$(echo $p | cut -d. -f2); one $p leg $p $B/r68a_$i/freq.set $B/r68a_$i/near $B/r68a_$i/none; done
for p in H.040 W.040 H.040.vol H.026 W.026 H.026.vol; do
  i=$(echo $p | cut -d. -f2); one $p leg $p $B/r68a_$i/freq.set $B/r68a_$i/near $B/r68a_$i/none; done
# 2. the memorisation check, BOTH arms: the same generator at 4 KB and 1 MB (64 KB is the leg's text, in 1), and the runs text
for p in H.009 W.009 H.025 W.025 H.043 W.043; do
  i=$(echo $p | cut -d. -f2)
  R68WHY_FREQ_LEN=4096 one $p len4k $p $B/r68a_$i/freq.set
  R68WHY_FREQ_LEN=1048576 one $p len1m $p $B/r68a_$i/freq.set
  R68WHY_FREQ_RUNS=8 one $p runs8 $p $B/r68a_$i/freq.set
done
echo "timing done: $out ($(wc -l < $out) lines)"
# 3. the summary: each program x condition x text, cycles and misses a byte (Mac: ns, no counters), median [min..max] over the 5 reps
python3 -I - "$out" "$BOX" <<'EOF' | tee $R/summary.txt
import sys, statistics as S
rows = {}
for l in open(sys.argv[1]):
    f = l.split()
    if len(f) < 14: continue
    p, cond, txt = f[0], f[1], f[3]
    rows.setdefault((p, cond, txt), []).append((float(f[9]), float(f[12]), float(f[13]), int(f[5]), int(f[8])))
mac = sys.argv[2] == 'mac'
print('prog            cond   text      matches  %s median [min..max]   misses/B median [min..max]  flags' % ('ns/B' if mac else 'cy/B'))
for k in sorted(rows):
    v = rows[k]; c = [x[2] if mac else x[0] for x in v]; m = [x[1] for x in v]
    print('%-15s %-6s %-9s %7d  %7.3f [%.3f..%.3f]   %7.4f [%.4f..%.4f]   %s' % (k[0], k[1], k[2], v[0][3], S.median(c), min(c), max(c), S.median(m), min(m), max(m), ','.join(sorted({str(x[4]) for x in v}))))
EOF
