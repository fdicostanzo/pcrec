"""walkfix R-9 (d): how long the walk's text is, and whether main runs the pattern as a DFA.   ceiling.py MAIN PROBE OUT.json [LEVER ..]    (env WORKERS, 4)
PROBE: a pcrec that prints `PROBE len=.. n=.. ncls=.. reached=.. tables=.. switches=.. defs=..` for each walk it writes (the first and the last are kept).
Population: movers.py's patterns under five settings, and the word families of most.py at 50 to 600 words in three forms."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import most, movers
from movers import K
SET = ('default', 'utf8', 'dfa', 'tune-2', 'flat')
def run(B, k, s, lev=()):
    q = k if s in ('default', 'tune-2', 'dfa') else (k[0].replace('u', ''), k[1])
    r = subprocess.run([B, '-p', 'rx', '--features', K.feats(q), *movers.OPT[s], *lev, '-o', '-', *K.args(q)], capture_output=True)
    t = r.stdout.decode('latin-1'); g = lambda n: (re.search(r'(?m)^#define RX_%s "?(.*?)"?$' % n, t) or [None, None])[1]
    return dict(engine=g('ENGINE') if r.returncode == 0 else 'refused', sel=g('ENGINE_SEL'), why=g('ENGINE_WHY'), search=g('VM_SEARCH'), code=len(re.sub(r'(?s)/\*.*?\*/', '', t))), [dict((a, int(b)) for a, b in re.findall(r'(\w+)=(\d+)', p)) for p in re.findall(r'(?m)^PROBE (.*)$', r.stderr.decode('latin-1'))]
def lists():
    for f in most.FAM:
        w = most.words(f)
        for n in (50, 100, 150, 200, 250, 300, 400, 500, 600):
            for form in ('^.*(?:%s)', '^[^,]*(?:%s)$', '(?m)^.*(?:%s)'): yield ('%s, %d, %s' % (f, n, form), ('', (form % '|'.join(w[:n])).encode()))
if __name__ == '__main__':
    MAIN, PROBE, OUT, *lev = sys.argv[1:]
    J = [(s, k, kind) for s in SET for k, kind in movers.population().items()] + [(s, k, 'list: ' + n) for s in ('default', 'utf8') for n, k in lists()]
    def one(a):
        s, k, kind = a; n, p = run(PROBE, k, s, lev)
        if not p: return None
        return dict(s=s, f=k[0], p=k[1].decode('latin-1')[:160], kind=kind, new=n, probe=[p[0], p[-1]], walks=len(p), main=run(MAIN, k, s)[0] if p[0]['len'] > 20000 or n['engine'] != 'dfa' else None)
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 4))) as X: R = [x for x in X.map(one, J) if x]
    json.dump(R, open(OUT, 'w')); print(len(J), 'asked,', len(R), 'with a walk')
