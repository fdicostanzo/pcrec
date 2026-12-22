"""fin.py: the final SPAN (price rule both sides, row 8 over findable positions, kept test) against its switch, over the corpus: movers by row, cost on files, growth."""
import sys,os,re,pickle,math,collections; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path.insert(0,Z); import keep,pair,growk
from concurrent.futures import ThreadPoolExecutor
g=lambda v:math.exp(sum(map(math.log,v))/len(v)) if v else 0
D=dict(PROTO_PAIR='2',PROTO_DENY='1'); S=dict(PROTO_PAIR='2',PROTO_R8='2',PROTO_KEEP='1'); OLD={}
X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/'; F=[X+'s_byte_'+f for f in 'english csource apache keyvalue randprint random'.split()]+[X+'d_synthlog',Z+'t/json']
EV=['(?<=status=)failed','(?<=key=)[a-z]+','(?<=item )done','(?<=Content-Length: )\\d','(?<=user=)root','(?<=price: )\\d+','(?<=@)\\w+','(?<=foo)bar','(?<=")error','(?<=\\$)\\d+','(?<=id=)[0-9]+','(?<=: )true','(?<=, )and','(?<=<b>)[^<]+','(?<=level=)warn']
out={}
for enc in('byte','ub'):
    def one(p):
        n,_=keep.comp(enc,D,p); s,e=keep.comp(enc,S,p); o,eo=keep.comp(enc,OLD,p); d0,_=keep.comp(enc,dict(PROTO_DENY='1'),p)
        rw=lambda e:(re.findall(rb'PROTO row (\S+)',e) or [b'-'])[-1].decode()
        return p,n,s,rw(e),o is not None and o!=d0,rw(eo),b'PROTO keep' in e
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,keep.C+EV))
    m=[r for r in R if r[1] is not None and r[1]!=r[2]]; c=m[:]; cor=[r for r in m if r[0] not in EV]
    print(enc,'corpus movers',len(cor),collections.Counter(r[3] for r in cor),'rev2 movers',sum(r[4] for r in R[:len(keep.C)]),'gained',[r[0] for r in R[:len(keep.C)] if r[1]!=r[2] and not r[4]],'lost',[r[0] for r in R[:len(keep.C)] if r[1]==r[2] and r[4]],'kept test',sum(r[6] for r in R))
    out[enc]=[r[0] for r in m]
    G=[f for f in F if enc=='byte' or not f.endswith('_random')]
    def cost(r):
        E=[pair.exe(r[1]),pair.exe(r[2])]; o=[]
        for f in G:
            n=os.path.getsize(f); v=[]; 
            for e in E: z=pair.ins(e,f,0)[0]; x,t=pair.ins(e,f,2); v.append(((x-z)/2/n,t))
            o.append((v[1][0]/max(v[0][0],1e-9),v[0][1]==v[1][1],v[0][0],v[1][0]))
        return r[0],o
    with ThreadPoolExecutor(4) as ex: O=list(ex.map(cost,m))
    print(' answers differ',sum(not x[1] for _,o in O for x in o))
    for i,f in enumerate(G):
        v=[(o[i][0],p) for p,o in O if o[i][2]>=.001]; q=[x for x,_ in v]
        print('  %-16s n %d gain %d lose %d mean x%.2f worst %s'%(f.split('/')[-1],len(q),sum(x<.95 for x in q),sum(x>1.05 for x in q),g(q),sorted(v)[-1:]))
    pickle.dump(O,open(Z+'fin_%s.pkl'%enc,'wb'))
pickle.dump(out,open(Z+'fin_movers.pkl','wb'))
