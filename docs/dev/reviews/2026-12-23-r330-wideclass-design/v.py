import sys,os,re; sys.dont_write_bytecode=True
E="/var/tmp/pcrec-pcrec/scratch/crit-wideclass-design/tree/docs/dev/lanes/wclassdesign_evidence"; sys.path.insert(0,E)
from wc_common import *
D={"WC_LINES":"20,20,60,250,0","WC_TRACE":"1"}; ONE={"WC_LINES":"1,1,1,1,1"}
st=lambda s,n:(re.search(rb'define RX_%s "?([^"\n]*)'%n.encode(),s) or [b'',b'-'])[1].decode()
def show(tag,p,ex=(),env=None,pc=PROTO):
    s,e=compile_c(pc,p,list(ex),env); w=re.findall(r"WC-FORM (\S+) cost=(\d+) sum=(\d+)",e)
    print("%-26s %-34s"%(tag,p[:34]),"REFUSED "+[l for l in e.splitlines() if not l.startswith("WC")][0][:110] if s is None else "%d B %s match=%s sel=%s"%(len(s),st(s,"DFA_SCAN"),st(s,"DFA_MATCH"),st(s,"ENGINE_SEL")),w[-1:] ); return s
if __name__=="__main__":
    print("== SIM-2")
    for p in (r'\p{L}{1,200}@',r'<\p{L}{1,300}>',r'\p{L}{1,100}@'):
        for t in ("0","2","-2"): show("today t"+t,p,["--tune="+t],None,TODAY); show("step t"+t,p,["--tune="+t],D)
        show("noyield",p,[],{**D,"WC_NOYIELD":"1"}); show("today nolm?",p,["-fno-landmark-walk"],D)
    print("== PREM-3")
    for p,x in ((r'\p{L}+@',[]),(r'\w+@',["--ucp"]),(r'\p{Greek}{2,}\p{Lu}{2,}:',[])):
        for t in ("-2","-1","0","1","2"): show("step t"+t,p,x+["--tune="+t],D)
    print("== READY-2")
    for p in (r'foo\b$a',r'x\b\w+y',r'\b\B'): show("today",p,["--ucp"],None,TODAY); show("proto no lever",p,["--ucp"],None)
    print("== READY-5"); show("today",r'(?<=x)[^\p{L}]?漢',[],None,TODAY); show("today ucp",r'(?<=x)[^\p{L}]?漢',["--ucp"],None,TODAY)
    print("== READY-10")
    for p in (r'\p{L}+$',r'\p{L}+\z'): show("noyield",p,[],{**D,"WC_NOYIELD":"1"}); show("yield",p,[],D)
    print("== SIM-5/6")
    for p in (r'\p{sc:Cyrillic}{1,60}',r'\p{Cyrillic}{1,20}',r'\p{Greek}.{0,6}\p{Greek}',r'\p{Greek}{1,975}@',r'\p{Lu}\p{L}{0,5}[;#]'): show("today",p,[],None,TODAY); show("step bal",p,[],D); show("step speed",p,["--tune=1"],D)
    print("== PREM-7/8"); show("today",r'\p{L}+$a',[],None,TODAY); show("step",r'\p{L}+$a',[],ONE); show("return",r'(?:\p{L}{1,50} ){3}',["--tune=2"],D)
