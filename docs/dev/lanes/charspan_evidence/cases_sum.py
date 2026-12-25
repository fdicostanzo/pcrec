"""cases.txt -> totals, the rows that differ, and the least matched pattern"""
import sys
pat=None;tot=0;D={};M={};L=[]
for l in open(sys.argv[1]):
    if l[:1].isalpha():pat=l.split('\t')[1];L.append(pat);continue
    f=l.split()
    if len(f)>8 and f[0] in('legal','broken'):
        tot+=int(f[2]) if not f[1].startswith('today') else 0;M[pat]=M.get(pat,0)+(int(f[4]) if f[1].startswith('today') else 0)
        if int(f[-1]) or int(f[-3]):D.setdefault((pat,f[0]),[]).append((f[1],'libpcre2 '+f[-3],'today '+f[-1]))
print(len(L),'patterns',tot,'calls of the new form');print('fewest matches:',sorted((v,k) for k,v in M.items())[:6])
for k,v in D.items():print(k,v)
