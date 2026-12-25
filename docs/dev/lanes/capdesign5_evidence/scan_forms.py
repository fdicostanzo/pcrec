import re,subprocess,os
S='/var/tmp/pcrec-pcrec/scratch/crit-u4d'; P=S+'/trial/build/pcrec'; D='/var/tmp/pcrec-pcrec/scratch/capdesign5'
src=open(S+'/cost.py').read(); L=src.split("L=r'''")[1].split("'''")[0]
pats=[l.split('\t')[0] for l in L.split('\n')]
rat={}
for l in open(S+'/cost.txt'):
    if l.startswith('nosplit'): continue
    p=l.split(' short ')[0]; rat[p]={k:float(v) for k,v in re.findall(r'(short|prose|digits|late|FAprose|FAdense) ([0-9.]+)\(',l)}
from collections import Counter
c=Counter();b=Counter()
for p in pats:
    if p not in rat: continue
    subprocess.run(['nice',P,'-p','rx','--features','all','-o',D+'/s.c','--pattern',p],env=dict(os.environ,CAPMODE='splitb',TIE='inline'),capture_output=True)
    s=re.search(r'define RX_DFA_SCAN "(.*)"',open(D+'/s.c').read())[1]
    c[s]+=1
    w=max(rat[p].values())
    if w>1.044: b[s]+=1
    if s=='cover': print('cover',p,'worst',w,'best',min(rat[p].values()))
print(c,b)
