# Implements graph_form.md 5.4's closure rule FROM ITS TEXT, per-position fixed-length operands (WHOLE mode).
# "the product's step on byte c follows the union, over every re-casing c' of c, of the JOINT step on c'
#  (host and checkers together) ... Only open/file edges widen (own edges keep their set)"
# Two readings of how own edges take part in the joint step on c':
#  J1: every edge is tested on c' (own edges keep their set, but are tested on the re-cased byte)
#  J2: open edges tested on c', own edges tested on the original c
# Compared with GFF 8.1's and-edge-mark rules (a) left mark, (b) own on either side, and with the RULED
# flag-inside-and-side (case-flag-by-spelling 2026-11-30): /(?i)${A & A}/, A := /(?-i)ab/, AB FAILS.
import itertools, string
def rc(c): return {c.lower(), c.upper()}
def S(s):
    out=set()
    i=0
    while i < len(s):
        if i+2 < len(s) and s[i+1]=='-': out|=set(chr(x) for x in range(ord(s[i]),ord(s[i+2])+1)); i+=3
        elif s[i]=='.': out|=set(string.ascii_letters); i+=1
        else: out.add(s[i]); i+=1
    return out
def J(host, chk, w, mode):
    for i,c in enumerate(w):
        (hs,hm),(cs,cm)=host[i],chk[i]
        ok=False
        for c2 in rc(c):
            ht = c2 if (mode=='J1' or hm=='open') else c
            ct = c2 if (mode=='J1' or cm=='open') else c
            if ht in hs and ct in cs: ok=True
        if not ok: return False
    return True
def RULE(host, chk, w, rule):
    for i,c in enumerate(w):
        (hs,hm),(cs,cm)=host[i],chk[i]
        st=hs&cs
        mark = hm if rule=='a' else ('own' if 'own' in (hm,cm) else 'open')
        if not (c in st or (mark=='open' and rc(c)&st)): return False
    return True
cases=[
 ("ARCH r121 F1(ii) /(?i)${/ab/ & /(?-i)a./}/", [("a","open"),("b","open")], [("a","own"),(".","own")], "AB"),
 ("swapped /(?i)${/(?-i)a./ & /ab/}/", [("a","own"),(".","own")], [("a","open"),("b","open")], "AB"),
 ("GFF and-edge-mark /(?i)${/[a-z]x/ & /(?-i)[a-z]x/}/", [("a-z","open"),("x","open")], [("a-z","own"),("x","own")], "AX"),
 ("swapped /(?i)${/(?-i)[a-z]x/ & /[a-z]x/}/", [("a-z","own"),("x","own")], [("a-z","open"),("x","open")], "AX"),
 ("RULED flag-inside-and-side /(?i)${A & A}/ A=/(?-i)ab/ (must FAIL)", [("a","own"),("b","own")], [("a","own"),("b","own")], "AB"),
 ("open [a-z] & own [A-Za-z] on A", [("a-z","open")], [("A-Za-z","own")], "A"),
 ("RULED row3 /(?i)${/[a-z]x/ & /[A-Z]x/}/ ax (must FAIL)", [("a-z","open"),("x","open")], [("A-Z","open"),("X","open")], "ax"),
]
for name,h,c,w in cases:
    h=[(S(s),m) for s,m in h]; c=[(S(s),m) for s,m in c]
    print(f"{name:62s} {w}: J1={J(h,c,w,'J1')} J2={J(h,c,w,'J2')} rule(a)left={RULE(h,c,w,'a')} rule(b)either={RULE(h,c,w,'b')}")
