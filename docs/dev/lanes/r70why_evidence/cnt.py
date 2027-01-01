"""r70why cnt: the landmark walk's own counts per (row, text), from the row's N text instrumented at its ONE rotated walk line
(the census's regex, r70t.ROT). No clock; any C compiler (the counts are the C program's, not the compiler's).
  python3 -I cnt.py PCREC TEXTDIR OUTDIR [IDS]   -> OUTDIR/cnt.tsv: id text bytes calls entries walked h0 h1 h2 h3 h4_7 h8p
Each row: pcrec -p tn (the night's flags), the walk line wrapped in counters, cc -O1 with cntdrv.c, run on r70t.text_set."""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), 'r70_evidence/time'))
import r70t
CC = os.environ.get('CC', 'cc')
def one(pcrec, tdir, out, u):
    d = os.path.join(out, u['id']); os.makedirs(d, exist_ok=True); pat = r70t.un(u['pattern_esc'])
    c = [pcrec] + ['--no-captures'] * (u['set'] == 'nocap') + ['-i'] * (u['icase'] == '1') + ['-e', 'utf8'] * (u['enc'] == 'utf8')
    subprocess.run(c + ['-p', 'tn', '--features', 'all', '-o', d + '/tn.c', '--pattern', pat], check=True, capture_output=True)
    s = open(d + '/tn.c', encoding='latin-1').read(); assert len(r70t.ROT.findall(s)) == 1, u['id']
    s = r70t.ROT.sub(lambda m: '%s{ unsigned long rxw_0 = %s; rxw_e++; if (%s) do %s++; while (%s); rxw_0 = %s - rxw_0; rxw_w += rxw_0; rxw_h[rxw_0 < 16 ? rxw_0 : 16]++; }'
                     % (m[1], m[3], m[2], m[3], m[2], m[3]), s)
    s = 'unsigned long rxw_e, rxw_w, rxw_h[17], rxw_c;\n' + s
    open(d + '/tnc.c', 'w', encoding='latin-1').write(s)
    subprocess.run([CC, '-O1', '-w', *(['-DUTF8'] * (u['enc'] == 'utf8')), '-I', d, '-o', d + '/cnt', d + '/tnc.c', os.path.join(H, 'cntdrv.c')], check=True, capture_output=True)
    T = r70t.text_set(u, tdir); a = []
    for n, (k, b) in T.items():
        open(f'{d}/{n}.txt', 'wb').write(b); a += [n, k, f'{d}/{n}.txt']
    r = subprocess.run([d + '/cnt', *a], check=True, capture_output=True, text=True, timeout=120).stdout
    return ''.join(u['id'] + '\t' + l + '\n' for l in r.splitlines())
def main(pcrec, tdir, out, ids=None):
    U = [u for u in r70t.rows(r70t.POPF) if not ids or u['id'] in ids.split(',')]
    with open(os.path.join(out, 'cnt.tsv'), 'w') as f:
        f.write('id\ttext\tbytes\tcalls\tentries\twalked\th0\th1\th2\th3\th4_7\th8p\n')
        for u in U: f.write(one(pcrec, tdir, out, u))
    print('cnt: rows', len(U))
if __name__ == '__main__': main(*sys.argv[1:])
