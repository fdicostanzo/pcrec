#!/usr/bin/env bash
# r71 sread.sh: the LEVER's machine code reproduces r71c's census reading on 3 rows (M131b132db4, M11625008f3,
# Md120851a77: the rows r71c READ). COMPILE ONLY, no timing. For each row (rows.txt: id, flags, pattern_esc) it writes
# the lever's text (`pcrec FLAGS --memfn=walk-rotated -p tn --features all`), compiles it -O2 -g -w -S per leg and reads
# it with r71c's walkstop.py (taken from lane/memfn-r71c, with the r70 jumps.py it imports), arm exp1; then diffs the rows
# against r71c's own rows (Mac: selftest/mac_census.tsv, legs gcc16 clangx86; Linux: linux/census.tsv, legs gcc clang).
#   bash sread.sh PCREC OUT [mac|linux]       (run from the worktree; writes only under OUT)
# Mac, lane r71 (2026-12-31): read.mac.tsv, 6 of 6 rows equal to r71c's Mac census (`REPRODUCED`). Linux (main's box,
# x86 gcc 15.2 and clang 21): the rows to equal are r71c_linux_exp1.tsv (gcc stops TAKEN, one jne, on all three).
set -u
P=${1:?PCREC}; O=${2:?OUT}; BOX=${3:-linux}; H=$(cd "$(dirname "$0")" && pwd); G=$(git -C "$H" rev-parse --show-toplevel)
X=$O/r71c/docs/dev/lanes; mkdir -p "$X/r71c_evidence" "$X/r70_evidence" || exit 1
git -C "$G" show origin/lane/memfn-r71c:docs/dev/lanes/r71c_evidence/walkstop.py > "$X/r71c_evidence/walkstop.py" || exit 1
git -C "$G" show origin/lane/memfn-r71c:docs/dev/lanes/r70_evidence/jumps.py > "$X/r70_evidence/jumps.py" || exit 1
if [ "$BOX" = mac ]; then LEGS="gcc16 clangx86"; want=$O/want.tsv
  git -C "$G" show origin/lane/memfn-r71c:docs/dev/lanes/r71c_evidence/selftest/mac_census.tsv | awk -F'\t' '$3=="exp1"' > "$want.all"
else LEGS="gcc clang"; want=$O/want.tsv; tail -n +2 "$H/r71c_linux_exp1.tsv" > "$want.all"; fi
: > "$O/read.tsv"
while IFS=$'\t' read -r id fl pe; do
  pat=$(python3 -c "import sys;sys.stdout.buffer.write(sys.argv[1].encode('latin-1').decode('unicode_escape').encode('latin-1'))" "$pe")
  mkdir -p "$O/$id"; "$P" $fl --memfn=walk-rotated -p tn --features all -o "$O/$id/tn.c" --pattern "$pat" || echo "sread: FAIL pcrec $id"
  for leg in $LEGS; do
    case $leg in gcc16) cc=(gcc-16) ;; clangx86) cc=(clang -target x86_64-apple-macos) ;; *) cc=("$leg") ;; esac
    timeout 300 "${cc[@]}" -O2 -g -w -S -I"$O/$id" -o "$O/$id/$leg.s" "$O/$id/tn.c" &&
      timeout 300 python3 -I "$X/r71c_evidence/walkstop.py" "$O/$id/$leg.s" "$O/$id/tn.c" tn "$id" "$leg" exp1 >> "$O/read.tsv"
  done
done < "$H/rows.txt"
awk -F'\t' 'NR==FNR{k[$1]=1; next} k[$1]' "$H/rows.txt" "$want.all" | sort > "$want"
sort "$O/read.tsv" > "$O/got.tsv"
if [ -s "$want" ] && [ "$(wc -l < "$want" | tr -d " ")" = 6 ] && diff "$want" "$O/got.tsv"; then echo "sread: REPRODUCED 6 of 6 ($BOX)"; else echo "sread: DIFFERS ($BOX)"; exit 1; fi
