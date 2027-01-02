#!/usr/bin/env python3
"""dens.py LABELS D ENTRY SEEDS : the repro with D random jumps per label (ENTRY: how many labels the start jumps to); slowest of SEEDS, 6 s limit"""
import sys,random,subprocess,time
h,d,e,m=map(int,sys.argv[1:5]); F='/var/tmp/pcrec-pcrec/scratch/gcchang/dens.c'; ts=[]
for s in range(m):
    r=random.Random(s); J=lambda k: '  switch (next ()) {'+' '.join(f'case {j}: goto l{x};' for j,x in enumerate(r.sample(range(h),k)))+'}\n  return x;\n'
    t='int next (void);\nint f (void)\n{\n  int x = 1;\n'+J(e)+''.join(f'l{i}:\n'+('  x = 2;\n' if i==h-1 else '')+J(d) for i in range(h))+'}\n'
    open(F,'w').write(t); a=time.time()
    try: subprocess.run(['gcc','-O2','-S','-o','/dev/null',F],timeout=6,check=True)
    except subprocess.TimeoutExpired: pass
    ts.append(round(time.time()-a,2))
print(f'{h} labels, {d} jumps each, start to {e}:',sorted(ts,reverse=True))
