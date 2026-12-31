#!/usr/bin/env bash
# timing1.sh SCRATCH -- review r444 TIMING-1 (lane r70fix): the groups-off x -i movers, from the tree this file is in.
#  1. movers.py over the two arms the first census left out (ncicbyte, ncicutf8) -> SCRATCH/movers_ncic.tsv
#  2. their rows appended to movers.tsv (the first six arms' rows unchanged, byte for byte)
#  3. r70t.py units -> pop.tsv re-made (the old 314 rows must come back unchanged: checked)
#  4. the NEW pop rows (src corpus:ncic*) -> SCRATCH/units_ncic.tsv, and answers.sh (guard pages, subjects of 0..3
#     tokens) and jumpsall.sh (taken jumps a byte, gcc NEW must read 1.00) over them, on the Mac's three compilers.
# Heavy (about 27k compiles in step 1): run under the Mac suite lock. Prints `timing1: DONE rc=N`.
set -u
S=${1:?usage: timing1.sh SCRATCH}; mkdir -p "$S"
E=$(cd "$(dirname "$0")" && pwd); W=$(cd "$E/../../../.." && pwd); P=$W/build/pcrec; rc=0
python3 -I "$E/movers.py" "$P" "$W" "$S/movers_ncic.tsv" "${J:-4}" ncicbyte,ncicutf8 || { echo "timing1: movers.py failed"; exit 1; }
cp "$E/movers.tsv" "$S/movers.before.tsv"; cp "$E/time/pop.tsv" "$S/pop.before.tsv"
grep -q $'\tncic' "$E/movers.tsv" && { echo "timing1: movers.tsv already holds ncic rows"; exit 1; }
tail -n +2 "$S/movers_ncic.tsv" >> "$E/movers.tsv"
[ -d "$S/texts/t" ] || python3 -I "$E/time/r70t.py" texts "$S/texts" > /dev/null
R70T_TEXTS=$S/texts/t python3 -I "$E/time/r70t.py" units || exit 1
python3 -I - "$S/pop.before.tsv" "$E/time/pop.tsv" "$S/units_ncic.tsv" <<'EOF' || rc=1
import sys
rd = lambda f: [l.split('\t') for l in open(f, encoding='latin-1').read().split('\n')[1:] if l]
o = {c[0]: c for c in rd(sys.argv[1])}; n = rd(sys.argv[2]); N = {c[0]: c for c in n}
same = [i for i in o if N.get(i) == o[i]]
merged = [i for i in o if i in N and N[i] != o[i] and N[i][:7] + N[i][8:] == o[i][:7] + o[i][8:]
          and all(t.startswith('corpus:ncic') for t in N[i][7].split() if t not in o[i][7].split() and t != '-')]
gone = [i for i in o if i not in same and i not in merged]
added = [c for c in n if c[0] not in o]
bad = [c for c in added if not c[1].startswith('corpus:ncic')]
print('timing1: pop rows before %d after %d; unchanged %d; also-merged (an ncic mover equal to the row) %d %s; added %d; changed or gone %d'
      % (len(o), len(n), len(same), len(merged), ' '.join(merged), len(added), len(gone)))
for i in gone: print('  GONE/CHANGED', '\t'.join(o[i])[:120])
for c in bad: print('  ADDED NOT ncic', '\t'.join(c)[:120])
with open(sys.argv[3], 'w', encoding='latin-1') as f:
    f.write('id\tset\tenc\ticase\tpattern_esc\n')
    for c in added: f.write('\t'.join([c[0], c[2], c[3], c[4], c[8]]) + '\n')
sys.exit(1 if gone or bad else 0)
EOF
echo "timing1: new rows $(($(wc -l < "$S/units_ncic.tsv") - 1)) (also-merged ncic movers name their row in pop.tsv's also column)"
bash "$E/answers.sh" "$P" "$S/units_ncic.tsv" "$S/ans" gcc-16 clang "clang -target x86_64-apple-macos" > "$S/answers.log" 2>&1 || rc=1
tail -3 "$S/answers.log"
bash "$E/jumpsall.sh" "$P" "$S/units_ncic.tsv" "$S/jmp" gcc-16 clang "clang -target x86_64-apple-macos" | tail -1
python3 -I - "$S/jmp/jumps.tsv" <<'EOF' || rc=1
import csv, sys, collections
R = list(csv.DictReader(open(sys.argv[1]), delimiter='\t', quoting=3)); bad = []; c = collections.Counter()
for r in R:
    c[(r['cc'], r['arm'], r['jumps'])] += 1
    if r['arm'] == 'new' and r['jumps'] != '1.00': bad.append(r)
for k, v in sorted(c.items()): print('timing1: jumps %s %s %s x%d' % (k + (v,)))
for r in bad: print('  NEW not 1.00:', r['id'], r['cc'], r['jumps'], r['loops'], r['pattern'])
sys.exit(1 if bad else 0)
EOF
echo "timing1: DONE rc=$rc"; exit $rc
