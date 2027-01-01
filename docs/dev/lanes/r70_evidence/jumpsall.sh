#!/bin/bash
# r70: taken jumps a byte at the landmark walk's byte loop, BASE text (the deny) against NEW, for every unit of a units
# file (loopstep's units.tsv columns: id set enc icase pattern_esc), per compiler. Compile only (-S); jumps.py reads it.
#   jumpsall.sh PCREC UNITS.tsv OUTDIR "CC1 [flags]" "CC2 [flags]" ...     -> OUTDIR/jumps.tsv
# On the Mac: "gcc-16" (arm64), "clang -target x86_64-apple-macos" (x86), "clang" (arm64).
# On Linux (main's x86 gcc leg): jumpsall.sh build/pcrec units.tsv OUT "gcc" "clang"
set -u
P=$1; U=$2; O=$3; shift 3
H=$(dirname "$0")
mkdir -p "$O"
printf 'id\tcc\tarm\tprobes\tjumps\tloops\tpattern\n' > "$O/jumps.tsv"
tail -n +2 "$U" | while IFS=$'\t' read -r id set enc icase pat; do
  f=(-p rx --features all)
  [ "$set" = nocap ] && f+=(--no-captures)
  [ "$enc" = utf8 ] && f+=(-e utf8)
  [ "$icase" = 1 ] && f+=(-i)
  p=$(python3 -I -c 'import sys; print(sys.argv[1].encode("latin-1").decode("unicode_escape"), end="")' "$pat")
  for arm in base new; do
    x=(); [ $arm = base ] && x=(--memfn=no-walk-rotated)
    mkdir -p "$O/$id"
    "$P" "${f[@]}" "${x[@]}" -o "$O/$id/rx.c" --pattern "$p" 2>"$O/$id/$arm.err" || { printf '%s\t-\t%s\t-\t?\tcompile refused\t%s\n' "$id" $arm "$pat" >> "$O/jumps.tsv"; continue; }
    cp "$O/$id/rx.c" "$O/$id/$arm.c"
    n=0
    for cc in "$@"; do
      n=$((n + 1))
      $cc -O2 -g -S -w -I"$O/$id" -o "$O/$id/$arm.cc$n.s" "$O/$id/rx.c" 2>>"$O/$id/$arm.err" || { printf '%s\t%s\t%s\t-\t?\tcc failed\t%s\n' "$id" "$cc" $arm "$pat" >> "$O/jumps.tsv"; continue; }
      r=$(python3 -I "$H/jumps.py" "$O/$id/$arm.cc$n.s" "$O/$id/rx.c" | cut -f2-)
      printf '%s\t%s\t%s\t%s\t%s\n' "$id" "$cc" $arm "$r" "$pat" >> "$O/jumps.tsv"
    done
  done
done
echo "jumpsall: DONE $O/jumps.tsv"
