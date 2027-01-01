#!/usr/bin/env bash
# r69why linux_cmd.sh: COMPILE ONLY (no timing, no clock read) on main's Linux box (x86, gcc 15.2). Reading lane r69why (R-69 NEED 1).
# ONE command, from a copy of this directory (it reads only files beside it):
#   bash linux_cmd.sh
# Reads: ./c/{N,O}/ID.{c,h} (R-67's texts, regenerated on the Mac by the night run's own pcrec builds N=40810e1a3, O=a8c7020f0),
#        ./mkvar.py (the one-change variants), and, if present, the night run's own dir NR (its c/ and so/; read only).
# Writes ONLY under $OUT = /var/tmp/pcrec-$(id -un)/scratch/r69why/linux-asm/ and its tarball. Bounded by timeout 600.
# Output: r69why_asm.tgz = asm/ID.ARM[.VAR].s (gcc -O2 -S), obj/ID.ARM[.VAR].dis (objdump of rx__search from gcc -O2 -c),
#   night/ID.ARM.Z.dis (objdump of rx__search in the night's TIMED .so, if NR exists), same.txt (sha256 of our texts against the night's),
#   gcc.txt.
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [ "${R69_INNER:-}" != 1 ]; then R69_INNER=1 exec timeout 600 bash "${BASH_SOURCE[0]}"; fi
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"
OUT=$PCREC_TMPDIR/scratch/r69why/linux-asm; NR=$PCREC_TMPDIR/scratch/r67time/run-40810e1a3
mkdir -p $OUT/asm $OUT/obj $OUT/night $OUT/var $OUT/tmp || exit 1
export TMPDIR=$OUT/tmp
gcc --version | head -1 > $OUT/gcc.txt; objdump --version | head -1 >> $OUT/gcc.txt; uname -m >> $OUT/gcc.txt
python3 -I $H/mkvar.py $H/c $OUT/var || exit 1
dis() { # OBJ -> rx__search's (and rx_search's) disassembly, addresses kept
  objdump -d --no-show-raw-insn -M att "$1" | awk '/^[0-9a-f]+ <(rx__search|rx_search)>:/{f=1} f&&/^$/{f=0} f'; }
for f in $H/c/N/*.c $H/c/O/*.c $OUT/var/*.c; do
  case $f in $OUT/var/*) n=$(basename $f .c); a=$(echo $n | cut -d. -f2) ;; *) a=$(basename $(dirname $f)); n=$(basename $f .c).$a ;; esac
  gcc -O2 -w -S -I$H/c/$a -o $OUT/asm/$n.s $f || echo "FAIL -S $n"
  gcc -O2 -w -c -fPIC -I$H/c/$a -o $OUT/tmp/$n.o $f && dis $OUT/tmp/$n.o > $OUT/obj/$n.dis || echo "FAIL -c $n"
done
: > $OUT/same.txt
if [ -d $NR ]; then
  for a in N O; do for f in $H/c/$a/*.c; do i=$(basename $f .c)
    if [ -f $NR/c/$a/$i.c ]; then
      [ "$(sha256sum < $f)" = "$(sha256sum < $NR/c/$a/$i.c)" ] && echo "SAME $a $i" || echo "DIFF $a $i"
    else echo "ABSENT $a $i"; fi >> $OUT/same.txt
    [ -f $NR/so/$i.$a.0.so ] && dis $NR/so/$i.$a.0.so > $OUT/night/$i.$a.0.dis
  done; done
else echo "no night run dir $NR" > $OUT/same.txt; fi
cat $OUT/same.txt
tar -C $OUT -czf $OUT/r69why_asm.tgz asm obj night same.txt gcc.txt && ls -la $OUT/r69why_asm.tgz
