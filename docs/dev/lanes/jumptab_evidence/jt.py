"""jumptab: today's emitted C with ONLY its DFA loops replaced (search forward, search reverse, and the match-here entry's own). The machine (states, byte classes, accepts), the first search, the
length and needed-byte checks and the way the start is found are today's own text, so every form stands behind the same first search.
forms: code  each state is a label: its self-loop is an inner loop, then one `switch` on the byte class (charspan's cs.py, rep=code span=1)
       rows  the state is a row of one table, the same inner loop driven by a mask loaded for the state (cs.py, rep=row span=1)
       flat  the state is a row, no inner loop: the plain table walk
       count flat, counting machine steps and state changes (never timed)"""
import re,subprocess,os
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..')
NOEDGE='-fno-scan-edge'
class No(Exception):pass
def pcrec(p,nm,*x):
    r=subprocess.run([W+'/build/pcrec',*x,'--features','all','-p',nm,'-o','-','--pattern',p],capture_output=True,text=True)
    if r.returncode:raise No(r.stderr[-300:])
    return r.stdout
def close(s,i):
    d=0
    for j in range(i,len(s)):
        if s[j]=='{':d+=1
        elif s[j]=='}':
            d-=1
            if d==0:return j+1
    raise No('brace')
def J(v):return ','.join(map(str,v))
class M:
    """one machine read back from the emitted tables: cl[256], K, nx[state][class] (-1 dead), acc[state], start"""
    def __init__(m,c,nm,w):
        g=lambda x:[int(v) for v in re.findall(r'\d+',re.search(r'%s_%s_%s\[\d+\] = \{([^}]*)\}'%(nm,w,x),c)[1])]
        m.cl=g('byte_class');m.K=K=max(m.cl)+1;t=g('next_state')
        if '"premultiplied"' not in re.search(r'_DFA_TABLE .*',c)[0]:raise No('table form')
        m.n=len(t)//K;m.nx=[[-1 if x==65535 else x//K for x in t[i*K:i*K+K]] for i in range(m.n)]
        if any(x!=65535 and x%K for x in t):raise No('not premultiplied')
        e=re.search(r'%s_%s_accepts\(([^)]*)\)\s*\{ return (.*?); \}'%(nm,w),c)
        if 'accepting' in e[1]:a=g('is_accepting');m.acc=[a[i*K] for i in range(m.n)]
        else:
            x=re.sub(r'\(unsigned\)|(?<=\d)u','',e[2]).replace('&&',' and ').replace('||',' or ')
            m.acc=[int(bool(eval(x,{},{'s':i*K}))) for i in range(m.n)]
        m.w=w;s=int(re.search(r'%s_%s_state %s_state = (\d+);'%(nm,w,w),c)[1]);m.start=s//K
