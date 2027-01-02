import subprocess,sys,re,resource
P,T=sys.argv[1:3]
def gcc(f,opt='-O2'):
    a=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    try: rc=subprocess.run(['nice','-n','19','gcc','-w','-std=gnu11',opt,'-c','-o',T+'/x.o',f],timeout=10,capture_output=True,text=True)
    except subprocess.TimeoutExpired: return '>10 s',''
    b=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    if rc.returncode: return 'ERR '+rc.stderr[:200],''
    s=subprocess.run(['size',T+'/x.o'],capture_output=True,text=True).stdout.split('\n')[1].split()[0]
    return '%.2f s'%(b-a),s
def emit(p,enc=('-e','utf8')):
    f=T+'/p.c'; r=subprocess.run([P,'-p','rx',*enc,'--features','all','-o',f,'--pattern',p],capture_output=True,text=True,timeout=20)
    return None if r.returncode else open(f).read()
W='error|warning|fatal|panic|timeout|refused|denied|failed|abort|crash'.split('|')
U='ошибка|сбой|отказ|паника|тревога|запрет|авария|предел'.split('|')
print('## threshold')
for sh in ('^.*?(?:%s)\\z|^(?:failed)','^.*?(?:%s)\\z','^.*(?:%s)$','^.*(?:%s)\\Z|^ok'):
  for un,ws in (('latin',W),('cyr',U)):
    for n in (3,4,5,6,8):
      t=emit(sh%'|'.join(ws[:n]))
      if not t: print(sh,un,n,'refused'); continue
      open(T+'/q.c','w').write(t); r=gcc(T+'/q.c'); print(sh,un,n,'switches',t.count('switch ('),'free',len(re.findall(r'\n    last = at;',t)),'table',t.count('goto *'),*r)
      if r[0]=='>10 s': break
def sub(t,a,b,c=1):
    assert t.count(a)>=1,(a,t.count(a)); return t.replace(a,b)
I='size_t at = start, last = (size_t)-1;'; Q='last != (size_t)-1'
def walk(t):
    i=t.index(I); j=t.index('\ndone:',i); return i,j
def totable(t):
    # every switch of the walk as a goto through a table of label addresses
    i,j=walk(t); n=1+max(map(int,re.findall(r'case (\d+):',t[i:j])))
    def f(m):
        d=re.search(r'default: goto (\w+);',m[2])[1]; to=[d]*n
        for l in re.findall(r'((?:case \d+: ?)+)goto (\w+);',m[2]):
            for c in re.findall(r'\d+',l[0]): to[int(c)]=l[1]
        if re.search(r'\{[^}]*last',m[2]): return m[0]
        return '{ static const void *const to[%d] = {%s}; goto *to[%s]; }'%(n,','.join('&&'+x for x in to),m[1])
    return t[:i]+re.sub(r'switch \((.*?)\) \{\n(.*?)\n    \}',f,t[i:j],flags=re.S)+t[j:]
V={
 'as it is':lambda t:t,
 'asm on start position':lambda t:sub(t,I,I+' __asm__ ("" : "+r" (at));'),
 'asm on last':lambda t:sub(t,I,I+' __asm__ ("" : "+r" (last));'),
 'none = end + 1':lambda t:sub(sub(t,I,'size_t at = start, last = end + 1;'),Q,'last <= end'),
 'none = -1, last = at + 0*..: last kept as at - 1':lambda t:sub(sub(t,I,'size_t at = start, last = 0;').replace('last = at;','last = at + 1;').replace('ptrdiff_t)last)','ptrdiff_t)(last - 1))'),Q,'last != 0'),
 'last as pointer':lambda t:sub(sub(t,I,'size_t at = start; const unsigned char *last = 0;').replace('last = at;','last = subject + at;').replace('ptrdiff_t)last)','ptrdiff_t)(last - subject))'),Q,'last != 0'),
 'address table':totable,
}
print('## cures')
C=[('latin6 utf8',emit('^.*?(?:error|warning|fatal|panic|timeout|refused)\\z|^(?:failed)')),('cyr6 utf8',emit('^.*?(?:%s)\\z|^(?:failed)'%'|'.join(U[:6]))),('latin2 utf8, harmless',emit('^.*?(?:error|warning)\\z|^(?:failed)')),('cyr4 utf8, slow',emit('^.*?(?:%s)\\z|^(?:failed)'%'|'.join(U[:4])))]
C.append(('first file',open(sys.argv[3]).read().replace(', optimize("no-tree-vrp")','')))
for nm,t in C:
    print('--',nm,'switches',t.count('switch ('))
    for v,f in V.items():
        try: u=f(t)
        except (AssertionError,ValueError) as e: print('   ',v,'n/a',str(e)[:80]); continue
        open(T+'/v.c','w').write(u); print('   ',v,*gcc(T+'/v.c'))
