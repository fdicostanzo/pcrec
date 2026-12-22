"""extract.py -- every worked line of core.md/library.md whose program has a language-level `&` or `~`.
A worked line = one with WHOLE/SEARCHED/FIND-ALL answers, or 'modes: a compile error'. Program = text from the last-answer '(`' to line end.
Language-level = outside string literals and outside rx text (inside ${...} of rx text counts)."""
import re,sys,json
D=sys.argv[2].rstrip('/')+'/'   # path changed by lane u7rev: extract.py ROWS.json PREDICATES_DIR, classify.py ROWS.json, trial.py ROWS2.json
def lang(s):
    """s with rx text and strings blanked (S for string, R for rx), ${} bodies kept"""
    out=[];i=0;n=len(s)
    def expr(i,close):
        while i<n:
            c=s[i]
            if close and c=='}' : return i+1
            if c=='"':
                j=i+1
                while j<n and s[j]!='"':
                    j+= 2 if s[j]=='\\' else 1
                out.append('S');i=j+1;continue
            if c=='/' :
                out.append('R');i=rx(i+1);continue
            if c=='{' : out.append('{'); i=expr(i+1,True); out.append('}');continue
            out.append(c);i+=1
        return i
    def rx(i):
        while i<n:
            if s[i]=='\\': i+=2;continue
            if s.startswith('${',i): out.append('${');i=expr(i+2,True);out.append('}');continue
            if s[i]=='/': return i+1
            i+=1
        return i
    expr(0,False);return ''.join(out)
rows=[]
for f in ('core','library'):
    sec=''
    for ln,l in enumerate(open(D+f+'.md'),1):
        l=l.rstrip('\n')
        m=re.match(r'^#.*\[([a-z0-9/-]+)\]',l)
        if m: sec=m.group(1);continue
        if 'FIND-ALL' in l and '(`' in l: i=l.rfind('FIND-ALL'); k='answers'
        elif re.search(r'modes: a compile error',l) and '(`' in l: i=l.find('modes: a compile error'); k='lang-error'
        else: continue
        j=l.find('(`',i)
        if j<0: continue
        t=l[j+1:]
        spans=re.findall(r'`([^`]+)`(?:\s*:=\s*`([^`]+)`)?',t)
        prog=spans[0][0]; 
        defs=re.findall(r'([A-Za-z_0-9]+(?:\([^()`]*\))?) := `([^`]+)`',t)
        full=prog+' ;; '+' ;; '.join('%s := %s'%d for d in defs)
        L=lang(full.replace(' ;; ','\n'))
        if '&' not in L and '~' not in L: continue
        rows.append(dict(file=f,line=ln,sec=sec,kind=k,prog=prog,defs=defs,lang=L))
json.dump(rows,open(sys.argv[1],'w'),indent=0)
from collections import Counter
print(len(rows),Counter((r['file'],r['kind']) for r in rows))
