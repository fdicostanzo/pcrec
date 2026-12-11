#!/bin/bash
# jsplice.sh DOC OUTDIR -- class_jump.md rev 2's real-artifact splice battery (r216 F1 ruling; the round's
# process lesson). Every case: render the pattern with build/pcrec (-p ro reference, -p rj spliced copy), splice
# DOC's own text block (jsplice.py), find-all compare at every resume with guard pages (jdrv.c).
#   A  hole sites: rev 2's OFFSET fact must DECLINE (artifact unchanged) -> 0 mismatches; and the same site under
#      rev 1's PLAN-POSITION fact (the F1 sabotage plant) must MISMATCH (the check can fail, per site).
#   B  admitted uniform sites (controls): every row, 0 mismatches required.
#   C  re-based shapes on real artifacts (wlo < 0 and a REST: no cover site reaches them today): every row, 0.
#   D  doc-text mutants (each a sabotage plant of §5.3): each must MISMATCH or CRASH (guard page).
#   P  rev 2, R-11: the POS-HEAD row (P/J-front) at admitted, wide, re-based and hole sites: 0 mismatches;
#      P_mutants: its own doc-text mutants, each must MISMATCH or CRASH.
# Prints one line per case and a SUMMARY per part. Directional evidence; never built or run by make.
H=$(cd "$(dirname "$0")" && pwd)
DOC=$1 OUT=$2; mkdir -p "$OUT"
export WD=$OUT/w; mkdir -p "$WD"
HEX=0123456789abcdefZ
WRD='ab_09XZy-. '
AZ='abcdxyz09 -'
WAN='aZ09_-xq.:'
alpha_of() { case "$1" in *'[0-9a-f]'*) echo $HEX;; *'[a-z]'*) echo "$AZ";; *'[A-Za-z0-9_-]'*) echo "$WAN";; *'\w'*) echo "$WRD";; *) echo "$WAN";; esac; }
run() { bash "$H/jsplice_one.sh" "$@"; }

echo "== B: admitted uniform sites"
B1() { local pat=$1 K=$2 tr=$3 mx=$4 a; a=$(alpha_of "$pat")
  for row in J-loop J-front J-rev; do [ "$K" -le 64 ] || [ $row = J-loop ] && run "$DOC" "$pat" $row "$a" $tr $mx; done
  for c in 4a 4c; do for f in F-v F-lane; do for hd in 0 4; do for w in 16 32; do
    [ "$K" -ge $w ] && run "$DOC" "$pat" $c/$f "$a" $tr $mx --w $w --head $hd
  done; done; done; done; }
{
  for X in '[0-9a-f]' '\w'; do for K in 16 17 20 24 31 32; do B1 "$X{$K}" $K 20000 80; done; done
  for X in '[a-z]' '[A-Za-z0-9_-]'; do for K in 16 32; do B1 "$X{$K}" $K 20000 80; done; done
} > "$OUT/B_w32.txt"
{
  for X in '[0-9a-f]' '\w'; do for K in 33 40 48 64 100; do WIDTH=4095 B1 "$X{$K}" $K 6000 $((4*K)); done; done
  for X in '[a-z]' '[A-Za-z0-9_-]'; do WIDTH=4095 B1 "$X{64}" 64 6000 256; done
} > "$OUT/B_wide.txt"

echo "== C: re-based shapes (wlo < 0, a REST) on real artifacts"
C1() { local pat=$1 A=$2 B=$3 R=$4 a; a=$(alpha_of "$pat")
  for row in J-loop J-front J-rev; do run "$DOC" "$pat" $row "$a" 20000 80 --win $A $B --base $R; done
  for c in 4a 4c; do for f in F-v F-lane; do for hd in 0 4; do
    run "$DOC" "$pat" $c/$f "$a" 20000 80 --win $A $B --base $R --w 16 --head $hd; done; done; done; }
{
  C1 '[0-9a-f]{24}' 2 17 0; C1 '[0-9a-f]{24}' 2 17 4; C1 '[0-9a-f]{24}' 4 19 6; C1 '[0-9a-f]{24}' 8 23 10
  C1 '\w{32}' 0 15 5; C1 '\w{32}' 8 31 12; C1 '\w{32}' 4 27 8
} > "$OUT/C_rebased.txt"

