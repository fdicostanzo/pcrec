#!/usr/bin/env bash
# u2cause: times every arm u2cause_build.py made (docs/dev/lanes/u2cause_rule.md "Figure"), u2time_run.sh's loop with its
# figure kept: each round a new process per (program, row), the median of REPS samples of at least MIN_NS, the first arm
# rotating by the round, taskset pinning where taskset exists, u2time_drv.c (loopmend's driver) as the timer.
#   bash u2cause_run.sh BUNDLE CELLS.tsv CENSUS.tsv OUTDIR     env: ROUNDS (35) REPS (5) MIN_NS (1000000) CPU (6) PERF (1 = counters)
# A row is timed on the texts its cells name (u2cause_cells.tsv, matched by compiler FAMILY gcc/clang and the row's alias), all
# its arms on the same texts. Writes OUTDIR/result.tsv: box, cell (<compiler>-O2), round, id, arm, then the driver's line
# (u2time_run.sh's columns, so u2time_ana.py's reader holds). Last line:  u2cause_run COMPLETE programs N bad B
set -u
here="$(cd "$(dirname "$0")" && pwd)"; B="${1:?usage: u2cause_run.sh BUNDLE CELLS CENSUS OUTDIR}"; CL="${2:?cells}"; C="${3:?census}"; O="${4:?outdir}"
mkdir -p "$O" || exit 1; O="$(cd "$O" && pwd)"
R="${ROUNDS:-35}" REPS="${REPS:-5}" NS="${MIN_NS:-1000000}" RES="$O/result.tsv"
[ -e "$RES" ] && { echo "$RES is there already: give a new directory"; exit 1; }
PIN=""; if command -v taskset >/dev/null 2>&1; then PIN="taskset -c ${CPU:-6}"; fi
M="$(uname -sm | tr ' ' '-')"
# the plan: compiler id arms(comma) texts(space), one line per timed (compiler, row)
awk -F'\t' 'NR==FNR { if (FNR>1) { f=$1; sub(/-.*/,"",f); t[f" "$3]=t[f" "$3]" "$4 } next }
  FNR>1 && $3=="ok" { f=$1; sub(/-.*/,"",f); a=$4; gsub(/ /,",",a); print $1"\t"$2"\t"a"\t"t[f" "$2] }' "$CL" "$C" > "$O/plan.tsv"
[ -s "$O/plan.tsv" ] || { echo "nothing to time"; exit 1; }
for cc in $(cut -f1 "$O/plan.tsv" | sort -u); do
  case "$cc" in clang-*) c=clang ;; gcc-*) c="${U2T_GCC:-gcc}" ;; esac
  "$c" -O2 -w ${PERF:+-DLM_PERF} -o "$O/drv-$cc" "$here/u2time_drv.c" $( [ "$(uname -s)" = Linux ] && echo -ldl ) || exit 1
done
: > "$RES"; : > "$O/bad.txt"; r=0
while [ "$r" -lt "$R" ]; do
  while IFS=$'\t' read -r cc id arms texts; do
    D="$B/so/$cc-O2"; f=""; tt="$(awk -F'\t' -v i="$id" '$1==i {print $2}' "$B/texts.tsv")"
    for want in $(echo $texts | tr ' ' '\n' | sort -u); do
      for x in $tt; do b="${x##*/}"; [ "${b%.set}" = "$want" ] || continue
        case $x in t/*) f="$f $B/$x" ;; *) f="$f $B/b/$id/$x" ;; esac; done
    done
    [ -n "$f" ] || { echo "NOTEXT $cc $id" >> "$O/bad.txt"; continue; }
    set -- $(echo "$arms" | tr ',' ' '); n=$#; k=$((r % n)); A=""
    for j in $(seq 0 $((n - 1))); do eval "A=\"\$A \${$(( (j + k) % n + 1 ))}\""; done
    for a in $A; do
      if $PIN "$O/drv-$cc" "$D/$id.$a.so" "$REPS" "$NS" $f > "$O/one.txt"; then :; else echo "BAD $cc $id $a" | tee -a "$O/bad.txt"; fi
      while IFS= read -r line; do printf '%s\t%s-O2\t%s\t%s\t%s\t%s\n' "$M" "$cc" "$r" "$id" "$a" "$line"; done < "$O/one.txt" >> "$RES"
    done
  done < "$O/plan.tsv"
  r=$((r+1))
  echo "round $r of $R, result lines $(wc -l < "$RES" | tr -d ' '), $(date +%H:%M:%S), $(uptime | sed 's/.*load/load/')"
done
progs=$(awk -F'\t' '{n+=split($3,x,",")} END{print n}' "$O/plan.tsv"); progs=$((progs * R)); bad=$(wc -l < "$O/bad.txt" | tr -d ' ')
echo "u2cause_run COMPLETE programs $progs bad $bad"
[ "$bad" -eq 0 ]
