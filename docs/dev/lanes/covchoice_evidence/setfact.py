"""covchoice2: does a fact of the PATTERN name the search's form?  python3 -I setfact.py SCRATCH TRACE_PCREC   (compiles only)
min = the size of the smallest byte set over the window's positions (the COVERSET trace: the pattern's own machine, not the kit's plan).
Asked of every cover pattern of census.tsv and of the 182 in groups.tsv (their --no-captures program).  -> SCRATCH/setfact.tsv"""
import codecs, collections, csv, multiprocessing, os, subprocess, sys
S, TR = sys.argv[1:3]; un = lambda s: codecs.decode(s.encode('latin-1'), 'unicode_escape').encode('latin-1')
def one(r):
    e = subprocess.run([TR, '-p', 'rx', '--features', 'all', '--no-captures', *(['-e', 'utf8'] if r['enc'] == 'utf8' else []), *(['-i'] if r.get('icase') == '1' else []), '-o', '-', '--pattern', un(r['pattern_esc'])], capture_output=True, env=dict(os.environ, PCREC_KIT_PROOF_TRACE='1'), timeout=120).stderr
    for l in e.split(b'\n'):
        f = l.split(b'\t')
        if l.startswith(b'COVERSET\tcover\t') and len(f) > 4 and f[4]: return [len(q.split(b',')) for q in f[4].split(b';')]
    return None
if __name__ == '__main__':
    rd = lambda n: list(csv.DictReader(open(S + '/' + n, encoding='latin-1'), delimiter='\t', quoting=3))
    A = [dict(r, pop='corpus', f=r['form']) for r in rd('census.tsv')] + [dict(r, pop='groups', f=r['free_form']) for r in rd('groups.tsv') if r['now'] == 'cover']
    with multiprocessing.get_context('fork').Pool(8) as p: Z = p.map(one, A, chunksize=8)
    c = collections.Counter(); out = open(S + '/setfact.tsv', 'w', encoding='latin-1'); out.write('pop\tenc\tform\tk\tmin\tsizes\tpattern_esc\n')
    for r, z in zip(A, Z):
        m = min(z) if z else -1; b = 'none' if m < 0 else '1' if m == 1 else '2' if m == 2 else '3+'; c[r['pop'], r['f'], b] += 1
        out.write('\t'.join([r['pop'], r['enc'], r['f'], str(len(z or [])), str(m), ','.join(map(str, z or [])), r['pattern_esc']]) + '\n')
    for k in sorted(c): print(*k, c[k])
