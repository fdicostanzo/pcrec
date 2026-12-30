#!/usr/bin/env bash
# u3time: times OFF (today's inline walk, the default: reported), Y (THE YARDSTICK, -fmemfn-simd=T with the walk's levels
# denied: judged, r424 MEASURE-2), ON (the walk's vector level at a target), FUNC (the function with no level body: reported,
# never judged) and Y2 (Y built again, the null) on every censused machine-code mover, per compiler, -O level and target
# (u3time_rule.md "One figure and the null").
#   bash u3time_run.sh BUNDLE CENSUS.tsv OUTDIR      env: ROUNDS (35) REPS (5) MIN_NS (1000000) CPU (6) PERF (unset; 1 = counters)
# u2time's loop (lane/memfn-r64u2 u2time_run.sh) with five arms: each round a new process per (program, pattern), the median
# of REPS samples of at least MIN_NS, the first program rotating (O Y N F P, then each of its five rotations), taskset where it
# exists. The programs are the census's own objects (BUNDLE/so/<compiler>-O<l>-<T>/{O,Y,N,F,P}/<id>.so), so what is timed is
# what was censused. Writes OUTDIR/result.tsv: box, cell (<compiler>-O<l>-<T>), round, id, arm, then the driver's line.
# Last line: u3time_run COMPLETE programs N bad B. A BAD program is listed and the run goes on (rc 1 at the end): its missing
# lines are ana's to read as an incomplete run, VOID with its reason (r424 MEASURE-5), never a run with no verdict line.
set -u
here="$(cd "$(dirname "$0")" && pwd)"; B="${1:?usage: u3time_run.sh BUNDLE CENSUS OUTDIR}"; C="${2:?census}"; O="${3:?outdir}"
mkdir -p "$O" || exit 1; O="$(cd "$O" && pwd)"
R="${ROUNDS:-35}" REPS="${REPS:-5}" NS="${MIN_NS:-1000000}" RES="$O/result.tsv"
[ -e "$RES" ] && { echo "$RES is there already: give a new directory"; exit 1; }
PIN=""; if command -v taskset >/dev/null 2>&1; then PIN="taskset -c ${CPU:-6}"; fi
M="$(uname -sm | tr ' ' '-')"
# the cells and their movers: compiler level target id (code_moved y only)
awk -F'\t' 'NR>1 && $13=="y" {print $2"\t"$3"\t"$4"\t"$5}' "$C" > "$O/movers.tsv"
CELLS="$(cut -f1-3 "$O/movers.tsv" | LC_ALL=C sort -u | tr '\t' '~' | tr '\n' ' ')"
[ -n "$CELLS" ] || { echo "no machine-code mover in $C: nothing to time"; echo "u3time_run COMPLETE programs 0 bad 0"; exit 0; }
for cell in $CELLS; do
  cc="${cell%%~*}"; [ -x "$O/drv-$cc" ] && continue
  case "$cc" in clang-*) c=clang ;; gcc-*) c="${U3T_GCC:-gcc}" ;; esac
  "$c" -O2 -w ${PERF:+-DLM_PERF} -o "$O/drv-$cc" "$here/u3time_drv.c" $( [ "$(uname -s)" = Linux ] && echo -ldl ) || exit 1
done
: > "$RES"; : > "$O/bad.txt"; r=0
while [ "$r" -lt "$R" ]; do
  case $((r % 5)) in 0) A="O Y N F P" ;; 1) A="Y N F P O" ;; 2) A="N F P O Y" ;; 3) A="F P O Y N" ;; 4) A="P O Y N F" ;; esac
  for cell in $CELLS; do
    cc="${cell%%~*}"; rest="${cell#*~}"; lev="${rest%%~*}"; tg="${rest#*~}"; name="$cc-$lev-$tg"; D="$B/so/$name"
    awk -F'\t' -v c="$cc" -v l="$lev" -v t="$tg" '$1==c && $2==l && $3==t {print $4}' "$O/movers.tsv" | while read -r id; do
      t="$(awk -F'\t' -v i="$id" '$1==i {print $2}' "$B/texts.tsv")"; f=""
      for x in $t; do case $x in t/*) f="$f $B/$x" ;; *) f="$f $B/b/$id/$x" ;; esac; done
      for a in $A; do
        if $PIN "$O/drv-$cc" "$D/$a/$id.so" "$REPS" "$NS" $f > "$O/one.txt"; then :; else echo "BAD $name $id $a" | tee -a "$O/bad.txt"; fi
        while IFS= read -r line; do printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$M" "$name" "$r" "$id" "$a" "$line"; done < "$O/one.txt" >> "$RES"
      done
    done
  done
  r=$((r+1)); n="$(wc -l < "$RES" | tr -d ' ')"
  echo "round $r of $R, result lines $n, $(date +%H:%M:%S), $(uptime | sed 's/.*load/load/')"
done
progs=$(( $(wc -l < "$O/movers.tsv") * 5 * R )); bad=$(wc -l < "$O/bad.txt" | tr -d ' ')
echo "u3time_run COMPLETE programs $progs bad $bad"
[ "$bad" -eq 0 ]
