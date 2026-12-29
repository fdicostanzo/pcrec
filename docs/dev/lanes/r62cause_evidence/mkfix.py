"""r62cause: n115.c with the next-byte \\w test as one table load (the ONE change), arms unchanged. mkfix.py IN.c OUT.c"""
import sys,re
s=open(sys.argv[1],encoding='latin-1').read()
a='(rx_mf1_s[rx_mf1_c + 1] <= 47 || (rx_mf1_s[rx_mf1_c + 1] >= 58 && rx_mf1_s[rx_mf1_c + 1] <= 64) || (rx_mf1_s[rx_mf1_c + 1] >= 91 && rx_mf1_s[rx_mf1_c + 1] <= 94) || rx_mf1_s[rx_mf1_c + 1] == 96 || rx_mf1_s[rx_mf1_c + 1] >= 123)'
assert s.count(a)==1
s=s.replace(a,'(!w_tab[rx_mf1_s[rx_mf1_c + 1]])')
t=','.join('1' if (chr(i).isalnum() and i<128) or i==95 else '0' for i in range(256))
s=s.replace('#include <string.h>\n','#include <string.h>\nstatic const unsigned char w_tab[256]={'+t+'};\n',1);assert 'w_tab[256]' in s
open(sys.argv[2],'w',encoding='latin-1').write(s)
