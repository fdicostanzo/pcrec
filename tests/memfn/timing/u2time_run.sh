#!/usr/bin/env bash
# u2time: times OLD (the walk inline, --memfn=no-walk-vector), NEW (the wrapped walk, the default) and OLD2 (OLD built again,
# the null) on every censused machine-code mover, per compiler and -O level (u2time_rule.md "One figure and the null").
#   bash u2time_run.sh BUNDLE CENSUS.tsv OUTDIR        env: ROUNDS (35) REPS (5) MIN_NS (1000000) CPU (6) PERF (unset; 1 = counters)
# loopmend's run.sh (lane/loopmend docs/dev/lanes/loopmend_evidence/bundle/run.sh) with its loop kept: each round a new
# process per (program, pattern), the median of REPS samples of at least MIN_NS, the first program rotating
# (OLD NEW OLD2 / NEW OLD2 OLD / OLD2 OLD NEW), taskset pinning where taskset exists. The programs are the census's own
# objects (BUNDLE/so/<compiler>-O<l>/<id>.{OLD,NEW,OLD2}.so, built with OLD2=1), so what is timed is what was censused.
# Writes OUTDIR/result.tsv: box, cell (<compiler>-O<l>), round, id, arm, then the driver's line. Last line:
#   u2time_run COMPLETE programs N bad B
set -u
here="$(cd "$(dirname "$0")" && pwd)"; B="${1:?usage: u2time_run.sh BUNDLE CENSUS OUTDIR}"; C="${2:?census}"; O="${3:?outdir}"
mkdir -p "$O" || exit 1; O="$(cd "$O" && pwd)"
R="${ROUNDS:-35}" REPS="${REPS:-5}" NS="${MIN_NS:-1000000}" RES="$O/result.tsv"
[ -e "$RES" ] && { echo "$RES is there already: give a new directory"; exit 1; }
PIN=""; if command -v taskset >/dev/null 2>&1; then PIN="taskset -c ${CPU:-6}"; fi
M="$(uname -sm | tr ' ' '-')"
# the cells and their movers, from the census: compiler level id (code_moved y only)
awk -F'\t' 'NR>1 && $9=="y" {print $2"\t"$3"\t"$4}' "$C" > "$O/movers.tsv"
CELLS="$(cut -f1,2 "$O/movers.tsv" | sort -u | tr '\t' '-' | tr '\n' ' ')"
[ -n "$CELLS" ] || { echo "no machine-code mover in $C: nothing to time"; echo "u2time_run COMPLETE programs 0 bad 0"; exit 0; }
for cell in $CELLS; do
  cc="${cell%-O*}"; [ -x "$O/drv-$cc" ] && continue
  case "$cc" in clang-*) c=clang ;; gcc-*) c="${U2T_GCC:-gcc}" ;; esac
  "$c" -O2 -w ${PERF:+-DLM_PERF} -o "$O/drv-$cc" "$here/u2time_drv.c" $( [ "$(uname -s)" = Linux ] && echo -ldl ) || exit 1
done
: > "$RES"; : > "$O/bad.txt"; r=0; n=0
while [ "$r" -lt "$R" ]; do
  case $((r % 3)) in 0) A="OLD NEW OLD2" ;; 1) A="NEW OLD2 OLD" ;; 2) A="OLD2 OLD NEW" ;; esac
  for cell in $CELLS; do
    cc="${cell%-O*}"; lev="${cell##*-}"; D="$B/so/$cell"
    awk -F'\t' -v c="$cc" -v l="$lev" '$1==c && $2==l {print $3}' "$O/movers.tsv" | while read -r id; do
      t="$(awk -F'\t' -v i="$id" '$1==i {print $2}' "$B/texts.tsv")"; f=""
      for x in $t; do case $x in t/*) f="$f $B/$x" ;; *) f="$f $B/b/$id/$x" ;; esac; done
      for a in $A; do
        if $PIN "$O/drv-$cc" "$D/$id.$a.so" "$REPS" "$NS" $f > "$O/one.txt"; then :; else echo "BAD $cell $id $a" | tee -a "$O/bad.txt"; fi
        while IFS= read -r line; do printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$M" "$cell" "$r" "$id" "$a" "$line"; done < "$O/one.txt" >> "$RES"
      done
    done
  done
  r=$((r+1)); n="$(wc -l < "$RES" | tr -d ' ')"
  echo "round $r of $R, result lines $n, $(date +%H:%M:%S), $(uptime | sed 's/.*load/load/')"
done
progs=$(( $(wc -l < "$O/movers.tsv") * 3 * R )); bad=$(wc -l < "$O/bad.txt" | tr -d ' ')
echo "u2time_run COMPLETE programs $progs bad $bad"
[ "$bad" -eq 0 ]
