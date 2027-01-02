"""python3 -I loop69w2.py PLACE69B.py SODIR ARMS ID..: lane r69w2's LISTING of the walk's byte loops (D233 (1)); no time is read.
For every ID and arm (ARMS comma-separated, e.g. O,N,NH,NA,OA), over the four placements SODIR/ID.ARM.Z.so (Z = 0 16 32 48):
the walk's function (place69b.walk_fn over the padded .s when SODIR/ID.ARM.Z.s is there, else rx__search if the object has it),
and for EACH byte loop of that function (place69b's reading: a backward jump over a byte load) its head's offset in its 64-byte
line, its length in bytes (head to the end of the back jump), the 16- and 32-byte windows it touches, and whether it crosses a
64-byte line, per placement; then the loop's instructions ONCE (placement 0, `objdump -d`, raw bytes kept), the taken-jump and
fused-pair facts left to the reader. Line `LOOP ID ARM k: z0 head H len L lines N | z16 ...`; `INS ID ARM k` lines follow.
It reuses place69b.py's loop reading (the file given, the build's own copy) so both read one loop the same way. Env: OBJDUMP."""
import importlib.util, os, re, subprocess, sys

spec = importlib.util.spec_from_file_location('place69b', sys.argv[1])
pl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pl)
LAY = (0, 16, 32, 48)
OBJ = os.environ.get('OBJDUMP', 'objdump')
INS = re.compile(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*(\S+)\s*(.*)$')


def dis(so):
    t = subprocess.run([OBJ, '-d', so], capture_output=True, text=True).stdout
    fns, cur = {}, None
    for l in t.split('\n'):
        m = re.match(r'^[0-9a-f]+ <_?(\w+)>:', l)
        if m:
            cur = m[1]
            fns[cur] = []
            continue
        m = INS.match(l)
        if m and cur:
            fns[cur].append((int(m[1], 16), len(m[2].split()), m[3], m[4].strip(), m[2].strip()))
    return fns


def byte_loops(ins):
    """place69b.loops' reading over one function's instructions: [(head, end, body)] for each backward jump over a byte load"""
    out = []
    for k, (a, n, op, args, _) in enumerate(ins):
        if not op.startswith('j'):
            continue
        m = re.match(r'(?:0x)?([0-9a-f]+)\b', args)
        if not m or int(m[1], 16) > a:
            continue
        tgt = int(m[1], 16)
        body = [x for x in ins if tgt <= x[0] <= a]
        if not any((o.startswith(('movzb', 'movzx')) or o in ('cmpb', 'testb')) and '(' in r for _, _, o, r, _ in body):
            continue
        out.append((tgt, a + n, body))
    return out


def main():
    sodir, arms, ids = sys.argv[2], sys.argv[3].split(','), sys.argv[4:]
    for i in ids:
        for a in arms:
            per, first = [], None
            for z in LAY:
                so = '%s/%s.%s.%d.so' % (sodir, i, a, z)
                if not os.path.exists(so):
                    per.append(None)
                    continue
                s = '%s/%s.%s.%d.s' % (sodir, i, a, z)
                fns = dis(so)
                wf = pl.walk_fn(open(s, encoding='latin-1').read()) if os.path.exists(s) else ('rx__search' if 'rx__search' in fns else 'rx_search')
                L = byte_loops(fns.get(wf, []))
                pin = ''
                if os.path.exists(s):
                    _, wi = pl.span_align(open(s, encoding='latin-1').read(), wf)
                    pin = ' TEXT-PINNED' if wi and wi > 16 else ''
                per.append((wf, L, pin))
                if first is None:
                    first = L
            if first is None:
                print('LOOP %s %s: no object' % (i, a))
                continue
            for k in range(max(len(p[1]) for p in per if p)):
                cells = []
                for z, p in zip(LAY, per):
                    if not p or k >= len(p[1]):
                        cells.append('z%d -' % z)
                        continue
                    h, e, _ = p[1][k]
                    ln = e - h
                    cells.append('z%d head %d len %d w16 %d w32 %d lines %d%s' % (
                        z, h % 64, ln, (e - 1) // 16 - h // 16 + 1, (e - 1) // 32 - h // 32 + 1, (e - 1) // 64 - h // 64 + 1, p[2]))
                print('LOOP %s %s %d (%s): %s' % (i, a, k, per[0][0] if per[0] else '?', ' | '.join(cells)))
                if k < len(first):
                    for x in first[k][2]:
                        print('INS %s %s %d  %5x  %-24s %s %s' % (i, a, k, x[0], x[4], x[2], x[3]))


main()
