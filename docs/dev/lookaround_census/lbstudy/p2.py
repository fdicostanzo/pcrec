"""Minimal libpcre2-8 ctypes oracle for lbstudy: first match (start, end) from startpos."""
import ctypes as C

_L = C.CDLL("libpcre2-8.so.0")
_L.pcre2_compile_8.restype = C.c_void_p
_L.pcre2_compile_8.argtypes = [C.c_char_p, C.c_size_t, C.c_uint32, C.POINTER(C.c_int), C.POINTER(C.c_size_t), C.c_void_p]
_L.pcre2_match_data_create_from_pattern_8.restype = C.c_void_p
_L.pcre2_match_data_create_from_pattern_8.argtypes = [C.c_void_p, C.c_void_p]
_L.pcre2_match_8.restype = C.c_int
_L.pcre2_match_8.argtypes = [C.c_void_p, C.c_char_p, C.c_size_t, C.c_size_t, C.c_uint32, C.c_void_p, C.c_void_p]
_L.pcre2_get_ovector_pointer_8.restype = C.POINTER(C.c_size_t)
_L.pcre2_get_ovector_pointer_8.argtypes = [C.c_void_p]

CASELESS = 0x8
UTF = 0x80000
NO_UTF_CHECK = 0x40000000


class P2:
    def __init__(self, pat, opts=0):
        if isinstance(pat, str):
            pat = pat.encode("utf-8")
        e = C.c_int()
        o = C.c_size_t()
        self.code = _L.pcre2_compile_8(pat, len(pat), opts, C.byref(e), C.byref(o), None)
        if not self.code:
            raise ValueError("pcre2 compile error %d at %d" % (e.value, o.value))
        self.md = _L.pcre2_match_data_create_from_pattern_8(self.code, None)
        self.utf = bool(opts & UTF)

    def match(self, subj, start=0):
        rc = _L.pcre2_match_8(self.code, subj, len(subj), start, 0, self.md, None)
        if rc < 0:
            if rc == -1:
                return None
            raise RuntimeError("pcre2 match rc %d" % rc)
        ov = _L.pcre2_get_ovector_pointer_8(self.md)
        return (ov[0], ov[1])
