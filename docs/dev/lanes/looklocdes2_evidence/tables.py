"""tables.py GROUP...: the three tables by the rule in tables_rule.txt. Groups: bench v15 th he ru el ar hi ja ko emoji asc.
Writes tab_<group>.tsv: pattern, text, bytes of each arm's memchr calls, instructions/byte per arm, matches."""
import sys,os,re,glob,gettext,random,unicodedata,hashlib,subprocess,pickle,collections
sys.dont_write_bytecode=True
X=os.environ.get('LL2','/var/tmp/pcrec-pcrec/scratch/looklocdes2/'); sys.path.insert(0,X)
from corp import comp,corpus
P=X+'N/build/pcrec'; LANGS='th he ru el ar hi ja ko'.split(); LOC='/usr/share/locale/%s/LC_MESSAGES/'
ARMS={'none':['-e','utf8'],'a':['-e','utf8','-I',X+'an','--analysis','u8a'],'b':['-e','utf8','-I',X+'an','--analysis','u8flat'],'c':['-e','utf8','-I',X+'an','--analysis','u8pair']}
SCR=dict(th='THAI',he='HEBREW',ru='CYRILLIC',el='GREEK',ar='ARABIC',hi='DEVANAGARI',ja='CJK|HIRAGANA|KATAKANA',ko='HANGUL',en='LATIN')
def files():
    s=[{os.path.basename(f) for f in glob.glob(LOC%l+'*.mo')} for l in LANGS]
    return sorted(f for f in set.intersection(*s) if not f.startswith('iso_'))
def insc(c,l): return unicodedata.category(c)[0] in 'LM' and re.match(SCR[l],unicodedata.name(c,'')) is not None
def messages(l):
    out=[]
    for f in files():
        cat=gettext.GNUTranslations(open((LOC%(l if l!='en' else 'ru'))+f,'rb'))._catalog
        for k,v in cat.items():
            m=(k[0] if isinstance(k,tuple) else k) if l=='en' else v
            if k!='' and any(insc(c,l) for c in m): out.append(m)
    return out
def cut(b,n=1<<18):
    b=b[:n]
    while True:
        try: b.decode(); return b
        except UnicodeDecodeError: b=b[:-1]
def runs(t,ok):
    out=[];cur=''
    for c in t+'\0':
        if ok(c): cur+=c
        else:
            if cur: out.append(cur)
            cur=''
    return out
def words(l,odd):
    t='\n'.join(odd)
    if l=='th':
        d=[w.split('/')[0].strip() for w in open(sorted(glob.glob('/snap/firefox/*/usr/share/hunspell/th_TH.dic'))[-1],encoding='utf8')][1:]
        w=[x for x in d if 3<=len(x)<=8 and all(insc(c,l) for c in x) and x in t]
    elif l=='ja':
        w=[]
        for n,lo,hi in (('CJK',2,6),('KATAKANA',3,8),('HIRAGANA',3,6)):
            w+=[x for x in runs(t,lambda c:unicodedata.name(c,'').startswith(n) and unicodedata.category(c)[0]=='L') if lo<=len(x)<=hi]
    else: w=[x for x in runs(t,lambda c:insc(c,l)) if 3<=len(x)<=8]
    return sorted(set(w))
def draw(l):
    m=messages(l); text=cut('\n'.join(m[0::2]).encode()); w=words(l,m[1::2])
    return text,random.Random(1221).sample(w,20),len(w)
def emoji():
    s=[]
    for ln in open(X+'N/third_party/ucd-16.0.0/emoji-data.txt',encoding='utf8'):
        k=re.match(r'([0-9A-F]+)(?:\.\.([0-9A-F]+))?\s*;\s*Emoji_Presentation',ln)
        if k: s+=[chr(c) for c in range(int(k[1],16),int(k[2] or k[1],16)+1)]
    r=random.Random(1221); w=r.sample(s,20); m=messages('en')[0::2]
    return cut('\n'.join(x+' '+r.choice(s) for x in m).encode()),w,len(s)
def ascii_texts():
    N=X+'N/'; rd=lambda *g:b'\n'.join(open(f,'rb').read() for q in g for f in sorted(glob.glob(N+q)))
    f=lambda b:bytes(c for c in b if c<128)[:1<<18]
    return dict(english=f(rd('README.md','CONTRIBUTING.md','docs/guide/*.md')),apache=f(rd('third_party/elastic*/apache_logs.txt')),csource=f(rd('src/gen/emit_dfa.c')))
BB='/home/pcrec/projects/pcrec-bench/bench/utf8/'
CV='/var/tmp/pcrec-pcrec/scratch/langtext/cv/'; UNSP='th lo km my ja zh-CN zh-HK zh-TW'.split()
def cvdraw(l):
    fs=sorted(f for f in glob.glob(CV+l+'__*.txt') if 'addresses' not in f and 'singleword' not in f) if l=='fr' else [CV+l+'__sentence-collector.txt']
    L=[x for f in fs for x in open(f,encoding='utf8',errors='replace').read().split('\n') if x.strip()]; q=random.Random(1221)
    ok=lambda c:unicodedata.category(c)[0] in 'LM'; mk=lambda c:unicodedata.category(c)[0]=='M'; text=cut('\n'.join(L[0::2]).encode())
    if l not in UNSP: w=sorted({x for s in L[1::2] for x in runs(s,ok) if 3<=len(x)<=10}); return text,q.sample(w,min(40,len(w))),len(w)
    R=[x for s in L[1::2] for x in runs(s,ok) if len(x)>=2]; w=[]
    while len(w)<40:
        x=q.choice(R); n=q.randint(2,6); i=q.randint(0,max(0,len(x)-n)); y=x[i:i+n]
        if len(y)>=2 and not mk(y[0]) and not (i+n<len(x) and mk(x[i+n])) and y not in w: w.append(y)
    return text,w,len(R)
