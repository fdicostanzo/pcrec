"""onewriter2: how often each row of the form tables is taken.   rows.py TRIAL RUNDIR   the walker's 492 patterns (OW_FORM=S), and the group step on ident.py's corpus population (--engine=dfa)"""
import sys, os, json, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import ident
N, D = sys.argv[1:3]; ENV = {**{k: v for k, v in os.environ.items() if not k.startswith('OW_')}, 'OW_ROWS': '1', 'OW_FORM': 'S'}
def ask(k, extra):
    a = [N, '-p', 'rx', '--features', 'all', *extra, '-o', '-'] + (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else []) + ['--pattern', k[1]]
    r = subprocess.run(a, capture_output=True, env=ENV); return collections.Counter(l[4:] for l in r.stderr.decode('latin-1').split('\n') if l.startswith('row ')) if not r.returncode else collections.Counter()
W = [(x['k'][0], x['k'][1].encode('latin-1')) for x in json.load(open(D + '/pop.json'))]; ws = set(W)
G = [k for name, L in ident.pops() if name in ('corpus', 'NAMED', 'review', 'big') for k in L if k not in ws]
with ThreadPoolExecutor(6) as X:
    for t, L, e in (('walker, %d patterns' % len(W), W, ()), ('group step, --engine=dfa, the patterns without this walker', sorted(set(G)), ('--engine=dfa',))):
        c = sum(X.map(lambda k: ask(k, e), L), collections.Counter()); print(t, '; '.join('%s %d' % z for z in sorted(c.items())))
