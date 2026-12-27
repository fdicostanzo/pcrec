import pickle,collections,re
A=pickle.load(open('/var/tmp/pcrec-pcrec/scratch/caprep/o/full.pkl','rb'))
C=collections.Counter
for w in 'DNL':
    X=[r for r in A if r['w']==w]
    print(w,'compiles',len(X),'by engine',dict(C(r['eng'] for r in X)))
    for e in sorted({r['eng'] for r in X}):
        Y=[r for r in X if r['eng']==e]
        print('  ',e,'R1 text moves',sum(r['r1'] for r in Y),'of them with a second pair written',sum(bool(r['two']) for r in Y),'asm differs',sum(r['c1'] for r in Y),'(second pair:',sum(r['c1'] and bool(r['two']) for r in Y),') | R2 text',sum(r['r2'] for r in Y),'asm',sum(r['c2'] for r in Y))
    print('   asm differs without a second pair:',[r['k'] for r in X if r['c1'] and not r['two']][:12])
S=lambda d,f:sum(v for k,v in d.items() if f(k))
sf=lambda k:k in('rx_prefilter','rx_search')
L=[r for r in A if r['w']=='L']
for n in ('base','O2g0','all','O2slp','O3base','O3g0','O3all','O3slp'):
    print('split',n,'patterns with a join in the search fn',sum(S(r['j'].get(n,{}),sf)>0 for r in L),'joins',sum(S(r['j'].get(n,{}),sf) for r in L),'| elsewhere: patterns',sum(S(r['j'].get(n,{}),lambda k:not sf(k))>0 for r in L),dict(C(k for r in L for k in r['j'].get(n,{}) if not sf(k)).most_common(6)))
print('search fn same as with slp off (O2)',C(r['same2'] for r in L))
for w in 'DN':
    X=[r for r in A if r['w']==w and r['r1']]
    for n in('base','all'):print(w,n,'joins, by function',C(k for r in X for k in r['j'].get(n,{})).most_common(8))
print([ (r['k'][1],r['j']['all']) for r in L if S(r['j']['all'],sf)][:6]);print([ (r['k'][1],r['j']['O3all']) for r in L if S(r['j']['O3all'],sf)][:6])
print('--- R2')
for w in 'DNL':
    c=C()
    for r in A:
        if r['w']!=w:continue
        for l in r['log']:
            f=l.split('\t');c[f[0],f[1],f[6]]+=1
    for k,v in sorted(c.items()):print(w,k,v)
for w in 'DNL':
    M=[r for r in A if r['w']==w and r['r2']];print(w,len(M),[(r['k'][0],r['k'][1].decode('latin-1'),r['eng']) for r in M][:40])
