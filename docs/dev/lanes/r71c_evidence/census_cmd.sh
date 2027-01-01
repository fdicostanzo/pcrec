#!/usr/bin/env bash
# r71c census_cmd.sh: COMPILE ONLY (no timing, no clock read, no kit build). Kit request R-71's first step (r71c_rulings.md
# R-0): over every row of r70's pop.tsv, compile the walk line in five forms (variants.py: B N exp1 exp2 exp3) with each compiler
# at -O2 -g -S, and read with walkstop.py how the walk enters, steps and STOPS (fall through or taken), and the call path.
#
# ONE command on main's Linux box, from THIS lane's checkout (lane/memfn-r71c):
#   bash docs/dev/lanes/r71c_evidence/census_cmd.sh
#   -> $PCREC_TMPDIR/scratch/r71c/census/r71c_census.tar.xz   (and the last line: its size and sha256)
# Reads, read only: the night run's per-row dirs $PCREC_TMPDIR/scratch/r70time/{gcc,clang}/ID/ (tn.c, tn.h, ta.c, ta.h).
# Writes ONLY under $PCREC_TMPDIR/scratch/r71c/census/. Bounded by timeout 1200 (the whole run). Light: 556 rows x 2
# compilers x (5 -S + 3 -c); 8 jobs at a time (CENSUS_J).
#
# The Mac self-test (the same script; no x86 gcc there, so gcc-16 arm64 and clang x86 Mach-O stand in):
#   CENSUS_NR=$PCREC_TMPDIR/scratch/r70why/cntall CENSUS_FLAT=1 CENSUS_OUT=$PCREC_TMPDIR/scratch/r71c/mac \
#   CENSUS_LEGS='gcc16=gcc-16 clangx86=clang:-target:x86_64-apple-macos' CENSUS_DIS=0 bash docs/dev/lanes/r71c_evidence/census_cmd.sh
#   (CENSUS_FLAT=1: the rows are NR/ID/, one dir for every leg; B is then variants.py's B of tn.c, not the night's ta.c.)
#
# Output r71c_census.tar.xz:
#   census.tsv        walkstop.py's row (HEADER there) for every (leg, row, arm)
#   paths/LEG/ID.ARM.txt   the call path and the resume path walkstop read (WALKSTOP_PATH), every (leg, row, arm)
#   dis/LEG/ID.ARM.dis     objdump of <p>__search in cc -O2 -w -c of the exp1/exp2/exp3 text (Linux; CENSUS_DIS=0 skips)
#   s/LEG/ID.ARM.s    the full -g -S of every (leg, row, arm) whose stop is TAKEN in an exp form (the ones to read)
#   cc.txt            compilers, objdump, machine
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"
OUT=${CENSUS_OUT:-$PCREC_TMPDIR/scratch/r71c/census}
NR=${CENSUS_NR:-$PCREC_TMPDIR/scratch/r70time}
LEGS=${CENSUS_LEGS:-gcc=gcc clang=clang}
ARMS="B N exp1 exp2 exp3"

