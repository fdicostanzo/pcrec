import pickle,collections
A=pickle.load(open('/var/tmp/pcrec-pcrec/scratch/caprep/o/full.pkl','rb'))
C=collections.Counter;c=C();ex={};pc=C();pe={}
for r in A:
    if r['w']=='N' or not r['log']:continue
    e={};
    for l in r['log']:
        f=l.split('\t');e[f[0]]=(f[6],f[1],f[2],f[3],f[4],f[5])
    k=(r['w'],e.get('entry',('-',))[0],e.get('restart',('-',))[0]);c[k]+=1;ex.setdefault(k,[]).append((r['k'][0],r['k'][1].decode('latin-1'),e))
for k,v in sorted(c.items()):print(k,v,ex[k][:2])
ks=C()
for r in A:
    if r['w']=='D' and r['r2']:
        for l in r['log']:
            f=l.split('\t')
            if f[6]=='ok':ks[f[2]]+=1
print(ks)
U={r['k'] for r in A if r['r2']};print('patterns moved by any of the three compiles',len(U))
for w in 'DN':print(w,C(r['eng'] for r in A if r['w']==w and r['r2']))
for w in 'DNL':
    M=[r for r in A if r['w']==w and r['r2']]
    print(w,'moved',len(M),'by proof from the run alone (K<0)',sum(any(l.split('\t')[6]=='ok' and '=-' in l.split('\t')[2] for l in r['log']) for r in M))
    print(w,'one site only',sum(len({l.split('\t')[0] for l in r['log'] if l.split('\t')[6]=='ok'})==1 for r in M))
