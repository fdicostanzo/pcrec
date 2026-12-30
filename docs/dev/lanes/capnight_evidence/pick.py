"""capnight: writes the night's sets from select.sh's output.   pick.py TREE SELDIR   -> set.tsv, manifest.tsv, stores.tsv here
set.tsv      section 6's patterns (role cell, guard) and `watch` rows: timed and reported, never a verdict
manifest.tsv every splitting pattern of the census on TREE with its search form; its sha256 heads set.tsv
stores.tsv   [VM-CAP-STORES]: 12 ordinary patterns written here before any time was taken (h00 is the control) and 12 of the corpus; night.py adds tests/captures/finish_big.py's 28
The 12 of a class are timeset.py's own: this file runs it and takes its order. Texts are kept as words, so that nothing
but this file and set.tsv is needed to build them again (night.py, texts())."""
import contextlib, csv, hashlib, io, os, random, re, runpy, subprocess, sys
TREE, SEL = map(os.path.abspath, sys.argv[1:3]); H = os.path.dirname(os.path.abspath(__file__)); X = TREE + '/build/pcrec-harness'
os.environ.update(BASE=X, TRIAL=X, SCR=SEL, SPIKE_DIR=TREE + '/studies/dfacap_spike'); sys.dont_write_bytecode = True
sys.path.insert(0, H + '/../capdesign_evidence'); sys.argv = ['losses.py', '', SEL + '/prose.txt']
import losses as L
F = L.F
sys.argv = ['timeset.py', SEL + '/classes.tsv', SEL + '/split_0.tsv']
with contextlib.redirect_stdout(io.StringIO()): T = runpy.run_path(H + '/../capdesign2_evidence/timeset.py')
C, val, src = T['C'], T['val'], T['src']; REC = {(r['enc'], r['pattern_esc']): r for r in csv.DictReader(open(SEL + '/recount.tsv'), delimiter='\t', quoting=csv.QUOTE_NONE)}
esc = lambda p: p.encode('unicode_escape').decode()
BY_HAND = {esc(a): b for a, b in ((r'(?:\Gab|x)(cat)(?=dog)', b'xcatdog'), (r'^(a)\18$', b'a\x018'), (r'^(a)[\1]$', b'a\x01'), (r'^(a)\10$', b'a\x08'), (r'(a)\18', b'a\x018'), (r'(a)\10', b'a\x08'))}   # the subject walk finds none
def words(k, fl):
    pat = F.dec(k[1]); u = k[0].startswith('utf'); P = L.oracle.Pcre2(pat, fl, u, pat.count(b'(')); alone, long, fill = L.texts(P, pat, fl, u); w = None
    if not alone:   # no match stands alone (`(?:\Gab|x)(cat)(?=dog)`): the shortest subject that holds one, whole; the census timed an empty text there
        alone = sorted((s for s in F.subjects(pat, fl, u, random.Random(5)) if (lambda m: m and m[0][1] > m[0][0])(F.pmatch(P, s, 0, 0))), key=lambda s: (len(s), s))[:1] or [b for a, b in BY_HAND.items() if a == k[1]]
    if fill:
        for x in alone[:12]:
            m = F.pmatch(P, fill * 8 + x + fill * 8, 0, 0)
            if m and m[0][0] >= 8: w = x; break
    return alone, long, fill, w
def scan(k, fl):
    o = subprocess.run([X, '--harness=vm-free-search', '--features', 'all', '-p', 'rx', '-o', '-', *(['-i'] if 'i' in fl else []), *(['-e', 'utf8'] if k[0].startswith('utf') else []), '--pattern', F.dec(k[1])], capture_output=True, check=True).stdout.decode('latin-1')
    assert '#define RX_VM_SEARCH "dfa"' in o, k; return re.search(r'#define RX_DFA_SCAN "(.*?)"', o)[1]
rows, n = [], 0
def row(role, cls, reg, k, text='', accepted='', only=None):
    fl = REC[k]['flags'] if k in REC else ''; assert not set(fl) - set('i'), (k, fl); alone, long, fill, w = words(k, fl); hx = lambda b: b.hex() if b else '-'
    if text == 'long': w = long
    assert only or alone, ('no text with a match', k)
    if only: w = only; alone = [only]
    if text.startswith('late') and not w: w = alone[0]
    rows.append([None, role, cls, reg, text or '-', accepted or '-', (fl or '') + ('8' if k[0].startswith('utf') else '') or '-', hx(fill), hx(w), ','.join(x.hex() for x in alone[:8]) or '-',
                 (REC[k]['src'] if k in REC else 'review'), hashlib.sha256(F.dec(k[1])).hexdigest()[:16], k[1]])
bench = T['bench'] + [k for k in REC if k[1] == '(cat)' and k not in T['bench']]   # the bench's tenth: the corpus holds it too now, and recount.py names the corpus first
for c in ('attempt', 'cover', 'rev-end', 'unanchored'):
    for k in sorted((k for k in C if C[k]['s_DFA_SCAN'] == c and T['byte'](k)), key=T['sha'])[:12]: assert k not in bench; row('cell', c, 'SNF', k)
