"""r62build cause check: from a loopmend bundle program (K under #else, R under LM_ROW) write one file with FOUR arms, each
one change from K or R: K today's; R the row's; RC the row with the compares in place of the table (own cursor kept);
RT today's loop on the shared cursor with the table in place of the compares. python3 -I mkvar.py IN.c OUT.c"""
import re,sys
s=open(sys.argv[1],encoding='latin-1').read()
m=re.search(r'#ifdef LM_ROW\n(\{ size_t (\w+)k = (\w+)c; while \(\2k( [+-] \d+)? < (\w+)n && !(\w+)st\[(\w+)s\[\2k\4?\]\]\) \2k\+\+; \2c = \2k; \} )\n#else\n(while \(\2c\4? < \2n && !\((.*)\)\) \2c\+\+; )\n#endif\n',s)
assert m,'no loop'
h=m[2];d=m[4] or '';R=m[1];K=m[8];cmp=m[9]
RC=f"{{ size_t {h}k = {h}c; while ({h}k{d} < {h}n && !({cmp.replace(h+'s['+h+'c'+d+']',h+'s['+h+'k'+d+']')})) {h}k++; {h}c = {h}k; }} "
RT=f"while ({h}c{d} < {h}n && !{h}st[{h}s[{h}c{d}]]) {h}c++; "
assert cmp.count(h+'s['+h+'c'+d+']')>0
blk=f"#if defined(LM_ROW)\n{R}\n#elif defined(LM_RC)\n{RC}\n#elif defined(LM_RT)\n{RT}\n#else\n{K}\n#endif\n"
s=s[:m.start()]+blk+s[m.end():]
s=s.replace('#ifdef LM_ROW\nstatic const unsigned char','#if defined(LM_ROW) || defined(LM_RT)\nstatic const unsigned char',1)
s=s.replace('#ifdef LM_ROW\nconst unsigned char *lm_table','#if defined(LM_ROW) || defined(LM_RT)\nconst unsigned char *lm_table',1)
assert '#ifdef LM_ROW' not in s
open(sys.argv[2],'w',encoding='latin-1').write(s)
print('arms written:',sys.argv[2])
