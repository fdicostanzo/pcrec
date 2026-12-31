"""premise: python3 -I premise.py WORKTREE PCREC"""
import sys, csv, codecs, subprocess, collections, re, concurrent.futures as cf
W, P = sys.argv[1:3]; sys.path.insert(0, W + '/tests/captures'); import place_model as M
rows = [r for r in csv.DictReader(open(W + '/docs/dev/lanes/covchoice_evidence/groups.tsv', encoding='latin-1'), delimiter='\t', quoting=3) if r['now'] == 'cover']
def one(r):
    pat = codecs.decode(r['pattern_esc'].encode('latin-1'), 'unicode_escape').encode('latin-1')
    u = r['enc'] == 'utf8'
    a = subprocess.run([P, '-p', 'rx', '--features', 'all', *(['-e', 'utf8'] if u else []), '-o', '-', '--pattern', pat], capture_output=True).stdout.decode('latin-1')
    st = dict(re.findall(r'^#define RX_(\w+) +(.*?)\s*$', a, re.M))
    return r, st.get('DFA_SCAN'), st.get('VM_SEARCH'), M.places('u' if u else '-', pat)
c = collections.Counter()
with cf.ThreadPoolExecutor(8) as ex:
    for r, scan, vs, pl in ex.map(one, rows):
        mc = 'memchr' in r['free_form']
        c[mc, scan, vs, None if pl is None else min(pl) > 2] += 1
        if pl is None or (min(pl) > 2) == mc: print('ODD', r['enc'], r['pattern_esc'], pl, scan, vs)
for k, v in sorted(c.items(), key=str): print('memchr=%s scan=%s search=%s wide=%s: %d' % (*k, v))
