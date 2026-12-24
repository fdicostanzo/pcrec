from v import *
A="ka to mi su re no ha li pe do ga fu".split(); B="ran tel bos nim kur dag wef zot pil cem hux vab".split()
exec(open("/var/tmp/pcrec-pcrec/scratch/crit-wideclass-design/readiness/cap.py").read().split('for n in')[0].split("\n",0)[0]) if False else None
C="ing ed er ly ous al ist ism ize ful ant ary".split(); ws=[a+b+c for a in A for b in B for c in C]+[a+b+c for a in A for b in B for c in ("oxy","unt","eck")]
p=r'\b(?:%s)\b'%'|'.join(ws[:1850])
print("== READY-4")
for t,pc,x,e in (("today",TODAY,[],None),("S14F",PROTO,[],{"WC_S14F":"1"}),("today refuse",TODAY,["--size-cap=refuse"],None),("S14F refuse",PROTO,["--size-cap=refuse"],{"WC_S14F":"1"})): show(t,p,["--ucp"]+x,e,pc)
print("== K-form equality: declined attempt vs K-form from the start (and vs today)")
sc=[r'\p{sc:Greek}',r'\p{sc:Cyrillic}',r'\p{sc:Arabic}',r'\p{sc:Hebrew}',r'\p{sc:Thai}',r'\p{sc:Han}',r'\p{sc:Armenian}',r'\p{sc:Georgian}',r'\p{sc:Devanagari}',r'\p{Lu}']
L=["".join(sc),"абвгдежзи"+r'\p{L}',"".join(sc[:9])+r'\p{L}+@',r'\p{L}(?:%s)'%'|'.join(ws[:1728]),r'(?:%s)?x+'%''.join(sc)+r'\p{L}+$',r'\p{L}(?:%s)\s+\p{Lu}'%'|'.join(ws[:1500]),r'^a|(?:%s)\p{L}$'%''.join(sc),r'(?:%s)|\d{3}-\p{Lu}'%''.join(sc)]
for q in L:
  for x in ([],["--ucp"],["--tune=-2"],["--engine=dfa"]):
    a,e=compile_c(PROTO,q,x,{**D}); b,e2=compile_c(PROTO,q,x,{**D,"WC_KFORM":"1"}); c,_=compile_c(TODAY,q,x)
    print(q[:24],x,"declined" if "WC-DECLINE" in e else "-", None if a is None else len(a), "eq kform",a==b,"eq today",a==c)
