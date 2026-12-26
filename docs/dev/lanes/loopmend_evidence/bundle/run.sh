#!/usr/bin/env bash
# loopmend: times today's byte loop (K, and K2 the same again) against the table loop (R). Needs a C compiler; no network, nothing installed.
#   bash run.sh OUTDIR [COMPILER..]     default compilers: gcc and clang, and gcc-NN where `gcc` is clang by another name
# Writes OUTDIR/result.tsv (send that one file back) and the built programs under OUTDIR; ROUNDS=7 REPS=5 MIN_NS=1000000 CPU=6
set -u
B="$(cd "$(dirname "$0")" && pwd)"; O="${1:?usage: run.sh OUTDIR [COMPILER..]}"; shift
mkdir -p "$O" || exit 1; O="$(cd "$O" && pwd)"
R="${ROUNDS:-7}" REPS="${REPS:-5}" NS="${MIN_NS:-1000000}" RES="$O/result.tsv"
[ -e "$RES" ] && { echo "$RES is there already: give a new directory"; exit 1; }
PIN=""; if command -v taskset >/dev/null 2>&1; then PIN="taskset -c ${CPU:-6}"; fi
label() { v="$("$1" --version 2>/dev/null | head -1)" || return 1; n="$("$1" -dumpfullversion 2>/dev/null || "$1" -dumpversion)"
  case "$v" in *clang*) echo "clang-$("$1" -dumpversion)" ;; "") return 1 ;; *) echo "gcc-$n" ;; esac; }
if [ $# -eq 0 ]; then set -- gcc clang; case "$(label gcc)" in clang*) for x in gcc-17 gcc-16 gcc-15 gcc-14 gcc-13; do command -v $x >/dev/null 2>&1 && { set -- $x clang; break; }; done ;; esac; fi
M="$(uname -sm | tr ' ' '-')"; CS=""; bad=0; n=0
for c in "$@"; do
  l="$(label "$c")" || { echo "no compiler $c: skipped"; continue; }
  case " $CS " in *" $l "*) echo "$c is $l again: skipped"; continue ;; esac
  CS="$CS $l"; mkdir -p "$O/$l"; echo "building with $c ($l)"
  "$c" -O2 -w ${PERF:+-DLM_PERF} -o "$O/$l/drv" "$B/drv.c" $( [ "$(uname -s)" = Linux ] && echo -ldl ) || exit 1
  while IFS="$(printf '\t')" read -r id rest; do
    "$c" -O2 -w -shared -fPIC -o "$O/$l/$id.K.so" "$B/p/$id.c" && "$c" -O2 -w -shared -fPIC -DLM_ROW -o "$O/$l/$id.R.so" "$B/p/$id.c" || { echo "BUILD FAILED $l $id"; exit 1; }
  done < "$B/list.tsv"
done
[ -n "$CS" ] || { echo "no compiler found"; exit 1; }
: > "$RES"; r=0
while [ $r -lt "$R" ]; do
  case $((r % 3)) in 0) A="K R K2" ;; 1) A="R K2 K" ;; 2) A="K2 K R" ;; esac
  for l in $CS; do
    while IFS="$(printf '\t')" read -r id texts; do
      f=""; for t in $texts; do case $t in t/*) f="$f $B/$t" ;; *) f="$f $B/b/$id/$t" ;; esac; done
      for a in $A; do
        $PIN "$O/$l/drv" "$O/$l/$id.${a%2}.so" "$REPS" "$NS" $f > "$O/one.txt" || { bad=$((bad+1)); echo "BAD $l $id $a"; }
        while IFS= read -r line; do printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$M" "$l" "$r" "$id" "$a" "$line"; done < "$O/one.txt" >> "$RES"
        n=$((n+1))
      done
    done < "$B/list.tsv"
  done
  r=$((r+1)); echo "round $r of $R, programs $n, $(date +%H:%M:%S), $(uptime | sed 's/.*load/load/')"
done
echo "run.sh COMPLETE programs $n bad $bad"
[ "$bad" -eq 0 ]
