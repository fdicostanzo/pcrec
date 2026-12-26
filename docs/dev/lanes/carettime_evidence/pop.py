"""the population of the caret timing: patterns, encodings, texts and which calls are made on each. No figure in here decides anything; carettime_rule.md does.
rows() yields dicts: grp, enc, pat (str, latin1), texts [(name, size, bytes, calls, named)]; `named` = the page's row the cell is held to, or ''.
groups: listed (the page's patterns) | later (corpus patterns that move, added since the page) | page (the page's table) | shape (reviews r385, r386) | made (r385's 270 hand-made ones) | still (20 that do not move)"""
import os,re,random,sys
H=os.path.dirname(os.path.abspath(__file__));L=H+'/../';W=H+'/../../../../';K=(4096,65536)
sys.dont_write_bytecode=True
rd=lambda f:[l.rstrip('\n').split('\t') for l in open(L+f,encoding='latin1') if l.strip() and l[0]!='#']
def src(f):return open(W+f,encoding='utf8').read()
def cut(b,n,utf):
    b=b[:n]
    while utf:
        try:b.decode('utf8');break
        except UnicodeDecodeError as e:
            if e.end<len(b)-0 and e.start<len(b)-4:break      # a text that was never UTF-8: left alone
            b=b[:e.start]
    return b
