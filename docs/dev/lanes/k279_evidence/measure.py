#!/usr/bin/env python3
"""Instructions of find-all, three programs a pattern.  measure.py WORKTREE OUT.tsv [ids..]
arms: def (default), nopf (-fno-prefilter), exact (-fprefilter -fno-prefilter-collapse, limits raised).
Each encoding in which the pattern is collapsed.  4 workers, niced."""
import subprocess, sys, os, re, concurrent.futures as cf
W, OUT = sys.argv[1:3]
E = os.path.dirname(os.path.abspath(__file__))
S = '/var/tmp/pcrec-pcrec/scratch/k279/m'
sys.path.insert(0, E)
from cases import CASES, PROSE
rows = [l.rstrip('\n').split('\t') for l in open(E+'/collapsed.tsv', encoding='utf-8')]
order = list(dict.fromkeys(r[2] for r in rows))
RAISE = ['--max-nfa-states=4000000', '--max-subset-elems=1000000000', '--max-auto-dfa-elems=1000000000',
         '--max-emit-bytes=100000000', '--max-emit-code-bytes=100000000']
ARMS = {'def': [], 'nopf': ['-fno-prefilter'], 'exact': ['--engine=vm', '-fprefilter', '-fno-prefilter-collapse'] + RAISE}
def fill(unit, n, tail=''):
    u = unit.encode(); k = max(1, (n - len(tail.encode())) // len(u))
    return u * k + tail.encode()
def texts(c):
    for n in c.get('sizes', (8000, 32000)):
        yield 'prose', n, fill(PROSE, n)
        yield 'nomatch', n, fill(c['nomatch'], n)
        yield 'match', n, fill(c['match'], n)
        yield 'oneline', n, fill(c['match'].replace('\n', ' '), n)
        for i, (head, unit, tail) in enumerate(c['hurt']):
            yield 'hurt%d' % i, n, head.encode() + fill(unit, n, tail)
def instr(binp, path):
    r = subprocess.run(['timeout', '20', 'perf', 'stat', '-x,', '-e', 'instructions:u', '--', binp, path], capture_output=True)
    if r.returncode: return None, 'rc%d' % r.returncode
    v = [l.split(b',')[0] for l in r.stderr.split(b'\n') if b'instructions' in l]
    return int(v[0]), r.stdout.decode().strip()
def one(job):
    i, enc, arm = job
    pat = order[i-1]; c = CASES[i]
    d = '%s/%d_%s_%s' % (S, i, enc, arm); os.makedirs(d, exist_ok=True)
    r = subprocess.run(['nice', 'timeout', '120', W+'/build/pcrec', '-p', 'rx', '--features', 'all', '-e', enc,
                        '--warn-emit-bytes=2000000000', '-o', d+'/m.c'] + ARMS[arm] + ['--pattern', pat.encode()], capture_output=True)
    if r.returncode:
        return ['%d\t%s\t%s\tNOBUILD\t%s' % (i, enc, arm, r.stderr.decode('utf-8','replace').strip().replace('\n',' ')[:160])]
    src = open(d+'/m.c', encoding='latin1').read()
    st = {k: v.strip('"') for k, v in re.findall(r'#define RX_(ENGINE|VM_PREFILTER|VM_PREFILTER_LANG|VM_RESEED|VM_PRUNE_CEILING)\s+(.*)', src)}
    stamp = '/'.join(st.get(k, '-') for k in ('ENGINE','VM_PREFILTER','VM_PREFILTER_LANG','VM_RESEED'))
    r = subprocess.run(['nice', 'timeout', '300', 'gcc', '-O2', '-w', '-I'+d, '-o', d+'/p', E+'/driver.c', d+'/m.c'], capture_output=True)
    if r.returncode: return ['%d\t%s\t%s\tNOGCC\t%s' % (i, enc, arm, r.returncode)]
    open(d+'/empty', 'wb').close()
    base = instr(d+'/p', d+'/empty')[0]
    out = []
    for name, n, data in texts(c):
        open(d+'/t', 'wb').write(data)
        v, res = instr(d+'/p', d+'/t')
        out.append('%d\t%s\t%s\t%s\t%s\t%d\t%d\t%s\t%s' % (i, enc, arm, stamp, name, n, len(data),
                   '-' if v is None else '%.1f' % ((v-base)/len(data)), res))
    print(i, enc, arm, 'done', flush=True)
    return out
ids = [int(x) for x in sys.argv[3:]] or sorted(CASES)
with cf.ThreadPoolExecutor(4) as ex, open(OUT, 'a') as o:
    for lines in ex.map(one, [(i, e, a) for i in ids for e in ('byte', 'utf8') if any(r[0] == e and r[2] == order[i-1] for r in rows) for a in ARMS]):
        o.write(''.join(l+'\n' for l in lines)); o.flush()
