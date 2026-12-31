import re,sys
src,dst,K=sys.argv[1],sys.argv[2],int(sys.argv[3]); t=open(src).read()
i=t.index('static __attribute__((noinline)) void rx__groups('); b=t.index('{\n',i); e=t.index('\n}\n',b)+3; body=t[b+2:e-3]
m=re.search(r'^s\d+:',body,re.M); head=body[:m.start()]; rest=body[m.start():]
parts=re.split(r'^(s\d+|end\d*|lost|\w+):\n',rest,flags=re.M)[1:]; blocks=[(parts[j],parts[j+1]) for j in range(0,len(parts),2)]
st=[x for x in blocks if re.fullmatch(r's\d+',x[0])]; tail=[x for x in blocks if x not in st]
regs=re.findall(r'ptrdiff_t (r\d+);',head); n=len(st); size=-(-n//K); home={}
for j,(l,_) in enumerate(st): home[l]=j//size
tl={l:-(q+1) for q,(l,_) in enumerate(tail)}
P='struct rxg { ptrdiff_t at; '+''.join(f'ptrdiff_t {r}; ' for r in regs)+'};\n'; fn=[]
save='g->at = at; '+''.join(f'g->{r} = {r}; ' for r in regs)
for c in range((n-1)//size+1):
    mine=[x for x in st if home[x[0]]==c]
    def go(mm):
        l=mm.group(1)
        if l in tl: return '{ '+save+f'return {tl[l]}; }}'
        return mm.group(0) if home[l]==c else '{ '+save+f'return {l[1:]}; }}'
    s=f'static __attribute__((noinline)) int rxg{c}(const unsigned char *subject, ptrdiff_t subject_length, ptrdiff_t match_end, struct rxg *g, int s)\n{{\n    ptrdiff_t at = g->at;'+''.join(f' ptrdiff_t {r} = g->{r};' for r in regs)+'\n    (void)subject_length;\n    switch (s) {\n'
    s+=''.join(f'    case {l[1:]}: goto {l};\n' for l,_ in mine)+'    default: __builtin_unreachable();\n    }\n'
    for k,(l,x) in enumerate(mine): s+=f'{l}:\n'+re.sub(r'goto (\w+);',go,x)
    fn.append(s+'    __builtin_unreachable();\n}\n')
sig=t[i:b]; first=re.search(r'goto s(\d+);',head).group(1)
drv=sig+'{\n'+re.sub(r'    goto s\d+;\n','',head)+'    struct rxg g_, *g = &g_; int s = '+first+';\n    '+save+'\n    for (;;) switch (s) {\n'
for c in range(len(fn)):
    for l,_ in st:
        if home[l]==c: drv+=f'    case {l[1:]}:'
    drv+=f' s = rxg{c}(subject, subject_length, match_end, g, s); break;\n'
load='at = g->at; '+''.join(f'{r} = g->{r}; ' for r in regs)
for l,_ in tail: drv+=f'    case {tl[l]}: {load} goto {l};\n'
drv+='    default: __builtin_unreachable();\n    }\n'+''.join(f'{l}:\n{x}' for l,x in tail)+'\n}\n'
open(dst,'w').write(t[:i]+P+''.join(fn)+drv+t[e:]); print(src[-6:],'states',n,'functions',len(fn),'left',sum(len(re.findall(r'return \d+;',f)) for f in fn),'of',sum(len(re.findall(r'goto s\d+;',x)) for _,x in st))
