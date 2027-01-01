#!/usr/bin/env bash
# probe.sh PCREC OUT: lane r69shape's Mac probes (DIRECTIONAL: gcc-16 16.2 arm64, and clang x86 reading gcc's arm). Compile only,
# nothing timed. PCREC = pcrec built at N (2e68a0b40; the lane built it from lane/memfn-r69job d42e8a1b6, whose src/ memfn/ cli/
# lib/ equal N's: `git diff --stat 2e68a0b40 d42e8a1b6 -- src memfn cli lib` is empty). OUT = a scratch dir. Run from anywhere.
#   A  build-mode pairs: 4 rows emitted with and without --emit-main, read by r69build's stoppath.py at -O2 and -O3  -> A.txt
#   B  the one-change probe wl2.c (beside this file): the window test trivial (-DTRIV) or real, w = 0 or 1          -> B.txt
#   C  class splits of the COMMITTED listings (r69job_evidence/{linux,mac}): by w/d (r69d2's wdcensus) and, at w = d = 0,
#      by whether RX_MF1_WT is `(1)` in N's --emit-main text                                                          -> C.txt
#   D  the draw's 120 WL rows read by stoppath.py from clang -target x86_64-linux-gnu -U__clang__ (gcc's arm, clang's x86
#      code): does the x86 reading lose the one-compare stratum without gcc?                                          -> D.txt
set -u
PC=$1 OUT=$2; H=$(cd "$(dirname "$0")" && pwd); L=$(dirname "$H"); R=$(git -C "$H" rev-parse --show-toplevel)
SP=$L/r69build_evidence/stoppath.py; export TMPDIR=$OUT/tmp; mkdir -p "$TMPDIR" "$OUT"/{lib,main,e606,c}
emit() { python3 -I - "$PC" "$@" <<'EOF'
import csv, subprocess, sys
pc, tsv, out, kind, extra = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
want = set(x for x in extra if not x.startswith('-')); flags = [x for x in extra if x.startswith('-')]
for l in open(tsv, encoding='latin-1'):
    c = l.rstrip('\n').split('\t')
    if c[0] == 'id' or (want and c[0] not in want): continue
    if kind == 'pop': a, p = ([] if c[2] in ('', '-') else [x.replace('_', ' ') for x in c[2].split()]), c[8]
    else: a, p = ([] if c[4] in ('', '-') else c[4].split()), c[3]
    subprocess.run([pc, '-p', 'rx', '--features', 'all', *flags, *a, '-o', f'{out}/{c[0]}.c', '--pattern', un(p)], capture_output=True, timeout=120)
EOF
}
POP=$R/tests/memfn/timing/u2time_pop.tsv DRAW=$L/r69list_evidence/fresh69.tsv
# A
emit "$POP" "$OUT/lib" pop c0000 c80439; emit "$POP" "$OUT/main" pop --emit-main c0000 c80439
emit "$DRAW" "$OUT/lib" draw g0030 g0032; emit "$DRAW" "$OUT/main" draw --emit-main g0030 g0032
{ for m in lib main; do for lv in -O2 -O3; do echo "== $m $lv"
    python3 -I -B "$SP" compile gcc-16 $lv "$OUT/$m" "$OUT/sp_$m$lv" c0000 g0030 c80439 g0032 | sed 's/ other=[^ ]*//g'; done; done; } > "$OUT/A.txt"
# B
{ for v in "TRIV W=0:-DTRIV -DW=0" "TEST W=0:-DW=0" "TEST W=1:-DW=1" "TRIV W=1:-DTRIV -DW=1"; do n=${v%%:*}; fl=${v#*:}
    gcc-16 -O2 -S $fl -o "$OUT/wl2.s" "$H/wl2.c" || exit 1; echo "=== $n ($fl)"
    for fn in run_rt run_k64; do printf '%s: ' $fn
      sed -n "/^_$fn:/,/^LFE/p" "$OUT/wl2.s" | grep -E '^\s(cmp|b[a-z.]*|csel|ldrb|ret)\b' | awk '{printf "%s %s; ", $1, $2}'; echo; done; done; } > "$OUT/B.txt"
# C
awk '$5=="w=d=0"{print $1}' "$L/r69d2_evidence/wdcensus_mend.txt" > "$OUT/wd0.txt"
emit "$POP" "$OUT/e606" pop --emit-main $(cat "$OUT/wd0.txt")
for i in $(cat "$OUT/wd0.txt"); do grep -q -E 'define RX_MF1_WT\([^)]*\) \(1\)' "$OUT/e606/$i.c" && echo "$i one" || echo "$i test"; done | sort > "$OUT/wd0_wt.txt"
{ for f in linux/stoppath_606-O2 mac/stoppath_606-O2 linux/stoppath_606-O3; do echo "== $f by class (wdcensus_mend.txt)"
    join <(awk '{print $1, $2}' "$L/r69job_evidence/$f.txt" | sort) <(awk '{print $1, $5}' "$L/r69d2_evidence/wdcensus_mend.txt" | sort) | awk '{print $3, $2}' | sort | uniq -c; done
  for b in linux mac; do echo "== $b stoppath_606-O2, w = d = 0 rows, by RX_MF1_WT (one = the text (1))"
    join "$OUT/wd0_wt.txt" <(awk '{print $1, $2}' "$L/r69job_evidence/$b/stoppath_606-O2.txt" | sort) | awk '{print $2, $3}' | sort | uniq -c; done
  echo "== the draw (fresh69.tsv): rows by w"; awk -F'\t' '{print "w=" $10}' "$DRAW" | sort | uniq -c
  echo "== linux stoppath_draw-O2 by stratum and bits"
  join <(awk '{print $1, $2}' "$L/r69job_evidence/linux/stoppath_draw-O2.txt" | sort) <(awk -F'\t' '{print $1, $6, "bits=" $11}' "$DRAW" | sort) | awk '{print $3, $4, $2}' | sort | uniq -c; } > "$OUT/C.txt"
# D
awk '{print $1}' "$L/r69job_evidence/linux/stoppath_draw-O2.txt" > "$OUT/draw_wl.txt"; emit "$DRAW" "$OUT/c" draw $(cat "$OUT/draw_wl.txt")
SDK=$(xcrun --show-sdk-path)
xargs python3 -I -B "$SP" compile "clang:-target:x86_64-linux-gnu:-U__clang__:-w:-fno-integrated-as:-isystem:$SDK/usr/include" -O2 \
  "$OUT/c" "$OUT/spx" < "$OUT/draw_wl.txt" > "$OUT/stoppath_draw_clangx86-O2.txt"
{ echo "== draw, gcc 15.2 x86 (Linux, job 105) against clang x86 on gcc's arm (Mac), by stratum"
  join <(awk '{print $1, $2}' "$L/r69job_evidence/linux/stoppath_draw-O2.txt" | sort) <(awk '{print $1, $2}' "$OUT/stoppath_draw_clangx86-O2.txt" | sort) |
  join - <(awk -F'\t' '{print $1, $6}' "$DRAW" | sort) | awk '{print $4, "gcc15x86=" $2, "clangx86=" $3}' | sort | uniq -c; } > "$OUT/D.txt"
echo "probe.sh COMPLETE $(wc -l < "$OUT/A.txt") $(wc -l < "$OUT/B.txt") $(wc -l < "$OUT/C.txt") $(wc -l < "$OUT/D.txt")"
