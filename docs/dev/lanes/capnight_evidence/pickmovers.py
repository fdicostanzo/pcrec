"""capnight: writes movers.tsv, the default patterns moved by captures repair 1 (D241; ruling R-5).   pickmovers.py TREE SELDIR
First the 14 that capture_repairs.md section 3 names for the night; then, to 40 in all, the lowest by sha256 of the corpus patterns whose
default DFA artifact had a start and an end joined into one store before the repair (found by undoing its spelling and reading
gcc -O2's output, as caprepb_evidence/sweep.py does), if a text of their own words holds many matches."""
import hashlib, os, random, sys
from concurrent.futures import ThreadPoolExecutor
TREE, SEL = map(os.path.abspath, sys.argv[1:3]); H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
os.environ.update(BASE='-', TRIAL='-', SCR=SEL, SPIKE_DIR=TREE + '/studies/dfacap_spike'); sys.argv = ['losses.py', '', SEL + '/prose.txt']
sys.path[:0] = [H + '/../capdesign_evidence', H + '/../caprepb_evidence']
import losses as L, sweep as W
F, MOST = L.F, 40
W1 = ['the ', 'quick ', 'fox, ', 'a ', 'jumps ', 'over1', 'it ', 'gone ']; LN = ['ab\n', 'quick brown fox\n', '\n', 'the lazy dog\n', 'x y\n']
LIST = [('', '(?m)$', LN), ('', r'\b', W1), ('', '(?m)^', LN), ('', 'x*', ['x', 'xx', 'a', 'b', ' ']), ('', '(?:a||b)', ['a', 'b', 'c', ' ', 'ab']), ('', 'b|c', ['b', 'c', 'a', 'd', 'e ', 'ad']),
        ('', 'foo', ['foo', 'foo ', 'fo', 'bar ', 'x']), ('', '[a-z]+', W1), ('', r'\d+', ['1', '22 ', '333', 'a', ' x ', '4,']), ('', 'dog|cat|bird', ['dog', 'cat ', 'bird', 'do', 'a ', 'and ']),
        ('u', r'(*UCP)\b\w*', W1 + ['été ', 'où ']), ('u', 'a|', ['a', 'b', 'é', ' ', 'aa']), ('u', '(?<=[éà])[éà](?=[éà])', ['é', 'à', 'éàé', ' ', 'e']), ('', 'a?', ['a', 'b', 'aa', ' '])]
esc = lambda b: b.decode('latin-1').encode('unicode_escape').decode(); sha = lambda p: hashlib.sha256(p).hexdigest()
def joined(k):
    t = W.run(TREE + '/build/pcrec', k, [])
    return bool(t) and W.st(t, 'ENGINE') == 'dfa' and bool(W.joins(W.cc(W.undo(t))))
def tokens(k):
    """The pattern's own words and a gap; None where a text of them holds few matches."""
    u = 'u' in k[0]; fl = ''.join({'i': 'i', 'p': 'u'}.get(c, '') for c in k[0]); P = L.oracle.Pcre2(k[1], fl.replace('u', ''), u, k[1].count(b'(')); a, _, fill = L.texts(P, k[1], fl, u)
    ws = a[:8] or sorted({s for s in F.subjects(k[1], fl, u, random.Random(5)) if s}, key=lambda s: (len(s), s))[:8]
    if not ws: return None
    ws += [(fill or b' ') * 3]; r = random.Random(1); t = b''.join(r.choice(ws) for _ in range(200)); p = n = 0
    while p <= len(t):
        m = F.pmatch(P, t, p, 0)
        if not m: break
        n += 1; p = m[0][1] + (m[0][1] == m[0][0])
        while u and p < len(t) and t[p] & 0xC0 == 0x80: p += 1
    return ws if n >= 20 else None
named = [(o, p.encode()) for o, p, _ in LIST]; rows = [(o, p.encode(), [x.encode() for x in t], 'named') for o, p, t in LIST]
pop = [k for k in W.population() if 'p' not in k[0]]
with ThreadPoolExecutor(4) as X: J = [k for k, j in zip(pop, X.map(joined, pop)) if j]
rest = sorted((k for k in J if k not in named), key=lambda k: sha(k[1])); few = over = 0
for k in rest:
    try: t = tokens(k)
    except Exception as e: t = None
    if not t: few += 1
    elif len(rows) >= MOST: over += 1
    else: rows.append((*k, t, 'joined'))
note = '%d named; %d corpus patterns had a joined store, %d of them not named: %d taken, %d left out for too few matches, %d left out by the limit of %d' % (len(LIST), len(J), len(rest), len(rows) - len(LIST), few, over, MOST)
with open(H + '/movers.tsv', 'w') as f:
    f.write('# ' + note + '\nid\tflags\ttokens\twhy\tsha256\tpattern_esc\n' + ''.join('m%02d\t%s\t%s\t%s\t%s\t%s\n' % (i, o.replace('u', '8') or '-', ','.join(x.hex() for x in t), w, sha(p)[:16], esc(p)) for i, (o, p, t, w) in enumerate(rows)))
print(note)
