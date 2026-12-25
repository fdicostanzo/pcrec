import ctypes as C
L=C.CDLL('libpcre2-8.so.0')
L.pcre2_compile_8.restype=C.c_void_p; L.pcre2_compile_8.argtypes=[C.c_char_p,C.c_size_t,C.c_uint32,C.POINTER(C.c_int),C.POINTER(C.c_size_t),C.c_void_p]
L.pcre2_match_data_create_8.restype=C.c_void_p; L.pcre2_match_8.argtypes=[C.c_void_p,C.c_char_p,C.c_size_t,C.c_size_t,C.c_uint32,C.c_void_p,C.c_void_p]
for p,s in ((rb'((?:\ba|\1*)bcbbcb)',b'bcbbcb'),(rb'((?:\ba|\1*)bcbbcb)',b'bcbbcbbcbbcb'),(rb'(\1*b)',b'b'),(rb'((?:a|\1*)b)',b'b'),(rb'((?:a|\1*)bb)',b'bb'),(rb'((?:a|\1?)bcb)',b'bcb')):
  for n,o in (('default',0),('NO_START_OPTIMIZE',0x10000),('NO_AUTO_POSSESS',0x4000)):
    e=C.c_int();q=C.c_size_t();c=L.pcre2_compile_8(p,len(p),o,C.byref(e),C.byref(q),None)
    m=L.pcre2_match_data_create_8(20,None); print(p,s,n,L.pcre2_match_8(c,s,len(s),0,0,m,None))
