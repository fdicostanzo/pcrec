"""forms.py SCRATCH OUT.tsv [pattern-name ..] -- the group walk in each form of variant.py: the compilers' work (user instructions, M), the object's code and
constants (bytes), the walk's cost (user instructions a match, find-all) and whether every group equals the default (backtracking) artifact's.
Patterns: tests/captures/finish_big.py's 28 knots `(a|b)*a(?:a|b){N}` and counts `(?:(a{1,N})b)*c`. FORMS, CCS: which. 60 s and 4 GB a compile; 3 at a time."""
import os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..')
sys.path[:0] = [H, W + '/tests/captures']
import finish_big, variant
PCREC = W + '/build/pcrec'; os.environ['PCREC_REAL'] = PCREC; os.environ['VARIANT_TMP'] = sys.argv[1]
OUT = tempfile.mkdtemp(dir=sys.argv[1])
FORMS = os.environ.get('FORMS', 'plain asis attr attrvn hide doors doorsw switch funcs:64 funcs:256 table').split()
CCS = os.environ.get('CCS', 'gcc clang').split()

def patterns():
    for n, f, p, _, t in finish_big.rows(): yield n, (b'(?m)' if 'm' in f else b'') + p, t
    r = random.Random('gccwork')
    t = ' '.join(''.join(r.choice('ab') for _ in range(r.randrange(40, 200))) for _ in range(200)).encode()
    for k in (3, 5, 7, 8, 9, 10): yield 'knot-%d' % k, b'(a|b)*a(?:a|b){%d}' % k, t
    t = ' '.join('b'.join('a' * r.randrange(1, 60) for _ in range(8)) + 'bc' for _ in range(200)).encode()
    for k in (100, 400, 1000): yield 'count-%d' % k, b'(?:(a{1,%d})b)*c' % k, t

def compile_(cc, src, o):
    r = subprocess.run(['nice', W + '/scripts/watchdog', '-s', '60', '-m', '4g', '-S', 'gccwork', '--', 'perf', 'stat', '-x,', '-o', o + '.p', '-e', 'instructions:u',
                        cc, '-O2', '-w', '-I' + W + '/lib', '-c', src, '-o', o], capture_output=True, text=True)
    if r.returncode: return ('over 60 s' if r.returncode in (124, 137) else 'rc %d %s' % (r.returncode, r.stderr[:200].replace('\n', ' '))), 0
    z = subprocess.run(['size', o], capture_output=True, text=True).stdout.split()
    return int(re.search(r'^(\d+),', open(o + '.p').read(), re.M)[1]) // 10**6, int(z[6]) + int(z[7])

def one(row):
    name, pat, text = row
    d = OUT + '/' + name; os.makedirs(d)
    open(d + '/t', 'wb').write(text)
    ng = len(re.findall(rb'(?<!\\)\((?!\?)', pat)) + 9
    out, want = [], None
    base = lambda *o: subprocess.run([PCREC, '-p', 'rx', '--features', 'all', '--warn-emit-bytes=0', *o, '-o', '-', '--pattern', pat], capture_output=True, text=True)
    args = [b'-p', b'rx', b'--features', b'all', b'--warn-emit-bytes=0', b'--engine=dfa', b'-o', d.encode() + b'/l.c', b'--pattern', pat]
    dfa = base('--engine=dfa').stdout
    walk = variant.WALK.search(dfa)
    states, bytes_ = len(re.findall(r'(?m)^s\d+:', walk[6])), len(walk[6])
    for form in ['today'] + FORMS:
        c = base().stdout if form == 'today' else base('--engine=dfa', '--no-captures').stdout if form == 'plain' else variant.change(dfa, form, args)
        src = '%s/%s.c' % (d, form.replace(':', '')); open(src, 'w').write(c)
        for cc in CCS:
            o = src + '.' + cc + '.o'
            m, size = compile_(cc, src, o)
            v = ['-', '-', '-']
            if isinstance(m, int):
                r = subprocess.run(['gcc', '-O2', '-w', '-DNG=%d' % ng, H + '/drv.c', o, '-o', o + '.x'], capture_output=True, text=True)
                v = subprocess.run([o + '.x', d + '/t'], capture_output=True, text=True, timeout=60).stdout.split() if r.returncode == 0 else ['link', r.stderr[:80], '-']
                if form == 'today' and cc == CCS[0]: want = v[2] if v else None
            per = '%.0f' % (int(v[1]) / max(int(v[0]), 1)) if v and v[0].isdigit() else '-'
            out.append((name, states, bytes_, form, cc, m, size, v[0] if v else 'died', per, 'groups=' + ('-' if form == 'plain' or not v or v[2] == '-' else 'equal' if v[2] == want else 'DIFFER')))
    return out

if __name__ == '__main__':
    P = [x for x in patterns() if not sys.argv[3:] or x[0] in sys.argv[3:]]
    with open(sys.argv[2], 'w') as f, ThreadPoolExecutor(3) as ex:
        print('pattern', 'states', 'walk C bytes', 'form', 'compiler', 'compiler M instr', 'object bytes', 'matches', 'instr a match', 'groups', sep='\t', file=f)
        for rows in ex.map(one, P):
            for r in rows: print(*r, sep='\t', file=f)
            f.flush()
