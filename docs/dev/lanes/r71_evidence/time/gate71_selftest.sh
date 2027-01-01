#!/usr/bin/env bash
# r71 gate71_selftest.sh (R-3, lane r71gate): the gcc pre-check's GATED reading (jumps71.sh's `walk` column: r71c's
# walkstop.py `| cut -f5`, gate iff it is not 1.00) on three x86-64 gcc 15.2 .s, one real and two hand-edited, all built
# from one census file (r71c lane/r71c-linux 0f4cacefb r71c_census.tar.xz, s/gcc/F0184f57d49.exp1.s, kept in
# docs/dev/lanes/r71gate_evidence/):
#   real    the census .s as compiled                           -> walk 1.00 (jumps.py 1.00): the gate passes
#   fprobe  THE 3-ROW SHAPE (main's 22:56 stop, reconstructed: the 3 rows' own .s are not on the Mac): a movzb of the next
#           subject byte indexed by the byte just loaded, then a branch before any test of it. jumps.py takes it for a
#           probe and prints `?` ("branch jne before a test of the probed value"); walkstop.py drops it -> walk 1.00, pass
#   twojump a 2-jumps-a-byte walk: an unconditional jmp on the miss side of the probe -> walk 2.00: the gate STOPS
# Static reading only: no compile, no clock. Exit 0 iff all three read as stated.   bash gate71_selftest.sh SCRATCH
set -u
H=$(cd "$(dirname "$0")" && pwd); E=$H/../../r71gate_evidence; X=$(mkdir -p "${1:?SCRATCH}" && cd "$1" && pwd)
WS=$H/../../r71c_evidence/walkstop.py; JP=$H/../../r70_evidence/jumps.py
cp "$E/F0184f57d49.exp1.c" "$X/"
python3 -I - "$E/F0184f57d49.exp1.s" "$X" <<'PY' || exit 2
import sys
src, x = sys.argv[1], sys.argv[2]
t = open(src, encoding='latin-1').read()
probe = '\tmovzbl\t(%r8,%rsi), %eax\n\t.loc 1 245 12 discriminator 3 view .LVU77\n\tcmpb\t$0, 0(%r13,%rax)\n\tjne\t.L45\n'
assert t.count(probe) == 1, 'fixture moved'
fp = probe.replace('%eax\n', '%eax\n\tmovzbl\t1(%r8,%rax), %edx\n\tcmpq\t%r10, %rsi\n\tjne\t.L45\n', 1)
tj = probe + '\tjmp\t.LMUT71\n.LMUT71:\n'
for name, body in (('real', t), ('fprobe', t.replace(probe, fp)), ('twojump', t.replace(probe, tj))):
    open('%s/%s.s' % (x, name), 'w', encoding='latin-1').write(body)
PY
bad=0
for c in real:1.00:1.00:pass fprobe:?:1.00:pass twojump:2.00:2.00:STOP; do
  IFS=: read -r n wj ww wg <<< "$c"
  j=$(python3 -I "$JP" "$X/$n.s" "$X/F0184f57d49.exp1.c" tn | cut -f3)
  w=$(python3 -I "$WS" "$X/$n.s" "$X/F0184f57d49.exp1.c" tn | cut -f5)
  case "$w" in [0-9]*.[0-9][0-9]) ;; *) w='?' ;; esac
  g=pass; [ "$w" = 1.00 ] || g=STOP
  r=ok; [ "$j" = "$wj" ] && [ "$w" = "$ww" ] && [ "$g" = "$wg" ] || { r=FAIL; bad=1; }
  echo "gate71 $n jumps.py $j walk $w gate $g $r"
done
[ $bad = 0 ] && echo "gate71 selftest: 3 of 3" || echo "gate71 selftest: FAIL"
exit $bad
