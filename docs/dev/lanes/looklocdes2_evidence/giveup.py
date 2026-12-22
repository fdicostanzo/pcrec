"""giveup.py: F2's answer cell. Two patterns whose rev-1 build answered PCREC_ERR_STEPS (-2); N, S2 (rev 1), S3 (rev 2) and libpcre2 with its match limit raised."""
import subprocess,tempfile; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'
C=[(r'(?<=therein)(?:[a-z ]|[a-z ][a-z ])*quux(\w)\1','quux#','therein '),(r'(?<=token=)(?:[a-z= ]|[a-z= ][a-z= ])*path(\w)\1','path#','token= ')]
D='''#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
#include "rx.h"
int main(int c,char**v){(void)c;char s[4096];strcpy(s,v[2]);for(int i=0;i<40;i++)strcat(s,v[3]);size_t n=strlen(s);ptrdiff_t o[RX_NCAPS][2];int e;PCRE2_SIZE q;
printf("pcrec %d  ",rx_search(s,n,0,o));pcre2_code*k=pcre2_compile((PCRE2_SPTR)v[1],PCRE2_ZERO_TERMINATED,0,&e,&q,0);pcre2_match_context*m=pcre2_match_context_create(0);pcre2_set_match_limit(m,4000000000u);pcre2_set_heap_limit(m,4000000u);
printf("libpcre2 %d  subject %zu bytes\\n",pcre2_match(k,(PCRE2_SPTR)s,n,0,PCRE2_NO_JIT,pcre2_match_data_create_from_pattern(k,0),m),n);}'''
for p,a,b in C:
    for t,pc in (('N',X+'N'),('S2 rev 1','/var/tmp/pcrec-pcrec/scratch/looklocdes/S2'),('S4 rev 2',X+'S4')):
        with tempfile.TemporaryDirectory(dir=X) as d:
            subprocess.run([pc+'/build/pcrec','-p','rx','--features','all','-o',d+'/rx.c','--pattern',p],check=True); open(d+'/a.c','w').write(D)
            subprocess.run(['gcc','-O2','-w','-I'+d,d+'/a.c',d+'/rx.c','-o',d+'/a','-lpcre2-8'],check=True)
            print(p,t,subprocess.run([d+'/a',p,a,b],capture_output=True,text=True,timeout=100).stdout.strip(),flush=True)
