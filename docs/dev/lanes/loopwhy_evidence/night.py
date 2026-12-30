"""the function against today on the quiet night's figures (lane/u2time-x86 6ca3c31b9, gcc -O2): cells split by what changed"""
import collections,math
src=open('/var/tmp/pcrec-pcrec/scratch/loopwhy/anaq.py').read().split('# none text')[0];exec(src)
g=lambda x:math.exp(sum(map(math.log,x))/len(x))
def cls(o,n):
    dj=n[2]-o[2];dm=(n[3]-o[3])*15;di=n[1]-o[1]
    return 'jumps fall' if dj<-.1 else 'jumps rise' if dj>.1 else 'same jumps, fewer instructions' if di<-.1 else 'same jumps, more instructions' if di>.1 else 'same jumps, same instructions'
for grp,T in(('ordinary',('prose','log','source','records')),('no match',('none',)),('near misses',('near',))):
    C=collections.defaultdict(list)
    for (i,t,a),o in M.items():
        if a=='OLD' and t in T:n=M[i,t,'NEW'];C[cls(o,n)].append((n[0]/o[0],n[0]-o[0],n[2]-o[2],(n[3]-o[3])*1000))
    tot=sum(math.log(x[0]) for v in C.values() for x in v);N=sum(map(len,C.values()))
    print(grp,'cells',N,'mean %.3f'%math.exp(tot/N))
    for k,v in sorted(C.items()):
        print('  %-32s n %3d ratio %.2f  cycles a byte %+.2f  slower by over 5%% %3d  share of the net gain %3.0f%%  guesses missed per KB %+.1f'%(k,len(v),g([x[0] for x in v]),sum(x[1] for x in v)/len(v),sum(x[0]>1.05 for x in v),100*sum(math.log(x[0]) for x in v)/tot,sum(x[3] for x in v)/len(v)))
for (i,t,a),o in sorted(M.items()):
    if a=='OLD' and t in('prose','source','records') and i in('c0082','c0046'):n=M[i,t,'NEW'];print(R[i][-1],t,[round(x,4) for x in o],[round(x,4) for x in n])
