#!/usr/bin/env bash
# r70why linux_cmd.sh: COMPILE ONLY (no timing, no clock read) on main's Linux box (x86, gcc 15.2 / clang 21), reading lane r70why.
# ONE command, from THIS lane's checkout (it reads the files beside it and the night run's dir read-only):
#   bash docs/dev/lanes/r70why_evidence/linux_cmd.sh
# Reads: the R-70 night run's dir NR=$PCREC_TMPDIR/scratch/r70time/{gcc,clang}/ID/{ta,tb,tn}.{c,h,o} (read only), jumps.py
#   (r70_evidence/, the lane r70 static counter).
# Writes ONLY under $OUT = $PCREC_TMPDIR/scratch/r70why/linux-asm/ and its tarball. Bounded by timeout 900. Light: ~2.5k cc -S.
# Output r70why_asm.tar.xz:
#   dis/LEG/ID.ARM.dis   objdump of t?_search and t?__search in the night's TIMED object ID/ARM.o, every row, both legs
#   s/LEG/ID.ARM.s       cc -O2 -g -S of the night's own ID/ARM.c, the DETAIL rows only (the 17 gcc losers, controls, clang rows)
#   jumps-LEG.tsv        jumps.py (taken jumps a byte at the walk's byte loop) on cc -O2 -g -S of ta and tn, every row
#   same-LEG.txt         per row/arm: SAME when cc -O2 -w -c of the night's .c disassembles to the night's timed .o (else DIFF)
#   cc.txt               compiler, objdump and machine
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); J=$(cd "$H/../r70_evidence" && pwd)/jumps.py
if [ "${R70W_INNER:-}" != 1 ]; then R70W_INNER=1 exec timeout 900 bash "${BASH_SOURCE[0]}"; fi
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"
OUT=$PCREC_TMPDIR/scratch/r70why/linux-asm; NR=$PCREC_TMPDIR/scratch/r70time
[ -d "$NR/gcc" ] && [ -d "$NR/clang" ] || { echo "r70why: no night run dir $NR/{gcc,clang}" >&2; exit 1; }
[ -f "$J" ] || { echo "r70why: no $J" >&2; exit 1; }
mkdir -p "$OUT/tmp" || exit 1
for d in dis/gcc dis/clang s/gcc s/clang; do mkdir -p "$OUT/$d"; done
export TMPDIR=$OUT/tmp
{ gcc --version | head -1; clang --version | head -1; objdump --version | head -1; uname -m; } > "$OUT/cc.txt"
DETAIL="F4084ab1910 F75de44b8e0 Fa190e9e742 Fbd6dcf72ca Ff7b6ad8634 M11625008f3 M131b132db4 M17bc6e42cf M22fe143c0f M341144fab5
 M4510456333 M4b37bd020a M5424f22326 M83343ce7be M84afe98c2a M9d928b2e52 Mb2d34219de Md05ed32ade Md120851a77 Md979c74bec Me47070469d
 Ja71d852c9 M14d2782443 M4149835c09 F28f0f35c95 M3bb9baf445 J7404e4611
 F284011fad7 F4934f52338 F0184f57d49 F07f32749bb F0e6e54eb6c F33fee6bacb"
dis() { objdump -d --no-show-raw-insn -M att "$1" | awk '/^[0-9a-f]+ <t[abn]_{1,2}search>:/{f=1} f&&/^$/{f=0} f'; }
body() { objdump -d --no-show-raw-insn -M att "$1" | awk '/^[0-9a-f]+ <t[abn]_{1,2}search>:/{f=1} f&&/^$/{f=0} f' | sed 's/^ *[0-9a-f]*:\t//'; }
for LEG in gcc clang; do
  printf 'id\tcc\tarm\tprobes\tjumps\tloops\n' > "$OUT/jumps-$LEG.tsv"; : > "$OUT/same-$LEG.txt"
  for d in "$NR/$LEG"/*/; do i=$(basename "$d"); [ -f "$d/args.json" ] || continue
    for a in ta tn; do
      [ -f "$d/$a.o" ] && dis "$d/$a.o" > "$OUT/dis/$LEG/$i.$a.dis"
      $LEG -O2 -w -c -I"$d" -o "$OUT/tmp/x.o" "$d/$a.c" 2>/dev/null && { [ "$(body "$OUT/tmp/x.o" | sha256sum)" = "$(body "$d/$a.o" | sha256sum)" ] && echo "SAME $i $a" || echo "DIFF $i $a"; } >> "$OUT/same-$LEG.txt"
      $LEG -O2 -g -w -S -I"$d" -o "$OUT/tmp/x.s" "$d/$a.c" || { echo "FAIL -S $LEG $i $a"; continue; }
      printf '%s\t%s\t%s\t%s\n' "$i" "$LEG" "$a" "$(python3 -I "$J" "$OUT/tmp/x.s" "$d/$a.c" "$a" | cut -f2-)" >> "$OUT/jumps-$LEG.tsv"
      case " $(echo $DETAIL) " in *" $i "*) cp "$OUT/tmp/x.s" "$OUT/s/$LEG/$i.$a.s"; cp "$d/$a.c" "$OUT/s/$LEG/$i.$a.c" ;; esac
    done
  done
  echo "$LEG: rows $(ls "$OUT/dis/$LEG" | wc -l) dis files; $(grep -c SAME "$OUT/same-$LEG.txt") SAME $(grep -c DIFF "$OUT/same-$LEG.txt") DIFF"
done
tar -C "$OUT" -cJf "$OUT/r70why_asm.tar.xz" dis s jumps-gcc.tsv jumps-clang.tsv same-gcc.txt same-clang.txt cc.txt && ls -la "$OUT/r70why_asm.tar.xz"
