#!/usr/bin/env python3
"""K74's `(?m)^` before an ill-formed end: libpcre2 (PCRE2_MATCH_INVALID_UTF) on 0a c3, every start. pcrec's answers are from rx_search."""
import ctypes, ctypes.util
L = ctypes.CDLL('libpcre2-8.so.0')
S = ctypes.c_size_t; V = ctypes.c_void_p; U = ctypes.c_uint32
L.pcre2_compile_8.restype = L.pcre2_match_data_create_8.restype = V
L.pcre2_compile_8.argtypes = [ctypes.c_char_p, S, U, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(S), V]
L.pcre2_match_data_create_8.argtypes = [U, V]
L.pcre2_match_8.argtypes = [V, ctypes.c_char_p, S, S, U, V, V]
L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(S); L.pcre2_get_ovector_pointer_8.argtypes = [V]
e, o = ctypes.c_int(), S()
p = b'(?m)^'
UTF, INVALID = 0x00080000, 0x04000000
c = L.pcre2_compile_8(p, len(p), UTF | INVALID, e, o, None)
m = L.pcre2_match_data_create_8(1, None)
for t in (b'\n\xc3', b'\na'):
    for at in range(2):
        r = L.pcre2_match_8(c, t, len(t), at, 0, m, None)
        v = L.pcre2_get_ovector_pointer_8(m)
        print(t, at, r, (v[0], v[1]) if r > 0 else '')
