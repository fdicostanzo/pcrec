"""capnight: today's selection against the design's (capdesign2_evidence/results, 2026-12-24).   changes.py OLDDIR NEWDIR   each with classes.tsv, split_0.tsv"""
import runpy,sys,io,contextlib,collections
E=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../';D=sys.argv[1:3]
def ts(d):
    sys.argv=['timeset.py',d+'/classes.tsv',d+'/split_0.tsv']
    with contextlib.redirect_stdout(io.StringIO()): return runpy.run_path(E+'capdesign2_evidence/timeset.py')
o,n=ts(D[0]),ts(D[1])
print('old',len(o['C']),'new',len(n['C']))
def sel(g):
    return {c:[k for k in sorted((k for k in g['C'] if g['C'][k]['s_DFA_SCAN']==c and g['byte'](k)),key=g['sha'])[:12]] for c in ('attempt','cover','rev-end','unanchored')}|{'bench':g['bench']}
a,b=sel(o),sel(n)
for c in a:
    print(c,'kept',len(set(a[c])&set(b[c])))
    for k in a[c]:
        if k not in b[c]: print('   out',k,'now', n['C'].get(k,{}).get('s_DFA_SCAN','NOT A SPLIT'), 'guard' if k in n['guard'] else '', n['src'].get(k))
    for k in b[c]:
        if k not in a[c]: print('   in ',k,'was', o['C'].get(k,{}).get('s_DFA_SCAN','not in the census'), 'guard' if k in o['guard'] else '')
mv=[(k,o['C'][k]['s_DFA_SCAN'],n['C'][k]['s_DFA_SCAN']) for k in o['C'] if k in n['C'] and o['C'][k]['s_DFA_SCAN']!=n['C'][k]['s_DFA_SCAN']]
print('class changed',len(mv),collections.Counter(x[1:] for x in mv)); [print('  ',x) for x in mv]
print('gone',[k for k in o['C'] if k not in n['C']])
print(collections.Counter(v['s_DFA_SCAN'] for v in n['C'].values()))
