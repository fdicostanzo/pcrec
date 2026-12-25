import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-u4d')
exec(open('/var/tmp/pcrec-pcrec/scratch/crit-u4d/thr.py').read().split('for pad')[0])
C='(?:(?:[a-c]x|[b-d]y){2,30}(?:[a-c]x|[b-d]y){2,30}){1,3}'
for n in (0,8,10,11,12,13,14,15,16):
  for t in ('(a)x*foo%s'%('[a-c][b-d]'*n)+C,):
    r=show(t); print(n,r[:4],r[2]-r[0],flush=True)
    if r[1]!=r[3]: mh.one(t)
