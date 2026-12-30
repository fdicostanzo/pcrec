#!/usr/bin/env python3
"""k278: every pattern of the corpus and of pcrec-bench, in both encodings, compiled by two builds; prints each one whose
outcome differs (refused / bytes), and counts.
  BASE=.. NEW=.. TRIAL=$NEW TESTS=tests BENCH=.../pcrec-bench/bench J=4 python3 -B movers.py > OUT.tsv
The population is capdesign_evidence/recount.py's, each pattern with its own flags."""
import collections as C, hashlib, os, resource, subprocess, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../capdesign_evidence'))


def lim():
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.nice(10)


def run(b, k, utf8):
    pat, fl, _, bo = k
    a = [b, '--features', 'all,bool-ops' if bo else 'all', '-p', 'rx']
    a += ['-i'] * ('i' in fl) + ['--ucp'] * ('u' in fl) + ['-e', 'utf8'] * utf8
    try:
        r = subprocess.run(a + ['-o', '-', '--pattern', pat], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=120, preexec_fn=lim)
    except subprocess.TimeoutExpired:
        return ('timeout', '')
    if r.returncode == 0:
        return ('ok', hashlib.sha256(r.stdout).hexdigest() + ' %d' % len(r.stdout))
    return ('refused' if r.returncode == 1 else 'rc%d' % r.returncode, r.stderr.decode('latin-1').strip())


def one(x):
    k, utf8 = x
    return k, utf8, run(os.environ['BASE'], k, utf8), run(os.environ['NEW'], k, utf8)


if __name__ == '__main__':
    import recount as RC
    keys = sorted({(k[0], k[1], '', k[3]) for k in RC.population() if len(k[0]) <= 100000}, key=repr)
    c = C.Counter()
    with Pool(int(os.environ.get('J', '4'))) as p:
        for k, utf8, a, b in p.imap_unordered(one, [(k, u) for k in keys for u in (False, True)], chunksize=8):
            kind = 'same' if a == b else 'message' if a[0] == b[0] == 'refused' else 'bytes' if a[0] == b[0] else 'outcome'
            c[a[0], b[0], kind] += 1
            if a != b:
                print(kind, 'utf8' if utf8 else 'byte', k[0].decode('latin-1').encode('unicode_escape').decode(),
                      a[0], a[1][:100], b[0], b[1][-100:], sep='\t', flush=True)
    print('#', len(keys), 'patterns, two encodings')
    for t, n in sorted(c.items()):
        print('#', n, *t)
