#!/usr/bin/env python3
"""hits.py : gcc -O2 on every artifact of the census with the shape and 14 switches or more, one at a time, 6 s limit"""
import re,subprocess,time
S='/var/tmp/pcrec-pcrec/scratch/gcchang/'; n=0; T=[]
for l in open(S+'census.log'):
    m=re.match(r'(\d+) (\d+) (\d+) (-e utf8|-) (.*)',l)
    if not m or int(m[2])<14: continue
    t0=time.time()
    try: r=subprocess.run(['gcc','-w','-std=gnu11','-O2','-c','-o',S+'h.o',S+f'hits/{m[1]}.c'],timeout=6,capture_output=True,text=True); rc=r.returncode
    except subprocess.TimeoutExpired: rc='HANG'
    dt=time.time()-t0; T.append((dt,rc,int(m[2]),m[4],m[5]))
T.sort(key=lambda x:-x[0]); print('compiled',len(T),'hang',sum(t[1]=='HANG' for t in T),'errors',sum(t[1] not in (0,'HANG') for t in T),'sum %.0f s'%sum(t[0] for t in T))
for t in T[:10]: print('%.2f'%t[0],*t[1:])
