"""capu4d7: which corpus patterns the row `narrow-place` moves.  python3 -I movers.py WORKTREE OLD_PCREC NEW_PCREC
OLD is the merged tree without the row. Every distinct (encoding, flags, pattern) of the corpus under several option sets, and the 532 texts of covchoice_evidence/groups.tsv (some are pcrec-bench's); text, message and exit code."""
import codecs, collections, concurrent.futures as cf, csv, re, subprocess, sys
W, A, B = sys.argv[1:4]; sys.path.insert(0, W + '/tests/captures')
import fixed_check as F
ARMS = {'default': [], 'no-captures': ['--no-captures'], 'facts': ['--emit-facts'], 'denied': ['-fno-vm-free-search'], 'engine-dfa': ['--engine=dfa'],
        'no-landmark-walk': ['-fno-landmark-walk'], 'no-window-search': ['--memfn=no-window-search'], 'width-64': ['--window-search-width=64']}
pop = {}
for rel, row in sorted(F.emit_sweep.corpus_rows(B, F.ROOT, 60), key=F.walk_order):
    pat = F.emit_sweep.decode_escape(row['pattern'])
    if b'\0' in pat: continue
    fl = row['flags']
    pop[row['encoding'], 'i' in fl, 'u' in fl, pat] = None
for r in csv.DictReader(open(W + '/docs/dev/lanes/covchoice_evidence/groups.tsv', encoding='latin-1'), delimiter='\t', quoting=3):
    pop.setdefault((r['enc'] if r['enc'] != 'byte' else '', False, False, codecs.decode(r['pattern_esc'].encode('latin-1'), 'unicode_escape').encode('latin-1')))
def run(exe, k, args):
    e, i, u, p = k
    r = subprocess.run([exe, '-p', 'rx', '--features', 'all', *args, *([] if '--emit-facts' in args else ['-o', '-']), *(['-e', 'utf8'] if e.startswith('utf') else []),
                        *(['-i'] if i else []), *(['--ucp'] if u else []), '--pattern', p], capture_output=True, timeout=300)
    return r.returncode, r.stdout, r.stderr
st = lambda t, n: (re.search(rb'^#define RX_%s +"?([^"\n]*)' % n, t, re.M) or [0, b'-'])[1].decode()
def one(k):
    out = []
    for arm, args in ARMS.items():
        a, b = run(A, k, args), run(B, k, args)
        if a != b: out.append((arm, a[0], b[0]) + ((tuple(st(x[1], n) for x in (a, b) for n in (b'DFA_SCAN', b'VM_SEARCH'))) if arm != 'facts' else ('listing',)))
    return k, out
c = collections.Counter()
with cf.ThreadPoolExecutor(14) as ex:
    for k, out in ex.map(one, pop):
        for o in out:
            c[o] += 1
            if o[0] == 'default': print(k[0], 'i' if k[1] else '-', 'p' if k[2] else '-', k[3].decode('latin-1').encode('unicode_escape').decode())
print('distinct', len(pop))
for o in sorted(c, key=str): print(*o, c[o])
