# R-13's chain on the real smoke legs (lane r68b). ARGS: SMOKEDIR OUT UTREE
set -u; SM=$1; O=$2; U=$3; A=$U/tests/memfn/timing/r68a_ana.py; J=$U/tests/memfn/timing/r68a_job.sh
mkleg() { # SRC NEWLEG DEST: a copy of a real leg dir, its leg name rewritten (files, legs.tsv, leg.txt)
  src=$1 n=$2 d=$3 o=$(basename $1); mkdir -p $d; cp -R $src/. $d/
  for f in $d/*"$o"*; do mv "$f" "${f//$o/$n}"; done
  role=$(case $n in x86-*-O2) echo decide ;; *) echo veto ;; esac)
  printf 'leg\trole\tcompiler\tunit\ttimes\tjudged\tcensus\tapart\n%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' $n $role ${n#*-} ns times-$n.out judged-$n.tsv census-$n.line apart-$n.tsv > $d/legs.tsv
  perl -pi -e "s/\Q$o\E/$n/g" $d/leg.txt $d/census-$n.line $d/apart-$n.tsv; }
night() { # NAME [HOT LEG]: six dirs: the 2 real Mac legs (copied) + 4 x86-form copies of mac-clang-O2; planted timings
  N=$O/$1; mkdir -p $N
  for lg in mac-gcc-O2 mac-clang-O2; do mkleg $SM/$lg $lg $N/$lg; done
  for lg in x86-gcc-O2 x86-clang-O2 x86-gcc-O3 x86-clang-O3; do mkleg $SM/mac-clang-O2 $lg $N/$lg; done
  for lg in mac-gcc-O2 mac-clang-O2 x86-gcc-O2 x86-clang-O2 x86-gcc-O3 x86-clang-O3; do
    python3 -I -B $A fakecells $N/$lg $lg $N/$lg/timed-$lg.tsv $([ "${3:-}" = $lg ] && echo "$2") || return 1; done; }
rd() { R68A_SMOKE=1 R68A_OUT=$O/read-$1 bash $J --read $O/$1/mac-gcc-O2 $O/$1/mac-clang-O2 $O/$1/x86-gcc-O2 $O/$1/x86-clang-O2 $O/$1/x86-gcc-O3 $O/$1/x86-clang-O3 > $O/read-$1.log 2>&1; grep 'VERDICT' $O/read-$1.log | tail -4; }
echo "== the REAL read of the two real smoke legs (real timings)"; R68A_SMOKE=1 R68A_OUT=$O/read-real bash $J --read $SM/mac-gcc-O2 $SM/mac-clang-O2 2>&1 | grep VERDICT | tail -3
echo "== LAND: planted timings (fakecells: W/H none 0.5, natural 0.9, made 0.95, N 1.0) on every leg"; night land && rd land
H=$(awk -F'\t' 'NR>1 && $2=="M"{print $1; exit}' $SM/mac-clang-O2/rows.tsv)
echo "== FAIL: the same, one deciding cell planted: $H:prose:1.30 on x86-clang-O2"; night fail "$H:prose:1.30" x86-clang-O2 && rd fail
echo "== STOP (inputs differ): the LAND night, x86-gcc-O3's c/H/$H.c changed by one appended line, its manifest re-written by the real writer's sha line"
night stop && echo '/* r68b R-13 plant */' >> $O/stop/x86-gcc-O3/c/H/$H.c && perl -pi -e 's/^([0-9a-f]{64})(  c\/H\/'"$H"'\.c)$/("0" x 64).$2/e' $O/stop/x86-gcc-O3/manifest.txt && rd stop
echo CHAIN-DONE