one() {   # one LEG CC(colon-separated words) ID DIR: every arm of one row, one leg
  local leg=$1 cc=${2//:/ } i=$3 d=$4 a c pfx s r w="$OUT/work/$1/$3"
  mkdir -p "$w"
  : > "$OUT/rows/$leg/$i.tsv"
  for a in $ARMS; do
    if [ "$a" = B ] && [ -f "$d/ta.c" ]; then c=$d/ta.c; pfx=ta
    else c=$w/$i.$a.c; pfx=tn; python3 -I "$H/variants.py" "$a" "$d/tn.c" "$c" || { printf '%s\t%s\t%s\tVARIANT FAILED\n' "$i" "$leg" "$a" >> "$OUT/rows/$leg/$i.tsv"; continue; }
    fi
    s=$w/$i.$a.s
    timeout 300 $cc -O2 -g -w -S -I"$d" -o "$s" "$c" 2> "$w/$a.err" || { printf '%s\t%s\t%s\tCC FAILED\n' "$i" "$leg" "$a" >> "$OUT/rows/$leg/$i.tsv"; continue; }
    r=$(WALKSTOP_PATH=1 timeout 300 python3 -I "$H/walkstop.py" "$s" "$c" "$pfx" "$i" "$leg" "$a" 2> "$OUT/paths/$leg/$i.$a.txt")
    printf '%s\n' "$r" >> "$OUT/rows/$leg/$i.tsv"
    case $a in exp*)
      case "$r" in *$'\t'taken$'\t'*) cp "$s" "$OUT/s/$leg/$i.$a.s"; cp "$c" "$OUT/s/$leg/$i.$a.c" ;; esac
      if [ "${CENSUS_DIS:-1}" = 1 ]; then
        timeout 300 $cc -O2 -w -c -I"$d" -o "$w/$a.o" "$c" 2>/dev/null &&
          objdump -d --no-show-raw-insn -M att "$w/$a.o" | awk '/^[0-9a-f]+ <_?tn__search>:/{f=1} f&&/^$/{f=0} f' > "$OUT/dis/$leg/$i.$a.dis"
      fi ;;
    esac
  done
  for a in $ARMS; do [ -f "$w/$i.$a.s" ] && : > "$w/$i.$a.s"; done   # the -S text is ~0.3 MB a file: emptied once read (kept: s/)
}

if [ "${1:-}" = --one ]; then shift; one "$@"; exit 0; fi
if [ "${R71C_INNER:-}" != 1 ]; then R71C_INNER=1 exec timeout 1200 bash "${BASH_SOURCE[0]}"; fi
[ -d "$NR" ] || { echo "r71c census: no night run dir $NR" >&2; exit 1; }
mkdir -p "$OUT/tmp" || exit 1
export TMPDIR=$OUT/tmp
{ for l in $LEGS; do cc=${l#*=}; ${cc//:/ } --version 2>&1 | head -1; done; objdump --version 2>&1 | head -1; uname -sm; } > "$OUT/cc.txt"
printf 'census: %s legs=%s arms=%s\n' "$(date)" "$LEGS" "$ARMS" >&2
for l in $LEGS; do
  leg=${l%%=*}; cc=${l#*=}
  for sub in rows paths dis s work; do mkdir -p "$OUT/$sub/$leg"; done
  if [ "${CENSUS_FLAT:-}" = 1 ]; then base=$NR; else base=$NR/$leg; fi
  [ -d "$base" ] || { echo "r71c census: no $base" >&2; exit 1; }
  for d in "$base"/*/; do d=${d%/}; [ -f "$d/tn.c" ] && printf '%s\0%s\0%s\0%s\0' "$leg" "$cc" "$(basename "$d")" "$d"; done |
    xargs -0 -n 4 -P "${CENSUS_J:-8}" bash "${BASH_SOURCE[0]}" --one
  echo "census: $leg $(ls "$OUT/rows/$leg" | wc -l) rows" >&2
done
python3 -I "$H/walkstop.py" --header > "$OUT/census.tsv"
for l in $LEGS; do cat "$OUT/rows/${l%%=*}"/*.tsv; done >> "$OUT/census.tsv"
printf 'census.tsv: %s lines, %s not read (? or FAILED)\n' "$(($(wc -l < "$OUT/census.tsv") - 1))" "$(grep -c 'FAILED\|	?	?	?' "$OUT/census.tsv")" >&2
tar -C "$OUT" -cJf "$OUT/r71c_census.tar.xz" census.tsv paths dis s cc.txt &&
  { ls -la "$OUT/r71c_census.tar.xz"; (sha256sum "$OUT/r71c_census.tar.xz" 2>/dev/null || shasum -a 256 "$OUT/r71c_census.tar.xz"); }
echo "census: COMPLETE" >&2
