"""covchoice build: the sample, the arms, the made texts, the shared objects.
  python3 -I build.py TREE OUT gcc|clang   (env J)   needs OUT/census.tsv (census.py)   -> OUT/rows.tsv OUT/texts.tsv OUT/s/<id>.<ARM>.c OUT/so.<cc>/
Rule: covchoice_rule.md. Texts and driver: R-68 (a)'s run directory (natural texts, u2time_bundle's made texts), read only."""
import collections, csv, hashlib, os, re, shutil, subprocess, sys
from multiprocessing import Pool
TREE, OUT = map(os.path.abspath, sys.argv[1:3]); CC = sys.argv[3]; S = '/var/tmp/pcrec-pcrec/scratch/'; R68 = S + 'r68a/run-x86-gcc-O2-86e0f37e2'
P, X = TREE + '/build/pcrec', TREE + '/build/pcrec-harness'; B68 = R68 + '/bU/pcrec'; B67 = S + 'r67time/run-40810e1a3/bN/pcrec'; LAY = (0, 16, 32, 48)
sys.dont_write_bytecode = True; sys.path.insert(0, R68 + '/tools'); sv = sys.argv; sys.argv = ['x', 'x', OUT, '--no-bench']; os.environ['TRACE'] = R68 + '/tU/pcrec'; os.environ['CC'] = 'gcc'
import u2time_bundle as U
L = U.L; sys.argv = sv
NAMED = [r'\b\d{4}\b', r'\b(\d{4})\b', r'\b\w\w\b', r'\b\d{6}\b', r'\b[a-z]{3}\b', r'[\xc2-\xdf](?![\x80-\xbf])']
NW = '--memfn=no-window-search'
def sample():
    C = list(csv.DictReader(open(OUT + '/census.tsv', encoding='latin-1'), delimiter='\t', quoting=csv.QUOTE_NONE)); D = {}; n = collections.Counter(r['search_text'] for r in C); rows = []
    for r in sorted((r for r in C if r['una_scan'] == 'unanchored'), key=lambda r: r['id']): D.setdefault(r['search_text'], r)
    F = collections.defaultdict(list)
    for r in D.values(): F[r['form']].append(r)
    for f, v in sorted(F.items()):
        for r in v[:40] if f.startswith('memchr') else v:
            rows.append(dict(id=r['id'], group='pop', form=f, weight=n[r['search_text']], enc=r['enc'], icase=r['icase'], caps='n', una=r['una_prefilter'], pattern_esc=r['pattern_esc']))
    print('units', {f: len(v) for f, v in F.items()}, 'patterns', {f: sum(n[r['search_text']] for r in v) for f, v in F.items()})
    cap = [l.rstrip('\n').split('\t') for l in subprocess.run(['git', '-C', TREE, 'show', 'lane/capu4d4:docs/dev/lanes/capnight_evidence/set.tsv'], capture_output=True, check=True).stdout.decode('latin-1').split('\n') if l and l[0] == 'c']
    for r in cap:
        if r[1] == 'cell' and r[2] == 'cover': rows.append(dict(id=r[0], group='cap', form='-', weight=0, enc='byte', icase='0', caps='y', una='-', pattern_esc=r[-1]))
    for k, p in enumerate(NAMED): rows.append(dict(id='n%d' % k, group='named', form='-', weight=0, enc='byte', icase='0', caps='y' if '(\\d' in p else 'n', una='-', pattern_esc=p.encode().decode('latin-1').encode('unicode_escape').decode()))
    return rows
def comp(b, r, *x):
    q = subprocess.run([b, '-p', 'rx', '--features', 'all', *(['-i'] if r['icase'] == '1' else []), *(['-e', 'utf8'] if r['enc'] == 'utf8' else []), *x, '-o', '-', '--pattern', L.unesc(r['pattern_esc'])], capture_output=True, timeout=120)
    return q.stdout.decode('latin-1') if q.returncode == 0 else ''
code = lambda t: re.sub(r'(?m)^( ?\*|/\*|#define RX_[A-Z_]+ ).*$', '', t)          # the program without comments and stamps
scan = lambda t: (re.search(r'^#define RX_DFA_SCAN "(.*?)"', t, re.M) or [0, '-'])[1]
def causes(t, nohop):
    """the CAUSE arms, one change each to COV's text (never a proposal): ASM an empty asm after the byte loop, which only keeps gcc from merging the
    loop's step with the failed test's; HBR the hop's usual skip added as a constant behind a branch, so the next load does not wait for the table;
    NOH the hop declined whole (--memfn=no-window-skip)"""
    o = {}
    a, n = re.subn(r'(\bRX_MF\d+_WV\(\w+, \w+, (\w+)\)) if ', r'\1 __asm__("" : "+r"(\2)); if ', t)
    if n: o['ASM'] = a
    q = re.search(r'(#define RX_MF\d+_WV\((\w+), \w+, (\w+)\) while \(\3( \+ \d+)? < \w+ && !\()(.*?)(\)\) \3\+\+; )', t)
    if n and q:
        sub = '%s[%s%s]' % (q[2], q[3], q[4] or ''); e = q[5].replace(sub, 'x').replace('&&', ' and ').replace('||', ' or '); assert re.fullmatch(r'[x0-9()<>=! andor]*', e), e
        v = eval('lambda x:' + e); tb = 'static const unsigned char cv_st[256] = { %s };\n' % ', '.join(str(int(bool(v(x)))) for x in range(256))
        o['TAB'] = t[:q.start()] + tb + q[1] + 'cv_st[%s]' % sub + q[6] + t[q.end():]
        o['TA'] = re.sub(r'(\bRX_MF\d+_WV\(\w+, \w+, (\w+)\)) if ', r'\1 __asm__("" : "+r"(\2)); if ', o['TAB'])
    m = re.search(r'mf\d+_sh\[256\] = \{ ([0-9, ]+) \}', t)
    if m:
        K = max(map(int, m[1].split(','))); o['HBR'], n = re.subn(r'\{ (\w+_c) \+= (\w+_sh\[\w+\]); continue; \}', r'{ size_t cz = \2; if (cz == %d) { __asm__ volatile("" : "+r"(\1)); \1 += %d; } else \1 += cz; continue; }' % (K, K), t); assert n == 1, n
        if nohop: o['NOH'] = nohop
    return o
