"""every figure of the owner's question, on S (corrected KEEP, PAIR at 2, SPAN rev 5)"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
src=open('/home/pcrec/projects/pcrec/worktrees/looklocdes5/docs/dev/lanes/looklocdes3_evidence/pair.py').read(); g_={'re':re}; exec(src[src.index('def scanset'):src.index('def exe')],g_); scanset=g_['scanset']
def share(f,s): d=open(f,'rb').read(); return 100*sum(d.count(bytes([x])) for x in s)/len(d) if s else 100.
O=[(p,f) for n in('MAIN','PHRASE') for p,f,_ in pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/pair2_%s.pkl'%n,'rb'))]
RR=lambda y,x:max(y,1e-3)/max(x,1e-3)
ARMS=[('N','utf8'),('N','ub'),('P','ub'),('K','ub'),('PK','ub'),('SK','ub')]
with ThreadPool(4) as t: Q=t.map(lambda x:(x,[cost(a,c,x[0],x[1]) for a,c in ARMS]),O,4)
print('660: answers differ',sum(len({v[1] for v in q[1]})>1 for q in Q))
for i,l in((1,'table'),(2,'table+price'),(3,'table+KEEP'),(4,'table+price+KEEP'),(5,'all units')):
    r=[RR(q[1][i][0],q[1][0][0]) for q in Q]; print('  %-18s slower %d faster %d mean x%.3f worst x%.2f'%(l,sum(x>1.05 for x in r),sum(x<.95 for x in r),gm(r),max(r)))
K=collections.defaultdict(list)
for q in Q:
    r=RR(q[1][5][0],q[1][0][0])
    if r<=1.05: continue
    p,f=q[0]; a,z=scanset(comp('N','utf8',p)[1]),scanset(comp('SK','ub',p)[1]); o,n=share(f,a),share(f,z)
    K['same' if a==z else 'commoner' if n>o else 'pair' if len(z)>len(a) else 'none'].append((round(r,2),p,f[-5:],round(o,2),round(n,2)))
for k,v in K.items(): v.sort(reverse=True); print('  losing:',k,len(v),v[:2] if k in('commoner','pair') else v)
pickle.dump(dict(K),open(D+'q5_K.pkl','wb'))
print('hallábamo',[round(cost(a,c,'(?i)hallábamo','/var/tmp/pcrec-pcrec/scratch/looklocdes3/t/es')[0],3) for a,c in ARMS],st(comp('N','utf8','(?i)hallábamo'))['mc'],st(comp('SK','ub','(?i)hallábamo'))['mc'],flush=True)
F3=['a_english','a_csource','a_apache']; F=F3+['d_synthlog','json','s_byte_keyvalue','s_byte_randprint']
m=movers('K','PK','byte',C)
with ThreadPool(4) as t: q=t.map(lambda x:(x,rat(cost('PK','byte',x[0],T+x[1])[0],cost('K','byte',x[0],T+x[1])[0])),[(p,f) for p in m for f in F3])
r=[x[1] for x in q]; print('PAIR byte movers',len(m),'cells',len(r),'faster',sum(x<.95 for x in r),'slower',sum(x>1.05 for x in r),'worst x%.2f mean x%.2f'%(max(r),gm(r)),'ub movers',len(movers('K','PK','ub',C)),'utf8 no rates',len(movers('K','PK','utf8',C)),flush=True)
p='(?<=Content-Length: )\\d'
for c in('byte','ub'):
    print(p,c,'real',{f:round(cost('SK',c,p,T+f)[0]/cost('PK',c,p,T+f)[0],3) for f in F},'near miss',{u.decode():round(ins('SK',c,p,u)[0]/ins('PK',c,p,u)[0],3) for u in(b'Content-Length: ~',b'Content-Length: ',b'Content-Length: x\n')},st(comp('PK',c,p))['mc'],st(comp('SK',c,p))['mc'])
p='(?<=[=:] )host'
for c in('byte','ub'): print(p,c,'SK same C as today',comp('SK',c,p)[1]==comp('PK',c,p)[1],'rev 4 text: ',{f:round(cost('S4',c,p,T+f)[0]/cost('PK',c,p,T+f)[0],3) for f in F},'crafted',round(ins('S4',c,p,b'= hosx')[0]/ins('PK',c,p,b'= hosx')[0],3),flush=True)
print('text of only the new byte'); 
for c,p,u in(('byte','(?<=key=)[a-z]+',b'='),('byte','((?<=qz)e)\\1',b'z'),('ub','(?<=é)e',b'\xc3'),('byte','(?<=ab)c',b'b'),('byte','(?<=item )done',b'm')): print('  ',c,p,u,round(ins('SK',c,p,u)[0]/ins('PK',c,p,u)[0],1),st(comp('SK',c,p))['mc'])
u='é~'.encode(); print('   ub é on Ã-lead only',round(ins('SK','ub','(?<=é)e',b'\xc3\xa9')[0]/ins('N','utf8','(?<=é)e',b'\xc3\xa9')[0],1))
w=['(?<="%s": %s)%s'%x for x in(('kind','"','compile'),('engine','"','vm'),('name','"','a'),('id','','\\d+'),('type','"','error'),('status','"','ok'),('pattern','"','foo'),('ok','','true'))]
print('JSON lookbehinds',[(p,round(cost('SK','byte',p,T+'json')[0]/cost('PK','byte',p,T+'json')[0],2)) for p in w],flush=True)
print('comma'); p='(?<=key=)[a-z ]*,'
for a,c in(('N','byte'),('K','byte'),('N','utf8'),('N','ub'),('P','ub'),('PK','ub'),('SK','ub')): print('  ',a,c,round(ins(a,c,p,b'key=on ')[0]*(1<<20)/1e6,2),'M; /byte',round(ins(a,c,p,b'key=on ')[0],3))
p='(?<=key=)[a-z]+[^#]*d(?:$|^)'
for a in('N','K','SK'):
    for tl in(b'',b'#d'): print('   64 KiB',a,tl,round(ins(a,'byte',p,b'key=ab ',tl,65536,1)[0]*65536/1e6,2),'M',flush=True)
sys.path.insert(0,R+'KPRICE'); P=open(R+'KPRICE/pop.py').read(); P=eval(P[P.index("r'''"):P.index("'''",P.index("r'''")+4)+3]).strip().split('\n')
for c in('byte','ub'):
    m=movers('N','K',c,P); print('ordinary patterns',len(P),c,'moved',len(m))
    for drv in('fa.c','fl.c'):
        with ThreadPool(4) as t: q=t.map(lambda x:(x,cost('N',c,x[0],T+x[1],drv),cost('K',c,x[0],T+x[1],drv)),[(p,f) for p in m for f in F],2)
        r=sorted((z[2][0]/z[1][0],z[0]) for z in q); print('  ',drv,'cells',len(r),'mean x%.3f worst'%gm([x[0] for x in r]),[(round(a,2),z) for a,z in r[::-1][:3]],'answers differ',sum(z[1][1]!=z[2][1] for z in q),'slower',sum(a>1.05 for a,_ in r),'faster',sum(a<.95 for a,_ in r),flush=True)
print('limit: foo\\d*, on a..a,', round(cost('K','byte','foo\\d*,',T+'z_a_comma')[0]/cost('N','byte','foo\\d*,',T+'z_a_comma')[0],3))
sc=open(R+'KPRICE/score.py').read(); MIN=eval(sc[sc.index('MIN={')+4:sc.index('\nW=[]')]); o=[]
for p,x in MIN.items():
    if p not in movers('N','K','byte',[p]): continue
    for k,y in(('dense',x+'\n'),('spaced',x+'\n'+'mnopr uvw 3\n'*4)):
        f=D+'tmp/q_'+hashlib.sha256(y.encode()).hexdigest()[:12]; open(f,'wb').write(y.encode()*(65536//len(y))); o.append((cost('K','byte',p,f)[0]/cost('N','byte',p,f)[0],k,p))
for k in('dense','spaced'): v=[x for x in o if x[1]==k]; print('  ',k,len(v),'mean x%.3f worst'%gm([x[0] for x in v]),max(v))
m=movers('N','K','byte',C)
for f in F: print('   corpus movers',f,'raw mean x%.4f'%gm([cost('K','byte',p,T+f)[0]/cost('N','byte',p,T+f)[0] for p in m]))
