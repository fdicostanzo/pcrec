"""walkfix: which artifacts a commit moves.
   movers.py hash PCREC OUT.json SETTING ..          the text of every pattern under each setting, as a hash (WORKERS, default 2)
   movers.py diff OLD.json NEW.json PCREC_OLD PCREC_NEW SCRATCH      what moved, by setting and kind; each mover compiled by gcc -O2 -Wall -Wextra -Werror under 10 s
The population: walkutf's (ways.py: the corpora and its made-up shapes), the 703 (walkmend's pop115.json), job 121's, and PREFIXED below: lists behind something
fixed, and of letters the shipped byte rates call rare. Settings as in walkutf_evidence/movers.py; ANALYSES holds flat.rxt and rated.rxt."""
import collections, hashlib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../walkutf_evidence', H + '/../walkerc_evidence', H]
import ways, kinds as K, job121
AN = os.environ.get('ANALYSES', '/var/tmp/pcrec-pcrec/scratch/walkutf/an'); A = ['-I', AN, '--analysis']
OPT = {'default': [], 'tune-2': ['--tune=-2'], 'tune2': ['--tune=2'], 'dfa': ['--engine=dfa'], 'byte': ['-e', 'byte'], 'utf8': ['-e', 'utf8'], 'flat': ['-e', 'byte', *A, 'flat'], 'rated': ['-e', 'utf8', *A, 'rated']}
W8, W3, UP = 'error|warning|fatal|panic|timeout|refused|denied|failed', 'error|warning|fatal', 'GET|POST|PUT|DELETE|HEAD|PATCH|TRACE|OPTIONS'
PREFIXED = [(k, p % w) for k, w in (('8 words', W8), ('3 words', W3), ('capitals', UP), ('digits', '1204|3391|5520|7782|9043|2267|4410|8125')) for p in
            (r'^\d{4}-\d\d-\d\d .*(?:%s)', r'^[0-9a-f]{12} .*(?:%s)', r'^(?:GET|POST) .*(?:%s)', r'^\w+ .*(?:%s)', r'^level=.*(?:%s)', r'(?m)^\S+ \S+ .*(?:%s)$', r'^\[[^\]]*\] .*(%s)', r'^.*(?:%s)', r'^[^,]*(?:%s)$')]
def population():
    P = ways.population()
    for _, _, f, p in json.load(open(H + '/../walkmend_evidence/pop115.json')): P.setdefault((f, p.encode('latin-1')), 'the 703')
    for r in job121.ROWS: P.setdefault(('', r[3].encode()), 'job 121')
    for k, p in PREFIXED: P.setdefault(('', p.encode()), 'behind a prefix: ' + k)
    return P
def text(B, k, s):
    q = k if s in ('default', 'tune-2', 'tune2', 'dfa') else (k[0].replace('u', ''), k[1])
    return K.emit(B, q, 'rx', OPT[s])
def hashes(B, OUT, *S):
    P = population(); L = [(s, k) for s in S for k in P]
    def one(a): t = text(B, a[1], a[0]); return None if t is None else hashlib.md5(t.encode('latin-1', 'replace')).hexdigest()
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 2))) as X: R = list(X.map(one, L))
    json.dump([[s, k[0], k[1].decode('latin-1'), h] for (s, k), h in zip(L, R)], open(OUT, 'w')); print(len(P), 'patterns', dict(collections.Counter(s for (s, _), h in zip(L, R) if h)), 'accepted')
def diff(OLD, NEW, A_, B_, D):
    P = population(); a, b = ({(s, f, p): h for s, f, p, h in json.load(open(x))} for x in (OLD, NEW)); os.makedirs(D, exist_ok=True); both = [k for k in b if k in a]
    M = [k for k in both if a[k] != b[k]]; n = collections.Counter((k[0], re.sub(r'^group step: .*', 'group step', P[k[1], k[2].encode('latin-1')])) for k in M)
    print('asked', dict(collections.Counter(k[0] for k in both)), 'moved', len(M)); [print('  %-8s %-34s %d' % (*k, v)) for k, v in sorted(n.items())]
    T = re.compile(r'static const void \*const to\['); G = re.compile(r'(?m)^#define (RX_\w+) (.*)$')
    def one(a):
        i, (s, f, p) = a; x, y = (text(z, (f, p.encode('latin-1')), s) for z in (A_, B_)); odd = []
        if x is None or y is None: return s, f, p, 0, 0, 'refused by one', 0
        d = {q for q in {*dict(G.findall(x)), *dict(G.findall(y))} if dict(G.findall(x)).get(q) != dict(G.findall(y)).get(q)}
        if d: odd.append('stamps ' + ' '.join(sorted(d)))
        c = '%s/%d.c' % (D, i); open(c, 'w', encoding='latin-1').write(y.replace('#include "-.h"', ''))
        r = subprocess.run(['gnutimeout', '10', 'gcc', '-O2', '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-c', c, '-o', c + '.o'], capture_output=True, text=True)
        if r.returncode: odd.append('gcc %d %s' % (r.returncode, r.stderr[:200].replace('\n', ' ')))
        return s, f, p, len(T.findall(x)), len(T.findall(y)), '; '.join(odd), len(y) - len(x)
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 2))) as X: R = list(X.map(one, enumerate(M)))
    print('compiled %d, ODD %d; tables to none %d, none to tables %d' % (len(R), sum(bool(r[5]) for r in R), sum(r[3] > 0 and not r[4] for r in R), sum(r[4] > 0 and not r[3] for r in R)))
    for r in R:
        if r[5] or P[r[1], r[2].encode('latin-1')][:5] not in ('extra', 'job 1'): print('  %-8s %-2s %s  tables %d>%d bytes %+d  %s' % (r[0], r[1], ascii(r[2])[1:-1][:150], r[3], r[4], r[6], r[5]))
if __name__ == '__main__': {'hash': hashes, 'diff': diff}[sys.argv[1]](*sys.argv[2:])
