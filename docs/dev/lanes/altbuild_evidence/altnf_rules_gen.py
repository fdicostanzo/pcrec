"""altnf_rules_gen.py OUT.rxt -- writes tests/altcls/altnf_rules.rxt, stage
2b's answer witnesses ([RUN-POS-SET], docs/design/alt_normal_form.md §3.2,
§5 2b S-d/S-k/S-w/S-h; lane altbuild, 2026-11-06). EVERY expectation is
read from libpcre2 10.46 (ctypes, /usr/lib/x86_64-linux-gnu/libpcre2-8.so.0;
utf8 cells with UTF|UCP), never from pcrec: span and every capture slot.
A block is `# pcre2-only` (\\K, lookaround and backreferences are outside
python `re`'s tier) and `features all`; a cell whose encoding is "re" is
plain syntax, carries neither, and python `re` checks it here as well."""
import ctypes, re, sys
L = ctypes.CDLL("/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0")
L.pcre2_compile_8.restype = ctypes.c_void_p
L.pcre2_compile_8.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32,
    ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p]
L.pcre2_match_data_create_from_pattern_8.restype = ctypes.c_void_p
L.pcre2_match_data_create_from_pattern_8.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
L.pcre2_match_8.restype = ctypes.c_int
L.pcre2_match_8.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t,
    ctypes.c_size_t, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p]
L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(ctypes.c_size_t)
L.pcre2_get_ovector_pointer_8.argtypes = [ctypes.c_void_p]
L.pcre2_pattern_info_8.restype = ctypes.c_int
L.pcre2_pattern_info_8.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
UTF, UCP, INFO_CAPTURECOUNT, UNSET = 0x00080000, 0x00020000, 4, (1 << 64) - 1

def run(enc, pat, subj):
    err, off = ctypes.c_int(), ctypes.c_size_t()
    p = pat.encode()
    code = L.pcre2_compile_8(p, len(p), (UTF | UCP) if enc == "utf8" else 0,
                             ctypes.byref(err), ctypes.byref(off), None)
    assert code, (pat, err.value)
    nc = ctypes.c_uint32()
    L.pcre2_pattern_info_8(code, INFO_CAPTURECOUNT, ctypes.byref(nc))
    md = L.pcre2_match_data_create_from_pattern_8(code, None)
    rc = L.pcre2_match_8(code, subj, len(subj), 0, 0, md, None)
    if rc == -1: return None
    assert rc > 0, (pat, subj, rc)
    ov = L.pcre2_get_ovector_pointer_8(md)
    sl = lambda i: (-1, -1) if ov[2 * i] == UNSET or i >= rc else (ov[2 * i], ov[2 * i + 1])
    return [sl(i) for i in range(nc.value + 1)]

def q(b):
    out = ""
    for c in b:
        ch = chr(c)
        if ch in '"\\': out += "\\" + ch
        elif 0x20 <= c < 0x7f: out += ch
        else: out += "\\x%02x" % c
    return '"%s"' % out

