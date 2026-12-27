D='/var/tmp/pcrec-pcrec/scratch/mgr/regs/'
import subprocess
s=open(D+'two.py').read()
s=s.replace("int main('''","""__attribute__((noinline)) size_t u_nx(const unsigned char*s,size_t n,struct sp*o){rx_iter it=rx_iter_init(s,n);ptrdiff_t c[RX_NCAPS][2];size_t t=0;while(rx_next(&it,c)){o[t&4095].s=c[0][0];o[t&4095].e=c[0][1];t++;}return t;}
__attribute__((noinline)) size_t u_nxe(const unsigned char*s,size_t n,struct sp*o){rx_iter it=rx_iter_init(s,n);ptrdiff_t c[RX_NCAPS][2];size_t t=0;while(rx_next(&it,c)){o[t&4095].e=c[0][1];t++;}return t;}
int main('''""",1).replace("case 6:","case 7:r=u_nx(t,n,out);break;case 8:r=u_nxe(t,n,out);break;case 6:").replace("('old','new')","('old','new','reg')").replace("open(D+n+'.c').read()+CALL","(open(D+n+'.c').read() if n!='reg' else open(D+'t_reg.c').read().split('\\n#include <stdio.h>\\n#include <stdlib.h>')[0])+CALL").replace("'w_'","'x_'").replace("'w_%s.c'","'x_%s.c'")
exec(s)
