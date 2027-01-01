"""r64u3: the U3 level DENY ARMS are byte-identical to the base (lane r64u3, R-64 U3; the brief's "deny arms byte-identical").
  python3 -I deny_identity.py ROOT REF_PCREC TIP_PCREC [--every N] [--jobs J]
For each target T with a walk level (x86-64: w16; x86-64-v3: w32, w16; armv8-a: q16), over the DISTINCT corpus patterns
(emit_sweep's own reader, memfn_arm's population), byte and utf8, the default engine and the VM:
  REF  -fmemfn-simd=T                       (the base: c18bf8e29 with only PCREC_ARTIFACT_ABI set to 122)
  TIP  -fmemfn-simd=T --memfn=<every walk level deny T admits>
must be the same bytes (artifact and header). A control arm, TIP -fmemfn-simd=T with no deny, is counted DIFFER against REF
(the levels render), so a deny that is unread shows as movers here. Prints one line per (T, enc, stream) and a verdict."""
import hashlib, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT, REF, TIP = sys.argv[1], sys.argv[2], sys.argv[3]
EVERY = int(sys.argv[sys.argv.index('--every') + 1]) if '--every' in sys.argv else 1
J = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 4
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import emit_sweep as es
TG = {'x86-64': ['no-walk-vector-w16'], 'x86-64-v3': ['no-walk-vector-w32', 'no-walk-vector-w16'], 'armv8-a': ['no-walk-vector-q16']}
ENC = {'byte': [], 'utf8': ['-e', 'utf8']}; ST = {'c-default': [], 'c-vm': ['--engine=vm']}
TMP = tempfile.mkdtemp(prefix='denyid.', dir=os.environ.get('TMPDIR'))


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
    pats = es.distinct_patterns(es.enumerate_corpus(TIP, ROOT, 60), EVERY)
    print('deny identity: %d distinct corpus patterns, every=%d, ref %s, tip %s' % (len(pats), EVERY, REF, TIP)); bad = 0
    for t, den in TG.items():
        for e, ef in ENC.items():
            for s, sf in ST.items():
                base = ef + sf + ['-fmemfn-simd=' + t]

                def cell(ip):
                    i, p = ip
                    k = '%s.%s.%s.%d' % (t, e, s, i)
                    r = one(REF, p, base, k + '.r'); d = one(TIP, p, base + ['--memfn=' + ','.join(den)], k + '.d')
                    c = one(TIP, p, base, k + '.c')
                    return r, d, c
                with ThreadPoolExecutor(J) as ex:
                    res = list(ex.map(cell, enumerate(pats)))
                mv = sum(r != d for r, d, c in res); ref_fail = sum(r.startswith(b'rc') for r, d, c in res)
                ctl = sum(r != c for r, d, c in res); bad += mv
                print('%-10s %-5s %-9s deny-vs-base movers %d | control (no deny) differ %d | ref refused %d of %d' % (
                    t, e, s, mv, ctl, ref_fail, len(res)), flush=True)
    print('deny identity: %s (movers %d)' % ('PASS' if bad == 0 else 'FAIL', bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