# (why, enc, pattern, subjects)
CELLS = [
 ("S-d: a merge must not cross an unequal-width sibling (row 3)", "byte", "(?:ab|a|ad)", [b"ad", b"ab", b"a", b"xadx"]),
 ("S-d: the same over three letters", "byte", "(?:for|fo|fox)", [b"fox", b"for", b"fo"]),
 ("S-d: the suffix-side form", "byte", "(?:ac|x|xc)", [b"xc", b"ac", b"x"]),
 ("S-k: a variable-width prefix key is never factored", "byte", "(?:a|ab)c|(?:a|ab)b", [b"abc", b"ac", b"ab", b"abb"]),
 ("S-w: row 2 must read WRITES (\\K)", "byte", "(?:ab|a\\Kd|ad)", [b"ad", b"ab", b"xad"]),
 ("S-w: its capture twin", "byte", "(?:ab|(a)d|ad)\\1?", [b"ada", b"ad", b"ab"]),
 ("S-h: row 1 must not read a head past a missing position", "byte", "(?:ab|a(?:x)?|ad)", [b"ad", b"ax", b"ab"]),
 ("S-h control: a repeat contributes no head, row 3 refuses", "byte", "(?:ab|ax+|ad)", [b"ad", b"axx", b"ab"]),
 ("S-b (review r53 F3): a backreference is a WALL in the head rule; read as a unit, ad merges past \\1dd", "byte", "(a)(?:ab|\\1dd|ad)", [b"aadd", b"aab", b"aad"]),
 ("row 2 reads the CONSUMED width, never a lookahead's (r7 SND-4)", "byte", "(?:ab|(?=ad)a|ad)", [b"ad", b"ab"]),
 ("a lookahead holding a capture writes (row 3)", "byte", "(?:ab|(?=(a))ad|ad)", [b"ad", b"ab"]),
 ("P never keys through \\K (r7 SND-3)", "byte", "(?:x\\Kac|xab)", [b"xac", b"xab"]),
 ("M across a branch row 1 passes", "byte", "x(?:a|b|cd|e|f)y", [b"xey", b"xcdy", b"xfy", b"xgy"]),
 ("M and S: the review's cells", "byte", "aaa|aab|aba|bba", [b"bba", b"aba", b"aab", b"bab"]),
 ("", "byte", "aab|bbb|bab", [b"bab", b"bbb", b"abb"]),
 ("", "byte", "ab|abc|ad", [b"abc", b"ad"]),
 ("", "byte", "aaa|ab|aab", [b"aab", b"aaa", b"ab"]),
 ("duplicates dropped", "byte", "bba|bb|bba|bb", [b"bba", b"bb", b"b"]),
 ("S then M over the heads P created", "byte", "(?:ab\\b|ad\\b)", [b"ad", b"ab", b"adq"]),
 ("S keeps the tried order with \\K in a head", "byte", "(?:a\\Kc|bc)", [b"ac", b"bc"]),
 ("S over a repeat tail", "byte", "(?:x(?:y)*z|w(?:y)*z)", [b"wyyz", b"xz", b"wz"]),
 ("S never factors a capture", "byte", "(?:a(x)|b(x))", [b"bx", b"ax"]),
 ("P with a set-valued key", "byte", "[ab]x|[ab]y|[ab]", [b"by", b"a", b"bz"]),
 ("utf8: P and M at code-point level", "utf8", "(?:éa|éb|ç)", ["éb".encode(), "ç".encode(), "éc".encode()]),
 ("utf8: the premise shape under a fold", "utf8", "(?i)(?:αb|α|αd)", ["αd".encode(), "Αb".encode()]),
 ("review r283 F2: a group opened at the front of a rest keeps what follows it (S4849)", "re", "a(?:bb)cab|ab", [b"abbcab", b"abb", b"xab"]),
 ("review r283 F2: a span is counted for the width in hand, not the last one asked (S4850)", "re", "ab|a|ad|c", [b"ad", b"ab", b"c"]),
 ("review r283 F2: the adjacency head reads every element of a branch (S4851)", "re", "c|ac?|a", [b"ac", b"a", b"c"]),
 # K203: the two classes differ and share one 64-bit `anf_cls_hash` (found by a birthday search; stale if that hash changes,
 # which altnf_hash_copy and the k203 lines of tests/resource/run_resource_tests.sh section 1g watch)
 ("K203: two different classes with one hash are not duplicates (S4935; the hash: tests/resource section 1g, altnf_hash_copy)", "utf8", "[\\x{4e6b}-\\x{4e6d}\\x{5fd4}]x|[\\x{4e6b}-\\x{4e6c}\\x{5fd6}-\\x{57abb}]x",
  ["\u6000x".encode(), "\u5fd4x".encode(), "\u4e6dx".encode(), "\u5fd5x".encode()]),
 ("K203: nor one prefix; the rests differ in two positions, so only rule P compares the two (S4935, review r297 F6)", "utf8",
  "[\\x{4e6b}-\\x{4e6d}\\x{5fd4}]xq|[\\x{4e6b}-\\x{4e6c}\\x{5fd6}-\\x{57abb}]yr",
  ["\u6000yr".encode(), "\u5fd4yr".encode(), "\u5fd4xq".encode(), "\u4e6byr".encode()]),
 # review r297 F2: a fold makes the last branch equal to the first, and what lies between refuses the move
 ("a branch a fold made equal to an earlier one is dropped whatever lies between (r297 F2): a repeat", "re", "(?:bx|by|b*|b[xy])y", [b"bxy", b"byy", b"by", b"bby", b"bxz"]),
 ("the same: a capture between", "re", "(?:bx|by|(b)*|b[xy])(?:y|$)", [b"bxy", b"by", b"bbb", b"bxx"]),
 ("the same: \\K between", "byte", "(?:bx|by|b\\Kx?|b[xy])y", [b"bxy", b"byy", b"by", b"bxx"]),
 ("the same: a call between", "byte", "(b?c)(?:bx|by|(?1)*|b[xy])y", [b"cbxy", b"bcbcy", b"cbyy", b"cby", b"bcbcbxy"]),
 ("K211: two positions came to one grown class, and the first of them grows again (S5025)", "re", "2yd|4yd|[24]yg|6y[dg]|[246]ya|[246]y[ce]|[13]xa|[13]x[ce]|1xb|3xb", [b"2yb", b"6ye", b"6yd", b"3xb", b"1xg"]),
 ("K211: a class that another left behind when it grew on is come to again, and the other then grows twice (S5024)", "re", "2yd|4yd|[24]yh|[68]y[dh]|[1357]xa|[1357]x[ce]|1xg|[357]xg|[13]xb|5xb|[135]xi|7x[bi]|[2468]y[ac]|[26]ye|[48]ye", [b"2yb", b"8yg", b"8yh", b"6ye", b"7xi", b"1xh"]),
]

def main():
    out = ["# tests/altcls/altnf_rules.rxt -- [RUN-POS-SET] stage 2b: the alternation",
           "# owner's rules M, P and S at the altcls caller (docs/design/alt_normal_form.md",
           "# §3.2-§3.3, §5 2b), the answer witnesses of sabotage rows S1888-S1893.",
           "#",
           "# GENERATED by docs/dev/lanes/altbuild_evidence/altnf_rules_gen.py: every",
           "# span and capture slot below was read from libpcre2 10.46, never from",
           "# pcrec. `# pcre2-only`: \\K, lookaround, backreferences; the rest is `re`'s too.", ""]
    for why, enc, pat, subs in CELLS:
        if why: out.append("# " + why)
        if enc != "re": out.append("# pcre2-only")
        out.append("pattern " + pat)
        if enc != "re": out.append("features all")
        if enc == "utf8": out.append("encoding utf8")
        for s in subs:
            r = run(enc, pat, s)
            if enc == "re":
                m = re.search(pat.encode(), s)
                assert (m and m.span()) == (r and r[0]), (pat, s, m, r)
            if r is None:
                out.append("n " + q(s)); continue
            out.append("m %s %d %d" % (q(s), r[0][0], r[0][1]))
            for i, (a, b) in enumerate(r[1:], 1):
                out.append("g %d %d %d" % (i, a, b))
        out.append("")
    open(sys.argv[1], "w").write("\n".join(out))

main()
