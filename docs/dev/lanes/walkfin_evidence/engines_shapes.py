"""walkfin: does a pattern that main runs as a DFA leave it, or one it builds get refused?   engines_shapes.py MAIN NEW JOBS [N]
Random patterns whose walks are large and are no lists of words (repeats with a count, states of a and b, filters, classes, literals, groups, `&`), drawn so that main's text is anywhere up to past its limits; three settings each. Prints every one that is worse off and counts the rest."""
import collections, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
M, N, JOBS = sys.argv[1:4]; COUNT = int((sys.argv[4:] or ['6000'])[0]); R = random.Random(458)
CL = [r'\d', r'\w', '[a-c]', '[a-f]', '.', r'[^\n]', '[a-z]', '(?:a|b)', r'\S', '[xyz]', r'\p{L}', r'[^,;]', '[0-9a-f]', r'\s', '(?:ab|cd)', r'[\x80-\xff]']; E = [';', ',', r'\n', '[;,]', 'c', 'x', r'\b', '(?:;|,|$)', 'w', r'[;,]\n?', ' ']
many = lambda top: int(top ** R.random()) + 1
def piece():
    k = R.randrange(8); c, e = R.choice(CL), R.choice(E); n = many(3000)
    if k < 3: return '(?:%s{%d,%d}%s)%s' % (c, R.choice((0, 1, 1, 1, 2, 3)), max(3, n), e, R.choice(('*', '*', '+', '')))
    if k == 3: return '(?:a|b)*a(?:a|b){%d}%s' % (R.randint(4, 12), e)
    if k == 4: return '(?:%s{1,%d}%s|%s{1,%d}%s)*' % (c, many(400), e, R.choice(CL), many(400), R.choice(E))
    if k == 5: return ''.join(R.choice('abcdefgh') for _ in range(many(1500)))
    if k == 6: return '%s{%d}%s' % (c, many(900), e)
    return '%s*%s{%d}' % (c, R.choice(CL), many(12))
def pattern():
    b = ''.join(piece() for _ in range(R.choice((1, 1, 2)))); k = R.random()
    if k < .15: b = '(?:%s|%s%s)' % (b, R.choice('defgh'), piece())
    elif k < .25: b = '(%s)' % b
    elif k < .33: b = '(?:%s&.*%s.*)' % (b, R.choice('abc7'))
    return R.choice(('^', '^', '^', '^.*', '(?m)^', r'\G', '(?:^|x)', '^[a-z]+=')) + b + R.choice(('', '', '$', r'\b', '(?:c|$)'))
SET = ([], ['-e', 'utf8'], ['--engine=dfa'])
def ask(x, p, o):
    r = subprocess.run(['/usr/bin/gnutimeout', '60', x, '-p', 'rx', '--features', 'all,bool-ops', *o, '-o', '-', '--pattern', p], capture_output=True); t = r.stdout
    return ('refused', len(t)) if r.returncode else (' '.join(re.findall(r'(?m)^#define RX_ENGINE "(.*)"', t.decode('latin-1'))) + (' + prefilter' if b'RX_VM_PREFILTER "none"' not in t and b'RX_ENGINE "vm"' in t else ''), len(t))
J = [(p, o) for p in [pattern() for _ in range(COUNT)] for o in SET]
with ThreadPoolExecutor(int(JOBS)) as X: A = list(X.map(lambda a: (ask(M, *a), ask(N, *a)), J))
C = collections.Counter((a[0], b[0]) for a, b in A); rank = {'refused': 0, 'vm': 1, 'vm + prefilter': 2, 'dfa': 3}
big = sum(a[1] > 300000 and a[0] == 'dfa' for a, b in A)
for (a, b), n in sorted(C.items()): print('%6d  main %-16s now %s' % (n, a, b))
for j, (a, b) in zip(J, A):
    if rank[b[0]] < rank[a[0]]: print('WORSE main %s (%d bytes), now %s: %s %s' % (a[0], a[1], b[0], ' '.join(j[1]), j[0][:300]))
print('asked %d, main a DFA of over 300,000 bytes %d, worse off %d\nENGINES COMPLETE' % (len(J), big, sum(rank[b[0]] < rank[a[0]] for a, b in A)))
