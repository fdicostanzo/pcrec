# builds one program per pattern and its texts; each program checks every group of all arms against PCRE2. usage: build.py
import re, subprocess, os, sys, json
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); M = '/home/pcrec/projects/pcrec'
sys.path.insert(0, M + '/tests/captures'); sys.dont_write_bytecode = True
import finish_big
prose = [l for l in open(M + '/APPROACH.md', encoding='ascii', errors='ignore').read().split('\n') if len(l) > 30]
ARMS = {'today': [], 'dfa': ['--engine=dfa'], 'nc': ['--no-captures'], 'again': []}
MANGLE = [lambda l: l[:-1], lambda l: l[1:], lambda l: l[:len(l) * 3 // 4], lambda l: l[:len(l) // 2], lambda l: l.replace(b'=', b' '), lambda l: l.replace(b'@', b'.'), lambda l: l + b'\t#']

def cut(text, k):
    return text if len(text) <= k else text[:text.rfind(b'\n', 0, k) + 1] or text[:text.rfind(b' ', 0, k)]

def one(job):
    i, (n, f, p, _, text) = job
    d = f'{D}/w/{i:02d}'; os.makedirs(d, exist_ok=True)
    pat = (b'(?m)' if 'm' in f else b'') + p
    for a, o in ARMS.items():
        subprocess.run([M + '/build/pcrec', '-p', a, '--features', 'all', '-o', f'{d}/{a}.c', *o, '--pattern', pat], check=True, stderr=subprocess.DEVNULL)
    subprocess.run(['gcc', '-O2', '-w', '-I' + d, '-o', d + '/prog', D + '/drv.c', *[f'{d}/{a}.c' for a in ARMS], '-lpcre2-8'], check=True)
    open(d + '/find.c', 'w').write('#include "nc.h"\n#include <stdio.h>\nint main(int c, char **v) { static unsigned char b[1 << 20]; FILE *f = fopen(v[1], "rb"); size_t n = fread(b, 1, sizeof b, f); ptrdiff_t o[64][2]; if (nc_search(b, n, 0, o) > 0) printf("%td %td", o[0][0], o[0][1]); return 0; }')
    subprocess.run(['gcc', '-O2', '-w', '-I' + d, '-o', d + '/find', d + '/find.c', d + '/nc.c'], check=True)
    def hit(t):   # the span of the first match, or None
        open(d + '/probe', 'wb').write(t); r = subprocess.run([d + '/find', d + '/probe'], capture_output=True, text=True, timeout=20)
        assert r.returncode == 0, (n, r.returncode)
        return tuple(map(int, r.stdout.split())) or None
    T = {}
    x = hit(text); rec = text[x[0]:x[1]]
    T['A'] = rec                                                   # the record alone
    T['F'] = cut(text, 4096)                                       # its own text, records one after another
    keep = [l for l in prose[:150] if not hit(l.encode())]
    fill = '\n'.join(keep).encode()[:4000]
    if len(fill) > 3000 and not hit(fill + b'\n'):
        T['S'] = fill + b'\n' + rec + b'\n'                        # one record behind 4 KB of prose
        T['N'] = fill                                              # prose, no match
    lines = cut(text, 4096).split(b'\n') if b'\n' in text else cut(text, 4096).split(b' ')
    sep = b'\n' if b'\n' in text else b' '
    for g in MANGLE:                                               # its own text, spoiled so that nothing matches: the needed bytes are there
        t = sep.join(map(g, lines))
        if len(t) > 1000 and not hit(t): T['D'] = t; break
    args = []
    for k, t in T.items(): open(f'{d}/{k}.txt', 'wb').write(t); args += [k, f'{d}/{k}.txt']
    json.dump([n, pat.decode(), args], open(d + '/args.json', 'w'))
    r = subprocess.run([d + '/prog', pat, '0', *args], capture_output=True, text=True, timeout=30)
    if r.returncode == 3 and 'BAD D rc today 0 dfa 0 nc 0 jit -9' in r.stdout:   # PCRE2's JIT gives up on the spoiled text: that text is left out
        args = args[:args.index('D')]; json.dump([n, pat.decode(), args], open(d + '/args.json', 'w'))
        r = subprocess.run([d + '/prog', pat, '0', *args], capture_output=True, text=True, timeout=30); r.stdout += 'D left out (JIT gives up)'
    return i, n, r.returncode, r.stdout.replace('\n', '; ').replace(' ok matches', '')

with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, enumerate(finish_big.rows())))
for r in R: print('%02d %-15s rc %d | %s' % r)
print('checked', sum(r[2] == 0 for r in R), 'of', len(R))