def loop(m,rep,rev,nm,block,bound,plant=False):
    """(tables, the text that replaces the loop)"""
    K=m.K;nx=[r[:] for r in m.nx];T=m.w[0].upper();o=[];tb=[]
    if plant:                                                # one live step on the shortest way from the start to an accept is cut
        seen={m.start:None};q=[m.start]
        for s in q:
            for a,x in enumerate(nx[s]):
                if x>=0 and x not in seen:seen[x]=(s,a);q.append(x)
        t=next((s for s in q if m.acc[s] and seen[s]),None)
        if t is None:raise No('no plant')
        s,a=seen[t];nx[s][a]=-1
    P='rewind_position' if rev else'scan_position';L='match_start_position' if rev else 'last_accept_position'
    cls=f'{nm}_{m.w}_byte_class'
    end=f'if({P}<={bound})goto {T}E;' if rev else f'if({P}>=subject_length)goto {T}E;'
    rd=f'{end} a={cls}[subject[{P}{"-1" if rev else ""}]];';go=f'{P}{"--" if rev else "++"};';hit=f'{L}={P};'
    ty,su=('unsigned','u') if K<=32 else('unsigned long long','ull')
    if K>64:raise No('classes')
    fr=f'if({L}==(size_t)-1) {{{block}}}' if block else ''
    selfl=[[a for a in range(K) if nx[i][a]==i and not(block and i==m.start)] for i in range(m.n)]
    mask=[sum(1<<a for a in v) for v in selfl]
    if rep=='code':
        o.append(f'{{ unsigned a; goto {T}{m.start};')
        for i in range(m.n):
            o.append(f' {T}{i}:; {hit if m.acc[i] else ""} {fr if i==m.start else ""}')
            if mask[i]:o.append(f'  for(;;){{ {rd} if(!({mask[i]}{su}>>a&1))break; {go}{hit if m.acc[i] else ""} }}')
            else:o.append('  '+rd)
            g={}
            for a in range(K):
                if a in selfl[i]:continue
                x=nx[i][a];g.setdefault(f'goto {T}E;' if x<0 else f'{go} goto {T}{x};',[]).append(a)
            o.append('  switch(a){'+' '.join(' '.join(f'case {a}:' for a in v)+' '+k for k,v in g.items())+' default:__builtin_unreachable();}')
        o.append(f'}} {T}E:;')
    else:
        t=[65535 if x<0 else x*K|m.acc[x]<<15 for r in nx for x in r]
        if m.n*K>=32767:raise No('rows')
        tb.append(f'static const unsigned short {nm}_{T}T[{len(t)}]={{{J(t)}}};')
        o.append(f'{{ unsigned a,x,st={m.start*K}; {hit if m.acc[m.start] else ""} for(;;){{')
        if fr:o.append(f' if(st=={m.start*K}&&{fr[3:]}'.replace('&&'+fr[3:],'&&'+fr[3:],1))
        o.append(' '+rd)
        if rep=='rows' and any(mask):
            z=lambda v:J([v[i//K] if i%K==0 else 0 for i in range(m.n*K)])
            tb.append(f'static const {ty} {nm}_{T}S[{m.n*K}]={{{z([str(v)+su for v in mask])}}};static const unsigned char {nm}_{T}A[{m.n*K}]={{{z(m.acc)}}};')
            o.append(f' {{ {ty} z={nm}_{T}S[st]; if(z>>a&1){{ do{{ {go} if({P}{"<="+bound if rev else ">=subject_length"})break; a={cls}[subject[{P}{"-1" if rev else ""}]]; }}while(z>>a&1); if({nm}_{T}A[st]){hit} {end} }} }}')
        cnt=f'{nm}_steps++; {nm}_changes+=(x&32767)!=st;' if rep=='count' else ''
        o.append(f' x={nm}_{T}T[st+a]; if(x==65535)goto {T}E; {go} {cnt} st=x&32767; if(x&32768){hit} }} }} {T}E:;')
    return '\n'.join(tb),'\n'.join(o)
def form(p,nm,rep,plant=None):
    """today's C for p under the name nm, with its loops in the form rep. plant: 'fwd', 'rev' or 'anc' (match-here), a fault"""
    st=lambda c:[re.findall(r'_%s "?([^"\n]*)'%k,c) for k in('DFA_SCAN','DFA_PREFILTER','DFA_PREFILTER_OFFSETS','DFA_START','DFA_MATCH','REQ_BYTE','REQ_RUN','REQ_WHY','REQ_HANDOFF')]
    c=pcrec(p,nm,NOEDGE)                       # today's scan edge jumps over states (a counted run), so the whole machine is read with it denied
    if st(c)!=st(pcrec(p,nm)):raise No('denying the edge moves something else')
    m=re.search(r'_DFA_SCAN "(.*?)"',c)
    if not m or m[1]!='unanchored':raise No('not the plain scan')
    i=c.index(f'\nint {nm}__search(const');e=close(c,c.index('{',i));f=c[i:e];F=M(c,nm,'forward');tabs=[]
    b=f.index('\n    for (;;) {\n');x=close(f,b);lp=f[b:x];hd=re.sub(r'\n    goto \w+_forward_scan_edge;[^\n]*','',f[:b]);block=None
    k=[z for z in re.finditer(r'if \(forward_state == (\d+) && last_accept_position == \(size_t\)-1\) \{',lp)]
    if len(k)>1:raise No('two fronts')
    if k:
        if int(k[0][1])!=F.start*F.K:raise No('front elsewhere')
        j=close(lp,k[0].start());block=lp[k[0].end():j-1]
        if 'goto' in block or 'forward_state' in block:raise No('front uses the state')
    t,l=loop(F,rep,False,nm,block,None,plant=='fwd');tabs.append(t);tail=f[x:];R=None
    if '\n        for (;;) {\n' in tail and f'{nm}_reverse_next_state' in c:
        R=M(c,nm,'reverse');b=tail.index('\n        for (;;) {\n');x=close(tail,b);bd=re.search(r'if \(rewind_position <= (\w+)\) break;',tail[b:x])[1]
        t,r=loop(R,rep,True,nm,None,bd,plant=='rev');tabs.append(t);tail=tail[:b]+'\n'+r+tail[x:]
    elif plant=='rev':raise No('no reverse')
    z=c[e:];b=z.index(f'\nptrdiff_t {nm}__match(const rx_ctx *ctx)\n{{');x=close(z,b);g=z[b:x];A=M(c,nm,'anchored')
    u=g.index('\n    for (;;) {\n');v=close(g,u);gh=re.sub(r'\n    goto \w+_anchored_scan_edge;[^\n]*','',g[:u])
    if 'anchored_state' in g[v:]:raise No('match-here tail')
    t,l2=loop(A,rep,False,nm,None,None,plant=='anc');tabs.append(t);c=c[:e]+z[:b]+gh+'\n'+l2+g[v:]+z[x:]
    ex=f'unsigned long {nm}_steps,{nm}_changes;\n' if rep=='count' else ''
    return ex+'\n'.join(tabs)+'\n'+c[:i]+hd+'\n'+l+tail+c[e:],F,R,block
