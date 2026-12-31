"""covchoice2: the 532 splitting patterns of capnight's manifest.tsv by the search they would use, joined to the timed units.
python3 -I groups.py TREE SCRATCH MANIFEST   -> SCRATCH/groups.tsv + counts.  Compiles only; no clock, no C compiler.
split = pcrec-harness --harness=vm-free-search (the groups' search on the DFA). The unit = the group-free program (--no-captures) with
the same search text as a unit of census.tsv; its cycles come from times.<cc>.out (reading.py)."""
import collections, csv, hashlib, importlib.util, os, re, sys
TREE, S, MAN = sys.argv[1:4]; sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__))
import multiprocessing; Pool = multiprocessing.get_context('fork').Pool
sys.argv = ['census', TREE, S]; q = importlib.util.spec_from_file_location('census_cv', H + '/census.py'); C = importlib.util.module_from_spec(q); q.loader.exec_module(C)
import codecs, subprocess
X = TREE + '/build/pcrec-harness'
un = lambda s: codecs.decode(s.encode('latin-1'), 'unicode_escape').encode('latin-1')
def comp(enc, pat, *x):
    r = subprocess.run([X, '-p', 'rx', '--features', 'all', *(['-e', 'utf8'] if enc == 'utf8' else []), *x, '-o', '-', '--pattern', pat], capture_output=True, timeout=120)
    return r.stdout.decode('latin-1') if r.returncode == 0 else ''
def text(t):
    b = t[re.search(r'^(?:static [^;\n]*?)?int rx__(?:find|search)\(const[^;]*?\)\n\{', t, re.M).start():]
    return hashlib.sha256((b[:b.index('\n}')] + ''.join(re.findall(r'^(?:static const unsigned char rx_mf|#define RX_MF).*$', t, re.M))).encode()).hexdigest()[:10]
def one(r):
    p = un(r['pattern_esc']); t = comp(r['enc'], p, '--harness=vm-free-search'); f = comp(r['enc'], p, '--no-captures')
    s = C.st(t, 'DFA_SCAN') if t else 'refused'
    return dict(r, now=s, form=C.form(t) if s == 'cover' else '-', free=C.st(f, 'DFA_SCAN') if f else 'refused', free_form=C.form(f) if f and C.st(f, 'DFA_SCAN') == 'cover' else '-', text=text(f) if f and C.st(f, 'DFA_SCAN') == 'cover' else '-')
if __name__ == '__main__':
    M = list(csv.DictReader(open(MAN, encoding='latin-1'), delimiter='\t', quoting=3))
    with Pool(8) as p: Y = p.map(one, M, chunksize=4)
    unit = {}; cen = list(csv.DictReader(open(S + '/census.tsv', encoding='latin-1'), delimiter='\t', quoting=3)); rows = {r['id'] for r in csv.DictReader(open(S + '/rows.tsv', encoding='latin-1'), delimiter='\t', quoting=3)}
    for r in cen:
        if r['id'] in rows: unit[r['search_text']] = r['id']
    for y in Y: y['unit'] = unit.get(y['text'], '-')
    k = ['enc', 'split_scan', 'now', 'today_scan', 'form', 'free', 'free_form', 'text', 'unit', 'pattern_esc']
    open(S + '/groups.tsv', 'w', encoding='latin-1').write('\n'.join(['\t'.join(k)] + ['\t'.join(y[c] for c in k) for y in Y]) + '\n')
    c = collections.Counter
    print('patterns', len(Y)); print('manifest scan against this tree', c((y['split_scan'], y['now']) for y in Y)); V = [y for y in Y if y['now'] == 'cover']
    print('cover by form', c(y['form'] for y in V)); print('form with groups != form without', c((y['form'], y['free_form']) for y in V if y['form'] != y['free_form']))
    print('joined to a timed unit', c((y['form'], y['unit'] != '-') for y in V)); print('today scan', c((y['form'], y['today_scan']) for y in V)); print('distinct searches', c(f for f, _ in {(y['form'], y['text']) for y in V}))
