import ctypes as C
L=C.CDLL('libpcre2-8.so.0')
V=C.c_void_p
L.pcre2_compile_8.restype=V; L.pcre2_compile_8.argtypes=[C.c_char_p,C.c_size_t,C.c_uint32,C.POINTER(C.c_int),C.POINTER(C.c_size_t),V]
L.pcre2_match_data_create_from_pattern_8.restype=V; L.pcre2_match_data_create_from_pattern_8.argtypes=[V,V]
L.pcre2_match_context_create_8.restype=V; L.pcre2_match_context_create_8.argtypes=[V]
CB=C.CFUNCTYPE(C.c_int,V,V)
L.pcre2_set_callout_8.argtypes=[V,CB,V]
L.pcre2_match_8.argtypes=[V,C.c_char_p,C.c_size_t,C.c_size_t,C.c_uint32,V,V]
L.pcre2_get_ovector_pointer_8.restype=C.POINTER(C.c_size_t); L.pcre2_get_ovector_pointer_8.argtypes=[V]
L.pcre2_pattern_info_8.argtypes=[V,C.c_uint32,V]
NOSTART=0x00010000; NOPOSS=0x00004000
def run(p,s,opt=0):
    e=C.c_int();o=C.c_size_t();p=p.encode();s=s.encode()
    re=L.pcre2_compile_8(p,len(p),opt,C.byref(e),C.byref(o),None)
    if not re: return 'ERR %d'%e.value
    n=[0]
    def cb(a,b): n[0]+=1; return 0
    f=CB(cb); mc=L.pcre2_match_context_create_8(None); L.pcre2_set_callout_8(mc,f,None)
    md=L.pcre2_match_data_create_from_pattern_8(re,None)
    rc=L.pcre2_match_8(re,s,len(s),0,0,md,mc)
    cc=C.c_uint32(); L.pcre2_pattern_info_8(re,4,C.byref(cc))
    if rc<0: return 'none calls=%d'%n[0]
    ov=L.pcre2_get_ovector_pointer_8(md)
    return ' '.join('%d..%d'%(ov[2*g],ov[2*g+1]) if ov[2*g]<10**9 else '-' for g in range(cc.value+1))+' calls=%d'%n[0]
