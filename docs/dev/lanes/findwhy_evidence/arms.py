"""findwhy: the arms. Each is the emitted C with ONE thing changed.
 K   today's window search            D   the forward DFA walk (--memfn=no-window-search), the loop captures get today
 T   K, the stop's test in the finding loop read from a 256-byte table (the test's truth table)
 B   K, an empty asm after the finding loop: same tests, gcc may no longer thread the loop into the code after it
 S   K, the finding loop on its own cursor, handed to the candidate after it (plain C for B's effect)
 M   T and S: the mend's text
 TB  T and B                              TV  T, and every other class test of two compares or more read from a table too
 C   D, the skip loop's table replaced by K's own compare chain
 (compiled -O2; every arm is checked for the same matches on every text)"""
import re
A=r'rx_mf\d+_'
W=re.compile(r'while \((%sc(?: \+ \d+)? < %sn) && !\((.*?)\)\) (%sc)\+\+;(?= if \()'%(A,A,A))
IDX=re.compile(r'%ss\[(%sc(?: [+-] \d+)?)\]'%(A,A))
def truth(test):
    """the 256 truth values of a C test over one byte expression"""
    p=IDX.sub('x',test).replace('&&',' and ').replace('||',' or ')
    if not re.fullmatch(r'[x0-9()<>= andor]*',p):raise ValueError(p)
    f=eval('lambda x:'+p);return [int(bool(f(x))) for x in range(256)]
def table(name,v):return 'static const unsigned char %s[256] = {%s};\n'%(name,','.join(map(str,v)))
def put(src,tabs):
    h='\n#include <string.h>\n';i=src.index(h)+len(h)
    return src[:i]+tabs+src[i:]
def find(src):
    ms=list(W.finditer(src))
    if not ms:return None
    return ms[0]
def T(src,name='rx_tw'):
    m=find(src)
    if not m:return None
    ix=set(IDX.findall(m[2]))
    if len(ix)!=1:return None
    s=re.search(r'%ss(?=\[)'%A,m[2])[0]
    new='while (%s && !%s[%s[%s]]) %s++;'%(m[1],name,s,ix.pop(),m[3])
    return put(src[:m.start()]+new+src[m.end():],table(name,truth(m[2])))
def Bar(src):
    m=re.search(r'while \(%sc[^;]*?(%sc)\+\+;(?= if \()'%(A,A),src)
    if not m:return None
    return src[:m.end()]+' __asm__("" : "+r"(%s));'%m[1]+src[m.end():]
def Sep(src):
    m=find(src)
    if not m:return None
    c=m[3];q=c+'q'
    return src[:m.start()]+'{ size_t %s = %s; while (%s && !(%s)) %s++; %s = %s; }'%(q,c,m[1].replace(c,q),m[2].replace(c,q),q,c,q)+src[m.end():]
def C(d,k):
    m=find(k)
    n=re.search(r'!rx_(?:can_begin_match|start_bytes)\[(subject\[[^\]]*\])\]',d)
    if not m or not n:return None
    dt=re.search(r'rx_(?:can_begin_match|start_bytes)\[256\] = \{(.*?)\}',d,re.S)
    if [int(x) for x in dt[1].replace(' ','').replace('\n','').strip(',').split(',')]!=truth(m[2]):return None   # K stops on another position's bytes
    return d[:n.start()]+'!(%s)'%IDX.sub(lambda _:n[1],m[2])+d[n.end():]
def TV(src):
    t=T(src)
    if not t:return None
    i=t.index('scan_position = ({');i=t.index('_c++;',i)+5;j=t.index('});',i);b=t[i:j];tabs='';n=0;out='';p=0
    while p<len(b):                       # the largest parenthesized test of ONE byte, left to right
        if b[p]!='(':out+=b[p];p+=1;continue
        d=0;q=p
        while True:
            d+={'(':1,')':-1}.get(b[q],0);q+=1
            if d==0:break
        x=b[p:q];ix=set(IDX.findall(x))
        try:
            if len(ix)!=1 or len(re.findall('<=|>=|==',x))<2:raise ValueError
            v=truth(x)
        except (ValueError,SyntaxError):out+=b[p];p+=1;continue
        n+=1;nm='rx_tv%d'%n;tabs+=table(nm,v);s=re.search(r'%ss(?=\[)'%A,x)[0]
        out+='(%s[%s[%s]])'%(nm,s,ix.pop());p=q
    return put(t[:i]+out+t[j:],tabs) if n else None
def arms(k,d):
    r={'K':k,'D':d,'T':T(k),'B':Bar(k),'C':C(d,k),'TV':TV(k),'S':Sep(k)}
    r['TB']=Bar(r['T']) if r['T'] else None
    # M: S's cursor around T's table
    t=r['T'];w=t and re.search(r'while \((%sc(?: \+ \d+)? < %sn) && !(rx_tw\[.*?\]\])\) (%sc)\+\+;'%(A,A,A),t)
    if w:
        c=w[3];q=c+'q';r['M']=t[:w.start()]+'{ size_t %s = %s; while (%s && !%s) %s++; %s = %s; }'%(q,c,w[1].replace(c,q),w[2].replace(c,q),q,c,q)+t[w.end():]
    return {a:s for a,s in r.items() if s}
