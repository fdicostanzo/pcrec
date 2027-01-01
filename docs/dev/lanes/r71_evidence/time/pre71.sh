#!/usr/bin/env bash
# r71 pre71.sh: R-70's PRE-JOB CHECKS restored for R-71 (review r451 RULE-4, ruled R-1), over the rows of a pop.tsv:
#   (1) answers71.sh: B and E answer alike under every compiler named, each subject ending at a guard page, every
#       subject of 0 to 3 tokens and 300 seeded long ones (R-70's ans.c);
#   (2) jumps71.sh: the walk line's taken jumps a byte, static, from -g assembly. GATED on a gcc* compiler only (the
#       deciding one, R-70's report: "gcc `new` must read 1.00 on every row"): E must read 1.00 on every row. On any other
#       compiler the count is RECORDED (jumps.tsv), never gated. The GATED figure is jumps.tsv's `walk` column, r71c's
#       walkstop.py (the census-validated reader: jumps.py's parser and search, less its x86 false probes); R-70's
#       jumps.py figure is RECORDED beside it (`jumps`). R-3, lane r71gate: jumps.py read `?` on 3 gcc rows at main's
#       22:56 stop (r71gate_report.md).
# COMPILE AND RUN ONLY: no clock, no figure. Rows run in J shards at once (default 8); every shard's files are kept.
#   bash pre71.sh PCREC POP.tsv OUT "CC1" ["CC2" ...]     -> OUT/answers.tsv OUT/jumps.tsv OUT/pre.txt, exit 0 iff ok
#   PRE_SRC=fresh71,fresh71_i bash pre71.sh ...          only the rows of those src values (the Mac record, RULE-4)
# The last line (also OUT/pre.txt, which r71t_read.py reads in each leg dir as pre/pre.txt):
#   pre CCS COMPLETE rows N answers-fail A jumps-off J gated G verdict ok|FAIL
# CCS is the compilers joined by `+`; A counts answers71's FAIL units plus any missing (unit, arm, compiler) line; J counts
# the gated compilers' rows whose E's `walk` does not read 1.00 (a `?` included) plus any missing jumps line; G is yes when a gcc*
# compiler is named. verdict ok iff A = 0 and (G = no or J = 0). In the job a FAIL stops the leg before `build`.
set -u
P=${1:?PCREC}; POP=${2:?POP.tsv}; O=${3:?OUT}; shift 3
[ $# -ge 1 ] || { echo "pre71: no compiler named" >&2; exit 2; }
H=$(cd "$(dirname "$0")" && pwd); J=${J:-8}
mkdir -p "$O" || exit 2
# pop.tsv columns: id src set enc icase fill words also pattern_esc -> units: id set enc icase pattern_esc
awk -F'\t' -v want="${PRE_SRC:-}" 'BEGIN{OFS="\t"; n=split(want, w, ","); for (i = 1; i <= n; i++) k[w[i]] = 1}
  NR == 1 {print "id", "set", "enc", "icase", "pattern_esc"; next}
  want == "" || ($2 in k) {print $1, $3, $4, $5, $9}' "$POP" > "$O/units.tsv"
N=$(($(wc -l < "$O/units.tsv") - 1)); NC=$#
[ "$N" -gt 0 ] || { echo "pre71: no rows selected (PRE_SRC=${PRE_SRC:-})" >&2; exit 2; }
k=0; pids=()
while [ $k -lt "$J" ]; do
  S=$O/s$k; mkdir -p "$S"
  awk -F'\t' -v k=$k -v J="$J" 'NR == 1 || (NR - 2) % J == k' "$O/units.tsv" > "$S/units.tsv"
  if [ "$(wc -l < "$S/units.tsv")" -gt 1 ]; then
    ( bash "$H/answers71.sh" "$P" "$S/units.tsv" "$S/a" "$@" > "$S/answers.log" 2>&1
      bash "$H/jumps71.sh" "$P" "$S/units.tsv" "$S/j" "$@" > "$S/jumps.log" 2>&1 ) &
    pids+=($!)
  fi
  k=$((k + 1))
done
for p in "${pids[@]}"; do wait "$p"; done
cat "$O"/s*/a/answers.tsv > "$O/answers.tsv" 2>/dev/null
{ printf 'id\tcc\tarm\tprobes\tjumps\tloops\twalk\tpattern\n'; for f in "$O"/s*/j/jumps.tsv; do tail -n +2 "$f"; done; } > "$O/jumps.tsv"
fails=$(cat "$O"/s*/answers.log | grep -c '^FAIL ')
na=$(wc -l < "$O/answers.tsv" | tr -d ' '); nj=$(($(wc -l < "$O/jumps.tsv") - 1)); want=$((N * 2 * NC))
[ "$na" -eq "$want" ] || fails=$((fails + want - na))
G=no; off=0
for cc in "$@"; do
  case "$cc" in gcc*) G=yes
    o=$(awk -F'\t' -v cc="$cc" '$2 == cc && $3 == "new" && $7 != "1.00"' "$O/jumps.tsv" | wc -l | tr -d ' ')
    h=$(awk -F'\t' -v cc="$cc" '$2 == cc && $3 == "new"' "$O/jumps.tsv" | wc -l | tr -d ' ')
    off=$((off + o + N - h)) ;;
  esac
done
[ "$nj" -eq "$want" ] || echo "pre71: jumps.tsv has $nj lines, $want expected" >&2
v=ok; { [ "$fails" -eq 0 ] && { [ $G = no ] || [ "$off" -eq 0 ]; }; } || v=FAIL
IFS=+; ccs="$*"; unset IFS
echo "pre $ccs COMPLETE rows $N answers-fail $fails jumps-off $off gated $G verdict $v" | tee "$O/pre.txt"
[ $v = ok ]
