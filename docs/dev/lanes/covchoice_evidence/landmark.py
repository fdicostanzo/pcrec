"""covchoice2: do the splitting patterns outside "cover" hold the kit's byte loop or hop in the group's search, and not today?
python3 -I landmark.py TREE SCRATCH   (compiles only)"""
import codecs, collections, csv, multiprocessing, re, subprocess, sys
T, S = sys.argv[1:3]; un = lambda s: codecs.decode(s.encode('latin-1'), 'unicode_escape').encode('latin-1')
kinds = lambda t: ('walk ' if re.search(r'#define RX_MF\d+_WV\(', t) else '') + ('hop' if re.search(r'mf\d+_sh\[256\]', t) else '')
def one(r):
    a = [subprocess.run([T + '/build/pcrec-harness', '-p', 'rx', '--features', 'all', *(['-e', 'utf8'] if r['enc'] == 'utf8' else []), *x, '-o', '-', '--pattern', un(r['pattern_esc'])], capture_output=True, timeout=120).stdout.decode('latin-1') for x in (['--harness=vm-free-search'], [])]
    return r['now'], kinds(a[0]).strip() or '-', kinds(a[1]).strip() or '-', r['pattern_esc']
if __name__ == '__main__':
    R = [r for r in csv.DictReader(open(S + '/groups.tsv', encoding='latin-1'), delimiter='\t', quoting=3)]
    with multiprocessing.get_context('fork').Pool(8) as p: Y = p.map(one, R, chunksize=8)
    c = collections.Counter(y[:3] for y in Y)
    print('search with groups on the DFA; kit loops in its text; kit loops in today\'s text; patterns')
    for k, n in sorted(c.items()): print(*k, n, sep=' | ')
    for y in Y:
        if y[0] == 'landmark-walk' or (y[0] != 'cover' and y[1] != y[2]): print('  ', *y, sep=' | ')
