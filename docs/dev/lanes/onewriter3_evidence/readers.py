"""onewriter3 (G2): who under tests/ and scripts/ reads the walker's text. Both texts are asked; no suite is run.   readers.py TRIAL_PCREC OUT_PREFIX
Every string of every tracked file there is asked twice.
As a PATTERN, with the options that stand on its line: where either artifact holds a walker or they differ, each #define it stamps is compared (OUT.stamps).
As a SEARCH, plain, as grep's ERE or BRE and as Python's re: on the walker artifacts of the file's own patterns, or on a fixed mix where it has none; printed where it finds something in one text only, or, on a line that counts, another number (OUT.greps)."""
import collections, json, os, re, subprocess, sys, warnings
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter('ignore'); H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); T, OUT = sys.argv[1:3]
ENV = {k: v for k, v in os.environ.items() if not k.startswith('OW_')}; NEW = dict(ENV, OW_FORM='S')
OPT = re.compile(r'(?<![\w-])(-f[a-z][\w-]*(?:=[\w-]+)?|--(?:engine|tune|unroll|harness|size-cap|ucp|features|vm|search|entries|max-[a-z-]+|dfa-[a-z-]+)[\w-]*(?:=[\w,.-]+)?|-e +(?:utf8|byte)|-i)(?![\w-])')
def opts(line): return tuple(x for o in OPT.findall(line) if o not in ('--features',) for x in o.split())
def emit(p, o, env):
    try: r = subprocess.run([T, '-p', 'rx', '--features', 'all', *o, '-o', '-', '--pattern', p], capture_output=True, env=env, timeout=60)
    except (subprocess.TimeoutExpired, ValueError, OSError): return None
    return r.stdout.decode('latin-1') if r.returncode == 0 else None
SQ = re.compile(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"")
def strings(line):
    for m in SQ.finditer(line):
        s = m[1] if m[1] is not None else m[2]
        if s: yield s; yield s.replace("\\'", "'").replace('\\"', '"'); yield s.replace('\\\\', '\\').replace('\\$', '$').replace('\\"', '"')
        if m[2] and "'" in s:                          # a command in quotes, with strings of its own
            for x in re.findall(r"'((?:[^'\\]|\\.)*)'", s): yield x; yield x.replace('\\\\', '\\')
    for x in re.findall(r'(?<![\w/])/((?:[^/\\]|\\.){3,})/', line): yield x        # awk's and sed's
FILES = [f for f in subprocess.run(['git', '-C', W, 'ls-files', 'tests', 'scripts'], capture_output=True, text=True).stdout.split('\n') if f and not f.endswith(('.md', '.rxt', '.ir', '.txt')) and '/pins/' not in f and '/manifests/' not in f and os.path.getsize(W + '/' + f) < 600000]
LINES = {f: open(W + '/' + f, encoding='latin-1').read().split('\n') for f in FILES}
def walker(t): return t and re.search(r'const \w+_targets_0\[', t)
def ask(a):
    p, o = a; t = emit(p, o, ENV)
    n = emit(p, o, NEW); return (t, n) if walker(t) or n and '__walk' in n or t != n else None
want = collections.defaultdict(set)
for f, L in LINES.items():
    for i, l in enumerate(L, 1):
        for s in set(strings(l)):
            if len(s) < 300 and re.search(r'[\^\\]|\(\?', s) and ('^' in s or '\\G' in s or '\\A' in s):
                for o in {opts(l), (), ('-e', 'utf8')}: want[s.encode('latin-1').decode('latin-1'), o].add((f, i))
with ThreadPoolExecutor(4) as X: R = {k: r for k, r in zip(want, X.map(lambda k: ask((k[0].encode('latin-1'), k[1])), list(want))) if r}
D = lambda t: {k: v for k, v in re.findall(r'^#define (RX_\w+) +(.*)$', t or '', re.M)}
SIZE = re.compile(r'\d{4,}'); own = collections.defaultdict(list)
with open(OUT + '.stamps', 'w') as w:
    print('strings compiled as patterns %d, of them with another text %d' % (len(want), len(R)), file=w)
    for (p, o), (t, n) in sorted(R.items()):
        for f, i in want[p, o]:
            if walker(t): own[f].append((t, n))
        a, b = D(t), D(n); d = ['only one text is refused'] if bool(t) != bool(n) else ['%s: %s -> %s' % (k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if SIZE.sub('N', a.get(k, '-')) != SIZE.sub('N', b.get(k, '-'))]
        if d: print(json.dumps(p), ' '.join(o), '|', '; '.join(d), '|', ' '.join(sorted({'%s:%d' % z for z in want[p, o]})[:6]), file=w)
MIX = [((), p) for p in (r'^\w+\B', r'(?m)^x{2,5}(?i:cat)', r'(?:\G|x)cat', r'\Ga|^b', r'^(a)(b)(?-1)$', r'^[^,]*$\n', r'^(?:abcd\b|ab(?=cd))', r'^(\w+),(\w+)$', r'(?m)^[ab]*$', r'^(?:a|bc|def)+x', r'\A\d{3}-\d{4}\z', r'(?m)^(\w+): (.*)$')] + [(('-e', 'utf8'), r'^\p{L}+ '), (('-e', 'utf8'), r'(?m)^é*x$')]
mix = [(emit(p.encode(), o, ENV), emit(p.encode(), o, NEW)) for o, p in MIX]; mix = [x for x in mix if walker(x[0])]
def bre(s): return re.sub(r'\\([(){}|+?])|([(){}|+?])', lambda m: m[1] or '\\' + m[2], s)
def finds(s, t):
    out = []
    for k, z in (('plain', re.escape(s)), ('ere', s), ('bre', bre(s))):
        try: out.append((k, len(re.findall(z, t, re.M))))
        except Exception: pass
    return out
def look(f):
    G = own.get(f) or mix; seen = set(); G = [g for g in G if g[1] and not (g[0] in seen or seen.add(g[0]))][:12]; a, b = ('\n'.join(x[j] for x in G) for j in (0, 1)); memo = {}; out = []
    for i, l in enumerate(LINES[f], 1):
        if l.lstrip().startswith(('#', '//', '*')): continue
        for s in dict.fromkeys(strings(l)):
            if not 4 <= len(s) < 200 or not re.search(r'[a-z_]{3}', s): continue
            if s not in memo: memo[s] = [(k, n, m) for (k, n), (_, m) in zip(finds(s, a), finds(s, b)) if (n == 0) != (m == 0) or n != m and re.search(r'grep -[a-zA-Z]*c|\.count\(|[+][+]', l)]
            if memo[s]: out.append((i, s, memo[s])); break
    return f, bool(own.get(f)), out
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as X, open(OUT + '.greps', 'w') as w:
        for f, mine, out in X.map(look, FILES, chunksize=8):
            for i, s, m in out: print('%s:%d %s %s %s' % (f, i, 'own' if mine else 'mix', json.dumps(s), ' '.join('%s %d->%d' % z for z in m)), file=w)
    print('files asked %d, with a walker pattern of their own %d' % (len(FILES), len(own)))
