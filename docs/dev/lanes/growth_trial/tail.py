import re,sys
src,dst=sys.argv[1:3]; t=open(src).read()
i=t.index('static __attribute__((noinline)) void rx__groups('); b=t.index('{\n',i); e=t.index('\n}\n',b)+3; body=t[b+2:e-3]
m=re.search(r'^s\d+:',body,re.M); head=body[:m.start()]
p=re.split(r'^(\w+):\n',body[m.start():],flags=re.M)[1:]; bl=[(p[j],p[j+1]) for j in range(0,len(p),2)]
regs=re.findall(r'ptrdiff_t (r\d+);',head); A='subject, match_end, moved, at'+''.join(', '+r for r in regs)
P='(const unsigned char *subject, ptrdiff_t match_end, ptrdiff_t *moved, ptrdiff_t at'+''.join(f', ptrdiff_t {r}' for r in regs)+')'
go=lambda x: re.sub(r'goto (\w+);',lambda q:f'return rxt_{q.group(1)}({A});',x)
o=''.join(f'static __attribute__((noinline)) void rxt_{l}{P};\n' for l,_ in bl)
for k,(l,x) in enumerate(bl):
    y=go(x); nx='' if re.search(r'return[^;]*;\s*$',y.strip()) or k+1==len(bl) else f'    return rxt_{bl[k+1][0]}({A});\n'
    o+=f'static __attribute__((noinline)) void rxt_{l}{P}\n{{\n    (void)subject; (void)match_end; (void)moved; (void)at;'+''.join(f' (void){r};' for r in regs)+f'\n{y}{nx}}}\n'
open(dst,'w').write(t[:i]+o+t[i:b]+'{\n'+go(head)+'}\n'+t[e:])