echo "== D: doc-text mutants (each must MISMATCH or CRASH)"
mut() { local name=$1 from=$2 to=$3; shift 3
  python3 -I - "$DOC" "$OUT/mut_$name.md" "$from" "$to" <<'EOF'
import sys
s = open(sys.argv[1]).read(); a, b = sys.argv[3], sys.argv[4]
i = s.index('splice-text:begin'); j = s.index('splice-text:end')
blk = s[i:j]; assert a in blk, 'plant text not found: ' + a
open(sys.argv[2], 'w').write(s[:i] + blk.replace(a, b) + s[j:])
EOF
  printf '%s: ' "$name"; run "$OUT/mut_$name.md" "$@"; }
{
  mut M1-resume-one-past 'size_t x = q - 1; G = C + WHI + 1; C = x + 1 - WLO;' 'size_t x = q - 1; G = C + WHI + 1; C = x + 2 - WLO;' '[0-9a-f]{16}' J-loop $HEX 20000 80
  mut M2-G-before-raise 'size_t G = C + WLO;' 'size_t G = C;' '[0-9a-f]{24}' J-loop $HEX 20000 80 --win 2 17 --base 4
  mut M3-shift-K+1 '{ C += K; G = C + WLO; continue; }' '{ C += K + 1; G = C + WLO; continue; }' '[0-9a-f]{16}' J-loop $HEX 20000 80
  mut M4-G-one-far 'size_t x = q - 1; G = C + WHI + 1;' 'size_t x = q - 1; G = C + WHI + 2;' '[0-9a-f]{16}' J-loop $HEX 20000 80
  mut M5-no-r-bound 'size_t r = x + 1 - WLO; if (!(r + CHI < N)) break;' 'size_t r = x + 1 - WLO;' '[0-9a-f]{32}' 4a/F-v $HEX 20000 80 --w 16 --head 0
  mut M6-back-clamp-below-p 'q - (C + WLO) >= W ? q - W : C + WLO; FMASK m = FAILMASK(S + bs);
                   if' 'q - (C + WLO) >= W ? q - W : C + WLO - 1; FMASK m = FAILMASK(S + bs);
                   if' '[0-9a-f]{20}' 4a/F-v $HEX 20000 80 --w 16 --head 0
  mut M7-4c-keep-first '      if (m) { x = bs + LASTLANE(m); miss = 1; } }' '      if (m && !miss) { x = bs + LASTLANE(m); miss = 1; } }' '[0-9a-f]{32}' 4c/F-v $HEX 20000 80 --w 16 --head 0
  mut M8-proved-G-one-far 'G = C + WHI + 1;
/* @TEST' 'G = C + WHI + 2;
/* @TEST' '[0-9a-f]{24}' J-loop $HEX 20000 80 --win 2 17 --base 0
  mut M9-flane-plus-one 'G = e + 1; C = y + 1 - WLO;' 'G = e + 1; C = y + 2 - WLO;' '[0-9a-f]{32}' 4a/F-lane $HEX 20000 80 --w 16 --head 0
  mut M10-fv-G-past-e 'G = e + 1; C = r + 1; continue;' 'G = e + 2; C = r + 1; continue;' '[0-9a-f]{32}' 4a/F-v $HEX 20000 80 --w 16 --head 0
} > "$OUT/D_mutants.txt"

echo "== A: hole sites (rev 2 declines; rev 1's fact is the plant)"
{
  echo '[0-9a-f]{8}[\s\S][0-9a-f]{7}'; echo '[0-9a-f]{12}(?s:.)[0-9a-f]{12}'
  for X in '[0-9a-f]' '\w' '[a-z]' '[A-Za-z0-9_-]'; do
    for K in 16 24 32; do
      echo "[\s\S]$X{$((K-1))}"; echo "$X{$((K-1))}[\s\S]"
      for h in 1 $((K/2)) $((K-2)); do echo "$X{$h}[\s\S]$X{$((K-1-h))}"; done
      echo "$X{3}[\s\S]$X{$((K-8))}[\s\S]$X{3}"
    done
  done
  for H2 in '(?s:.)' '[\d\D]' '[\w\W]' '[\x00-\xff]' '(?:a|[^a])'; do echo "[0-9a-f]{8}$H2[0-9a-f]{7}"; done
  echo '(?s)[0-9a-f]{8}.[0-9a-f]{7}'; echo '[0-9a-f]{8}[\s\S]{8}[0-9a-f]{8}'; echo '[a-z]{10}[\s\S]{2}[a-z]{10}'
  echo '[0-9a-f]{8}\w[0-9a-f]{7}'; echo '[0-9a-f]{8}.[0-9a-f]{7}'
} | sed 's/{1}//g' | while IFS= read -r pat; do
  a=$(alpha_of "$pat")
  run "$DOC" "$pat" J-loop "$a" 20000 80
  for row in J-loop J-front J-rev; do run "$DOC" "$pat" $row "$a" 20000 80 --fact rev1; done
done > "$OUT/A_w32.txt"
for pat in '[0-9a-f]{20}[\s\S][0-9a-f]{43}' '\w{39}[\s\S]' '[0-9a-f]{50}[\s\S][0-9a-f]{49}' '[a-z]{30}[\s\S][a-z]{9}'; do
  a=$(alpha_of "$pat")
  WIDTH=4095 run "$DOC" "$pat" J-loop "$a" 6000 400
  WIDTH=4095 run "$DOC" "$pat" J-loop "$a" 6000 400 --fact rev1
  WIDTH=4095 run "$DOC" "$pat" 4a/F-v "$a" 6000 400 --fact rev1 --w 16 --head 4
done > "$OUT/A_wide.txt"

echo "== P: R-11's POS-HEAD (P/J-front): admitted, re-based, wide, and its own doc-text mutants"
{
  for X in '[0-9a-f]' '\w' '[a-z]' '[A-Za-z0-9_-]'; do for K in 16 17 20 24 31 32; do
    run "$DOC" "$X{$K}" P/J-front "$(alpha_of "$X")" 20000 80; done; done
  for X in '[0-9a-f]' '\w'; do for K in 40 64; do WIDTH=4095 run "$DOC" "$X{$K}" P/J-front "$(alpha_of "$X")" 6000 $((4*K)); done; done
  run "$DOC" '[0-9a-f]{24}' P/J-front $HEX 20000 80 --win 2 17 --base 0; run "$DOC" '[0-9a-f]{24}' P/J-front $HEX 20000 80 --win 2 17 --base 4
  run "$DOC" '\w{32}' P/J-front "$WRD" 20000 80 --win 0 15 --base 5; run "$DOC" '\w{32}' P/J-front "$WRD" 20000 80 --win 8 31 --base 12
  for pat in '[0-9a-f]{8}[\s\S][0-9a-f]{7}' '[\s\S][0-9a-f]{15}'; do run "$DOC" "$pat" P/J-front $HEX 20000 80; done
} > "$OUT/P_poshead.txt"
{
  mut MP1-resume-one-past 'size_t x = C + i; C = x + 1 - WLO; break; }' 'size_t x = C + i; C = x + 2 - WLO; break; }' '[0-9a-f]{16}' P/J-front $HEX 20000 80
  mut MP2-start-untested 'if (C + CHI < N && IN(S[C + WLO])) do {' 'if (C + CHI < N && IN(S[C + WLO + 1])) do {' '[0-9a-f]{16}' P/J-front $HEX 20000 80
  mut MP3-no-bound 'if (C + CHI < N && IN(S[C + WLO])) do {' 'if (IN(S[C + WLO])) do {' '[0-9a-f]{16}' P/J-front $HEX 20000 80
} > "$OUT/P_mutants.txt"

echo "== SUMMARY"
for f in A_w32 A_wide B_w32 B_wide C_rebased D_mutants P_poshead P_mutants; do
  python3 -I - "$OUT/$f.txt" "$f" <<'EOF'
import re, sys
L = [l for l in open(sys.argv[1]) if ': ' in l]
cases = runs = mm = 0; dec = adm = crash = bad = nd = 0; plantmiss = []
for l in L:
    m = re.search(r'runs (\d+) mismatches (\d+)', l)
    r = int(m.group(1)) if m else 0; x = int(m.group(2)) if m else 0
    cases += 1; runs += r
    if 'CRASH' in l: crash += 1
    if 'decline' in l: dec += 1
    if 'admit' in l: adm += 1
    if 'not-D-hors' in l: nd += 1
    if 'BUILD-FAIL' in l or 'SPLICE-FAIL' in l: bad += 1
    if 'fact=rev1' in l or sys.argv[2] in ('D_mutants', 'P_mutants'):
        if x == 0 and 'CRASH' not in l and 'admit' in l: plantmiss.append(l.strip()[:120])
    else:
        mm += x
print('%-10s cases %d (admit %d, decline %d, not-D-hors %d) runs %d mismatches(required 0) %d crash %d fail %d plants-not-biting %d'
      % (sys.argv[2], cases, adm, dec, nd, runs, mm, crash if sys.argv[2] not in ('D_mutants', 'P_mutants') else 0, bad, len(plantmiss)))
for p in plantmiss: print('   NOT BITING: ' + p)
EOF
done