def pops(g):
    """[(pattern, {text name: bytes})]"""
    if g=='bench':
        t={f[2:-4]:open(BB+'throughput/'+f,'rb').read() for f in sorted(os.listdir(BB+'throughput'))}
        return [(p,t) for p in BENCH]
    if g=='v15':
        W=dict(th=['ตลาด','โรงเรียน','น้ำ'],he=['ספר','ילדים','תודה'],ru=['книга','человек','рынок'],ja=['学校','テレビ','ありがとう'],emoji=['🎉','😂','🚀'])
        return [(w,{l:(emoji() if l=='emoji' else draw(l))[0]}) for l,ws in W.items() for w in ws]
    if g=='asc':
        t=ascii_texts(); m=messages('en'); w=random.Random(1221).sample(words('en',m[1::2]),20); w=[x for x in w]
        mv=pickle.load(open(X+'ascmov.pkl','rb')); return [(p,t) for p in w+random.Random(1221).sample(mv,min(40,len(mv)))]
    if g in('ruci','elci'): text,w,n=draw(g[:2]); return [('(?i)'+x,{g[:2]:text}) for x in w]
    if g[:3]=='cv_': text,w,n=cvdraw(g[3:]); print(g,'population',n,'text bytes',len(text),flush=True); return [(x,{g:text}) for x in w]
    text,w,n=emoji() if g=='emoji' else draw(g); print(g,'word population',n,'text bytes',len(text),file=sys.stderr)
    return [(x,{g:text}) for x in w]
BENCH=['日本語|日本国','日本|日曜|日付',r'\bcat\b',r'\bМосква\b','(?m)^日','(?<=é)x','(?<!日)本','(?i)abc','(?i)αβγ','(?i)москва','(?i)straße','日','Москва','user@例え.jp','日本語','café','@é','é@','Straße','😀{2,4}','(?:日本){2,}','é+','(?<=é)e']
strip=lambda c:re.sub(rb'(?m)^.*(FINDINGS|findings|REQ_WHY).*$',b'',c)
def exe(p,arm):
    r=comp(P,ARMS[arm],p,['-o','-'])
    if r[0]: raise RuntimeError(r[2][:200])
    h=hashlib.sha256(strip(r[1])).hexdigest()[:20]; e=X+'x/'+h
    if not os.path.exists(e):
        d=X+'x/d_'+h; os.makedirs(d,exist_ok=True); open(d+'/rx.c','wb').write(r[1]); open(d+'/rx.h','w').close()
        subprocess.run(['gcc','-O2','-w','-include',d+'/rx.c','-I'+d,'-o',e+'.%d'%os.getpid(),X+'fa.c'],check=True); os.rename(e+'.%d'%os.getpid(),e)
    return e,re.findall(rb'memchr\([^;]*?, *(\d+),',r[1]),h
def ins(e,f,R):
    r=subprocess.run(['perf','stat','-e','instructions:u','-x,',e,f,str(R)],capture_output=True,text=True,timeout=60)
    if r.returncode: raise RuntimeError('run %s %s'%(r.stdout,r.stderr[:100]))
    return int(r.stderr.split(',')[0]),r.stdout.strip()
base={}
def cost(e,f,n):
    k=(e,f)
    if k not in base:
        z=ins(e,f,0)[0]; a,s=ins(e,f,3); base[k]=((a-z)/3/n,s)
    return base[k]
if __name__=='__main__':
    os.makedirs(X+'x',exist_ok=True); os.makedirs(X+'t',exist_ok=True)
    for g in sys.argv[1:]:
        bad=0; o=open(X+'tab_%s.tsv'%g,'w')
        for p,ts in pops(g):
            try: E={a:exe(p,a) for a in ARMS}
            except RuntimeError as x: print(repr(p),'skipped',x,file=sys.stderr); continue
            for t,b in ts.items():
                f=X+'t/%s_%s'%(g if g in('bench','asc') else 'w',t)
                if not os.path.exists(f): open(f,'wb').write(b)
                c={a:cost(E[a][0],f,len(b)) for a in ARMS}
                if len({v[1] for v in c.values()})!=1: bad+=1
                pk=[','.join('%02X:%.2f%%'%(int(m),100*b.count(bytes([int(m)]))/len(b)) for m in E[a][1][:3]) or '-' for a in ARMS]
                print(p if isinstance(p,str) else p.decode('utf8','replace'),t,*pk,*['%.4f'%c[a][0] for a in ARMS],c['none'][1].split()[0],sep='\t',file=o)
        o.close(); print(g,'cells written; answers differ',bad)
