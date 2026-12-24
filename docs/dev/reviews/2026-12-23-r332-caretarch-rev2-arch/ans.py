# ans.py TREE ENC PATTERN HEX POS -- rx_search and rx_match of one compiler, beside libpcre2 anchored / unanchored
import ctypes,subprocess,sys,tempfile
t,e,p,h,pos=sys.argv[1:6];pos=int(pos);s=bytes.fromhex(h) if not h.startswith('*') else bytes.fromhex(h.split(',')[1])*int(h.split(',')[0][1:])
d=tempfile.mkdtemp();extra=sys.argv[6:]
r=subprocess.run([t+'/build/pcrec','-p','rx','--features','all','-e',e,*extra,'-o',d+'/rx.c','--pattern',p],capture_output=True,text=True)
if r.returncode: print(t[-3:],'REFUSED',r.stderr[:160]);sys.exit()
subprocess.run(['gcc','-O1','-w','-shared','-fPIC','-o',d+'/x.so',d+'/rx.c'],check=True)
class C(ctypes.Structure): _fields_=[('s',ctypes.c_char_p),('l',ctypes.c_size_t),('p',ctypes.c_size_t),('x',ctypes.c_char*512)]
l=ctypes.CDLL(d+'/x.so');b=(ctypes.c_ssize_t*512)();l.rx_match.restype=ctypes.c_ssize_t
g=l.rx_search(ctypes.c_char_p(s),ctypes.c_size_t(len(s)),ctypes.c_size_t(pos),b);c=C(s,len(s),pos)
import re
st=re.findall(r'#define RX_(?:ENGINE|DFA_SCAN|COMPOUND|VM_PREFILTER) "([^"]*)"',open(d+'/rx.c').read())
print(t[-3:],st,'search',g,(b[0],b[1]) if g>0 else None,'match',l.rx_match(ctypes.byref(c)),'bytes',len(open(d+'/rx.c').read()))