def one(r):
    i = r['id']; g = r['caps'] == 'y'; b, h = (X, ['--harness=vm-free-search']) if g else (P, []); T = {}; note = []
    T['COV'] = comp(b, r, *h); T['UNA'] = T['UNA2'] = comp(b, r, *h, NW)
    if g: T['OFF'] = comp(b, r)
    if (scan(T['COV']), scan(T['UNA'])) != ('cover', 'unanchored'): return dict(r, arms='-', note='scan %s/%s' % (scan(T['COV']), scan(T['UNA']))), None
    if g: note.append('groups: no cure arms')
    else:
        for a, bn, deny in (('C68', B68, '--memfn=no-skip-floor'), ('C67', B67, '--memfn=no-walk-loop')):
            t, d = comp(bn, r), comp(bn, r, deny)
            if code(d) != code(T['COV']): note.append(a + ':base-differs'); continue
            if code(t) != code(T['COV']): T[a] = t
    T.update(causes(T['COV'], comp(b, r, *h, '--memfn=no-window-skip')))
    for a, t in T.items(): open(f'{OUT}/s/{i}.{a}.c', 'w', encoding='latin-1').write(t)
    k = ['t/' + x for x in ('prose', 'log', 'source', 'records', 'short')]
    q = L.unesc(r['pattern_esc']); args = '--no-captures' if g else '-'
    if r['icase'] == '1': args = '-i' if args == '-' else args + ' -i'
    if r['enc'] == 'utf8': args = '-e utf8' if args == '-' else args + ' -e utf8'
    W = U.sets(args, q); r = dict(r, k='-', sets='-')
    if W and all(W):
        d = min(range(len(W)), key=lambda z: len(W[z])); L.walk = lambda src: dict(truth=[int(x in W[d]) for x in range(256)], d=d)
        shutil.copyfile(f'{OUT}/s/{i}.COV.c', f'{OUT}/o/{i}.c'); k += [f'b/{i}/{x}' for x in U.made(dict(id=i, args=args), q, '')]
        r = dict(r, k=len(W), sets=';'.join(bytes(1 if x in s else 0 for x in range(256)).hex()[1::2] and '%064x' % sum(1 << x for x in s) for s in W))
    return dict(r, arms=','.join(T), note=' '.join(note) or '-'), k
def so(j):
    i, a, z = j; c = f'{OUT}/so.{CC}/{i}.{a}.{z}'; t = open(f'{OUT}/s/{i}.{a}.c', encoding='latin-1').read()
    open(c + '.c', 'w', encoding='latin-1').write('__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n' % z + t)
    q = subprocess.run([CC, '-O2', '-w', '-shared', '-fPIC', '-o', c + '.so', c + '.c'], capture_output=True, text=True, timeout=300); return (j, q.returncode, q.stderr[:200])
if __name__ == '__main__':
    for d in ('s', 'o', 'b', 't', 'tmp', 'so.' + CC): os.makedirs(f'{OUT}/{d}', exist_ok=True)
    J = int(os.environ.get('J', '4'))
    if CC == 'gcc':
        for x in ('prose', 'log', 'source', 'records', 'short'): shutil.copyfile(f'{R68}/bundle/t/{x}', f'{OUT}/t/{x}')
        with Pool(J) as p: Y = p.map(one, sample(), chunksize=2)
        cols = 'id group form weight enc icase caps una k arms note sets pattern_esc'.split()
        with open(OUT + '/rows.tsv', 'w', encoding='latin-1') as f: f.write('\n'.join(['\t'.join(cols)] + ['\t'.join(str(r.get(c, '-')) for c in cols) for r, _ in Y]) + '\n')
        open(OUT + '/texts.tsv', 'w').write(''.join('%s\t%s\n' % (r['id'], ' '.join(k)) for r, k in Y if k))
        subprocess.run(['gcc', '-O2', '-w', '-DLM_PERF', '-o', OUT + '/drv', R68 + '/tools/drv.c', '-ldl'], check=True)
        print('rows', len(Y), 'out', [(r['pattern_esc'], r['note']) for r, k in Y if not k]); print('arms', collections.Counter((r['form'], a) for r, k in Y if k for a in r['arms'].split(','))); print('notes', collections.Counter(r['note'] for r, k in Y))
        print('texts', collections.Counter(x.split('/')[-1] for r, k in Y if k for x in k))
    R = [l.split('\t') for l in open(OUT + '/rows.tsv', encoding='latin-1').read().split('\n')[1:] if l]
    jobs = [(r[0], a, z) for r in R if r[9] != '-' for a in r[9].split(',') if not (CC == 'clang' and a == 'C67') for z in LAY]
    with Pool(J) as p: bad = [q for q in p.imap_unordered(so, jobs, chunksize=8) if q[1]]
    print(CC, 'objects', len(jobs), 'failed', len(bad), bad[:3])
