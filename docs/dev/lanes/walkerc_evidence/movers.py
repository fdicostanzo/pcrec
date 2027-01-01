"""walkerc: which artifacts move, and what else of them does.   movers.py BASEDIR NEWDIR OUTDIR [ENGINE-OR-TUNE ARG ..]   (OUTDIR fresh; BASEDIR, NEWDIR hold pcrec and pcrec-harness)
Every pattern of kinds.py and of the group step's populations (onewriter2's ident.py), at the given arguments. For each, the base's text against the new one's, the abi number aside:
 - a text that moves holds the walker or a group step in the base; every text with the walker moves; no stamp moves, and no pattern is refused by one of the two alone;
 - a group step's object code, where no walker is beside it, is the same;
 - a moved text compiles under -O1 and -O2 -std=gnu11 -Wall -Wextra -Werror;
 - pcrec-harness's record check (--harness=state-records) refuses none, and says the states it held, by customer;
 - --harness=no-walker-loops moves a text only where the walker is, and how many.
An engine that moves from the VM to the DFA is listed by itself: a text that was over a size limit and fits."""
import collections, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import kinds as K
import ident
B, N, O = sys.argv[1:4]; EXTRA = tuple(sys.argv[4:])
ABI = re.compile(r'(\(abi |\.abi = |PCREC_RX_ABI_H \+ 0\) != |#define PCREC_RX_ABI_H )\d+')
NOTE = re.compile(r'(?m)^ *(?:/\*(?:[^*]|\*(?!/))*\*/)\n?')
def stamps(t): return {m[1]: m[2] for m in re.finditer(r'(?m)^#define RX_(\w+) (.*)$', t) if m[1] not in ()}
def gcc(t, fn, *o):
    open(fn + '.c', 'w', encoding='latin-1').write(t)
    return subprocess.run(['gcc', *o, '-c', fn + '.c', '-o', fn + '.o'], capture_output=True, text=True, timeout=600)
def code(fn): return subprocess.run(['objdump', '-s', '-j', '.text', '-j', '.rodata', '-j', '.data.rel.ro.local', fn + '.o'], capture_output=True, text=True).stdout.split('\n', 3)[-1]
def one(a):
    i, (k, kind) = a; f = '%s/%d' % (O, i); r = dict(k=[k[0], k[1].decode('latin-1')], kind=kind, bad=[])
    b, n = K.emit(B + '/pcrec', k, 'rx', EXTRA), K.emit(N + '/pcrec', k, 'rx', EXTRA)
    if b is None or n is None:
        r['refused'] = 1
        if (b is None) != (n is None): r['newly'] = 'accepted' if b is None else 'REFUSED'
        return r
    w, g = bool(K.WALKER.search(b)), '__groups(const' in b; r.update(walker=int(w), group=int(g))
    b0, n0 = ABI.sub(r'\1N', b), ABI.sub(r'\1N', n); r['moved'] = int(b0 != n0)
    sb, sn = stamps(b), stamps(n); d = sorted(q for q in set(sb) | set(sn) if sb.get(q) != sn.get(q) and 'PCREC_RX_ABI' not in q)
    if d:
        r['stamps'] = {q: [sb.get(q), sn.get(q)] for q in d}
        r['engine'] = '%s to %s' % (sb.get('ENGINE'), sn.get('ENGINE')) if sb.get('ENGINE') != sn.get('ENGINE') else 'same'
    if r['moved'] and not (w or g) and not d: r['bad'].append('moves and holds neither')
    if w and not r['moved']: r['bad'].append('holds the walker and does not move')
    if not r['moved']: return r
    for o in ('-O1', '-O2'):
        x = gcc(n, f + 'n', o, '-std=gnu11', '-Wall', '-Wextra', '-Werror')
        if x.returncode: r['bad'].append('warning at %s: %s' % (o, x.stderr[:200]))
    if g and not w and not EXTRA_TUNED:
        gcc(ABI.sub(r'\g<1>1', b), f + 'b', '-O2', '-w'); gcc(ABI.sub(r'\g<1>1', n), f + 'n', '-O2', '-w'); r['samecode'] = int(code(f + 'b') == code(f + 'n'))
    c = [N + '/pcrec-harness', '-p', 'rx', '--features', K.feats(k), *EXTRA, '--harness=state-records', '-o', '-', *K.args(k)]
    x = subprocess.run(c, capture_output=True, timeout=300); e = x.stderr.decode('latin-1')
    if x.returncode: r['bad'].append('records: ' + e[:200])
    r['held'] = [[s, int(a), int(z)] for s, a, z in re.findall(r'STATERECORDS (\S+) states=(\d+) checked=(\d+)', e)]
    c[c.index('--harness=state-records')] = '--harness=no-walker-loops'; x = subprocess.run(c, capture_output=True, timeout=300); l = x.stdout.decode('latin-1')
    strip = lambda t: re.sub(r'(?m)^.*(?:HARNESS|harness|size cap|bytes of code).*\n', '', ABI.sub(r'\1N', t))
    r['loops'] = int(strip(l) != strip(n0))
    if r['loops'] and '__walk' not in n and 'size_t at = start, last' not in n: r['bad'].append('the lever moves a text without the walker')
    return r
EXTRA_TUNED = any('tune' in e for e in EXTRA)
if __name__ == '__main__':
    os.makedirs(O); P = {k: v[0] for k, v in K.population().items()}
    for name, L in ident.pops():
        for k in L: P.setdefault((k[0] + ('d' if 'd' not in k[0] else ''), k[1]), 'group step: ' + name)
    with ThreadPoolExecutor(8) as X: R = list(X.map(one, enumerate(P.items())))
    json.dump(R, open(O + '/movers.json', 'w')); c = collections.Counter(); s = lambda q: sum(r.get(q, 0) for r in R)
    A = [r for r in R if 'refused' not in r]; M = [r for r in A if r['moved']]
    print('%s: patterns %d, accepted by both %d; refused by one alone: %s' % (' '.join(EXTRA) or 'default', len(R), len(A), dict(collections.Counter(r['newly'] for r in R if 'newly' in r))))
    print('with the walker %d, with a group step %d, with both %d; moved %d: walker %d, group step alone %d, neither %d' % (s('walker'), s('group'), sum(r['walker'] and r['group'] for r in A), len(M),
          sum(r['walker'] for r in M), sum(r['group'] and not r['walker'] for r in M), sum(not r['group'] and not r['walker'] for r in M)))
    print('stamps moved on %d: %s; engine moved: %s' % (sum('stamps' in r for r in A), dict(collections.Counter(q for r in A for q in r.get('stamps', ()))), [(r['engine'], r['k']) for r in A if r.get('engine', 'same') != 'same'][:30]))
    print('group step without the walker: object code compared %d, equal %d' % (sum('samecode' in r for r in A), s('samecode')))
    h = [(('group step' if q.endswith('__groups') else 'walker' if q.endswith('__walk') else q), a, z) for r in A for q, a, z in r.get('held', ())]
    for w in sorted({q[0] for q in h}): print('records held, %s: %d machines, %d states written, %d records checked' % (w, sum(q[0] == w for q in h), sum(q[1] for q in h if q[0] == w), sum(q[2] for q in h if q[0] == w)))
    print('the lever no-walker-loops moves %d texts' % s('loops'))
    bad = [(r['k'], r['bad']) for r in R if r['bad']]; print('BAD %d' % len(bad)); [print('  ', *x) for x in bad[:30]]