for k in bench: row('cell', 'bench', 'SNF', k)
strings = sorted((k for k in T['guard'] if len(re.findall(r'\[(?!\^a-z \])', k[1])) >= 3 and val(k, 'N')), key=lambda k: -val(k, 'N'))[:2]   # "the two worst class strings", by no match
ASK = 'class-string-search?'
G = [(strings[0][1], 'N', 'fill', ASK, ''), (strings[1][1], 'N', 'fill', ASK, ''), (r'(?<g>\b\w)(?&g)*', 'N', 'fill', ASK, ''), (r'(\w+?(?:\b|))', 'N', 'fill', ASK, ''), (r'(\w)\b', 'N', 'fill', ASK, ''),
     (r'([^a-z ])', 'N', 'fox', 'D242', ''), (r'\b(\d{4})\b', 'N', 'fox', ASK, ''), (r'(?i)error: (.*)', 'S', 'late:dash', '', ''), ('(b|c)', 'F', '', '', ''), ('(?i)(q)r', 'F', '', '', ''),
     ('(a)(?=b)', 'S', 'late:fox', '', ''), ('((?:a(?!b)|ab)(?:cd){0,3}b)', 'S', 'late:fox', '', ''), ('(a+?)$', 'M', 'long', '', ''), (r'(\p{L}+)$', 'M', 'long', '', 'utf8')]
gk = []
for p, reg, text, acc, enc in G:
    e = p if p in (strings[0][1], strings[1][1]) else esc(p); k = next((k for k in REC if k[1] == e and k[0].startswith('utf') == bool(enc)), (enc, e)); gk.append(k)
    row('guard', scan(k, ''), reg, k, text, acc, {r'(?i)error: (.*)': b'Error: bad thing', '(a)(?=b)': b'ab'}.get(p))
for k in sorted((k for k in C if (C[k]['s_DFA_SCAN'] == 'landmark-walk' or k in T['guard']) and k not in gk and not k[0].startswith('utf')), key=lambda k: (C[k]['s_DFA_SCAN'], T['sha'](k))): row('watch', C[k]['s_DFA_SCAN'], 'SNF', k)
man = '\n'.join(['enc\tsplit_scan\ttoday_scan\tpattern_esc'] + ['\t'.join([k[0] or 'byte', C[k]['s_DFA_SCAN'], C[k]['t_DFA_SCAN'], k[1]]) for k in sorted(C)]) + '\n'
open(H + '/manifest.tsv', 'w').write(man)
for i, r in enumerate(rows): r[0] = '%s%02d' % (r[1][0], i)
with open(H + '/set.tsv', 'w') as f:
    f.write('# manifest.tsv sha256 %s, %d splitting patterns\n' % (hashlib.sha256(man.encode()).hexdigest(), len(C)))
    f.write('id role class regimes text accepted flags fill w words src sha256 pattern_esc'.replace(' ', '\t') + '\n' + ''.join('\t'.join(r) + '\n' for r in rows))
B = []; HAND = [r'(a)(b)?(c)?', r'(-)?(\d+)', r'(\d+)\.(\d+)', r'(\w)(\w+)', r'(\w+) (\w+)', '(GET|POST) (\\S+)', '(foo)|(bar)', '([a-z]+)(\\d+)?', r'(\w+)@(\w+)', r'<(\w+)( [^>]*)?>', r'(\d+)(st|nd|rd|th)', '(a)|b']
def store(q, k):
    alone, _, fill, w = words(k, '')
    if fill and w: B.append(['%s%02d' % (q, sum(b[0][0] == q for b in B)), fill.hex(), ','.join(x.hex() for x in alone[:8]), hashlib.sha256(F.dec(k[1])).hexdigest()[:16], k[1]])
    return bool(fill and w)
for p in HAND: assert store('h', ('', esc(p))), p
for k in sorted((k for k, r in REC.items() if r['src'] == 'corpus' and not k[0].startswith('utf') and r['flags'] == '' and r['boolops'] == '0' and r['engine'] == 'vm' and r['trial_engine'] == 'vm' and r['why'].startswith('capture group')
                 and not re.search(r'\(\*|\\\\[1-9gkK]|\(\?(?!:)', k[1])), key=T['sha']):   # ordinary: no verb, callout, backreference, call, lookaround or atomic group
    if k[1] not in [b[4] for b in B]: n += 1; store('v', k)
    if len(B) == len(HAND) + 12: break
open(H + '/stores.tsv', 'w').write('id\tfill\twords\tsha256\tpattern_esc\n' + ''.join('\t'.join(r) + '\n' for r in B))
print('set.tsv', {q: sum(r[1] == q for r in rows) for q in ('cell', 'guard', 'watch')}, 'stores.tsv', len(B), 'of the first', n)
