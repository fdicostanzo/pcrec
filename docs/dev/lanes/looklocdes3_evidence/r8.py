"""r8.py: SPAN's row 8 with its second half (today's text) against the price rule alone. env PROTO_PAIR=2; PROTO_R8 drops the second half."""
import sys,os,pickle; Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; sys.path.insert(0,Z); import keep,pair
from concurrent.futures import ThreadPoolExecutor
CI=[f'(?<={a}){b}{c}{d}' for a in('[ab]c','x[yz]','(?i:ab)','(?i:k)=','[=:] ','é','[éè]') for b in('host','e','(?i:key)','[0-9]','done') for c in('','\\w*','(\\w)\\1') for d in('',';','(?=x)')]+['(?:(?<=xw)a|(?<=yw)b)cd','(?<=ab|xyz)c','(?<=[àé]z)e']
for enc in('byte','ub'):
    def one(p):
        o={}
        for k,e in dict(deny=dict(PROTO_DENY='1',PROTO_PAIR='2'),half=dict(PROTO_PAIR='2'),price=dict(PROTO_PAIR='2',PROTO_R8='1'),old=dict(PROTO_PAIR='0')).items(): o[k]=keep.comp(enc,e,p)[0]
        return p,o
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,keep.C+CI))
    n=len(keep.C)
    for nm,Q in(('corpus',R[:n]),('chosen',R[n:])):
        d=[(p,o) for p,o in Q if o['half'] is not None and o['half']!=o['price']]
        print(enc,nm,'SPAN movers with both halves',sum(o['half']!=o['deny'] for p,o in Q),'price only',sum(o['price']!=o['deny'] for p,o in Q),'differ',len(d))
        for p,o in d:
            r=[]
            for f in ('s_byte_english','s_byte_csource','s_byte_apache','s_byte_keyvalue','s_byte_randprint'):
                F='/var/tmp/pcrec-pcrec/scratch/looklocdes2/t/'+f; sz=os.path.getsize(F); v=[]
                for k in('deny','price'): e=pair.exe(o[k]); v.append((pair.ins(e,F,2)[0]-pair.ins(e,F,0)[0])/2/sz)
                r.append('%.2f'%(max(v[1],1e-3)/max(v[0],1e-3)))
            print('   ',p,[sorted(map(hex,pair.scanset(o[k])))[:4] for k in('deny','price')],'price/today on 5 files',r)
