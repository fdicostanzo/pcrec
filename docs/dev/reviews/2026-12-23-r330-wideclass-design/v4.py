from v import *
for p in (r'\b\p{L}{1,40}\b\p{P}',r'\p{Greek}{0,12}\p{Greek}*'):
    for t in ("-2","0","1","2"): show("today t"+t,p,["--tune="+t],None,TODAY); show("step t"+t,p,["--tune="+t],D)
s,e=compile_c(PROTO,r'\p{L}{2,30}@',[],{**D,"WC_NOYIELD":"1"}); print([st(s,n) for n in ("DFA_SCAN","REQ_HANDOFF","DFA_PREFILTER","REQ_WHY")], b'handoff_position -=' in s)
