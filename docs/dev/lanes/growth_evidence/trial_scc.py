import re,sys
sys.setrecursionlimit(100000)
t=open(sys.argv[1]).read(); i=t.index('void rx__groups('); e=t.index('\n}\n',i); p=re.split(r'^(s\d+):\n',t[i:e],flags=re.M)[1:]
g={p[j]:[x for x in re.findall(r'goto (s\d+);',p[j+1])] for j in range(0,len(p),2)}
idx={};low={};st=[];on=set();out=[]
def f(v):
    idx[v]=low[v]=len(idx); st.append(v); on.add(v)
    for w in g[v]:
        if w not in idx: f(w); low[v]=min(low[v],low[w])
        elif w in on: low[v]=min(low[v],idx[w])
    if low[v]==idx[v]:
        c=0
        while True:
            w=st.pop(); on.discard(w); c+=1
            if w==v: break
        out.append(c)
for v in g:
    if v not in idx: f(v)
print('states',len(g),'groups that can return to each other, largest:',sorted(out)[-3:])
