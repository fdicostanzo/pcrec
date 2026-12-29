"""u2time: the census (u2time_rule.md "Population", "The -O3 row and the vectorized column").
  python3 -I u2time_census.py BUNDLE OUT.tsv CC [CC..]      env: J (parallel builds, 4), LEVELS ("2 3"), OLD2=1 (build OLD2 too)
Builds the TIMED programs' objects, the very files the timing dlopens: BUNDLE/so/<label>-O<l>/<id>.{OLD,NEW[,OLD2]}.so, each
`CC -O<l> -w -shared -fPIC` of o/<id>.c or n/<id>.c (loopmend's run.sh build line at -O<l>). For each row whose C moved:
  code_moved  y/n: `objdump -d --no-show-raw-insn`, addresses and the file line cut, OLD against NEW
  vec_old, vec_new  the number of SIMD byte-compare/reduce instructions in the object (the stated test, VEC below); y/n beside
  size_old, size_new  the text section's bytes (`size -A` .text on Linux, `size -m` __text on the Mac)
Rows whose C did not move (or was refused) are LISTED with `-` and are not built. One line per (box, compiler, level, row).
VEC: x86 (p)cmpeq/(p)cmpgt/pminu/pmaxu/pmovmskb/ptest/psubus/vpcmpu?b/kortest; arm64 cmeq/cmhs/cmhi/cmge/cmgt/cmtst/
umaxp/umaxv/uminp/uminv on a v register (GNU `cmhs v0.16b, ..` and llvm-objdump's `cmhs.16b v0, ..` both). Scalar code never uses them; a SIMD-off artifact has no intrinsic, so a
count above 0 is the compiler's own vectorizer. It counts the whole object, not the walk's blocks alone (gcc -O3 vectorizes
other loops of OLD too): walk_vectorized = the count of NEW over the count of OLD (EMIT-1's measurement, the same test)."""
import os, platform, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
E = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, E)
import u2time_lib as L
VEC = re.compile(r'\b(v?p?cmp(eq|gt)[bwdq]?|v?pminu[bw]|v?pmaxu[bw]|v?pmovmskb|v?ptest|v?psubus[bw]|vpcmpu?b|kortest[bwdq])\b'
                 r'|\b(cmeq|cmhs|cmhi|cmge|cmgt|cmtst|umaxp|umaxv|uminp|uminv)(\.\w+)?\s+v\d+')
ADDR = re.compile(r'^\s*[0-9a-f]+:\s*')


def label(cc):
    v = subprocess.run([cc, '--version'], capture_output=True, text=True).stdout.split('\n')[0]
    n = subprocess.run([cc, '-dumpfullversion'], capture_output=True, text=True)
    n = (n.stdout.strip() if n.returncode == 0 and n.stdout.strip() else
         subprocess.run([cc, '-dumpversion'], capture_output=True, text=True).stdout.strip())
    return ('clang-' + subprocess.run([cc, '-dumpversion'], capture_output=True, text=True).stdout.strip()) if 'clang' in v else 'gcc-' + n


def dis(so):
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', so], capture_output=True, text=True, errors='replace').stdout
    lines = [ADDR.sub('', l) for l in t.split('\n') if l.strip() and 'file format' not in l and not l.startswith(so)]
    return lines


def size(so):
    if platform.system() == 'Darwin':
        t = subprocess.run(['size', '-m', so], capture_output=True, text=True).stdout
        m = re.search(r'Section __text: (\d+)', t); return int(m[1]) if m else -1
    t = subprocess.run(['size', '-A', so], capture_output=True, text=True).stdout
    m = re.search(r'^\.text\s+(\d+)', t, re.M); return int(m[1]) if m else -1


def build(cc, lev, src, out):
    r = subprocess.run([cc, '-O' + lev, '-w', '-shared', '-fPIC', '-o', out, src], capture_output=True, timeout=600)
    return r.returncode


def main():
    B, OUT, ccs = sys.argv[1], sys.argv[2], sys.argv[3:]
    J = int(os.environ.get('J', '4')); LEV = os.environ.get('LEVELS', '2 3').split(); OLD2 = os.environ.get('OLD2') == '1'
    rows = L.read_pop(B + '/rows.tsv'); box = '%s-%s' % (platform.system(), platform.machine())
    out = []; bad = 0; seen = set()
    for cc in ccs:
        lb = label(cc)
        if lb in seen:
            print('u2time_census: %s is %s again: skipped' % (cc, lb)); continue
        seen.add(lb)
        for lev in LEV:
            d = '%s/so/%s-O%s' % (B, lb, lev); os.makedirs(d, exist_ok=True)

            def cell(r):
                if r['text_moved'] != 'y':
                    return [box, lb, 'O' + lev, r['id'], r['src'], r['band'], r['form'], r['text_moved'], '-', '-', '-', '-', '-']
                i = r['id']; jobs = [('OLD', 'o'), ('NEW', 'n')] + ([('OLD2', 'o')] if OLD2 else [])
                for a, s in jobs:
                    if build(cc, lev, '%s/%s/%s.c' % (B, s, i), '%s/%s.%s.so' % (d, i, a)):
                        return [box, lb, 'O' + lev, i, r['src'], r['band'], r['form'], 'y', 'BUILD-FAILED', '-', '-', '-', '-']
                o, n = '%s/%s.OLD.so' % (d, i), '%s/%s.NEW.so' % (d, i); do, dn = dis(o), dis(n)
                vo, vn = sum(bool(VEC.search(x)) for x in do), sum(bool(VEC.search(x)) for x in dn)
                return [box, lb, 'O' + lev, i, r['src'], r['band'], r['form'], 'y', 'y' if do != dn else 'n',
                        '%s:%d' % ('y' if vo else 'n', vo), '%s:%d' % ('y' if vn else 'n', vn), str(size(o)), str(size(n))]
            with ThreadPoolExecutor(J) as ex:
                res = list(ex.map(cell, rows))
            bad += sum(x[8] == 'BUILD-FAILED' for x in res); out += res
            m = [x for x in res if x[8] == 'y']
            vc = lambda x, k: int(x[k].split(':')[1])
            print('u2time_census %s %s O%s: rows %d text_moved %d code_moved %d vec_new %d vec_old %d walk_vectorized %d' % (
                box, lb, lev, len(res), sum(x[7] == 'y' for x in res), len(m), sum(vc(x, 10) > 0 for x in m),
                sum(vc(x, 9) > 0 for x in m), sum(vc(x, 10) > vc(x, 9) for x in m)), flush=True)
    with open(OUT, 'w') as f:
        f.write('box\tcompiler\tlevel\tid\tsrc\tband\tform\ttext_moved\tcode_moved\tvec_old\tvec_new\tsize_old\tsize_new\n')
        for x in out:
            f.write('\t'.join(x) + '\n')
    print('u2time_census COMPLETE lines %d build_failed %d' % (len(out), bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
