#!/bin/bash
# r71 answers: R-70's answers.sh (docs/dev/lanes/r70_evidence/answers.sh, frozen at be94f8968; `diff` the two) with
# R-71's ARMS: base = the default (B, the old text), new = the lever --memfn=walk-rotated (E, exp1). Every unit's matches
# in both arms under every compiler named, with guard pages and every subject of 0 to 3 tokens (R-70's ans.c, used in
# place). One line a (unit, arm, compiler); a unit whose lines differ is a FAIL. Run by pre71.sh (r451 RULE-4).
#   answers71.sh PCREC UNITS.tsv OUTDIR "CC1" "CC2" ...    (UNITS: id set enc icase pattern_esc)
# On the Mac: "gcc-16" "clang -target x86_64-apple-macos" (the x86 binary runs under Rosetta); on Linux the job's CC.
set -u
P=$1; U=$2; O=$3; shift 3
H=$(cd "$(dirname "$0")/../../r70_evidence" && pwd)   # R-70's ans.c
mkdir -p "$O"
: > "$O/answers.tsv"
fails=0; units=0
while IFS=$'\t' read -r id set enc icase pat; do
  [ "$id" = id ] && continue
  units=$((units + 1))
  f=(-p rx --features all)
  [ "$set" = nocap ] && f+=(--no-captures)
  [ "$enc" = utf8 ] && f+=(-e utf8)
  [ "$icase" = 1 ] && f+=(-i)
  p=$(python3 -I -c 'import sys; print(sys.argv[1].encode("latin-1").decode("unicode_escape"), end="")' "$pat")
  lines=()
  for arm in base new; do
    x=(); [ $arm = new ] && x=(--memfn=walk-rotated)
    d="$O/$id/$arm"; mkdir -p "$d"
    "$P" "${f[@]}" "${x[@]}" -o "$d/rx.c" --pattern "$p" 2>"$d/err" || { lines+=("$arm compile-refused"); continue; }
    n=0
    for cc in "$@"; do
      n=$((n + 1))
      run=(); case "$cc" in *x86_64*) run=(arch -x86_64) ;; esac
      if $cc -O2 -w -I"$d" -DRXC='"rx.c"' -o "$d/ans$n" "$H/ans.c" 2>>"$d/err"; then
        r=$("${run[@]}" "$d/ans$n" $([ "$enc" = utf8 ] && echo utf8) 2>&1 | tail -1)
      else r="cc-failed"; fi
      printf '%s\t%s\t%s\t%s\t%s\n' "$id" "$arm" "$cc" "$r" "$pat" >> "$O/answers.tsv"
      lines+=("$r")
    done
  done
  if [ "$(printf '%s\n' "${lines[@]}" | sort -u | wc -l)" -ne 1 ] || printf '%s\n' "${lines[@]}" | grep -qv '^subjects '; then
    fails=$((fails + 1)); echo "FAIL $id $pat"; printf '  %s\n' "${lines[@]}"
  fi
done < "$U"
echo "answers: units=$units fail=$fails ($O/answers.tsv)"
[ "$fails" -eq 0 ]
