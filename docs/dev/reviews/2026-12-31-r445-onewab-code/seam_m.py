import ctypes,itertools,os,random,re,subprocess,sys,collections
D=os.path.dirname(os.path.abspath(__file__));A,B,C,N,X=1,2,4,8,16;ALL=31
FAIL,DONE=-1,-2
def READ(v): return -16-v
CH=b'ab,\nx'
def bit(c): return 1<<CH.index(c)
class St:
    def __init__(s,stay=0,sw=0,end=(DONE,0),end_nl=None,end_way=(),last_nl=None,writes=0,way=()):
        s.stay,s.sw,s.end,s.end_nl,s.end_way,s.last_nl,s.writes,s.way=stay,sw,end,end_nl,list(end_way),last_nl,writes,list(way)
# machine: dict(cmap,nread,lists,st,start) ; way=(set,to,w); op=(dst,kind,src,k)
REG,CONST,POS,START=0,1,2,3
def ser(m):
    o=list(m['cmap'])+[m['nread'],len(m['lists'])]
    for l in m['lists']:
        o.append(len(l)); [o.extend(x) for x in l]
    o.append(len(m['st']))
    for s in m['st']:
        o+=[s.stay,s.sw,*s.end,int(s.end_nl is not None),*(s.end_nl or (0,0)),len(s.end_way)]
        for w in s.end_way:o+=w
        o+=[int(s.last_nl is not None),*(s.last_nl or (0,0)),s.writes,len(s.way)]
        for w in s.way:o+=w
    o.append(len(m['start']))
    for wh,ways in m['start']:
        o+=[wh,len(ways)]
        for w in ways:o+=w
    return ' '.join(map(str,o))
class Undef(Exception): pass
def run(m,t,end,start,frm,hits=None):
    r=[-7,-7,-1]
    def ops(l,at):
        for d,k,s,c in m['lists'][l]:
            r[d]=(r[s]+c if k==REG else c if k==CONST else at+c if k==POS else start+c)
    def pick(ways,b):
        for w in ways:
            if w[0]&b: return w[1:]
        raise Undef
    p=start;tl=len(t);go=None
    if not m['start']: go=(FAIL,0)
    for i,(wh,ways) in enumerate(m['start']):
        if i==len(m['start'])-1 or (wh==0 and p==0) or (wh==1 and p==frm):
            if len(ways)>1:
                if p==0: raise Undef
                go=pick(ways,bit(t[p-1]))
            else: go=ways[0][1:]
            break
    ops(go[1],p);s=go[0];n=0
    while s>=0:
        n+=1
        if n>100: raise Undef
        q=m['st'][s];c=p
        while p<end and bit(t[p])&q.stay:p+=1
        if p>c: ops(q.sw,p)
        if p==end:
            if p==tl or (q.end_nl is None and not q.end_way): go=q.end
            elif q.end_nl is not None and p+1==tl and t[p]==10: go=q.end_nl
            elif q.end_way: go=pick(q.end_way,bit(t[p]))
            else: raise Undef
        elif q.last_nl is not None and p+1==tl and t[p]==10: p+=1;go=q.last_nl
        else:
            ops(q.writes,p);b=bit(t[p])
            go=pick(q.way,b);p+=1
        ops(go[1],p);s=go[0]
    return (0 if s==FAIL else 1 if s==DONE else 100+(-16-s)),r
def build(ms,tag,ty,checked=1,cc=()):
    p=subprocess.run([D+'/drv',ty,str(checked)],input=str(len(ms))+'\n'+'\n'.join(map(ser,ms)),capture_output=True,text=True)
    open(f'{D}/{tag}.c','w').write(p.stdout)
    if p.returncode: print('drv rc',p.returncode,p.stderr[-300:])
    ref={int(x.split()[1]):x for x in p.stderr.splitlines() if x.startswith('REFUSED')}
    g=subprocess.run(['gcc','-O1','-std=gnu11','-Wall','-Wextra','-Werror',*cc,'-shared','-fPIC','-o',f'{D}/{tag}.so',f'{D}/{tag}.c'],capture_output=True,text=True)
    if g.returncode: print('GCC',tag,g.stderr[:1500]); return None,ref
    return ctypes.CDLL(f'{D}/{tag}.so'),ref
def call(so,k,t,end,start,frm):
    o=(ctypes.c_long*3)();f=getattr(so,f'f{k}')
    f.argtypes=[ctypes.c_char_p]+[ctypes.c_long]*4+[ctypes.c_void_p]
    rc=f(t,end,len(t),start,frm,o);return rc,list(o)
