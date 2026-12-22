"""rowshape.py: growth per row of SPAN's table AND per scan shape. Loads of one search at 2, 4, 8 KiB, today's C (N) against the final prototype (S). New growth: S above x4.4 where N is not."""
import sys,os,re,random,collections; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path.insert(0,Z); import growk
from concurrent.futures import ThreadPoolExecutor
D=dict(PROTO_PAIR='2',PROTO_DENY='1'); S=dict(PROTO_PAIR='2',PROTO_R8='2',PROTO_KEEP='1'); S4=dict(PROTO_PAIR='0'); P=Z+'P/build/pcrec'; B4='/var/tmp/pcrec-pcrec/scratch/crit-looklocdes2-design/bin/pcrec.S4'
T={'user=':b'user=','key=':b'key=ab ','id:':b'id: ','foo':b'foo ','qz':b'qzhost ','ab':b'ab ','a':b'aab','foobar':b'foobar ','é':'é e'.encode(),'item ':b'item done ','clé=':'clé=a '.encode()}
MID=[('.*',''),('([^;]*)',''),('[a-z ]*',''),('(\\w*)-?','\\1')]; HD=['','host','e','on','h','x']; NB=['d','h',',','host=','q','']; END={'ordinary':['',';?'],'attempt':['(?:$|^)','(?:$|\\A)','(?m:$|^)','(?:;|^)']}
q=random.Random(1270); pats=[]
for lb in T:
    for sh in END:
        for _ in range(26):
            m,bk=q.choice(MID); pats.append((f'(?<={lb}){q.choice(HD)}{m}{q.choice(NB)}{q.choice(END[sh])}{bk}',lb))
named=[('(?<=key=).*d(?:$|^)','key='),('(?<=key=)([^;]*)d(?:$|^)','key='),('(?<=key=).*d(?m:$|^)','key='),('(?m)(?<=key=)[^;]*d\\s^','key='),('(?<=key=).*d(?:$|\\A)','key='),('(?<=user=)(.*)host=\\1','user='),('(?<=item )done[a-z ]*;','item '),('(?<=key=)[a-z]+[^#]*d(?:$|^)','key=')]
pats=named+sorted(set(pats)-set(named))
def one(a):
    (p,lb),c=a; u=T[lb]; nb=[x for x in('host=','d',',','h','q') if x in p.split(')',1)[1]]
    tx=[(b'',u,b''),((nb[0] if nb else 'd').encode()+b' ',u,b''),(b'',u,(nb[0] if nb else 'd').encode())]
    try:
        r={}
        for k,(b,e) in dict(N=(P,D),S=(P,S),R=(B4,{})).items():
            if k=='R' and c in('ub','ubfpf'): pass
            r[k]=growk.loads(b,c,e,p,tx)
            if r[k][1] is None: return a,None
        return a,r
    except Exception as x: return a,None
J=[(p,c) for p in pats for c in('byte','vm','fpf')]+[(p,'ub') for p in pats if p[1] in('é','clé=','key=')]
q.shuffle(J); J=[(p,c) for p in named for c in('byte','vm','fpf','ub')]+J[:int(sys.argv[1])]
with ThreadPoolExecutor(4) as ex: R=[x for x in ex.map(one,J) if x[1]]
cell=collections.defaultdict(lambda:[0,0,0]); seen=set()
for (p,c),r in R:
    if (p,c) in seen: continue
    seen.add((p,c)); (row,en,sc),L=r['S']; f=lambda l:l[2]/max(l[0],1)
    sh={'byte':'default','ub':'default utf8','vm':'forced VM','fpf':'hybrid'}[c]+'/'+sc
    k=cell[row,sh]; k[0]+=1
    for i in range(3):
        ns=f(L[i])>4.4 and f(r['N'][1][i])<=4.4; no=f(r['R'][1][i])>4.4 and f(r['N'][1][i])<=4.4; k[1]+=ns; k[2]+=no
        if ns: print('NEW GROWTH',p[0],c,row,L[i],r['N'][1][i])
print('patterns x settings',len(seen),'texts each 3')
print('%-15s %-28s patterns  new growth now  with rev 2'%('row','setting/scan')); 
for k,v in sorted(cell.items()): print('%-15s %-28s %d  %d  %d'%(k[0],k[1],*v))
