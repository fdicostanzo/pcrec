import sys,re;sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/caprep');import sweep as W,pickle
A=pickle.load(open(W.S+'/o/full.pkl','rb'));n=same=0;o=[]
for r in A:
    if r['w']=='D' and r['eng']=='dfa':
        k=[f for f in r['j'].get('base',{}) if not f.startswith(('rx_match','rx__match'))]
        if not k:continue
        n+=1;F=W.funcs(W.cc(W.run(W.R+'/build/pcrec',r['k'],[])[0]))
        L=[m for f in k for m in re.findall(r'\t(?:punpcklqdq|movhps|pinsrq|movlhps)\t([^\n]*)',F[f])]
        if all(re.match(r'%(xmm\d+), %\1$',l) for l in L):same+=1
        else:o.append((r['k'],L[:3]))
print(n,'all joins of one value with itself',same,o[:6])
