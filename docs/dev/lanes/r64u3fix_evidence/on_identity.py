"""r64u3fix: the ON arms (every -fmemfn-simd target) are byte-identical to U3's tip after the r424 kit fixes (EMIT-1, EMIT-2:
shared op lists, one head writer), which move no byte by design.
  python3 -I on_identity.py ROOT REF_PCREC TIP_PCREC [--jobs J]
REF is a build of 405223737 (U3's tip; the Rosetta clean export of lane r64u3, every src/memfn/cli/lib file equal to the
commit's, checked), TIP this tree's build/pcrec. Over the DISTINCT corpus patterns (emit_sweep's reader), byte and utf8,
the default engine and the VM, at the default (no flag) and at -fmemfn-simd=T for x86-64, x86-64-v3 and armv8-a: the
artifact and its header must be the same bytes. One line per (target, enc, stream), then a verdict."""
import hashlib, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT, REF, TIP = sys.argv[1], sys.argv[2], sys.argv[3]
J = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 4
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import emit_sweep as es
TG = ['default', 'x86-64', 'x86-64-v3', 'armv8-a']
ENC = {'byte': [], 'utf8': ['-e', 'utf8']}; ST = {'c-default': [], 'c-vm': ['--engine=vm']}
TMP = tempfile.mkdtemp(prefix='onid.', dir=os.environ.get('TMPDIR'))


def one(bin_, pat, flags, k):
    d = os.path.join(TMP, k); os.makedirs(d, exist_ok=True); o = os.path.join(d, 'a.c')
    r = subprocess.run([bin_, '-p', 'rx', '--features', 'all', *flags, '-o', o, '--pattern', pat], capture_output=True, timeout=120)
    if r.returncode:
        return ('rc%d' % r.returncode).encode()
    h = hashlib.sha256(open(o, 'rb').read())
    if os.path.exists(o[:-2] + '.h'):
        h.update(open(o[:-2] + '.h', 'rb').read())
    return h.digest()


def main():
    pats = es.distinct_patterns(es.enumerate_corpus(TIP, ROOT, 60), 1)
    print('on identity: %d distinct corpus patterns, ref %s, tip %s' % (len(pats), REF, TIP)); bad = 0
    for t in TG:
        for e, ef in ENC.items():
            for s, sf in ST.items():
                base = ef + sf + ([] if t == 'default' else ['-fmemfn-simd=' + t])

                def cell(ip):
                    i, p = ip
                    k = '%s.%s.%s.%d' % (t, e, s, i)
                    return one(REF, p, base, k + '.r'), one(TIP, p, base, k + '.t')
                with ThreadPoolExecutor(J) as ex:
                    res = list(ex.map(cell, enumerate(pats)))
                mv = sum(r != d for r, d in res); rf = sum(r.startswith(b'rc') for r, d in res); bad += mv
                print('%-10s %-5s %-9s movers %d | refused by both %d of %d' % (t, e, s, mv, rf, len(res)), flush=True)
    print('on identity: %s (movers %d)' % ('PASS' if bad == 0 else 'FAIL', bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
