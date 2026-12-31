#!/usr/bin/env python3
"""tests/captures/place_model.py -- how many byte values each place of a fixed-width match admits, asked of libpcre2 alone
(D257: split_check.py's model for the patterns that keep the forward scan). It reads nothing of pcrec: not its text, its
stamps, its machines or its traces.

A pattern whose matches are all of one width, every place independent of the others, is known from ONE of its matches: a byte
belongs at a place exactly when the match still stands with that byte put there. `places` finds a match by growing a text that
libpcre2 calls a partial match, one character at a time, beside one byte before it and one after, and then puts every character
in every place. It answers for such patterns only, and its caller asks it for no others.

Usage: place_model.py OPTS PATTERN  (OPTS: u utf8, i caseless, p UCP, - none): the count at each place."""
import ctypes, ctypes.util, sys
NAME = ctypes.util.find_library('pcre2-8')
ANCHORED, PARTIAL_HARD = 0x80000000, 0x20
CASELESS, UCP, UTF = 0x8, 0x20000, 0x80000
PARTIAL = -2
MOST, TRIES = 64, 20000   # a match's characters; the texts tried for one


class Pat:
    def __init__(self, opts, pat):
        self.L = L = ctypes.CDLL(NAME)
        L.pcre2_compile_8.restype = L.pcre2_match_data_create_8.restype = ctypes.c_void_p
        L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(ctypes.c_size_t)
        L.pcre2_get_ovector_pointer_8.argtypes = L.pcre2_match_data_free_8.argtypes = L.pcre2_code_free_8.argtypes = [ctypes.c_void_p]
        L.pcre2_match_8.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p]
        e, o = ctypes.c_int(), ctypes.c_size_t()
        fl = (UTF if 'u' in opts else 0) | (CASELESS if 'i' in opts else 0) | (UCP if 'p' in opts else 0)
        self.code = L.pcre2_compile_8(pat, ctypes.c_size_t(len(pat)), ctypes.c_uint32(fl), ctypes.byref(e), ctypes.byref(o), None)
        if not self.code: raise ValueError('libpcre2 refuses %r: %d' % (pat, e.value))
        self.md = L.pcre2_match_data_create_8(ctypes.c_uint32(64), None)
        self.ov = L.pcre2_get_ovector_pointer_8(self.md)

    def full(self, before, s, after):
        """Does a match stand on exactly `s`, between `before` and `after`?"""
        t, at = before + s + after, len(before)
        return self.L.pcre2_match_8(self.code, t, len(t), at, ANCHORED, self.md, None) > 0 and self.ov[0] == at and self.ov[1] == at + len(s)

    def open(self, before, s):
        """Can `s`, after `before`, be the beginning of a match?"""
        t = before + s
        return self.L.pcre2_match_8(self.code, t, len(t), len(before), ANCHORED | PARTIAL_HARD, self.md, None) == PARTIAL

    def free(self):
        self.L.pcre2_match_data_free_8(self.md)
        self.L.pcre2_code_free_8(self.code)


def chars(n):
    """Every character of n bytes in UTF-8."""
    lo, hi = ((0, 0x80), (0x80, 0x800), (0x800, 0x10000), (0x10000, 0x110000))[n - 1]
    return [chr(c).encode() for c in range(lo, hi) if not 0xd800 <= c < 0xe000]


def places(opts, pat):
    """The count of byte values at each place, or None where no match was found."""
    p, utf = Pat(opts, pat), 'u' in opts
    one = [b'%c' % c for c in range(0x80 if utf else 256)]
    # what may stand in a match, what may stand beside it: in utf8 the pattern's own characters come before the other long ones
    own = [c.encode() for c in dict.fromkeys(pat.decode('utf8')) if ord(c) > 0x7f] if utf else []
    letters = one + own + (chars(2) if utf else [])
    beside = [b''] + sorted(one, key=lambda c: c not in b' a0\n_-') + own
    tries = 0
    def grow(before, s):
        nonlocal tries
        for a in beside if s else ():
            if p.full(before, b''.join(s), a): return s, a
        if len(s) == MOST: return None
        for c in letters:
            tries += 1
            if tries > TRIES: return None
            t = b''.join(s) + c
            if p.open(before, t) or any(p.full(before, t, a) for a in beside[:8]):
                got = grow(before, s + [c])
                if got: return got
        return None
    try:
        for before in beside:
            tries = 0
            got = grow(before, [])
            if got: break
        else: return None
        s, after = got
        out = []
        for i, c in enumerate(s):
            head, tail = b''.join(s[:i]), b''.join(s[i + 1:])
            fit = [x for x in (chars(len(c)) if utf else one) if p.full(before, head + x + tail, after)]
            out += [len({x[k] for x in fit}) for k in range(len(c))]
        return out
    finally: p.free()


if __name__ == '__main__':
    print(places(sys.argv[1], sys.argv[2].encode()))
