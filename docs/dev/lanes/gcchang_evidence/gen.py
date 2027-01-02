#!/usr/bin/env python3
"""gen6.py H [VAR] : H labels, each: one switch that can jump to every label.
VAR a (default): the last label may set x; first: the first one does; two: two do; enter: x = 2 on entry of the label;
par: x starts from a parameter; end: every switch has a default to one exit; none: nobody sets x; bool: x is 0/1"""
import sys
h=int(sys.argv[1]); v=(sys.argv+['a'])[2]
print('int next (void);\n\n#define JUMP \\\n  switch (next ()) \\\n    { \\')
for i in range(0,h,4): print('    '+' '.join(f'case {j}: goto l{j};' for j in range(i,min(h,i+4)))+' \\')
if v=='end': print('    default: goto end; \\')
print('    }\n\nint\nf (%s)\n{\n  int x = %s;\n  JUMP\n  return x;'%(('int a','a') if v=='par' else ('void','1' if v!='bool' else '0')))
for i in range(h):
    w={'first':i==0,'two':i>=h-2,'none':False}.get(v,i==h-1)
    s='JUMP'
    if w: s='if (next ()) x = %d; JUMP'%(1 if v=='bool' else 2+h-1-i)
    if w and v=='enter': s='x = 2; JUMP'
    print(f'l{i}: {s} return x;')
if v=='end': print('end: return x;')
print('}')
