"""sw.py: TABLE's switch on the stand-ins: (1) with it, C under -e utf8 equals N's over the corpus; (2) identity, not name; (3) the note."""
import sys,re,os,subprocess; sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/')
from corp import *; from concurrent.futures import ThreadPoolExecutor
E=dict(os.environ,PROTO_NODEF='1'); d=S+'sw'; os.makedirs(d,exist_ok=True)
b=open(S+'an/u8flat.rxt').read(); open(d+'/default.rxt','w').write(b.replace('analysis u8flat','analysis default',1))
t=open(S+'N/src/findings/default.rxt').read(); i=t.index('\nanalysis default'); open(d+'/byteonly.rxt','w').write(t[i+1:].replace('analysis default','analysis byteonly',1))
f=lambda r:(re.findall(rb'define RX_FINDINGS "([^"]*)"',r[1]) or [b'-'])[0].decode()+(' NOTE '+r[2].decode()[:110].strip() if r[2] else '')
for t in('TBa','TBb'):
    B=S+t+'/build/pcrec'
    with ThreadPoolExecutor(3) as ex: r=list(ex.map(lambda p:comp(B,CFG['utf8'],p,['-o','-'],E)[:2]==comp(S+'N/build/pcrec',CFG['utf8'],p,['-o','-'])[:2],corpus()))
    print(t,'switch, utf8: patterns',len(r),'differ from N',r.count(False))
    for n,a in(('plain',[]),('own default.rxt',['-I',d,'--analysis','default']),('store default by name',['--analysis','default']),('weblog',['--analysis','weblog']),('byte-only bundle',['-I',d,'--analysis','byteonly'])):
        print('  ',n,'| no switch:',f(comp(B,CFG['utf8']+a,'(?<=é)e',['-o','-'])),'| switch:',f(comp(B,CFG['utf8']+a,'(?<=é)e',['-o','-'],E)))
