"""u3time: the census (u3time_rule.md "Population": census and the vectorized column).
  python3 -I -B u3time_census.py BUNDLE OUT.tsv CC [CC..]      env: J (4), LEVELS ("2 3"), TARGETS (the bundle's)
Builds the TIMED objects, the very files the timing dlopens, each `CC -O<l> -w -shared -fPIC` (on Darwin one constant install
name: u2p_census's output-path trap), at EQUAL-LENGTH paths BUNDLE/so/<compiler>-O<l>-<T>/<arm letter>/<id>.so:
  O  OFF (o/<id>.c)    N  ON at T (n-<T>/<id>.c)    F  FUNC (f/<id>.c)    P  OFF2 (o/<id>.c built again: the null)
For each row whose ON at T names a walk token:
  code_moved  y/n   objdump -d --no-show-raw-insn, addresses and branch targets cut, OFF against ON
  vec_off, vec_on   SIMD byte-compare/reduce instruction counts (VEC, the rule's list), `y:N`/`n:0`
  size_off, size_on the text section's bytes
Rows whose ON names no walk token at T are LISTED with `-` and not built. One line per (box, compiler, level, target, row)."""
import os, platform, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
E = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, E)
import u2time_lib as L
import u2p_census as U2P
VEC = re.compile(r'\b(v?p?cmp(eq|gt)[bwdq]?|v?pminu[bw]|v?pmaxu[bw]|v?pmovmskb|v?ptest|v?psubus[bw]|v?pshufb|vpcmpu?b|kortest[bwdq])\b'
                 r'|\b(cmeq|cmhs|cmhi|cmtst|tbl|shrn|umaxp|umaxv|uminp|uminv)(\.\w+)?\s+v\d+')
ARMS = (('O', 'o'), ('N', 'n-%s'), ('F', 'f'), ('P', 'o'))


def size(so):
    if platform.system() == 'Darwin':
        t = subprocess.run(['size', '-m', so], capture_output=True, text=True).stdout
        m = re.search(r'Section __text: (\d+)', t); return int(m[1]) if m else -1
    t = subprocess.run(['size', '-A', so], capture_output=True, text=True).stdout
    m = re.search(r'^\.text\s+(\d+)', t, re.M); return int(m[1]) if m else -1


def main():
    B, OUT, ccs = sys.argv[1], sys.argv[2], sys.argv[3:]
    J = int(os.environ.get('J', '4')); LEV = os.environ.get('LEVELS', '2 3').split()
    rows = L.read_pop(B + '/rows.tsv'); TG = [c[4:] for c in rows[0] if c.startswith('tok_')] if rows else []
    TG = os.environ.get('TARGETS', ' '.join(TG)).split(); box = '%s-%s' % (platform.system(), platform.machine())
    out = []; bad = 0; seen = set()
    for cc in ccs:
        lb = U2P.label(cc)
        if lb in seen:
            print('u3time_census: %s is %s again: skipped' % (cc, lb)); continue
        seen.add(lb)
        for lev in LEV:
            for t in TG:
                d = '%s/so/%s-O%s-%s' % (B, lb, lev, t)
                for a, _ in ARMS:
                    os.makedirs('%s/%s' % (d, a), exist_ok=True)

                def cell(r):
                    i = r['id']; tok = r.get('tok_' + t, '-'); head = [box, lb, 'O' + lev, t, i, r['src'], r['cls'], r['shape'], r['band'], r['form'], r['d'], tok]
                    if not tok.startswith('walk-vector@'):
                        return head + ['-'] * 5
                    for a, s in ARMS:
                        src = '%s/%s/%s.c' % (B, s % t if '%' in s else s, i)
                        if not os.path.exists(src) or U2P.build(cc, lev, src, '%s/%s/%s.so' % (d, a, i)):
                            return head + ['BUILD-FAILED-' + a] + ['-'] * 4
                    o, n = '%s/O/%s.so' % (d, i), '%s/N/%s.so' % (d, i); do, dn = U2P.dis(o), U2P.dis(n)
                    vo, vn = sum(bool(VEC.search(x)) for x in do), sum(bool(VEC.search(x)) for x in dn)
                    return head + ['y' if do != dn else 'n', '%s:%d' % ('y' if vo else 'n', vo), '%s:%d' % ('y' if vn else 'n', vn),
                                   str(size(o)), str(size(n))]
                with ThreadPoolExecutor(J) as ex:
                    res = list(ex.map(cell, rows))
                bad += sum(x[12].startswith('BUILD-FAILED') for x in res); out += res
                m = [x for x in res if x[12] == 'y']
                print('u3time_census %s %s O%s %s: rows %d walk-token %d code_moved %d off_vectorized %d' % (
                    box, lb, lev, t, len(res), sum(x[11].startswith('walk-vector@') for x in res), len(m),
                    sum(int(x[13].split(':')[1]) > 0 for x in m)), flush=True)
    with open(OUT, 'w') as f:
        f.write('box\tcompiler\tlevel\ttarget\tid\tsrc\tcls\tshape\tband\tform\td\ttoken\tcode_moved\tvec_off\tvec_on\tsize_off\tsize_on\n')
        for x in out:
            f.write('\t'.join(x) + '\n')
    print('u3time_census COMPLETE lines %d build_failed %d' % (len(out), bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
