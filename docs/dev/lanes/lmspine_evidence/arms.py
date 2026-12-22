import re,glob,sys
W=sys.argv[1]
fn=re.compile(r'^(?:static |PCREC_OWN_FRAME |inline |const |struct |unsigned |long )*[\w\*]+[ \*]+(\w+)\(')
tot=0
for p in sorted(glob.glob(W+'/src/**/*.c',recursive=True)):
    L=open(p).read().split('\n'); cur=None; start=0; fs=[]
    for i,l in enumerate(L):
        m=fn.match(l)
        if m and not l.rstrip().endswith(';'): cur=m.group(1); start=i
        if l.startswith('}') and cur: fs.append((cur,start,i)); cur=None
    for f,a,b in fs:
        body='\n'.join(L[a:b+1]); body=re.sub(r'/\*.*?\*/','',body,flags=re.S)
        calls=re.findall(r'\b'+f+r'\(([^;]*?->l\b[^;]*)',body[body.find('{'):] )
        if calls and ('A_CAT' in body or 'default' in body or 'A_ALT' in body):
            tot+=1
            it='SPINE' if 'SPINE_EACH' in body else ''
            lp='LOOP' if re.search(r'a = a->l|= \w+->l[;,)]',body) else ''
            m=re.search(r'case A_CAT:.*?(?=\n    case A_(?!ALT|CAT))',body,re.S)
            print(f'{p[len(W)+1:]}:{a+1} {f} {it} {lp}', '' if it or lp else '\n        '+(m.group(0)[:500] if m else 'NOARM').replace('\n','\n        '))
print(tot)
