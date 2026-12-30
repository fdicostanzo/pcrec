"""real.py SCRATCH OUT.tsv [STRIDE] -- gcc -O2's work (user instructions, M) on every pattern of tests/**/*.rxt and of pcrec-bench's .rxt files whose
`--engine=dfa` artifact holds a group walk: today's default artifact, the DFA artifact, and the DFA artifact with the walk entered through a switch over all
states (variant.py doorsw). One line a distinct pattern, with the walk's states, jumps, registers and C bytes. pcrec-bench is only read."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..')
sys.path[:0] = [H, W + '/scripts', W + '/tests/captures']
import emit_sweep, variant
PCREC = W + '/build/pcrec'
BENCH = os.path.abspath(os.path.join(W.split('/worktrees/')[0], '..', 'pcrec-bench', 'bench'))
OUT = tempfile.mkdtemp(dir=sys.argv[1])

def population():
    """{(options, pattern): where it was first seen}"""
    seen = {}
    rows = [('tests', r, x) for r, x in sorted(emit_sweep.corpus_rows(PCREC, W, 60), key=lambda x: x[0])]
    for d, dirs, files in os.walk(BENCH):
        dirs.sort()
        for f in sorted(files):
            if f.endswith('.rxt'):
                try: rows += [('bench', os.path.relpath(os.path.join(d, f), BENCH), x) for x in emit_sweep.list_source_rows(PCREC, os.path.join(d, f), 60)]
                except Exception as e: print('unread:', f, str(e)[:100], file=sys.stderr)
    for src, rel, x in rows:
        pat = emit_sweep.decode_escape(x['pattern'])
        if b'(' not in pat or b'\0' in pat: continue
        o = (['-e', 'utf8'] if x['encoding'].startswith('utf') else []) + (['-i'] if 'i' in x['flags'] else []) + (['--ucp'] if 'u' in x['flags'] else [])
        k = (tuple(o), pat)
        if k not in seen or (src == 'bench' and not seen[k].startswith('bench')): seen[k] = src + ':' + rel
    return sorted((v, k) for k, v in seen.items())

def emit(o, pat, *more):
    r = subprocess.run([PCREC, '-p', 'rx', '--features', 'all', '--warn-emit-bytes=0', *o, *more, '-o', '-', '--pattern', pat], capture_output=True, timeout=60)
    return r.stdout.decode('latin-1') if r.returncode == 0 else None

def gcc(d, name, c):
    open(d + '/' + name + '.c', 'w', encoding='latin-1').write(c)
    r = subprocess.run(['nice', W + '/scripts/watchdog', '-s', '60', '-m', '4g', '-S', 'gccwork', '--', 'perf', 'stat', '-x,', '-o', d + '/' + name + '.p', '-e', 'instructions:u',
                        'gcc', '-O2', '-w', '-c', d + '/' + name + '.c', '-o', d + '/' + name + '.o'], capture_output=True, text=True)
    return int(re.search(r'^(\d+),', open(d + '/' + name + '.p').read(), re.M)[1]) // 10**6 if r.returncode == 0 else -1

def one(job):
    i, (where, (o, pat)) = job
    try:
        c = emit(o, pat, '--engine=dfa')
        if not c or '__groups(const' not in c: return None
        w = [m for m in variant.WALK.finditer(c)]
        today = emit(o, pat)
        d = '%s/%d' % (OUT, i); os.mkdir(d)
        n = [len(re.findall(r'(?m)^s\d+:', m[6])) for m in w]
        return (where, sum(n), max(n), sum(len(re.findall(r'goto s\d+;', m[6])) for m in w), sum(len(re.findall(r'ptrdiff_t r\d+;', m[4])) for m in w), sum(len(m[6]) for m in w),
                gcc(d, 'today', today), gcc(d, 'dfa', c), gcc(d, 'door', variant.change(c, 'doorsw')), ' '.join(o) or '-', pat.decode('utf8', 'backslashreplace').replace('\t', '\\t').replace('\n', '\\n')[:300])
    except subprocess.TimeoutExpired:
        return (where, 'time out', pat[:80])

if __name__ == '__main__':
    P = population()
    P = P[::int(sys.argv[3])] if sys.argv[3:] else P
    print(len(P), 'patterns with a group', file=sys.stderr)
    with open(sys.argv[2], 'w') as f, ThreadPoolExecutor(3) as ex:
        print('where', 'states', 'largest walk', 'jumps', 'registers', 'walk C bytes', 'gcc M today', 'gcc M dfa', 'gcc M dfa, doors', 'options', 'pattern', sep='\t', file=f)
        for r in ex.map(one, enumerate(P)):
            if r: print(*r, sep='\t', file=f); f.flush()
