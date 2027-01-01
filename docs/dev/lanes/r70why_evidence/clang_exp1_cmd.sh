#!/usr/bin/env bash
# r70why clang_exp1_cmd.sh: COMPILE ONLY, main's Linux box: clang 21 -O2 -g -S (and -c, objdump) of the `exp1` variant
# (tcheck.py VARIANTS['exp1'], the ONE substitution at the walk line) of the night's clang-leg tn.c, for the clang rows below.
#   bash docs/dev/lanes/r70why_evidence/clang_exp1_cmd.sh      -> $PCREC_TMPDIR/scratch/r70why/clang-exp1/r70why_clang_exp1.tar.xz
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"
NR=$PCREC_TMPDIR/scratch/r70time/clang; OUT=$PCREC_TMPDIR/scratch/r70why/clang-exp1
[ -d "$NR" ] || { echo "no $NR" >&2; exit 1; }
mkdir -p "$OUT/tmp" && export TMPDIR=$OUT/tmp
for i in F284011fad7 F4934f52338 F0184f57d49 F07f32749bb M84afe98c2a M5424f22326; do
  d=$NR/$i; [ -f "$d/tn.c" ] || { echo "no $d/tn.c"; continue; }
  timeout 120 python3 -I -c 'import sys; sys.path.insert(0, sys.argv[1]); import tcheck; s = open(sys.argv[2], encoding="latin-1").read(); open(sys.argv[3], "w", encoding="latin-1").write(tcheck.VARIANTS["exp1"](s))' "$H" "$d/tn.c" "$OUT/$i.exp1.c" || exit 1
  timeout 120 clang -O2 -g -w -S -I"$d" -o "$OUT/$i.exp1.s" "$OUT/$i.exp1.c" || exit 1
  timeout 120 clang -O2 -w -c -I"$d" -o "$OUT/tmp/$i.o" "$OUT/$i.exp1.c" && objdump -d --no-show-raw-insn -M att "$OUT/tmp/$i.o" | awk '/^[0-9a-f]+ <tn_{1,2}search>:/{f=1} f&&/^$/{f=0} f' > "$OUT/$i.exp1.dis"
done
clang --version | head -1 > "$OUT/cc.txt"
tar -C "$OUT" -cJf "$OUT/r70why_clang_exp1.tar.xz" $(cd "$OUT" && ls *.exp1.* cc.txt) && ls -la "$OUT/r70why_clang_exp1.tar.xz"
