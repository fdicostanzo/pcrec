import sys,subprocess,time,resource; sys.path.insert(0,sys.argv[1]); import tagmodel as M,gen
for k in(8,16,34):
    m=M.Mach(b'^(?:(\\w+)[,;]?){1,%d}$'%k,'');c='#include <stddef.h>\n#include <string.h>\n#define PCREC_UNSET ((ptrdiff_t)-1)\n'+gen.code(m)+'void go(const unsigned char*b,size_t n,size_t S,size_t E,ptrdiff_t(*c)[2]){tagged_finish(b,n,S,E,c);}\n'
    f=sys.argv[2]+'/g%d.c'%k;open(f,'w').write(c);r=subprocess.run(['perf','stat','-x,','-e','instructions:u','gcc','-O2','-w','-c',f,'-o',f[:-1]+'o'],capture_output=True,text=True).stderr.split(',')[0];print(k,m.n,len(c),r,flush=True)
