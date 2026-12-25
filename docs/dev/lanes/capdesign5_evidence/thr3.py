import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-u4d')
exec(open('/var/tmp/pcrec-pcrec/scratch/crit-u4d/thr.py').read().split('for pad')[0])
for n in range(0,40,2):
    p='(a)(?:(?:[a-c]x|[b-d]y){2,30}(?:[a-c]x|[b-d]y){2,30}){1,3}'+'[a-c][b-d]'*(n//2)+'z'
    r=show(p); print(n,r[:4],flush=True)
    if r[1]!=r[3]: print('DIFF',p); mh.one(p); break
