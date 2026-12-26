"""loopmend: the arms, on emitted C. K today's text; R the ROW's exact text (docs/design/memfn/walk_table.md "The text"):
 { size_t H_k = C; while (H_k + d < N && !H_st[S[H_k + d]]) H_k++; C = H_k; }    and, at file scope, the 256-byte table H_st."""
import re
A=r'rx_mf\d+_'
W=re.compile(r'while \((%sc)( [+-] \d+)? < (%sn) && !\((.*?)\)\) (%sc)\+\+; (?=if \(!\()'%(A,A,A))
IDX=re.compile(r'(%ss)\[%sc( [+-] \d+)?\]'%(A,A))
def find(src):
    """the byte loop: where it is, its compares, its stop's truth table; None where the text has none, or a table already"""
    ms=list(W.finditer(src))
    if len(ms)!=1:return None
    m=ms[0];t=m[4];ix={x.group(0) for x in IDX.finditer(t)};r=dict(m=m,n=len(re.findall('<=|>=|==',t)),h=m[1][:-1],off=int((m[2] or '0').replace(' ','')))
    e=IDX.sub('x',t).replace('&&',' and ').replace('||',' or ')
    if len(ix)!=1 or not re.fullmatch(r'[x0-9()<>= andor]*',e):r['h']=None;r['truth']=[];return r
    f=eval('lambda x:'+e);r['truth']=[int(bool(f(x))) for x in range(256)];return r
def loop(r):
    h=r['h'];d=r['m'][2] or ''
    return f"{{ size_t {h}k = {h}c; while ({h}k{d} < {h}n && !{h}st[{h}s[{h}k{d}]]) {h}k++; {h}c = {h}k; }} "
def table(r):return f"static const unsigned char {r['h']}st[256] = {{ "+', '.join(map(str,r['truth']))+" };\n"
def both(src):
    """one file, today's text and under -DLM_ROW the row's: they differ in the loop and the table only"""
    r=find(src)
    if not r or r['h'] is None:return None
    a,b=r['m'].span();i=src.index('\n#include <string.h>\n')+len('\n#include <string.h>\n')
    return src[:i]+'#ifdef LM_ROW\n'+table(r)+'#endif\n'+src[i:a]+'\n#ifdef LM_ROW\n'+loop(r)+'\n#else\n'+src[a:b]+'\n#endif\n'+src[b:],r
