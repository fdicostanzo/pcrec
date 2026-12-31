"""loopstep loops: fault J beside every emitted byte loop, found by its effect.   python3 -B loops.py CENSUSDIR OUT gcc|clang [ONLY-FILE]  (env J)
Every distinct artifact of census.tsv that holds a one-line `while (..) x++;` (or the kit's macro loop) is compiled as it is and once a loop variable with an
empty asm behind the loop; jumps taken a byte (exact counts, no clock) on 4 KB of words, 4 KB of one byte, 16 KB of prose, of log. A site is JOINED when the asm
takes away 0.25 jumps a byte or more on a text with at most one match in 16 bytes (a dense text shows the cost of a call, not of the loop)."""
import collections, csv, hashlib, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import run as X
LP = re.compile(r'(while \([^\n]*\) (\w+)\+\+;)(?=\s*\n)'); MF = re.compile(r'(\bRX_MF\d+_WV\(\w+, \w+, (\w+)\)) if ')
def variants(t):
    o = {}
    for v in sorted({m[2] for m in LP.finditer(t)} - {'i', 'k'}): o[v] = LP.sub(lambda m: '{ %s __asm__("" : "+r"(%s)); }' % (m[1], v) if m[2] == v else m[0], t)
    if MF.search(t): o['kit-window'] = MF.sub(r'\1 __asm__("" : "+r"(\2)); if ', t)
    return o
def main(cen, out, cc, only=None):
    os.makedirs(out + '/' + cc); T = {'fox': X.FOX, 'blank': b' ' * 4096, 'prose': open(X.NT + 'prose', 'rb').read()[:16384], 'log': open(X.NT + 'log', 'rb').read()[:16384]}
    for n, b in T.items(): open(f'{out}/{n}', 'wb').write(b)
    X.tool('gcc', '-O2', '-w', '-o', out + '/cnt', H + '/cnt.c', '-ldl'); U = {}
    for r in X.rows(cen + '/census.tsv'):
        t = open(f"{cen}/c/{r['text']}.c", encoding='latin-1').read(); c = re.sub(r'//.*|/\*.*?\*/|^#define RX_[A-Z_]+ .*$', '', t, flags=re.S if 0 else re.M); h = hashlib.sha256(re.sub(r'/\*.*?\*/', '', c, flags=re.S).encode()).hexdigest()[:12]
        if h in U: U[h][0]['n'] += 1; continue
        if (LP.search(t) or MF.search(t)): U[h] = (dict(r, n=1), t)
    if only: keep = {l.split('\t')[0] for l in open(only)}; U = {h: x for h, x in U.items() if h in keep}
    def go(h):
        r, t = U[h]; V = variants(t); o = {}
        for k, s in {'today': t, **V}.items():
            f = f'{out}/{cc}/{h}.{k}'; open(f + '.c', 'w', encoding='latin-1').write(s)
            try:
                t0 = X.tool(cc, '-O2', '-w', '-shared', '-fPIC', '-o', f + '.so', f + '.c'); q = X.tool('gnutimeout', '20', out + '/cnt', f + '.so', *(f'{out}/{n}' for n in T))
            except Exception as e: return h, 'RED ' + str(e)[:200]
            o[k] = {l.split('\t')[0]: list(map(int, l.split('\t')[1:])) for l in q.splitlines()}
        return h, o
    C = collections.Counter(); J = []; RAW = []
    with ThreadPoolExecutor(int(os.environ.get('J', '8'))) as ex:
        for h, o in ex.map(go, U):
            r = U[h][0]
            if isinstance(o, str): C['RED'] += 1; print(h, r['pattern_esc'][:40], o.replace('\n', ' ')); continue
            route = r['engine'] + '/' + r['scan'] + '/' + (r['vmscan'] if r['engine'] == 'vm' else r['prefilter'])
            for k in o:
                if k == 'today': continue
                C['loops', k, route.rsplit('/', 1)[0]] += 1; d = {n: ((o['today'][n][2] - o[k][n][2]) / o['today'][n][0], (o['today'][n][3] - o[k][n][3]) / o['today'][n][0]) for n in T}; S = [n for n in T if 16 * o['today'][n][1] <= o['today'][n][0]]; b = max(S or T, key=lambda n: d[n][0])
                RAW.append((h, k, route, r['n'], *('%s:%d:%.3f:%.3f:%.3f:%.3f' % (n, o['today'][n][1], o['today'][n][2] / o['today'][n][0], o[k][n][2] / o['today'][n][0], o['today'][n][3] / o['today'][n][0], o[k][n][3] / o['today'][n][0]) for n in T), r['pattern_esc']))
                if S and d[b][0] >= .25: C['JOINED', k, route.rsplit('/', 1)[0]] += 1; J.append((h, k, route, r['n'], b, '%.2f' % (o['today'][b][2] / o['today'][b][0]), '%.2f' % (o[k][b][2] / o[k][b][0]), '%.2f' % max(-x[0] for x in d.values()), r['pattern_esc']))
    print('loops.py', cc, 'COMPLETE artifacts', len(U)); [print(*k, n) if isinstance(k, tuple) else print(k, n) for k, n in sorted(C.items(), key=str)]
    open(f'{out}/raw.{cc}.tsv', 'w', encoding='latin-1').write(''.join('\t'.join(map(str, j)) + '\n' for j in RAW))
    open(f'{H}/joined.{cc}.tsv', 'w', encoding='latin-1').write('id\tloop\troute\tn\ttext\tjumps_today\tjumps_apart\tworst_more\tpattern_esc\n' + ''.join('\t'.join(map(str, j)) + '\n' for j in J))
if __name__ == '__main__': main(*sys.argv[1:])
