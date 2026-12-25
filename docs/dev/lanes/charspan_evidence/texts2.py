"""the second text set: no word lists. every character drawn at random; word lengths flat 1..12. plus one natural text (this repository's journal). usage: texts2.py OUTDIR JOURNAL"""
import sys,random,os
r=random.Random(77);O=sys.argv[1];os.makedirs(O,exist_ok=True)
rg=lambda a,b:[chr(c) for c in range(a,b+1) if chr(c).isalpha()]
A=rg(65,122);RU=rg(0x410,0x44f);GR=rg(0x391,0x3c9);TH=rg(0xe01,0xe2e);HA=rg(0x4e00,0x9fa5);AR=rg(0x621,0x64a);GO=rg(0x10330,0x10340);LA=rg(0xc0,0x17f);HE=rg(0x5d0,0x5ea)
SETS={'r_ascii':[A],'r_cyrillic':[RU],'r_thai':[TH],'r_han':[HA],'r_wordmix':[A,RU,GR,TH,HA,AR,LA],'r_charmix':None,'r_astral':[GO,A]}
for k,v in SETS.items():
    b=bytearray()
    while len(b)<262144:
        s=r.choice(v) if v else None
        w=''.join(r.choice(s if s else r.choice([A,RU,GR,TH,HA,AR,LA,HE])) for _ in range(r.randint(1,12)))
        b+=(w+r.choice([' ']*12+[', ','. ','? ',' 12 ','@','-','\n'])).encode()
    open(f'{O}/{k}','wb').write(bytes(b).decode('utf8','ignore').encode())
open(O+'/natural','wb').write(open(sys.argv[2],'rb').read(262144).decode('utf8','ignore').encode())
