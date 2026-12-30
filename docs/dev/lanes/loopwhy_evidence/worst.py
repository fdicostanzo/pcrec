import sys,collections
exec(open('/var/tmp/pcrec-pcrec/scratch/loopwhy/an.py').read().split("arms=[]")[0].replace("print(","(lambda *a:0)("))
a,t=sys.argv[2],sys.argv[3];lo=int(sys.argv[4]) if len(sys.argv)>4 else 40
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/loopwhy/tm')
P={}
for l in open('/var/tmp/pcrec-pcrec/scratch/loopwhy/tm/u2time_pop.tsv',encoding='latin-1'):
    f=l.rstrip('\n').split('\t');P[f[0]]=(f[3],f[-1])
r=sorted(((M[i,t,a][0]/M[i,t,'O'][0],i) for i,u,b in M if u==t and b==a),reverse=True)
for x,i in r[:lo]+r[-8:]:
    o,n=M[i,t,'O'],M[i,t,a];per=[min([z[0] for z,k in V[i,t,q] if k%4==w] or [0]) for q in('O',a) for w in range(4)]
    print('%.2f %-7s O %.2fcy %.1fi %.2fj %.3fm | %s %.2fcy %.1fi %.2fj %.3fm |'%(x,i,*o,a,*n),' '.join('%.2f'%p for p in per),P.get(i))
