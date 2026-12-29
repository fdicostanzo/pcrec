#!/usr/bin/env python3
"""accept.py : which spellings of a count each side takes, and whether it reads them the same (texts of a, b, braces, digits)."""
import ctypes as C, subprocess, itertools, sys
W='/home/pcrec/projects/pcrec/worktrees/hunt2'; p2=C.CDLL('libpcre2-8.so.0'); p2.pcre2_compile_8.restype=C.c_void_p
def ok2(p):
    e=C.c_int(); o=C.c_size_t(); return (bool(p2.pcre2_compile_8(p.encode(),C.c_size_t(len(p.encode())),C.c_uint32(0x40),C.byref(e),C.byref(o),None)), e.value)
qs=['{2}','{2,}','{,2}','{2,3}','{0}','{0,0}','{,0}','{,}','{}','{ 2}','{2 }','{ 2 , 3 }','{2 3}','{+2}','{-1}','{2,1}','{65535}','{65536}','{0,65535}','{0,65536}','{,65536}','{99999999999}','{2,x}','{2','{2,','{2,3','{\\x32}','{002}','{1,1}','*','+','?']
items=['a','^','$','\\b','\\B','\\A','\\z','\\Z','\\G','\\K','(?=a)','(?!a)','(?<=a)','(?*a)','(?:^)','(?:)','()','(a)\\1','(a)(?1)','(a)(?R)?','[ab]','\\Qab\\E','\\Q\\E','(?>a)','(?i)','(?C1)','(|a)','a|','a+','a+?','a++','a{2}','a{2}?','','\\x{61}','(?:a|(?=b))']
bad=n=0
for it in items:
    for q in qs:
        for suf in ('','?','+'):
            p=it+q+suf; n+=1; r2,e=ok2(p)
            r=subprocess.run([W+'/build/pcrec-harness','--features','all','-o','-','--pattern',p],capture_output=True)
            m=r.stderr.decode().strip().splitlines(); m=m[-1] if m else ''
            if (r.returncode==0)!=r2: bad+=1; print(f'{p}\tpcre2 {"takes" if r2 else "refuses %d"%e}\tpcrec {"takes" if r.returncode==0 else m[:110]}')
            elif r.returncode>1: print(p,'exit',r.returncode,m[:100])
print(n,'spellings,',bad,'differ')
