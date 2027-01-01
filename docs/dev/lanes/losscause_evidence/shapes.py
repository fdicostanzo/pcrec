"""how many of the 703 patterns' unit C texts have a state of each shape, and what job 115 says of their cells.   shapes.py CELLS.tsv"""
import re, sys, json, csv, statistics as st, collections
S = '/var/tmp/pcrec-pcrec/scratch/freshtext/prog'; X = [x for x in json.load(open('/var/tmp/pcrec-pcrec/scratch/placed/prog/pop.json')) if 'bad' not in x]
R = list(csv.reader(open(sys.argv[1]), delimiter='\t')); C = collections.defaultdict(list)
for r in R[1:]: d = dict(zip(R[0], r)); C[int(d['n'])].append(d)
out = collections.defaultdict(list)
for x in X:
    c = open('%s/%d/Zb.c' % (S, x['n']), encoding='latin-1').read(); got = set()
    for m in re.finditer(r'(?m)^(s\d+):\n((?:(?!s\d+:|done:)[^\n]*\n)*)', c):
        s, b = m[1], m[2]; lp = re.search(r'    while \(at < \w+ && [^\n]*\) at\+\+;\n', b)
        if not lp: continue
        rest = b[lp.end():]; rest_ = re.sub(r"    if \(at \+ 1 == \w+ && subject\[at\] == '\\n'\)[^\n]*\n", '', rest)
        if re.search(r'goto %s;' % s, rest_): got.add('a byte leaves the loop and comes back to its state')
        ways = set(re.findall(r'at\+\+; goto (s\d+)|case \d+: goto (s\d+)|^    goto (s\d+);', rest_, re.M)); ways = {w for t in ways for w in t if w and w != s}
        if ways: got.add('loop, then %s' % ('one way on' if len(ways) == 1 else 'two to four ways on' if len(ways) < 5 else 'five ways on or more'))
    for g in got or {'no such state'}: out[g].append(x['n'])
for g, v in sorted(out.items()):
    cells = [d for n in v for d in C[n]]; q = [float(d['cyc_b']) / float(d['cyc_t']) - 1 for d in cells]; w = [float(d['wrong_b']) - float(d['wrong_t']) for d in cells]
    print('%-52s %3d patterns, %4d cells; unit C against main: median %+.1f %%; more than 5 %% dearer %3d, 5 %% cheaper %4d; a wrong guess or more in addition %3d, fewer %3d' % (g, len(v), len(q), 100 * st.median(q), sum(z > .05 for z in q), sum(z < -.05 for z in q), sum(z >= 1 for z in w), sum(z <= -1 for z in w)))
    if 'comes back' in g:
        for n in v:
            x = next(x for x in X if x['n'] == n); print('   ', n, x['engine'], x['k'][1][:60].replace('\n', '\\n'), ' '.join('%s %.0f>%.0f w%+.1f' % (d['kind'], float(d['cyc_t']), float(d['cyc_b']), float(d['wrong_b']) - float(d['wrong_t'])) for d in C[n]))