DOC=(src('docs/spec/tuning.md')+src('docs/spec/match_api.md')+src('docs/spec/limits.md')).encode();SRC=src('src/ir/dfa.c').encode()
CSV=''.join('%d,ab%d,"x y",foo-%d\n'%(i,i*7,i%9) for i in range(9000)).encode()   # the hand-made probe's CSV file
LOG=open('/home/pcrec/projects/pcrec-bench/bench/loglines/throughput/t-064k-syslog.bin','rb').read()
def rep(p,u,s,n):return p+(u*(n//len(u)+1))[:n//len(u)*len(u)]+s
def ordinary(utf,calls='ASM'):
    for n in K:
        for nm,b in(('spec',DOC),('source',SRC),('log',LOG)):yield 'ord-'+nm,n,cut(b,n,utf),calls,''
un=lambda s:s.encode('latin1').decode('unicode_escape').encode('latin1')
# the page's table, row by row: (name, encoding, pattern, prefix, unit, suffix, calls). The figures are in ana.py.
LW=lambda hs,m,e:hs+(m*80)[:max(len(m),78-len(hs)-len(e))]+e+'\n'
PAGE=[('one match','byte',r'(?:^|\W).*=\d(?:$|\s)','=','=a','=7','A'),('one match','utf8',r'(?:^|\s)\w+\s[0-9](?:$|\s)',' ','a',' 7','A'),
 ('long matches','byte',r'(?:^|\W).*=\d(?:$|\s)','',LW('=','=a','=7'),'','A'),('long matches','utf8',r'(?:^|\s)\w+\s[0-9](?:$|\s)','',LW(' ','ab',' 7'),'','A'),
 ('short matches','byte',r'(?:^|,)\w+\s[0-9](?:$|\s)','',',ab 7 ','','A'),('short matches','utf8',r'(?:^|\s)\w+\s[0-9](?:$|\s)','',' ab 7 ','','A'),
 ('end missing','byte',r'(?:^|x)q[^;]*;(?:$|\s)','xqa;','q','','A'),('end missing','utf8',r'(?:^|x)q[^;]*;(?=;)','xqa;','q','','A'),
 *[('blank lines',e,r'(?:^|\n)\s*(?:\n|$)','','\n','','A') for e in('byte','utf8')],
 *[('csv quoted',e,r'(?:^|,)"[^"\n]*"','','"abcdefgh ijklmnop qrstuvwx abcdefgh ijklmnop qrstuvwx abcdefgh ijklmnop qrstuvwx",','','A') for e in('byte','utf8')],
 *[('csv short',e,r'(?:^|,)[^,\n]*','',u,'','A') for e in('byte','utf8') for u in('ab,cd,efg,h\n','a,b,c\n','1042,Smith,2026-12-25,17.50,open\n',',,,\n')],
 *[('exactly here','byte',p,'',u,'','M') for p,u in((r'(?:^|x)[a-z]*;','x'),(r'(?:^|\s)[^;]*;',' '))],('exactly here','utf8',r'(?:^|\W).*[\x{e9}\x{e8}]\d(?:$|\s)','','=','','M'),
 *[('gain',e,r'(?:^|b)[a-c]+\d','','b','','AS') for e in('byte','utf8')],*[('gain',e,r'(?:^|,)[a-c]+\d','','ab','','M') for e in('byte','utf8')]]
TINY=[('" foo "',e,r'(?:^|\s)foo(?:\s|$)',b' foo ') for e in('byte','utf8')]+[('"ab,cd"',e,r'(?:^|,)[^,\n]*',b'ab,cd') for e in('byte','utf8')]
# reviews r385 (F1's nine) and r386 (F1's splits, F3): pattern, encoding, (prefix, unit, suffix) of its own tail
SHAPE=[('byte',r'(?:^|\s)#(\w+)$',('','a','')),('byte',r'(\A|\s)@(\w+)\z',('','a','')),('byte',r'(?:^|;)\s*(\w+)=(\w*)$',('','a','')),('byte',r'(?:^|\s)TODO:\s*(.*)$',('','a','')),
 ('byte',r'(^|,)"[^"]*$',('','a','')),('byte',r'(?s)(?:^|\n)BEGIN(.*)$',('','a','')),('byte',r'(^|\s)ERR(?:\w+\s)*=\z',('','ab ','ERRab =')),('byte',r'(?:(b|c)|^\b)*ba{1,3}.*+$',('',',a','')),
 ('byte',r'(?>^| )cfoo*?\z',('','o','')),('byte',r'^x|\n(?m:^)a$',('','a','')),('byte',r'^\d+|(?:\n(?m:^)|\s)@.*$',('','a ','')),('byte',r'^#x|\n(?m:^)#\w+$',('','a','')),
 ('byte',r'^#\d|(?:(?m:^)|,)#\w+$',('','a','')),('byte',r'^\d+@|(?:\n(?m:^)|\s)@.*$',('','a ','')),('byte',r'(?<=key=)[a-z]+[^#]*d(?:$|^)',('key=a','m','mmmd')),('utf8',r'(?<=key=)[a-z]+[^#]*d(?:$|^)',('key=a','m','mmmd')),
 ('byte',r'(?:^|,)a.*zz',('','a',',az')),('byte',r'(?:^|,)a.*zz',('','azz','')),('utf8',r'(?:^|x)[^#]*##(?=;)',('','x#a#','')),('utf8',r'(?:^|\b)"[^\x{e9}]*=',('','"ab=','')),('byte',r'(?:^|\b)"[^\xe9]*=',('','"ab=','')),
 ('utf8',r'(?:^|\s)#(\p{L}+)$',('','a','')),('utf8',r'(?:^|,)(\p{L}+)=(.*)$',('','a','')),('utf8',r'(?:^|\W)@(\p{L}+)(?!\w)$',('','a',''))]
# do not move: no `^`; `^` on every branch; `\G`; one byte value before every start. new == today is checked when they are built
STILL=['foo','[a-z]+\\d','\\bkey=\\w+','(a|b)*c','"[^"\\n]*"','\\d{2,4}-\\d\\d','(?:cat|dog)s?','\\w+@\\w+\\.\\w+','.*=\\d','[^,\\n]*','^foo','^\\w+\\s','^(?:a|b)+c','\\A[^;]*;','(?m)^\\w+:','(?m)^#.*$','\\Gfoo','(?:^|(?<=\\n))abc','(?m)\\w+$','(?:\\A|(?<=/))\\.\\.']
def made(enc):
    """r385's hand-made patterns, from its generator with the review's seeds, and the texts that go with each"""
    s=open(L+'caretua3fix_evidence/handmade.py').read();a=sys.argv;sys.argv=['','',enc,{'byte':'385','utf8':'386'}[enc],'1','/dev/null'];g={'__file__':L+'caretua3fix_evidence/handmade.py'}
    exec(s[s.index('import sys'):s.index('lim={')],g);sys.argv=a;want=[];[want.append(x[2]) for x in rd('caretua3end_evidence/results/handmade_%s.tsv'%enc) if x[2] not in want];got={}
    for _ in range(20000):
        p,*tx=g['pat']();got.setdefault(p.replace('\n','\\n'),(p,tx))
        if all(w in got for w in want):break
    return [(got[w][0],lambda n,tx=got[w][1]:dict(g['texts'](*tx,n))) for w in want]
def rows():
    import census                                                              # reread_evidence: words of a pattern's own machine
    for enc in('byte','utf8'):
        u=enc=='utf8';now={x[-1]:x for x in rd('caretua3end_evidence/results/price_%s.tsv'%enc)};lst=[x[-1] for x in rd('caretdesign3_evidence/results/price54_%s.tsv'%enc)]
        lst+=[x[-1] for x in rd('caretdesign3_evidence/results/price_held_utf8.tsv')] if u else []
        for p in lst:
            x=now.get(p);w=[bytes.fromhex(y.replace('-','')) for y in x[-2].split()] if x else None
            yield dict(grp='listed',enc=enc,pat=p,texts=list(ordinary(u)),worst=w,probe=True)
        for p,x in now.items():      # corpus patterns that move and are newer than the page
            if p not in lst:yield dict(grp='later',enc=enc,pat=p,texts=list(ordinary(u,'AS')),worst=[bytes.fromhex(y.replace('-','')) for y in x[-2].split()],probe=True)
        for p in STILL:yield dict(grp='still',enc=enc,pat=p,texts=list(ordinary(u)),worst=None,probe=True)
        for q in dict.fromkeys(x[2] for x in PAGE+TINY if x[1]==enc):
            t=[]
            for nm,e,p,a,b,c,calls in PAGE:
                if (e,p)==(enc,q):t+=[('p%d-'%len(t)+nm.replace(' ','_'),n,rep(a.encode(),b.encode(),c.encode(),n),calls,nm) for n in((4096,65536,262144) if nm=='exactly here' else (4096,16384) if nm=='gain' and 'A' in calls else K)]
            t+=[('p%d-tiny'%len(t),len(b),b,'S',nm) for nm,e,p,b in TINY if (e,p)==(enc,q)];yield dict(grp='page',enc=enc,pat=q,texts=t,worst=None,probe=False)
        for p in dict.fromkeys(x[1] for x in SHAPE if x[0]==enc):
            tails=[x[2] for x in SHAPE if x[:2]==(enc,p)]
            yield dict(grp='shape',enc=enc,pat=p,texts=[*ordinary(u,'AS')]+[('tail%s'%(i or ''),n,rep(a.encode(),b.encode(),c.encode(),n),'ASM','') for i,(a,b,c) in enumerate(tails) for n in K],worst=None,probe=False)
        for p,f in made(enc):
            t=[];cod='utf8' if u else 'latin1'
            for n in K:
                d=f(n)
                for k in('ord-doc','ord-src','ord-csv','dense','lines','one-long','no-b','end-b'):t.append((k,n,d[k].encode(cod,'replace') if not u else d[k].encode(),'A',''))
            yield dict(grp='made',enc=enc,pat=p,texts=t,worst=None,probe=False)
