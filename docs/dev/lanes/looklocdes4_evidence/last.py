import sys,math; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from ag import *
BASE['NG']=('PG',BASE['N'][1])
W=[('byte','(?<=key=)[a-z ]*,',b'key=on ',('N','N:G','FIX','SPANNK','SPANNK:G')),('byte','(?<=id=)[a-z ]*,',b'id=on ',('N','N:G','FIX','SPANNK','SPANNK:G')),
('byte','(?<=ref=)[;#]up[a-z ]*,',b'ref=#up ',('N','N:G','FIX','SPANNK','SPANNK:G')),('byte','(?<=key=)on[a-z ]*,',b'key=on ',('N','N:G','FIX','SPANNK','SPANNK:G')),('byte','(?i:t)e +y',b'te ',('N','PAIR','PAIR:G')),
('ub','(?<=id=)[a-z ]*,',b'id=on ',('N','N:G','FIX','SPANNK','SPANNK:G')),('ub','(?<=key=)on[a-z ]*,',b'key=on ',('N','FIX','SPANNK','SPANNK:G')),('ub','(?i:t)e +y',b'te ',('N','PAIR','PAIR:G'))]
print('one search of 1 MiB, instructions a byte')
for c,p,u,A in W:
    f=D+'tmp/w_'+hashlib.sha256(u).hexdigest()[:12]
    open(f,'wb').write(u*(1048576//len(u)))
    print(c,p,{a:round(ins1(a,c,p,f),2) if 0 else cost(a,c,p,f)[0] for a in A})
print('growth, 4/16/64 KiB, million instructions')
for c,p,u,s in (('byte','(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b''),('byte','(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b'#d'),('byte',',[^#]*d(?:$|^)',b', ab ',b''),('byte','(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)',b'key=ab ;',b''),('byte','(?<=key=)[a-z]+[^#]*d',b'key=ab ',b'#d'),('utf8','(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b''),('ub','(?<=key=)[a-z]+[^#]*d(?:$|^)',b'key=ab ',b'')):
    print(c,p,s,{a:gr(a,c,p,u,s) for a in('N','N:G','SPANNK:G')})
Q=pickle.load(open(D+'price_byte_N_NG.pkl','rb')); P=sorted({q[0] for q in Q})
import collections
def kind(c,p):
    a,b_=st(comp('N',c,p)),st(comp('NG:G',c,p)); return ('lone byte in front of a scan that proved the rest' if a['why']=='dominated' else 'needed byte put in front of the run', a['scan'] or 'no DFA scan')
for n in('byte','utf8','ub'):
    Q=pickle.load(open(D+'price_%s_N_NG.pkl'%n,'rb')); print(n,collections.Counter(kind(n,p) for p in {q[0] for q in Q}))
C=pickle.load(open(D+'corpus.pkl','rb'))
for c in('vm','fpf'):
    with ThreadPool(4) as t: r=[p for p in t.map(lambda p:p if (lambda x,y:x[0]==0 and x[1]!=y[1])(comp('N',c,p),comp('NG:G',c,p)) else None,C,8) if p]
    print(c,'movers',len(r),r[:4],flush=True)
