"""walkerc: this tree's text of every corpus pattern against the timed trial's (onewriter2's trial.diff), comments aside.   cmp_trial.py PCREC TRIAL_PCREC [FLAGS]
The trial was cut from an older tree, so an artifact may differ elsewhere: the walk alone (from `size_t at = start` to the function's end, with its matchers) is compared too."""
import os, re, subprocess, sys, collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../caprepb_evidence']
import sweep
P, T = sys.argv[1:3]; EXTRA = sys.argv[3:]
def emit(exe, k, form):
    a = [exe, '-p', 'rx', '--features', 'all', *EXTRA, '-o', '-'] + (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else []) + ['--pattern', k[1]]
    r = subprocess.run(a, capture_output=True, timeout=300, env=dict(os.environ, OW_FORM=form)); return re.sub(r'/\*.*?\*/', '', r.stdout.decode('latin-1'), flags=re.S) if r.returncode == 0 else None
def walk(t): return [re.findall(r'^static [^\n]*rx__walk_\w+.*?^}', t, re.S | re.M), re.findall(r'size_t at = start, last.*?\n}\n', t, re.S)]
def one(k):
    a, b = emit(P, k, ''), emit(T, k, 'S'); wa, wb = a and 'size_t at = start, last' in a, b and 'size_t at = start, last' in b
    return k, wa, wb, a == b, bool(wa and wb and walk(a) == walk(b)), a, b
c = collections.Counter(); shown = 0
with ThreadPoolExecutor(6) as X:
    for k, wa, wb, same, samew, a, b in X.map(one, sweep.population()):
        c['patterns'] += 1; c['walker here'] += bool(wa); c['walker in the trial'] += bool(wb)
        if wa or wb:
            c['whole text equal'] += same; c['walk equal'] += samew
            if not samew: print('DIFFERS', k); open(os.environ.get('OUT', '/dev/null') + ('.%d' % shown if 'OUT' in os.environ else ''), 'w').write(str(a) + '\n=====\n' + str(b)); shown += 1
print(dict(c))
