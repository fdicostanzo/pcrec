#!/usr/bin/env bash
# z71_time.sh (lane r69br, rulings R-0 item (1)): z0071's N with the END TEST as the back edge, everything else the same, timed
# the way main's position_test3.py times `prose none` (5 processes each, taskset -c 6, the job's drv, 100000, field 7 = cycles
# a byte), at the four offsets of position_test.py (`.p2align 6` + `.skip K,0x90` right before `.type rx__search, @function`).
# Arms: O and N (gcc -O2 -w -fPIC -S of r69ztime/build-2e68a0b40/c/{O,N}/z0071.c, the controls: main's figures should come back)
# and Ne = N's .s through endback.py (the ONE change; endback refuses unless the simulator reads N as j=1 BYTE and Ne as j=1 END
# with the same instructions a byte). For main on the Linux dev box, as `pcrec`; it times, so it runs in a timing window.
# Writes ONLY under /var/tmp/pcrec-pcrec/scratch/r69br/z71. One line:
#   git -C /home/pcrec/projects/pcrec fetch -q origin lane/memfn-r69br && git -C /home/pcrec/projects/pcrec show FETCH_HEAD:docs/dev/lanes/r69br_evidence/z71_time.sh | bash
# Prints per arm and offset: `none` (the control) and `prose none`, 5 sorted figures each, and the driver's answer hash (Ne = N).
set -u
M=${M:-/home/pcrec/projects/pcrec} S=${S:-/var/tmp/pcrec-pcrec/scratch/r69br/z71}
B=${B:-/var/tmp/pcrec-pcrec/scratch/r69ztime/build-2e68a0b40} CPU=${CPU:-6} REF=${REF:-FETCH_HEAD}
mkdir -p "$S/tmp" || exit 1; export TMPDIR=$S/tmp
for f in endback.py jumps_all.py; do git -C "$M" show "$REF:docs/dev/lanes/r69br_evidence/$f" > "$S/$f" || exit 1; done
P=$B/bundle/t/prose Z=$B/bundle/b/z0071/none
for x in "$P" "$Z" "$B/drv" "$B/c/N/z0071.c" "$B/c/O/z0071.c"; do [ -e "$x" ] || { echo "missing $x"; exit 1; }; done
for a in O N; do gcc -O2 -w -fPIC -S -I "$B/c/$a" -o "$S/z0071.$a.s" "$B/c/$a/z0071.c" || exit 1; done
python3 -I -B "$S/endback.py" "$S/z0071.N.s" "$S/z0071.Ne.s" "$B/c/N/z0071.c" || exit 1
diff "$S/z0071.N.s" "$S/z0071.Ne.s"
python3 -I -B - "$S" "$B" "$CPU" "$P" "$Z" <<'EOF'
import re, subprocess, sys
S, B, CPU, P, Z = sys.argv[1:6]
def sh(*a): return subprocess.run(a, capture_output=True, text=True)
print('arm K | none: 5 sorted | prose none: 5 sorted | answer hash (drv field 4)')
for a in ('O', 'N', 'Ne'):
    t = open('%s/z0071.%s.s' % (S, a)).read()
    m = re.search(r'(?m)^\t\.type\trx__search, @function\n', t)
    for k in (0, 16, 32, 48):
        f = '%s/z0071.%s.%d' % (S, a, k)
        open(f + '.s', 'w').write(t[:m.start()] + '\t.p2align 6\n\t.skip %d,0x90\n' % k + t[m.start():])
        r = sh('gcc', '-shared', '-o', f + '.so', f + '.s'); assert r.returncode == 0, r.stderr
        row, hs = [], set()
        for nm, tx in (('none', [Z]), ('prose none', [P, Z])):
            v = []
            for _ in range(5):
                o = sh('taskset', '-c', CPU, B + '/drv', f + '.so', '3', '100000', *tx).stdout.strip().split('\n')[-1].split('\t')
                v.append(float(o[6])); hs.add(o[3])
            row.append(' '.join('%.2f' % x for x in sorted(v)))
        print('%-2s %2d | %s | %s | %s' % (a, k, row[0], row[1], ','.join(sorted(hs))), flush=True)
print('z71_time: COMPLETE arms 3 offsets 4')
EOF
