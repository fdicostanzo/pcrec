"""regime.py: TABLE by regime (F6, F8): instructions/byte, find-all, no table / (a) / (b), tree N -e utf8. Texts: real files, key=value, random, and texts dense in one byte."""
import sys,random,unicodedata; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; sys.path.insert(0,X); sys.dont_write_bytecode=True
import tables as T, spanreg as G
P=['(?<=é)e','(?<=é)x','café','Straße','@é','日本語','Москва','(?i)москва','ตลาด','x86_64',r'\bcat\b','status=failed','foo[a-z]+bar',r'\d+ms','error']
s=G.texts(); q=random.Random(1221)
ts={k:s[k] for k in('english','csource','apache','keyvalue','randprint')}
for l in('fr','de','ru','ja','th'): ts[l]=T.cvdraw(l)[0]
A=[chr(c) for c in range(0x20,0x110000) if unicodedata.category(chr(c)) not in('Cn','Cs','Co','Cc')]; ts['randutf8']=''.join(q.choice(A) for _ in range(1<<16)).encode()
ch=lambda b:bytes([b]) if b<128 else b'\xc3'+bytes([b]) if b<0xc0 else bytes([b,0xa9]) if b<0xe0 else bytes([b,0xa0 if b==0xe0 else 0x90,0x90]) if b<0xf0 else bytes([b,0x90,0x90,0x90])
o=open(X+'regime.tsv','w'); bad=0; dn={'a':[],'b':[]}; do={'a':[],'b':[]}
for p in P:
    E={a:T.exe(p,a) for a in('none','a','b')}; fb={a:[int(m) for m in E[a][1][:1]] for a in E}; tt=dict(ts)
    for a in E:
        if fb[a]: tt['dense-%02X'%fb[a][0]]=(ch(fb[a][0])+b'~')*(1<<16)
    print('\n%-14s searches %s'%(p,' '.join('%s:%s'%(a,'%02X'%fb[a][0] if fb[a] else '-') for a in E)))
    for t,b in tt.items():
        f=X+'t/r_%s'%t; open(f,'wb').write(b); c={a:T.cost(E[a][0],f+'_'+str(len(b)) if 0 else f,len(b)) for a in E}; bad+=len({v[1] for v in c.values()})!=1
        T.base.clear() if t.startswith('dense') else None
        v=[c[a][0] for a in('none','a','b')]; print('   %-10s none %.4f  (a) x%.2f  (b) x%.2f'%(t,v[0],v[1]/v[0],v[2]/v[0])); print(p,t,*['%.4f'%x for x in v],sep='\t',file=o)
print('answers differ',bad)
