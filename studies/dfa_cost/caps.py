#!/usr/bin/env python3
"""caps.py WORKTREE SCRATCH -- which limit binds first at default settings: word lists and nth-from-the-end."""
import re,subprocess,sys,random
W,S=sys.argv[1:3]
def words(n,seed=7):
  rng=random.Random(seed); s=[]
  while len(s)<n:
    w=''.join(rng.choice('etaoinshrdlucmfwypvbgkqjxz') for _ in range(rng.randint(4,9)))
    if w not in s: s.append(w)
  return '(?:'+'|'.join(s)+')'
for n,p in [(f'w{n}',words(n)) for n in (100,200,300,350,400,500,700,1000,1200)]+[('n%d'%n,'[ab]*a[ab]{%d}'%n) for n in (11,12,13)]:
  for eng in ('auto','dfa'):
    r=subprocess.run([W+'/build/pcrec','-p','rx','--no-captures','--engine='+eng,'-o',S+'/c.c','--pattern',p],capture_output=True,text=True,env={'PCREC_DFA_BUILD_TRACE':'1'})
    if r.returncode: print(n,eng,'REFUSED',r.stderr.splitlines()[-1][:200] if r.stderr.strip() else '');continue
    c=open(S+'/c.c').read(); st=dict(re.findall(r'#define RX_(\w+) (.*)',c))
    print(n,eng,len(c),'eng',st.get('ENGINE'),st.get('ENGINE_SEL'),st.get('ENGINE_WHY','')[:90],st.get('DFA_TABLE'),re.findall(r'(\w+)_next_state\[(\d+)\]',c)[:6])
