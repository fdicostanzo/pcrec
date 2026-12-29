import subprocess
D='/var/tmp/pcrec-pcrec/scratch/mgr/regs/'
src=open(D+'mk.py').read(); CALL=src[src.index("CALL=r'''")+9:src.index("'''\ndef reg")]
new=r'''
__attribute__((noinline)) size_t u_swap(const unsigned char*s,size_t n,struct sp*o){ptrdiff_t b[2][RX_NCAPS][2];size_t p=0,t=0;while(p<=n&&rx_search(s,n,p,b[t&1])==1){ptrdiff_t(*c)[2]=b[t&1];o[t&4095].s=c[0][0];o[t&4095].e=c[0][1];t++;p=NEXT(c[0][0],c[0][1]);}return t;}
__attribute__((noinline)) size_t u_late(const unsigned char*s,size_t n,struct sp*o){ptrdiff_t b[2][RX_NCAPS][2];size_t p=0,t=0;while(p<=n&&rx_search(s,n,p,b[t&1])==1){ptrdiff_t(*c)[2]=b[t&1];if(t){ptrdiff_t(*q)[2]=b[(t-1)&1];o[(t-1)&4095].s=q[0][0];o[(t-1)&4095].e=q[0][1];}t++;p=NEXT(c[0][0],c[0][1]);}
 if(t){ptrdiff_t(*q)[2]=b[(t-1)&1];o[(t-1)&4095].s=q[0][0];o[(t-1)&4095].e=q[0][1];}return t;}
int main('''
CALL=CALL.replace('int main(',new,1).replace('case 2:r=u_nn(t,n,out);break;','case 2:r=u_nn(t,n,out);break;case 5:r=u_swap(t,n,out);break;case 6:r=u_late(t,n,out);break;').replace('w==1||w==2||w==4','w')
for n in ('old','new'):
    open(D+'w_%s.c'%n,'w').write(open(D+n+'.c').read()+CALL); subprocess.run(['gcc','-O2','-w','-I',D,'-o',D+'w_'+n,D+'w_%s.c'%n],check=True)
